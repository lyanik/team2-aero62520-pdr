"""Regression checks for cached calibration and per-pair geometry validation."""

from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aero_vision.calibration import CalibrationCache  # noqa: E402


def image(seconds=0, width=640, height=480, frame='camera_color_optical_frame'):
    """Make the metadata consumed by the cache without ROS dependencies."""
    return SimpleNamespace(width=width, height=height,
                           header=SimpleNamespace(frame_id=frame,
                                                  stamp=SimpleNamespace(sec=seconds, nanosec=0)))


def calibration(width=640, height=480):
    """Make static colour calibration with a timestamp unrelated to images."""
    info = image(0, width, height)
    info.binning_x = info.binning_y = 0
    info.roi = SimpleNamespace(x_offset=0, y_offset=0, width=0, height=0)
    return info


def test_one_camera_info_supports_many_image_pairs():
    """Low-rate or zero-stamped calibration must not throttle image processing."""
    cache = CalibrationCache()
    info = calibration()
    cache.update(info)
    for seconds in range(1, 101):
        assert cache.for_pair(image(seconds), image(seconds)) is info


def test_pair_keeps_snapshot_when_camera_info_updates():
    """A pending pair retains its calibration when newer metadata arrives."""
    cache = CalibrationCache()
    first = calibration()
    cache.update(first)
    pending = cache.for_pair(image(), image())
    second = calibration()
    cache.update(second)
    assert cache.for_pair(image(), image()) is second
    assert pending is first


def test_missing_calibration_cannot_produce_positions():
    """Wait for real calibration instead of substituting arbitrary intrinsics."""
    with pytest.raises(ValueError, match='Waiting for colour CameraInfo'):
        CalibrationCache().for_pair(image(), image())


@pytest.mark.parametrize('colour,depth', [
    (image(width=320), image()),
    (image(), image(height=240)),
    (image(frame='other_camera'), image()),
    (image(), image(frame='depth_optical_frame')),
    (image(frame=''), image(frame='')),
])
def test_incompatible_image_pairs_are_rejected(colour, depth):
    """Reusing metadata must not bypass size, frame or alignment checks."""
    cache = CalibrationCache()
    cache.update(calibration())
    with pytest.raises(ValueError):
        cache.for_pair(colour, depth)


def test_profile_change_needs_matching_calibration():
    """Reject a new image size until its matching CameraInfo is received."""
    cache = CalibrationCache()
    cache.update(calibration())
    colour, depth = image(width=1280, height=720), image(width=1280, height=720)
    with pytest.raises(ValueError, match='sizes must match'):
        cache.for_pair(colour, depth)
    cache.update(calibration(1280, 720))
    assert cache.for_pair(colour, depth).width == 1280


@pytest.mark.parametrize('field,value', [('binning_x', 2), ('binning_y', 2)])
def test_binned_calibration_is_rejected(field, value):
    """Preserve the full-resolution calibration requirement."""
    cache = CalibrationCache()
    info = calibration()
    setattr(info, field, value)
    cache.update(info)
    with pytest.raises(ValueError, match='Binned/cropped'):
        cache.for_pair(image(), image())


def test_cropped_calibration_is_rejected():
    """A matching image width alone does not establish compatible ROI geometry."""
    cache = CalibrationCache()
    info = calibration()
    info.roi.x_offset = 10
    cache.update(info)
    with pytest.raises(ValueError, match='Binned/cropped'):
        cache.for_pair(image(), image())
