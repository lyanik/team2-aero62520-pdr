"""Keep colour detection live and use only timestamp-compatible aligned depth."""

import json
import math
import time

from aero_interfaces.msg import BlockDetection, BlockDetectionArray
from cv_bridge import CvBridge
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import CameraInfo, Image
from std_msgs.msg import String
from visualization_msgs.msg import MarkerArray

from aero_vision.calibration import CalibrationCache
from aero_vision.colour_stability import ColourStability
from aero_vision.detector import annotate, load_ranges
from aero_vision.frame_buffer import FrameBuffer, stamp_ns
from aero_vision.rgbd import CameraIntrinsics, detect_2d, detect_rgbd
from aero_vision.rviz_markers import make_markers


class VisionNode(Node):
    """Publish frame-local observations with explicit validity of surface points."""

    def __init__(self, **kwargs):
        """Configure independent inputs, bounded history and processing outputs."""
        super().__init__('vision_node', **kwargs)
        defaults = {
            'image_topic': '/camera/camera/color/image_raw',
            'depth_topic': '/camera/camera/aligned_depth_to_color/image_raw',
            'camera_info_topic': '/camera/camera/color/camera_info',
            'colour_ranges_file': '',
            'min_area': 500,
            'min_area_fraction': 0.005,
            'max_area_fraction': 0.5,
            'min_fill': 0.3,
            'max_aspect_ratio': 8.0,
            'reject_border': True,
            'min_value': 0,
            'min_depth_m': 0.15,
            'max_depth_m': 3.0,
            'min_depth_samples': 20,
            'min_valid_fraction': 0.25,
            'max_depth_spread_m': 0.12,
            'sync_slop_sec': 0.05,
            'sync_queue_size': 10,
            'processing_rate_hz': 10.0,
            'require_depth': False,
            'colour_reliability': 'best_effort',
            'depth_reliability': 'best_effort',
            'publish_debug_image': True,
            'stabilize_colours': False,
        }
        self.settings = {
            name: self.declare_parameter(name, default).value
            for name, default in defaults.items()
        }
        p = self.settings
        if (p['sync_slop_sec'] <= 0 or p['sync_queue_size'] < 1 or
                not math.isfinite(p['processing_rate_hz']) or p['processing_rate_hz'] <= 0):
            raise ValueError('Invalid synchronisation or processing rate settings')
        for name in ('colour_reliability', 'depth_reliability'):
            if p[name] not in ('best_effort', 'reliable'):
                raise ValueError(f'{name} must be best_effort or reliable')
        self.detector_options = {
            name: p[name] for name in ('min_area', 'min_area_fraction',
                                       'max_area_fraction', 'min_fill',
                                       'max_aspect_ratio', 'reject_border', 'min_value')
        }
        self.detector_options['ranges'] = load_ranges(p['colour_ranges_file'])
        self.colour_stability = ColourStability()
        self.depth_options = {
            name: p[name] for name in ('min_depth_m', 'max_depth_m', 'min_depth_samples',
                                       'min_valid_fraction', 'max_depth_spread_m')
        }
        self.bridge = CvBridge()
        sensor_qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST, depth=5,
            reliability=ReliabilityPolicy.BEST_EFFORT)
        colour_qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST, depth=1,
            reliability=(ReliabilityPolicy.RELIABLE if p['colour_reliability'] == 'reliable'
                         else ReliabilityPolicy.BEST_EFFORT))
        depth_qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST, depth=5,
            reliability=(ReliabilityPolicy.RELIABLE if p['depth_reliability'] == 'reliable'
                         else ReliabilityPolicy.BEST_EFFORT))
        preview_qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST, depth=1,
            reliability=ReliabilityPolicy.RELIABLE)
        self.results_publisher = self.create_publisher(
            BlockDetectionArray, '/aero/detections', 1)
        self.json_publisher = self.create_publisher(
            String, '/aero/vision/detections_json', 1)
        self.marker_publisher = self.create_publisher(
            MarkerArray, '/aero/vision/markers', 1)
        self.debug_publisher = self.create_publisher(
            Image, '/aero/vision/debug_image', preview_qos)
        self.calibration = CalibrationCache()
        self.frames = FrameBuffer(p['sync_queue_size'], p['sync_slop_sec'])
        self.input_counts = {'colour': 0, 'depth': 0, 'info': 0}
        self.paired_frames = self.replaced_frames = self.processed_frames = 0
        self.rgbd_frames = 0
        self.processing_seconds = self.pair_delta_seconds = 0.0
        self.stats_started = time.monotonic()
        self.colour_subscription = self.create_subscription(
            Image, p['image_topic'], self.colour_callback, colour_qos)
        self.depth_subscription = self.create_subscription(
            Image, p['depth_topic'], self.depth_callback, depth_qos)
        self.info_subscription = self.create_subscription(
            CameraInfo, p['camera_info_topic'], self.camera_info_callback, sensor_qos)
        self.processing_timer = self.create_timer(
            1.0 / p['processing_rate_hz'], self.process_latest_frame)
        self.last_frame = self.last_rgbd_frame = time.monotonic()
        self.watchdog = self.create_timer(5.0, self.check_stream)
        self.get_logger().info(
            f"Colour-driven detector started; require_depth={p['require_depth']}, "
            f"colour_reliability={p['colour_reliability']}, "
            f"depth_reliability={p['depth_reliability']}, "
            f"processing_rate_hz={p['processing_rate_hz']}.")
        self.get_logger().info(
            'Preview uses scale-aware white labels on dark backgrounds; '
            f"min_value={p['min_value']}.")
        self.get_logger().info(
            f"Loaded colour palette: {p['colour_ranges_file'] or 'built-in defaults'}; "
            f"stabilize_colours={p['stabilize_colours']}. "
            'Confirmation changes colour labels only; positions remain current-frame samples.')

    def check_stream(self):
        """Separate live colour throughput from usable RGB-D and input rates."""
        now = time.monotonic()
        elapsed = max(now - self.stats_started, 1e-6)
        mean_ms = self.processing_seconds * 1000 / max(self.processed_frames, 1)
        mean_delta_ms = self.pair_delta_seconds * 1000 / max(self.paired_frames, 1)
        self.get_logger().info(
            f'vision {self.processed_frames / elapsed:.1f} FPS; '
            f'RGB-D {self.rgbd_frames / elapsed:.1f} FPS; '
            f'mean processing {mean_ms:.1f} ms; '
            f"colour {self.input_counts['colour'] / elapsed:.1f} FPS; "
            f"depth {self.input_counts['depth'] / elapsed:.1f} FPS; "
            f"info {self.input_counts['info'] / elapsed:.1f} Hz; "
            f'paired stamp gap {mean_delta_ms:.1f} ms; '
            f'replaced {self.replaced_frames} pending colour frames')
        self.stats_started = now
        self.paired_frames = self.replaced_frames = self.processed_frames = 0
        self.rgbd_frames = 0
        self.processing_seconds = self.pair_delta_seconds = 0.0
        self.input_counts = dict.fromkeys(self.input_counts, 0)
        if now - self.last_frame > 5:
            self.get_logger().warning('No processed colour frame for 5s. Check input/errors.')
        if now - self.last_rgbd_frame > 5:
            self.get_logger().warning(
                'No usable RGB-D pair for 5s. Check aligned depth rate, USB/driver, '
                'transport QoS and timestamps. 2D detections have invalid positions.')

    def colour_callback(self, msg):
        """Replace the pending colour frame regardless of depth availability."""
        self.input_counts['colour'] += 1
        self.replaced_frames += int(self.frames.add_colour(msg))

    def depth_callback(self, msg):
        """Retain bounded aligned-depth history for capture-time matching."""
        self.input_counts['depth'] += 1
        self.frames.add_depth(msg)

    def camera_info_callback(self, info):
        """Cache calibration independently of the image capture rate."""
        self.input_counts['info'] += 1
        self.calibration.update(info)

    def process_latest_frame(self):
        """Consume colour once, using a matched depth or explicit 2D fallback."""
        pending = self.frames.take()
        if pending is None:
            return
        colour, depth = pending
        info = None
        reason = 'depth_unavailable'
        if depth is not None:
            self.paired_frames += 1
            self.pair_delta_seconds += abs(stamp_ns(colour) - stamp_ns(depth)) / 1e9
            try:
                info = self.calibration.for_pair(colour, depth)
            except ValueError as exc:
                self.get_logger().warning(str(exc), throttle_duration_sec=5.0)
                reason = 'calibration_unavailable'
        if self.settings['require_depth'] and (depth is None or info is None):
            return
        self.image_callback(colour, depth, info, reason)

    def image_callback(self, colour_msg, depth_msg, info, fallback_reason):
        """Detect in the current colour image without ever reusing stale 3D."""
        started = time.monotonic()
        try:
            frame_id = colour_msg.header.frame_id
            frame = self.bridge.imgmsg_to_cv2(colour_msg, desired_encoding='bgr8')
            used_depth = False
            if depth_msg is not None and info is not None:
                try:
                    depth = self.bridge.imgmsg_to_cv2(depth_msg, desired_encoding='passthrough')
                    intrinsics = CameraIntrinsics(
                        info.width, info.height, info.k[0], info.k[4], info.k[2], info.k[5],
                        tuple(info.d), info.distortion_model)
                    items = detect_rgbd(frame, depth, depth_msg.encoding, intrinsics,
                                        self.detector_options, **self.depth_options)
                    used_depth = True
                except Exception as exc:
                    self.get_logger().error(
                        f'RGB-D rejected: {exc}', throttle_duration_sec=5.0)
                    if self.settings['require_depth']:
                        return
                    fallback_reason = 'depth_error'
            if not used_depth:
                items = detect_2d(frame, self.detector_options, fallback_reason)
        except Exception as exc:
            self.get_logger().error(f'Colour frame rejected: {exc}', throttle_duration_sec=5.0)
            return
        self.last_frame = time.monotonic()
        if used_depth:
            self.rgbd_frames += 1
            self.last_rgbd_frame = self.last_frame
        if self.settings['stabilize_colours']:
            items = self.colour_stability.update(
                items, started, (frame_id, colour_msg.width, colour_msg.height))
        result = BlockDetectionArray()
        result.header = colour_msg.header
        for index, item in enumerate(items):
            block = BlockDetection()
            block.index = index
            block.colour = item['colour']
            block.shape = item['shape']
            block.bbox = item['bbox']
            block.centre_px = item['centre_px']
            block.area_px = item['area_px']
            block.position_valid = item['position_m'] is not None
            if block.position_valid:
                block.position.x, block.position.y, block.position.z = item['position_m']
            block.depth_status = item['depth_status']
            block.depth_valid_fraction = item['depth_valid_fraction']
            block.depth_samples = item['depth_samples']
            result.detections.append(block)
        self.results_publisher.publish(result)
        if self.marker_publisher.get_subscription_count():
            self.marker_publisher.publish(make_markers(colour_msg.header, items))
        if self.json_publisher.get_subscription_count():
            payload = {
                'schema_version': 1,
                'mode': 'rgbd' if used_depth else 'rgb',
                'header': {
                    'stamp': {'sec': colour_msg.header.stamp.sec,
                              'nanosec': colour_msg.header.stamp.nanosec},
                    'frame_id': frame_id,
                },
                'detections': [dict(index=index, **item) for index, item in enumerate(items)],
            }
            self.json_publisher.publish(String(data=json.dumps(payload, allow_nan=False)))
        if (self.settings['publish_debug_image'] and
                self.debug_publisher.get_subscription_count()):
            debug = self.bridge.cv2_to_imgmsg(annotate(frame, items), encoding='bgr8')
            debug.header = colour_msg.header
            self.debug_publisher.publish(debug)
        self.processed_frames += 1
        self.processing_seconds += time.monotonic() - started


def main(args: list[str] | None = None) -> None:
    """Run the detector with the repository's ROS lifecycle convention."""
    try:
        rclpy.init(args=args)
        node = VisionNode()
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except Exception as e:
        print(e)


if __name__ == '__main__':
    main()
