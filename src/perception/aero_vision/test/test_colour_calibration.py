"""Check coral-pink calibration and exclusive inclusive-HSV box subtraction."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aero_vision.detector import DEFAULT_RANGES, detect, load_ranges  # noqa: E402

SCRIPT = Path(__file__).resolve().parents[4] / 'scripts/calibrate_colour.py'
SPEC = importlib.util.spec_from_file_location('calibrate_colour_script', SCRIPT)
calibration = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(calibration)


def contains(pixels, band):
    """Return membership in an inclusive HSV box."""
    return np.all((pixels >= band[0]) & (pixels <= band[1]), axis=1)


def test_subtraction_preserves_every_pixel_outside_reserved_volume():
    """Carving overlaps must neither lose other colours nor duplicate HSV pixels."""
    rng = np.random.default_rng(21)
    pixels = rng.integers(0, [180, 256, 256], size=(100000, 3))
    original = [[0, 60, 50], [179, 255, 255]]
    reserved = [[5, 80, 130], [12, 150, 240]]
    pieces = calibration.subtract_band(original, reserved)
    matches = sum(contains(pixels, band).astype(int) for band in pieces)
    expected = contains(pixels, original) & ~contains(pixels, reserved)
    np.testing.assert_array_equal(matches, expected.astype(int))


@pytest.mark.parametrize('hue', [3, 178])
def test_coral_pink_and_saturated_red_remain_separate(hue):
    """Recover pale red-hue pink without relabelling a saturated red reference."""
    hsv = np.zeros((480, 640, 3), np.uint8)
    hsv[:, :, 2] = 110
    hsv[100:230, 100:230] = (hue, 110, 230)
    hsv[100:230, 350:480] = (hue, 240, 210)
    frame = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    assert [item['colour'] for item in detect(frame)] == ['red', 'red']
    palette, fitted = calibration.calibrate_palette(
        DEFAULT_RANGES, 'pink', frame[130:200, 130:200])
    assert [item['colour'] for item in detect(frame, ranges=palette)] == ['pink', 'red']
    assert DEFAULT_RANGES['pink'] == [([150, 70, 45], [169, 255, 255])]
    for band in fitted:
        for red in palette['red']:
            assert np.any(np.maximum(band[0], red[0]) > np.minimum(band[1], red[1]))


def test_wraparound_pink_samples_do_not_expand_across_green_and_blue():
    """A pink patch spanning H=179/0 must use two short circular bands."""
    hsv = np.full((30, 30, 3), (179, 100, 220), np.uint8)
    hsv[15:, :, 0] = 1
    bands = calibration.fit_bands(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR))
    assert len(bands) == 2
    for band in bands:
        assert band[1][0] - band[0][0] < 15


def test_neutral_patch_is_rejected():
    """White glare or an unpainted background must not become the pink model."""
    with pytest.raises(ValueError):
        calibration.fit_bands(np.full((30, 30, 3), 200, np.uint8))


def test_noisy_patch_keeps_pink_without_learning_saturated_blue_outliers():
    """Sparse reflected/noisy hues must not abort or expand the selected model."""
    hsv = np.full((50, 50, 3), (3, 110, 230), np.uint8)
    hsv[::5, :] = (115, 250, 200)
    bands = calibration.fit_bands(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR))
    probes = np.array([[3, 110, 230], [115, 250, 200], [3, 240, 230]])
    accepted = np.any([contains(probes, band) for band in bands], axis=0)
    np.testing.assert_array_equal(accepted, [True, False, False])


def test_mixed_three_colour_patch_is_rejected_instead_of_guessing():
    """A broad selection of different objects must not silently become pink."""
    hsv = np.full((60, 60, 3), (3, 110, 230), np.uint8)
    hsv[20:40, :, 0] = 65
    hsv[40:, :, 0] = 115
    with pytest.raises(ValueError, match='No dominant hue cluster'):
        calibration.fit_bands(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR))


def warm_scene():
    """Reproduce red, orange and pink all falling inside the default red band."""
    hsv = np.zeros((480, 640, 3), np.uint8)
    hsv[:, :, 2] = 140
    rects = {'red': (50, 100, 110, 130), 'orange': (250, 100, 110, 130),
             'pink': (450, 100, 110, 130)}
    colours = {'red': (179, 240, 210), 'orange': (6, 240, 210), 'pink': (3, 110, 230)}
    for label, (x, y, width, height) in rects.items():
        hsv[y:y + height, x:x + width] = colours[label]
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR), rects


def patches_from(frame, rects):
    """Extract painted patches from known native-image rectangles."""
    return {label: frame[y + 10:y + height - 10, x + 10:x + width - 10]
            for label, (x, y, width, height) in rects.items()}


def test_joint_calibration_recovers_three_warm_colours_and_removes_overlap():
    """Replace the broad selected red range instead of leaving it to undo fitting."""
    frame, rects = warm_scene()
    assert [item['colour'] for item in detect(frame)] == ['red', 'red', 'red']
    palette, fitted, report = calibration.calibrate_joint_palette(
        DEFAULT_RANGES, patches_from(frame, rects))
    assert [item['colour'] for item in detect(frame, ranges=palette)] == [
        'red', 'orange', 'pink']
    assert min(report['retained_sample_coverage'].values()) >= .9
    for a, first in enumerate(fitted):
        for second in list(fitted)[a + 1:]:
            for band in fitted[first]:
                for other in fitted[second]:
                    assert np.any(np.maximum(band[0], other[0]) >
                                  np.minimum(band[1], other[1]))
    # Existing non-warm colours are not silently replaced by this calibration.
    np.testing.assert_array_equal(palette['blue'], DEFAULT_RANGES['blue'])
    np.testing.assert_array_equal(palette['green'], DEFAULT_RANGES['green'])


def test_joint_calibration_does_not_depend_on_selection_order():
    """Do not assign ambiguous overlapping pixels to the first selected colour."""
    frame, rects = warm_scene()
    patches = patches_from(frame, rects)
    result = calibration.calibrate_joint_palette(DEFAULT_RANGES, patches)
    reversed_result = calibration.calibrate_joint_palette(
        DEFAULT_RANGES, dict(reversed(list(patches.items()))))
    assert result == reversed_result


def test_joint_calibration_handles_red_hue_wraparound():
    """Red paint spanning H=179/0 remains one colour alongside orange and pink."""
    frame, rects = warm_scene()
    patches = patches_from(frame, rects)
    hsv = np.full((40, 40, 3), (179, 240, 210), np.uint8)
    hsv[20:, :, 0] = 0
    patches['red'] = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    _, fitted, _ = calibration.calibrate_joint_palette(DEFAULT_RANGES, patches)
    probes = np.array([[179, 240, 210], [0, 240, 210], [6, 240, 210], [3, 110, 230]])
    red_membership = np.any([contains(probes, band) for band in fitted['red']], axis=0)
    np.testing.assert_array_equal(red_membership, [True, True, False, False])


def test_joint_calibration_rejects_brightness_only_separation():
    """Different exposures alone must not justify separating identical chroma."""
    patches = {}
    for name, value in [('red', 220), ('orange', 80)]:
        hsv = np.full((40, 40, 3), (3, 220, value), np.uint8)
        patches[name] = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    with pytest.raises(ValueError, match='Cannot reliably separate'):
        calibration.calibrate_joint_palette(DEFAULT_RANGES, patches)


def test_palette_save_retains_previous_file_and_failed_write_preserves_current(tmp_path):
    """A failed calibration serialization must not truncate a working palette."""
    output = tmp_path / 'palette.json'
    output.write_text('{"previous": true}\n')
    calibration.save_palette(output, DEFAULT_RANGES)
    assert json.loads((tmp_path / 'palette-previous.json').read_text()) == {'previous': True}
    good_bytes = output.read_bytes()
    with pytest.raises(TypeError):
        calibration.save_palette(output, {'bad': np.zeros(3)})
    assert output.read_bytes() == good_bytes
    assert not list(tmp_path.glob('.colours-*'))


def test_joint_cli_saves_valid_palette_samples_and_report_without_ros(tmp_path):
    """Exercise the exact multi-ROI workflow and its detector-compatible output."""
    frame, rects = warm_scene()
    image_path, output = tmp_path / 'source.png', tmp_path / 'colours.json'
    assert cv2.imwrite(str(image_path), frame)
    args = [sys.executable, str(SCRIPT), '--image', str(image_path), '--output', str(output),
            '--colours', *rects]
    for x, y, width, height in rects.values():
        args += ['--roi', str(x + 10), str(y + 10), str(width - 20), str(height - 20)]
    result = subprocess.run(args, cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    palette = load_ranges(output)
    assert [item['colour'] for item in detect(frame, ranges=palette)] == [
        'red', 'orange', 'pink']
    for label in rects:
        assert (tmp_path / f'colours-{label}-roi.png').is_file()
    assert (tmp_path / 'colours-report.json').is_file()
    assert 'Saved trial palette:' in result.stdout


def test_failed_joint_cli_does_not_overwrite_existing_palette(tmp_path):
    """Leave the saved profile intact when the chosen colours are indistinguishable."""
    hsv = np.full((100, 200, 3), (3, 220, 210), np.uint8)
    image_path, output = tmp_path / 'source.png', tmp_path / 'colours.json'
    assert cv2.imwrite(str(image_path), cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR))
    output.write_text(json.dumps(DEFAULT_RANGES))
    previous = output.read_bytes()
    result = subprocess.run(
        [sys.executable, str(SCRIPT), '--image', str(image_path), '--output', str(output),
         '--colours', 'red', 'orange', '--roi', '10', '10', '50', '50',
         '--roi', '110', '10', '50', '50'],
        cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode != 0
    assert 'Cannot reliably separate' in result.stderr
    assert output.read_bytes() == previous
    assert (tmp_path / 'colours-red-roi.png').is_file()
    assert (tmp_path / 'colours-orange-roi.png').is_file()


def near_and_far_samples():
    """Make distance-dependent shifts that a near-only palette labels all red."""
    near, rects = warm_scene()
    far = np.zeros((480, 640, 3), np.uint8)
    far[:, :, 2] = 140
    values = {'red': (0, 250, 210), 'orange': (2, 240, 210), 'pink': (0, 230, 230)}
    for label, (x, y, width, height) in rects.items():
        far[y:y + height, x:x + width] = values[label]
    return near, cv2.cvtColor(far, cv2.COLOR_HSV2BGR), rects


def test_joint_near_far_fit_separates_views_that_near_only_mislabels():
    """Find boundaries from all views instead of only averaging near medians."""
    near, far, rects = near_and_far_samples()
    close_patches, distant_patches = patches_from(near, rects), patches_from(far, rects)
    old, _, _ = calibration.calibrate_joint_palette(DEFAULT_RANGES, close_patches)
    assert [item['colour'] for item in detect(far, ranges=old)] == ['red', 'red', 'red']
    both = {label: [close_patches[label], distant_patches[label]] for label in rects}
    palette, _, report = calibration.calibrate_joint_palette(DEFAULT_RANGES, both)
    for frame in (near, far):
        assert [item['colour'] for item in detect(frame, ranges=palette)] == [
            'red', 'orange', 'pink']
    assert all(min(values) >= .9 for values in report['per_sample_coverage'].values())


def test_small_distant_patch_cannot_be_outvoted_by_large_near_patch():
    """Check each view even when distant pixels are a tiny fraction of the total."""
    frame, rects = warm_scene()
    patches = {label: [patch] for label, patch in patches_from(frame, rects).items()}
    identical_far = cv2.cvtColor(np.full((8, 8, 3), (3, 220, 210), np.uint8),
                                 cv2.COLOR_HSV2BGR)
    patches['red'].append(identical_far)
    patches['orange'].append(identical_far)
    with pytest.raises(ValueError, match='Cannot reliably separate'):
        calibration.calibrate_joint_palette(DEFAULT_RANGES, patches)


def test_multi_image_cli_keeps_near_and_far_samples_separate(tmp_path):
    """Repeat --image and select each colour in each image with no ROS or GUI."""
    near, far, rects = near_and_far_samples()
    first, second = tmp_path / 'near.png', tmp_path / 'far.png'
    assert cv2.imwrite(str(first), near)
    assert cv2.imwrite(str(second), far)
    output = tmp_path / 'colours.json'
    args = [sys.executable, str(SCRIPT), '--image', str(first), '--image', str(second),
            '--colours', *rects, '--output', str(output)]
    for _ in range(2):
        for x, y, width, height in rects.values():
            args += ['--roi', str(x + 10), str(y + 10), str(width - 20), str(height - 20)]
    result = subprocess.run(args, cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    palette = load_ranges(output)
    for frame in (near, far):
        assert [item['colour'] for item in detect(frame, ranges=palette)] == [
            'red', 'orange', 'pink']
    report = json.loads((tmp_path / 'colours-report.json').read_text())
    assert report['sources'] == [str(first), str(second)]
    for colour in rects:
        assert len(report['per_sample_coverage'][colour]) == 2
        assert (tmp_path / f'colours-{colour}-roi-01.png').is_file()
        assert (tmp_path / f'colours-{colour}-roi-02.png').is_file()
