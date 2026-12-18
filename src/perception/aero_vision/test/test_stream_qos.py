"""Check stream compatibility and confirmed messages using actual ROS classes."""

import json
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pytest

pytest.importorskip('rclpy')
pytest.importorskip('aero_interfaces.msg')
from rclpy.context import Context  # noqa: E402
from rclpy.parameter import Parameter  # noqa: E402
from rclpy.qos import (  # noqa: E402
    QoSCompatibility, QoSProfile, ReliabilityPolicy, qos_check_compatible)
from cv_bridge import CvBridge  # noqa: E402

from aero_vision.vision_node import VisionNode  # noqa: E402


@pytest.fixture
def context():
    """Isolate test nodes from the process-wide ROS context."""
    instance = Context()
    instance.init(args=[])
    yield instance
    instance.try_shutdown()


def test_preview_can_serve_reliable_and_best_effort_viewers(context):
    """Prevent the reported no-image connection with a Reliable RViz viewer."""
    node = VisionNode(context=context)
    try:
        offered = node.debug_publisher.qos_profile
        for reliability in (ReliabilityPolicy.RELIABLE, ReliabilityPolicy.BEST_EFFORT):
            requested = QoSProfile(depth=1, reliability=reliability)
            assert qos_check_compatible(offered, requested)[0] == QoSCompatibility.OK
    finally:
        node.destroy_node()


@pytest.mark.parametrize('reliability', ['best_effort', 'reliable'])
def test_colour_transport_configuration_and_processing_rate(context, reliability):
    """Allow camera QoS selection while keeping colour backlog to one frame."""
    node = VisionNode(context=context, parameter_overrides=[
        Parameter('colour_reliability', value=reliability),
        Parameter('processing_rate_hz', value=15.0),
    ])
    try:
        offered = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE)
        requested = node.colour_subscription.qos_profile
        assert qos_check_compatible(offered, requested)[0] == QoSCompatibility.OK
        # In reliable mode a Best Effort camera must be rejected, rather than
        # silently pretending that retransmission is enabled for that stream.
        best_effort = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
        compatibility = qos_check_compatible(best_effort, requested)[0]
        expected = QoSCompatibility.ERROR if reliability == 'reliable' else QoSCompatibility.OK
        assert compatibility == expected
        assert requested.depth == 1
        assert abs(node.processing_timer.timer_period_ns - 1e9 / 15.0) <= 1
    finally:
        node.destroy_node()


def test_confirmed_labels_do_not_replay_a_previous_valid_depth(context):
    """Publish unknown until confirmed, then invalidate depth independently of votes."""
    node = VisionNode(context=context, parameter_overrides=[
        Parameter('stabilize_colours', value=True)])
    try:
        node.results_publisher = Mock()
        node.json_publisher = Mock()
        node.json_publisher.get_subscription_count.return_value = 1
        frame = np.full((480, 640, 3), 140, np.uint8)
        frame[100:220, 100:240] = (0, 0, 220)
        colour = CvBridge().cv2_to_imgmsg(frame, encoding='bgr8')
        colour.header.frame_id = 'camera_color_optical_frame'
        depth = CvBridge().cv2_to_imgmsg(np.full((480, 640), 750, np.uint16), '16UC1')
        info = SimpleNamespace(width=640, height=480,
                               k=[500., 0., 320., 0., 500., 240., 0., 0., 1.],
                               d=[], distortion_model='plumb_bob')
        for index in range(4):
            colour.header.stamp.sec = index
            node.image_callback(colour, depth, info, 'depth_unavailable')
            result = node.results_publisher.publish.call_args.args[0]
            detection, = result.detections
            assert detection.colour == ('unknown' if index < 3 else 'red')
            assert detection.position_valid
            assert detection.position.z == pytest.approx(.75)
        colour.header.stamp.sec = 5
        node.image_callback(colour, None, None, 'depth_unavailable')
        result = node.results_publisher.publish.call_args.args[0]
        detection, = result.detections
        assert detection.colour == 'red'
        assert not detection.position_valid
        assert detection.position.z == 0.
        payload = json.loads(node.json_publisher.publish.call_args.args[0].data)
        assert payload['mode'] == 'rgb'
        assert payload['detections'][0]['position_m'] is None
        assert payload['detections'][0]['colour_raw'] == 'red'
        assert payload['detections'][0]['colour_status'] == 'confirmed'
    finally:
        node.destroy_node()
