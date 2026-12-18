"""Hardware-independent regression checks for block observations."""

import json
from pathlib import Path
import sys
import tempfile
import unittest

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from aero_vision.detector import annotate, detect, load_ranges  # noqa: E402
from aero_vision.rgbd import (  # noqa: E402
    CameraIntrinsics, depth_metres, detect_2d, detect_rgbd)


def scene():
    """Build a neutral floor and five separated coloured silhouettes."""
    frame = np.full((480, 640, 3), 140, np.uint8)
    cv2.rectangle(frame, (40, 40), (90, 330), (220, 50, 20), -1)
    cv2.rectangle(frame, (160, 60), (230, 130), (0, 0, 210), -1)
    cv2.circle(frame, (360, 260), 55, (0, 0, 210), -1)
    cv2.rectangle(frame, (460, 60), (530, 130), (180, 40, 15), -1)
    cv2.fillPoly(frame, [np.array([[180, 300], [240, 240], [290, 330], [190, 360]])],
                 (20, 160, 20))
    return frame


def fragmented_block():
    """Mimic a teal block with patches crossing the green/blue hue boundary."""
    hsv = np.zeros((480, 640, 3), np.uint8)
    hsv[:, :, 2] = 140
    hsv[100:250, 100:500] = (85, 220, 150)
    hsv[115:150, 120:210] = (94, 200, 180)
    hsv[170:200, 280:340] = (92, 200, 170)
    hsv[215:240, 440:480] = (93, 200, 175)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)


