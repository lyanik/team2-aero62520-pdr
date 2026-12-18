"""ROS-independent depth validation and colour-camera deprojection."""

from dataclasses import dataclass

import cv2
import numpy as np

from aero_vision.detector import detect


@dataclass(frozen=True)
class CameraIntrinsics:
    """Calibration for the full-resolution colour image (not raw depth)."""

    width: int
    height: int
    fx: float
    fy: float
    cx: float
    cy: float
    distortion: tuple = ()
    distortion_model: str = 'plumb_bob'

    def validate(self, shape):
        """Reject incompatible images and unsupported camera models."""
        if tuple(shape) != (self.height, self.width):
            raise ValueError('Colour, aligned depth and calibration sizes must match')
        if (not np.isfinite([self.fx, self.fy, self.cx, self.cy]).all() or
                self.fx <= 0 or self.fy <= 0):
            raise ValueError('Camera calibration must contain valid focal lengths')
        if self.distortion_model not in ('', 'plumb_bob', 'rational_polynomial', 'equidistant'):
            raise ValueError(f'Unsupported distortion model: {self.distortion_model}')
        if self.distortion:
            allowed = (4,) if self.distortion_model == 'equidistant' else (4, 5, 8, 12, 14)
            if len(self.distortion) not in allowed or not np.isfinite(self.distortion).all():
                raise ValueError('Invalid distortion coefficients')

    def deproject(self, pixel, z):
        """Return metres in the colour optical frame: right, down, forward."""
        matrix = np.array([[self.fx, 0, self.cx], [0, self.fy, self.cy], [0, 0, 1.]])
        point = np.asarray(pixel, dtype=np.float64).reshape(1, 1, 2)
        if self.distortion_model == 'equidistant':
            coeffs = np.asarray(self.distortion or (0.,) * 4, dtype=np.float64)
            ray = cv2.fisheye.undistortPoints(point, matrix, coeffs)[0, 0]
        else:
            coeffs = np.asarray(self.distortion, dtype=np.float64) if self.distortion else None
            ray = cv2.undistortPoints(point, matrix, coeffs)[0, 0]
        return [float(ray[0] * z), float(ray[1] * z), float(z)]


def depth_metres(depth, encoding):
    """Accept ROS 16UC1 millimetres or 32FC1 metres; never guess units."""
    if depth.ndim != 2:
        raise ValueError('Depth must have one channel')
    if encoding == '16UC1' and depth.dtype.kind == 'u' and depth.dtype.itemsize == 2:
        return depth.astype(np.float32) * 0.001
    if encoding == '32FC1' and depth.dtype.kind == 'f' and depth.dtype.itemsize == 4:
        return depth
    raise ValueError(f'Unsupported depth encoding/dtype: {encoding}/{depth.dtype}')


def detect_2d(frame, detector_options=None, depth_status='depth_unavailable'):
    """Keep colour/shape observations live while explicitly invalidating 3D."""
    items = detect(frame, **(detector_options or {}))
    for item in items:
        item.update(position_m=None, sample_px=None, depth_m=None,
                    depth_valid_fraction=0.0, depth_samples=0,
                    depth_spread_m=None, depth_status=depth_status)
    return items


def detect_rgbd(frame, depth, encoding, intrinsics, detector_options=None,
                min_depth_m=0.15, max_depth_m=3.0, min_depth_samples=20,
                min_valid_fraction=0.25, max_depth_spread_m=0.12):
    """Attach robust visible-surface positions, retaining invalid 2D detections.

    Depth must ALREADY be aligned to colour. Matching dimensions alone cannot
    establish alignment. Positions are surface samples, not grasp poses or
    geometric object centres. Eroded colour masks exclude most edge mixtures.
    """
    if (not 0 < min_depth_m < max_depth_m or min_depth_samples < 1 or
            not 0 < min_valid_fraction <= 1 or max_depth_spread_m <= 0):
        raise ValueError('Invalid depth limits')
    intrinsics.validate(frame.shape[:2])
    if depth.shape != frame.shape[:2]:
        raise ValueError('Depth must be aligned to the colour image at the same size')
    metres = depth_metres(depth, encoding)
    items = detect(frame, **(detector_options or {}), include_masks=True)
    for item in items:
        mask = item.pop('_mask')
        # Padding forces erosion at the tight component boundary too.
        padded = np.pad(mask, 2)
        mask = cv2.erode(padded, np.ones((5, 5), np.uint8))[2:-2, 2:-2].astype(bool)
        x, y, width, height = item['bbox']
        local_depth = metres[y:y + height, x:x + width]
        valid = mask & np.isfinite(local_depth)
        valid &= (local_depth >= min_depth_m) & (local_depth <= max_depth_m)
        values = local_depth[valid]
        fraction = len(values) / max(int(mask.sum()), 1)
        item.update(position_m=None, sample_px=None, depth_m=None,
                    depth_valid_fraction=float(fraction), depth_samples=int(len(values)),
                    depth_spread_m=None, depth_status='insufficient_depth')
        if len(values) < min_depth_samples or fraction < min_valid_fraction:
            continue
        z = float(np.median(values))
        spread = float(np.percentile(values, 90) - np.percentile(values, 10))
        item['depth_spread_m'] = spread
        if spread > max_depth_spread_m:
            item['depth_status'] = 'unstable_depth'
            continue
        # Pick an actual valid pixel near the centre, on the median surface.
        rows, cols = np.nonzero(valid)
        surface = np.abs(values - z) <= max(0.005, spread / 2)
        cx, cy = item['centre_px']
        distances = (cols + x - cx) ** 2 + (rows + y - cy) ** 2
        distances = np.where(surface, distances, np.inf)
        if not surface.any():
            item['depth_status'] = 'unstable_depth'
            continue
        index = int(np.argmin(distances))
        pixel = [int(cols[index] + x), int(rows[index] + y)]
        sample_z = float(values[index])
        item.update(depth_status='ok', depth_m=sample_z, sample_px=pixel,
                    position_m=intrinsics.deproject(pixel, sample_z))
    return items
