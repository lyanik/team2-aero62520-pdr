"""Save a native-resolution ROS colour frame as PNG, without RViz or overlays."""

import argparse
import json
from pathlib import Path
import time

import cv2
from cv_bridge import CvBridge
import rclpy
from rclpy.node import Node
from rclpy.qos import HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import Image


def main():
    """Capture one received frame with bounded waiting and retain its metadata."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--topic', default='/camera/camera/color/image_raw')
    parser.add_argument('--output', type=Path, default=Path('/tmp/aero-colour.png'))
    parser.add_argument('--reliability', choices=['reliable', 'best_effort'], default='reliable')
    parser.add_argument('--timeout', type=float, default=15.0)
    args = parser.parse_args()
    if not 0 < args.timeout < float('inf'):
        parser.error('--timeout must be finite and positive')
    if args.output.suffix.lower() != '.png':
        parser.error('--output must end in .png to keep a lossless source image')

    rclpy.init(args=[])
    node = Node('capture_colour_frame')
    received = []

    def receive(message):
        if not received:
            received.append(message)

    qos = QoSProfile(
        history=HistoryPolicy.KEEP_LAST, depth=1,
        reliability=(ReliabilityPolicy.RELIABLE if args.reliability == 'reliable'
                     else ReliabilityPolicy.BEST_EFFORT))
    subscription = node.create_subscription(Image, args.topic, receive, qos)
    try:
        deadline = time.monotonic() + args.timeout
        while not received and rclpy.ok() and time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=min(0.2, max(0.0, deadline - time.monotonic())))
        if not received:
            raise RuntimeError(
                'No colour frame received. Check topic/publisher and QoS; '
                'use --reliability best_effort for a Best Effort publisher.')
        message = received[0]
        frame = CvBridge().imgmsg_to_cv2(message, desired_encoding='bgr8')
        args.output.parent.mkdir(parents=True, exist_ok=True)
        if not cv2.imwrite(str(args.output), frame):
            raise RuntimeError(f'Could not save {args.output}')
        metadata = {
            'topic': args.topic,
            'width': message.width,
            'height': message.height,
            'source_encoding': message.encoding,
            'saved_encoding': 'bgr8',
            'frame_id': message.header.frame_id,
            'stamp': {'sec': message.header.stamp.sec,
                      'nanosec': message.header.stamp.nanosec},
        }
        args.output.with_suffix('.json').write_text(json.dumps(metadata, indent=2) + '\n')
        print(f'Saved {message.width}x{message.height} colour frame: {args.output}')
        print('Inspect at 100% size. No resize, sharpening, denoising or annotation applied.')
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_subscription(subscription)
        node.destroy_node()


if __name__ == '__main__':
    main()