class BlockTests(unittest.TestCase):
    """Check detection behavior and the RGB-D consumer contract."""

    def setUp(self):
        """Use a known synthetic camera and colour scene."""
        self.frame = scene()
        self.camera = CameraIntrinsics(640, 480, 500., 500., 320., 240.)
        self.depth = np.full((480, 640), 750, np.uint16)

    def test_multiple_same_colour_and_long_block(self):
        """Keep separate red/blue targets and a block longer than four widths."""
        items = detect(self.frame)
        self.assertEqual(len(items), 5)
        self.assertEqual([i['colour'] for i in items].count('blue'), 2)
        self.assertEqual([i['colour'] for i in items].count('red'), 2)
        self.assertEqual(items[0]['shape'], 'rectangle')
        self.assertGreater(items[0]['aspect_ratio'], 4.)
        self.assertIn('circle', [i['shape'] for i in items])
        self.assertIn('square', [i['shape'] for i in items])

    def test_rotated_rectangle(self):
        """Keep a tilted long block using rotation-independent dimensions."""
        frame = np.full_like(self.frame, 140)
        points = cv2.boxPoints(((320, 240), (35, 230), 40)).astype(np.int32)
        cv2.fillPoly(frame, [points], (220, 30, 10))
        item, = detect(frame)
        self.assertEqual(item['shape'], 'rectangle')
        self.assertGreater(item['aspect_ratio'], 6)

    def test_no_neutral_background_targets(self):
        """Grey, white and black backgrounds are outside the target palette."""
        for value in (0, 140, 255):
            self.assertEqual(detect(np.full_like(self.frame, value)), [])

    def test_border_and_noise_rejection(self):
        """Reject cropped blocks and small dots, with an explicit border opt-in."""
        frame = np.full_like(self.frame, 140)
        cv2.rectangle(frame, (0, 80), (70, 160), (0, 0, 220), -1)
        cv2.circle(frame, (300, 200), 3, (0, 0, 220), -1)
        self.assertEqual(detect(frame), [])
        self.assertEqual(len(detect(frame, reject_border=False)), 1)

    def test_red_hue_wrap(self):
        """Recognise red on both ends of the OpenCV hue axis."""
        for hue in (0, 179):
            hsv = np.zeros_like(self.frame)
            hsv[100:180, 100:180] = (hue, 220, 180)
            item, = detect(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR))
            self.assertEqual(item['colour'], 'red')

    def test_basic_colour_palette(self):
        """Separate the seven reference colours, including purple/yellow."""
        hues = {'red': 0, 'orange': 15, 'yellow': 28, 'green': 60,
                'blue': 115, 'purple': 140, 'pink': 160}
        hsv = np.zeros_like(self.frame)
        for index, hue in enumerate(hues.values()):
            x = 15 + index * 78
            hsv[150:215, x:x + 50] = (hue, 220, 200)
        items = detect(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR))
        self.assertEqual([i['colour'] for i in items], list(hues))

    def test_blue_purple_and_low_saturation_pink(self):
        """Keep provisional bluish-purple, teal-green and pale pink boundaries."""
        for colour, hsv_value in [('purple', (127, 170, 130)),
                                  ('green', (88, 170, 130)),
                                  ('pink', (162, 80, 230))]:
            hsv = np.zeros_like(self.frame)
            hsv[100:200, 100:200] = hsv_value
            item, = detect(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR))
            self.assertEqual(item['colour'], colour)

    def test_installed_example_matches_defaults(self):
        """The editable example must describe the current built-in palette."""
        path = Path(__file__).resolve().parents[1] / 'config/colours.example.json'
        self.assertEqual(json.dumps(load_ranges(path)), json.dumps(load_ranges()))

    def test_one_block_with_neighbouring_hue_patches(self):
        """Produce one whole-block box instead of several blue reflection boxes."""
        item, = detect(fragmented_block())
        self.assertEqual(item['colour'], 'green')
        self.assertEqual(item['shape'], 'rectangle')
        self.assertGreater(item['area_px'], 59000)
        x, y, width, height = item['bbox']
        self.assertLessEqual(x, 102)
        self.assertLessEqual(y, 102)
        self.assertGreaterEqual(width, 395)
        self.assertGreaterEqual(height, 145)

    def test_small_regions_rejected_at_camera_resolution(self):
        """Keep sizeable blocks and drop small distractions at 640px and 1920px."""
        frame = np.full_like(self.frame, 140)
        cv2.rectangle(frame, (100, 100), (320, 240), (0, 150, 0), -1)
        cv2.rectangle(frame, (400, 150), (430, 180), (0, 0, 220), -1)
        for scale in (1, 3):
            enlarged = cv2.resize(frame, None, fx=scale, fy=scale,
                                  interpolation=cv2.INTER_NEAREST)
            item, = detect(enlarged)
            self.assertEqual(item['colour'], 'green')
        # Deliberately allow small targets when testing distant blocks later.
        self.assertEqual(len(detect(frame, min_area_fraction=0)), 2)

    def test_touching_different_colour_blocks(self):
        """Keep two touching blocks whose colours and spatial extent differ."""
        frame = np.full_like(self.frame, 140)
        cv2.rectangle(frame, (100, 100), (250, 240), (0, 140, 0), -1)
        cv2.rectangle(frame, (251, 100), (350, 240), (180, 30, 0), -1)
        self.assertEqual(sorted(i['colour'] for i in detect(frame)), ['blue', 'green'])

    def test_similar_colour_blocks_with_overlapping_boxes(self):
        """Do not merge nearby diagonal blocks just because their boxes overlap."""
        hsv = np.zeros_like(self.frame)
        hsv[:, :, 2] = 140
        first = cv2.boxPoints(((250, 220), (170, 45), 35)).astype(np.int32)
        second = cv2.boxPoints(((270, 290), (170, 45), 35)).astype(np.int32)
        cv2.fillPoly(hsv, [first], (85, 220, 180))
        cv2.fillPoly(hsv, [second], (94, 220, 180))
        self.assertEqual(len(detect(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR))), 2)

    def test_enclosed_separate_block_with_gap(self):
        """A nearby hue inside another hull needs actual adjacency before merging."""
        hsv = np.zeros_like(self.frame)
        hsv[:, :, 2] = 140
        hsv[100:300, 100:400] = (85, 220, 180)
        hsv[135:265, 135:365] = (0, 0, 140)
        hsv[180:220, 200:260] = (94, 220, 180)
        self.assertEqual(len(detect(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR))), 2)

    def test_enclosed_distinct_colour_is_not_reflection(self):
        """Keep a distinct blue target even if a green contour surrounds it."""
        frame = np.full_like(self.frame, 140)
        cv2.rectangle(frame, (100, 100), (400, 300), (0, 150, 0), -1)
        cv2.rectangle(frame, (170, 160), (240, 220), (180, 30, 0), -1)
        self.assertEqual(sorted(i['colour'] for i in detect(frame)), ['blue', 'green'])

    def test_merged_depth_mask_preserves_holes(self):
        """Merging hue patches must not fill background holes in the depth mask."""
        frame = fragmented_block()
        frame[180:220, 370:410] = (140, 140, 140)
        item, = detect(frame, include_masks=True)
        x, y, _, _ = item['bbox']
        self.assertEqual(item['_mask'][200 - y, 390 - x], 0)
        self.assertEqual(item['_mask'][130 - y, 150 - x], 1)
        depth = self.depth.copy()
        depth[180:220, 370:410] = 2500
        item, = detect_rgbd(frame, depth, '16UC1', self.camera)
        self.assertEqual(item['depth_status'], 'ok')
        self.assertAlmostEqual(item['depth_m'], .75, places=5)

    def test_depth_units_and_deprojection(self):
        """16-bit millimetres and float metres yield matching optical coordinates."""
        mm = detect_rgbd(self.frame, self.depth, '16UC1', self.camera)
        metres = detect_rgbd(self.frame, self.depth.astype('float32') / 1000,
                             '32FC1', self.camera)
        for a, b in zip(mm, metres):
            self.assertEqual(a['depth_status'], 'ok')
            np.testing.assert_allclose(a['position_m'], b['position_m'], atol=1e-6)
            u, v = a['sample_px']
            np.testing.assert_allclose(a['position_m'],
                                       [(u - 320) * .75 / 500,
                                        (v - 240) * .75 / 500, .75], atol=1e-6)
        json.dumps(mm, allow_nan=False)

    def test_object_mask_excludes_background_and_holes(self):
        """A circular target samples its surface, not the surrounding floor."""
        frame = np.full_like(self.frame, 140)
        cv2.circle(frame, (320, 240), 60, (0, 0, 220), -1)
        cv2.circle(frame, (320, 240), 18, (140, 140, 140), -1)
        depth = np.full_like(self.depth, 2500)
        depth[np.all(frame == (0, 0, 220), axis=2)] = 700
        item, = detect_rgbd(frame, depth, '16UC1', self.camera)
        self.assertEqual(item['depth_status'], 'ok')
        self.assertAlmostEqual(item['depth_m'], .7, places=5)
        self.assertGreater(np.linalg.norm(np.array(item['sample_px']) - [320, 240]), 18)

    def test_depth_hole_at_centre(self):
        """Choose a valid interior pixel when the component centre has no depth."""
        self.depth[30:340, 62:68] = 0
        for item in detect_rgbd(self.frame, self.depth, '16UC1', self.camera):
            self.assertEqual(item['depth_status'], 'ok')
            u, v = item['sample_px']
            self.assertNotEqual(self.depth[v, u], 0)

    def test_invalid_depth_is_not_a_zero_position(self):
        """Keep 2D objects but explicitly invalidate missing and nonfinite depth."""
        for value in (0., float('nan'), float('inf'), .05, 8.):
            depth = np.full(self.depth.shape, value, np.float32)
            items = detect_rgbd(self.frame, depth, '32FC1', self.camera)
            self.assertEqual(len(items), 5)
            for item in items:
                self.assertIsNone(item['position_m'])
                self.assertEqual(item['depth_status'], 'insufficient_depth')
            json.dumps(items, allow_nan=False)

    def test_colour_fallback_has_no_3d_measurements(self):
        """A live 2D frame must not claim old coordinates when depth disappears."""
        items = detect_2d(self.frame)
        self.assertEqual(len(items), 5)
        for item in items:
            self.assertIsNone(item['position_m'])
            self.assertIsNone(item['depth_m'])
            self.assertEqual(item['depth_status'], 'depth_unavailable')
            self.assertEqual(item['depth_samples'], 0)
        json.dumps(items, allow_nan=False)

    def test_too_few_valid_samples(self):
        """Reject a few plausible depth pixels surrounded by depth holes."""
        self.depth[:] = 0
        self.depth[200, 65] = 750
        items = detect_rgbd(self.frame, self.depth, '16UC1', self.camera)
        self.assertTrue(all(i['position_m'] is None for i in items))

    def test_inconsistent_depth(self):
        """Reject broad depth mixtures instead of placing an object between surfaces."""
        self.depth[:, ::2] = 1500
        items = detect_rgbd(self.frame, self.depth, '16UC1', self.camera)
        self.assertTrue(all(i['depth_status'] == 'unstable_depth' for i in items))

    def test_wrong_size_and_encoding(self):
        """Reject incompatible calibration, depth dimensions and ambiguous units."""
        with self.assertRaises(ValueError):
            detect_rgbd(self.frame, self.depth[:200], '16UC1', self.camera)
        with self.assertRaises(ValueError):
            detect_rgbd(self.frame, self.depth, 'mono16', self.camera)
        with self.assertRaises(ValueError):
            depth_metres(self.depth.astype(np.float64), '32FC1')
        wrong = CameraIntrinsics(320, 240, 500, 500, 160, 120)
        with self.assertRaises(ValueError):
            detect_rgbd(self.frame, self.depth, '16UC1', wrong)

    def test_bad_calibration(self):
        """Do not project with uncalibrated or unsupported camera models."""
        for camera in (CameraIntrinsics(640, 480, 0, 500, 320, 240),
                       CameraIntrinsics(640, 480, 500, 500, 320, 240,
                                        distortion_model='unknown')):
            with self.assertRaises(ValueError):
                detect_rgbd(self.frame, self.depth, '16UC1', camera)

    def test_distorted_camera_roundtrip(self):
        """Undo lens distortion rather than assuming every colour image is rectified."""
        coeffs = (.1, -.03, .001, .002, 0.)
        camera = CameraIntrinsics(640, 480, 500, 500, 320, 240, coeffs)
        camera.validate((480, 640))
        xyz = np.array([[[.12, -.08, .75]]], dtype=np.float64)
        matrix = np.array([[500., 0, 320], [0, 500., 240], [0, 0, 1]])
        pixel, _ = cv2.projectPoints(xyz, np.zeros(3), np.zeros(3), matrix,
                                     np.array(coeffs))
        np.testing.assert_allclose(camera.deproject(pixel[0, 0], .75), xyz[0, 0], atol=1e-7)

    def test_ranges_and_bad_ranges(self):
        """Desktop and ROS share one validated colour configuration."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'colours.json'
            path.write_text(json.dumps({'red': [[[0, 100, 50], [10, 255, 255]]]}))
            self.assertEqual(list(load_ranges(path)), ['red'])
            path.write_text(json.dumps({'red': [[[180, 0, 0], [190, 255, 255]]]}))
            with self.assertRaises(ValueError):
                load_ranges(path)

    def test_annotation_does_not_change_source(self):
        """Debug output is independent and all public results are JSON-safe."""
        before = self.frame.copy()
        items = detect_rgbd(self.frame, self.depth, '16UC1', self.camera)
        output = annotate(self.frame, items)
        np.testing.assert_array_equal(self.frame, before)
        self.assertFalse(np.array_equal(output, before))
        self.assertNotIn('_mask', json.dumps(items, allow_nan=False))


if __name__ == '__main__':
    unittest.main()
