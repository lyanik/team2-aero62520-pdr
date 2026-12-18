"""Verify optional shadow rejection without claiming semantic object detection."""

from pathlib import Path
import sys

import cv2
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aero_vision.detector import detect  # noqa: E402
from aero_vision.rgbd import CameraIntrinsics, detect_rgbd  # noqa: E402


def shadow_scene():
    """Create a yellow surface connected to a darker same-hue reflection."""
    hsv = np.zeros((480, 640, 3), dtype=np.uint8)
    hsv[:, :, 2] = 100
    hsv[100:220, 160:300] = (28, 220, 230)
    hsv[220:300, 160:300] = (28, 180, 75)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)


def test_optional_gate_trims_connected_dark_shadow():
    """Keep the measured bright surface rather than its connected dark tail."""
    frame = shadow_scene()
    ordinary, = detect(frame)
    filtered, = detect(frame, min_value=120, include_masks=True)
    assert ordinary['bbox'][1] + ordinary['bbox'][3] > 290
    assert filtered['bbox'][1] + filtered['bbox'][3] <= 220
    assert filtered['colour'] == 'yellow'
    assert filtered['_mask'].shape == (filtered['bbox'][3], filtered['bbox'][2])


def test_rgbd_does_not_sample_removed_shadow():
    """Removed shadow pixels must not contaminate surface spread or position."""
    frame = shadow_scene()
    depth = np.full(frame.shape[:2], 2000, np.uint16)
    depth[100:220, 160:300] = 750
    camera = CameraIntrinsics(640, 480, 500., 500., 320., 240.)
    ordinary, = detect_rgbd(frame, depth, '16UC1', camera)
    filtered, = detect_rgbd(frame, depth, '16UC1', camera, {'min_value': 120})
    assert ordinary['depth_status'] == 'unstable_depth'
    assert filtered['depth_status'] == 'ok'
    assert filtered['position_m'][2] == pytest.approx(.75)
    assert filtered['sample_px'][1] < 220


def test_default_preserves_dark_objects_and_opt_in_can_remove_them():
    """Make the profile's dark-object tradeoff explicit; defaults stay usable."""
    hsv = np.zeros((480, 640, 3), np.uint8)
    hsv[:, :, 2] = 100
    hsv[100:220, 160:300] = (115, 220, 80)
    frame = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    item, = detect(frame)
    assert item['colour'] == 'blue'
    assert detect(frame, min_value=120) == []


def test_bright_coloured_distractors_still_pass():
    """A brightness threshold cannot establish whether a region is a block."""
    frame = shadow_scene()
    cv2.rectangle(frame, (400, 100), (500, 220), (0, 220, 220), -1)
    assert len(detect(frame, min_value=120)) == 2


@pytest.mark.parametrize('value', [-1, 256, float('nan')])
def test_invalid_brightness_limits(value):
    """Reject invalid gates instead of silently suppressing every candidate."""
    with pytest.raises(ValueError):
        detect(shadow_scene(), min_value=value)
