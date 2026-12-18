"""Check node behaviour with missing depth when real ROS classes are available."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

pytest.importorskip('rclpy')
pytest.importorskip('aero_interfaces.msg')
from aero_vision.calibration import CalibrationCache  # noqa: E402
from aero_vision.frame_buffer import FrameBuffer  # noqa: E402
from aero_vision.vision_node import VisionNode  # noqa: E402


def image(seconds):
    """Create image metadata for exercising real node scheduling callbacks."""
    return SimpleNamespace(width=640, height=480,
                           header=SimpleNamespace(frame_id='camera_color_optical_frame',
                                                  stamp=SimpleNamespace(sec=seconds, nanosec=0)))


def scheduling_node(require_depth=False):
    """Provide the state used by node callbacks without a running executor."""
    info = image(0)
    info.binning_x = info.binning_y = 0
    info.roi = SimpleNamespace(x_offset=0, y_offset=0, width=0, height=0)
    cache = CalibrationCache()
    cache.update(info)
    return SimpleNamespace(frames=FrameBuffer(), calibration=cache,
                           input_counts={'colour': 0, 'depth': 0, 'info': 0},
                           paired_frames=0, replaced_frames=0, pair_delta_seconds=0.0,
                           settings={'require_depth': require_depth},
                           image_callback=Mock(), get_logger=Mock())


def test_slow_consumer_processes_newest_frame_only_once():
    """A burst of inputs must not become a queue of stale displayed frames."""
    node = scheduling_node()
    for index in range(100):
        VisionNode.colour_callback(node, image(index))
    VisionNode.process_latest_frame(node)
    VisionNode.process_latest_frame(node)
    assert node.image_callback.call_count == 1
    colour, depth, info, reason = node.image_callback.call_args.args
    assert colour.header.stamp.sec == 99
    assert depth is None and info is None and reason == 'depth_unavailable'
    assert node.replaced_frames == 99


def test_matching_depth_uses_cached_calibration():
    """Use genuine matching depth while reusing compatible static calibration."""
    node = scheduling_node()
    for index in range(15):
        VisionNode.depth_callback(node, image(index))
        VisionNode.colour_callback(node, image(index))
        VisionNode.process_latest_frame(node)
    assert node.image_callback.call_count == 15
    assert node.paired_frames == 15
    assert all(call.args[2] is node.calibration.info
               for call in node.image_callback.call_args_list)


def test_strict_mode_does_not_publish_without_depth():
    """Allow consumers to require RGB-D instead of accepting 2D observations."""
    node = scheduling_node(require_depth=True)
    VisionNode.colour_callback(node, image(1))
    VisionNode.process_latest_frame(node)
    node.image_callback.assert_not_called()
    VisionNode.depth_callback(node, image(2))
    VisionNode.colour_callback(node, image(2))
    VisionNode.process_latest_frame(node)
    node.image_callback.assert_called_once()


def test_missing_calibration_falls_back_with_invalid_positions():
    """Missing metadata must not suppress 2D or substitute arbitrary calibration."""
    node = scheduling_node()
    node.calibration = CalibrationCache()
    VisionNode.depth_callback(node, image(1))
    VisionNode.colour_callback(node, image(1))
    VisionNode.process_latest_frame(node)
    assert node.image_callback.call_args.args[2] is None
    assert node.image_callback.call_args.args[3] == 'calibration_unavailable'
