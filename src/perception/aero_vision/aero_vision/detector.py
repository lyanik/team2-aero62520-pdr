"""Detect coloured blocks and describe their visible 2D silhouettes."""

import json
from pathlib import Path

import cv2
import numpy as np


# OpenCV HSV: H=0..179, S/V=0..255. Calibrate on the RealSense in the lab.
DEFAULT_RANGES = {
    'red': [([0, 90, 45], [9, 255, 255]),
            ([170, 90, 45], [179, 255, 255])],
    'orange': [([10, 90, 45], [19, 255, 255])],
    'yellow': [([20, 80, 45], [35, 255, 255])],
    'green': [([36, 80, 35], [89, 255, 255])],
    'blue': [([90, 80, 35], [124, 255, 255])],
    'purple': [([125, 70, 35], [149, 255, 255])],
    'pink': [([150, 70, 45], [169, 255, 255])],
}

BOX_COLOURS = {
    'red': (40, 40, 255), 'green': (40, 220, 40), 'blue': (255, 140, 40),
    'orange': (0, 150, 255), 'yellow': (0, 255, 255), 'cyan': (255, 255, 0),
    'purple': (220, 60, 180), 'pink': (180, 100, 255),
    'unknown': (180, 180, 180),
}


def load_ranges(path=None):
    """Read the same validated HSV configuration on desktop and ROS."""
    if not path:
        return DEFAULT_RANGES
    ranges = json.loads(Path(path).read_text(encoding='utf-8'))
    if not isinstance(ranges, dict) or not ranges:
        raise ValueError('HSV configuration must be a non-empty colour mapping')
    for colour, bands in ranges.items():
        if not isinstance(colour, str) or not colour or not isinstance(bands, list):
            raise ValueError('Each colour must have a list of HSV bands')
        if not bands:
            raise ValueError(f'No HSV bands for {colour}')
        for band in bands:
            values = np.asarray(band)
            if (values.shape != (2, 3) or values.dtype.kind not in 'iu' or
                    np.any(values < 0) or
                    np.any(values > np.array([179, 255, 255])) or
                    np.any(values[0] > values[1])):
                raise ValueError(f'Invalid HSV band for {colour}: {band}')
    return ranges


def _shape(contour):
    """Describe a silhouette; this does not establish a solid's 3D identity."""
    area = cv2.contourArea(contour)
    perimeter = cv2.arcLength(contour, True)
    rect = cv2.minAreaRect(contour)
    short, long = sorted(rect[1])
    aspect = long / max(short, 1.0)
    rectangularity = area / max(short * long, 1.0)
    circularity = 4.0 * np.pi * area / max(perimeter ** 2, 1.0)
    vertices = len(cv2.approxPolyDP(contour, 0.025 * perimeter, True))
    if vertices >= 5 and circularity >= 0.80 and aspect <= 1.25:
        shape = 'circle'
    elif aspect >= 1.4 and rectangularity >= 0.70:
        shape = 'rectangle'
    elif vertices == 4:
        shape = 'square' if aspect <= 1.2 and rectangularity >= 0.85 else 'quadrilateral'
    elif vertices == 3:
        shape = 'triangle'
    else:
        shape = 'polygon'
    return {
        'shape': shape,
        'aspect_ratio': float(aspect),
        'circularity': float(circularity),
        'fill_ratio': float(rectangularity),
        'rotated_box_px': cv2.boxPoints(rect).tolist(),
    }


