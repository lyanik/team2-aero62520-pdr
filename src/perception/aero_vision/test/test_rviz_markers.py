"""Check RViz marker lifecycle using real ROS message classes when available."""

import pytest

pytest.importorskip('visualization_msgs.msg')
from std_msgs.msg import Header  # noqa: E402
from visualization_msgs.msg import Marker  # noqa: E402

from aero_vision.rviz_markers import make_markers  # noqa: E402


def test_valid_surface_and_invalid_depth():
    """Visualise valid points and omit invalid positions without changing inputs."""
    header = Header(frame_id='camera_color_optical_frame')
    header.stamp.sec = 12
    position = [0.1, 0.2, 0.7]
    items = [dict(colour='green', shape='rectangle', position_m=position),
             dict(colour='blue', shape='square', position_m=None)]
    result = make_markers(header, items)
    assert len(result.markers) == 3
    clear, point, label = result.markers
    assert clear.action == Marker.DELETEALL
    assert point.type == Marker.SPHERE
    assert point.header == header
    assert point.pose.position.z == 0.7
    assert point.pose.orientation.w == 1.0
    assert point.lifetime.sec == 1
    assert label.type == Marker.TEXT_VIEW_FACING
    assert 'green rectangle' in label.text
    assert '(0.10, 0.20, 0.70) m' in label.text
    assert position == [0.1, 0.2, 0.7]


def test_empty_observation_clears_old_markers():
    """An empty frame must explicitly erase previous detections."""
    result = make_markers(Header(), [])
    assert len(result.markers) == 1
    assert result.markers[0].action == Marker.DELETEALL


def test_no_default_point_for_missing_depth():
    """Missing depth must not create a misleading marker at the camera origin."""
    items = [dict(colour='green', shape='rectangle', position_m=None)]
    assert len(make_markers(Header(), items).markers) == 1