def _merge_colour_fragments(regions):
    """Combine small adjacent hue fragments enclosed by a larger block.

    A bounding-box overlap alone is insufficient: require containment in the
    dominant component's convex hull, mask adjacency and nearby circular hue.
    Keep separate candidates when these checks do not support a merge.
    """
    pending = sorted(regions, key=lambda region: region['area'], reverse=True)
    merged = []
    while pending:
        parent = pending.pop(0)
        # Freeze the dominant component's geometry: absorbed fragments must
        # never grow a hull that swallows progressively more nearby objects.
        x, y, width, height = parent['bbox']
        support = np.pad(parent['mask'], 3)
        contours, _ = cv2.findContours(support, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        hull = cv2.convexHull(max(contours, key=cv2.contourArea))
        enclosure = np.zeros_like(support)
        cv2.fillConvexPoly(enclosure, hull, 1)
        adjacent = cv2.dilate(support, np.ones((7, 7), np.uint8))
        remaining = []
        for child in pending:
            cx, cy, cw, ch = child['bbox']
            if (child['area'] > parent['area'] * 0.5 or parent['hue'] is None or
                    child['hue'] is None or cx < x - 3 or cy < y - 3 or
                    cx + cw > x + width + 3 or cy + ch > y + height + 3):
                remaining.append(child)
                continue
            hue_distance = abs(parent['hue'] - child['hue'])
            if min(hue_distance, 180 - hue_distance) > 18:
                remaining.append(child)
                continue
            ox, oy = cx - x + 3, cy - y + 3
            child_mask = child['mask'].astype(bool)
            inside = enclosure[oy:oy + ch, ox:ox + cw][child_mask].mean()
            touching = adjacent[oy:oy + ch, ox:ox + cw][child_mask].any()
            if inside < 0.9 or not touching:
                remaining.append(child)
                continue
            # Preserve only measured foreground pixels, not the filled hull;
            # RGB-D must not start sampling background or holes after merging.
            support[oy:oy + ch, ox:ox + cw] |= child['mask']
        rows, cols = np.nonzero(support)
        left, top, right, bottom = cols.min(), rows.min(), cols.max() + 1, rows.max() + 1
        parent['bbox'] = [int(x + left - 3), int(y + top - 3),
                          int(right - left), int(bottom - top)]
        parent['mask'] = support[top:bottom, left:right].copy()
        parent['area'] = int(parent['mask'].sum())
        merged.append(parent)
        pending = remaining
    return merged


def detect(frame, ranges=None, min_area=500, max_area_fraction=0.5,
           min_fill=0.3, reject_border=True, max_aspect_ratio=8.0,
           include_masks=False, min_area_fraction=0.005, min_value=0):
    """Return block candidates with enclosed neighbouring-hue fragments merged.

    With include_masks, each result also contains an internal cropped mask for
    depth sampling. Callers must remove that array before serialising results.
    Same-colour touching objects can merge; coloured distractors can be detected.
    Optional min_value removes dark pixels before connected components. This
    can trim coloured shadows but also removes genuinely dark block surfaces.
    """
    if frame.dtype != np.uint8 or frame.ndim != 3 or frame.shape[2] != 3:
        raise ValueError('Expected a uint8 BGR image')
    if (min_area < 1 or not 0 < max_area_fraction <= 1 or
            not 0 <= min_area_fraction <= max_area_fraction or
            not 0 <= min_fill <= 1 or max_aspect_ratio < 1 or not 0 <= min_value <= 255):
        raise ValueError('Invalid detection size or fill limits')
    hsv = cv2.cvtColor(cv2.medianBlur(frame, 5), cv2.COLOR_BGR2HSV)
    image_height, image_width = frame.shape[:2]
    minimum_area = max(min_area, image_width * image_height * min_area_fraction)
    kernel = np.ones((3, 3), dtype=np.uint8)
    regions = []
    for colour, bands in (DEFAULT_RANGES if ranges is None else ranges).items():
        mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
        for lower, upper in bands:
            mask |= cv2.inRange(hsv, np.array(lower), np.array(upper))
        if min_value:
            mask[hsv[:, :, 2] < min_value] = 0
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        count, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
        for label in range(1, count):
            x, y, width, height, area = map(int, stats[label])
            if area < max(16, minimum_area / 10):
                continue
            local_mask = (labels[y:y + height, x:x + width] == label)
            pixels = hsv[y:y + height, x:x + width][local_mask]
            chromatic = pixels[pixels[:, 1] >= 60]
            hue = None
            if len(chromatic):
                angles = chromatic[:, 0].astype(float) * (2 * np.pi / 180)
                hue = float(np.arctan2(np.sin(angles).mean(),
                                       np.cos(angles).mean()) * 180 / (2 * np.pi) % 180)
            regions.append(dict(colour=colour, bbox=[x, y, width, height], area=area,
                                mask=local_mask.astype('uint8'), hue=hue))
    detections = []
    for region in _merge_colour_fragments(regions):
        x, y, width, height = region['bbox']
        area = region['area']
        if area < minimum_area or area > image_width * image_height * max_area_fraction:
            continue
        if reject_border and (
                x <= 1 or y <= 1 or x + width >= image_width - 1 or
                y + height >= image_height - 1):
            continue
        local_mask = region['mask']
        contours, _ = cv2.findContours(
            local_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contour = max(contours, key=cv2.contourArea)
        features = _shape(contour + np.array([[[x, y]]]))
        if features['aspect_ratio'] > max_aspect_ratio or features['fill_ratio'] < min_fill:
            continue
        moments = cv2.moments(local_mask, binaryImage=True)
        item = {
            'colour': region['colour'],
            'bbox': [x, y, width, height],
            'centre_px': [x + moments['m10'] / moments['m00'],
                          y + moments['m01'] / moments['m00']],
            'area_px': area,
            **features,
        }
        if include_masks:
            item['_mask'] = local_mask
        detections.append(item)
    return sorted(detections, key=lambda item: (item['centre_px'][0], item['centre_px'][1]))


def annotate(frame, detections):
    """Draw legible overlays on an unfiltered copy at the camera's resolution."""
    output = frame.copy()
    image_height, image_width = output.shape[:2]
    scale = max(0.6, min(1.2, min(image_width / 640, image_height / 480) * 0.65))
    thickness = max(1, round(scale * 2))
    font = cv2.FONT_HERSHEY_SIMPLEX
    labels = []
    for item in detections:
        x, y, width, height = item['bbox']
        colour = BOX_COLOURS.get(item['colour'], (0, 220, 255))
        corners = (x, y), (x + width - 1, y + height - 1)
        cv2.rectangle(output, *corners, (15, 15, 15), thickness + 3, cv2.LINE_AA)
        cv2.rectangle(output, *corners, colour, thickness, cv2.LINE_AA)
        centre = tuple(map(round, item['centre_px']))
        cv2.circle(output, centre, 4, (15, 15, 15), -1, cv2.LINE_AA)
        cv2.circle(output, centre, 2, colour, -1, cv2.LINE_AA)
        name = 'colour pending' if item.get('colour_status') == 'pending' else item['colour']
        text = f"{name} {item['shape']}"
        if item.get('position_m') is not None:
            text += f" z={item['position_m'][2]:.2f}m"
        elif 'depth_status' in item:
            text += ' no 3D'
        labels.append((x, y, width, height, colour, text))
    # Draw labels last so another object's box cannot cross through the text.
    occupied = []
    for x, y, width, height, colour, text in labels:
        padding = 5
        (text_width, text_height), baseline = cv2.getTextSize(text, font, scale, thickness)
        # Keep long labels and objects at the right/top edge inside the image.
        label_scale = scale * min(1.0, max(1, image_width - 2 * padding) / max(text_width, 1))
        (text_width, text_height), baseline = cv2.getTextSize(
            text, font, label_scale, thickness)
        label_width = min(image_width, text_width + 2 * padding)
        label_height = min(image_height, text_height + baseline + 2 * padding)
        left = max(0, min(x, image_width - label_width))
        candidates = [max(0, min(top, image_height - label_height))
                      for top in (y - label_height, y + height, y)]
        top = candidates[0]
        for candidate in candidates:
            if all(left + label_width <= ox or left >= ox + ow or
                   candidate + label_height <= oy or candidate >= oy + oh
                   for ox, oy, ow, oh in occupied):
                top = candidate
                break
        occupied.append((left, top, label_width, label_height))
        cv2.rectangle(output, (left, top),
                      (left + label_width - 1, top + label_height - 1), (20, 20, 20), -1)
        cv2.line(output, (left, top), (left + label_width - 1, top), colour, 2, cv2.LINE_AA)
        cv2.putText(output, text, (left + padding, top + padding + text_height),
                    font, label_scale, (255, 255, 255), thickness, cv2.LINE_AA)
    return output
