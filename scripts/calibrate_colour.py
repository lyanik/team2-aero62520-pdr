"""Calibrate native colour patches, including joint red/orange/pink separation."""

import argparse
import copy
import json
import math
from pathlib import Path
import tempfile
import time

import cv2
import numpy as np


def sample_pixels(bgr):
    """Retain a dominant chromatic hue cluster without learning sparse outliers."""
    if bgr.dtype != np.uint8 or bgr.ndim != 3 or bgr.shape[2] != 3:
        raise ValueError('Expected a uint8 BGR patch')
    pixels = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).reshape(-1, 3)
    pixels = pixels[(pixels[:, 1] >= 25) & (pixels[:, 2] >= 35)]
    if len(pixels) < 64 or len(pixels) < bgr.shape[0] * bgr.shape[1] * 0.5:
        raise ValueError('Select a larger painted area without white glare or background')
    # Estimate the dominant circular hue cluster before fitting percentiles.
    # A few noisy or reflected pixels must not stretch a coral-pink model
    # through unrelated hues, nor broaden its saturation range into true red.
    histogram = np.bincount(pixels[:, 0], minlength=180)
    support = sum(np.roll(histogram, shift) for shift in range(-12, 13))
    peak = int(np.argmax(support))
    distance = (pixels[:, 0].astype(float) - peak + 90) % 180 - 90
    keep = np.abs(distance) <= 12
    fraction = float(keep.mean())
    if fraction < 0.6 or int(keep.sum()) < 64:
        raise ValueError(f'No dominant hue cluster ({fraction:.0%} coverage); '
                         'inspect the saved ROI and select one painted face')
    return pixels[keep]


def fit_bands(bgr):
    """Fit circular hue bands and S/V limits to a reasonably uniform patch."""
    pixels = sample_pixels(bgr)
    hue = pixels[:, 0].astype(float)
    angles = hue * (2 * np.pi / 180)
    centre = np.arctan2(np.sin(angles).mean(), np.cos(angles).mean()) * 180 / (2 * np.pi)
    offsets = (hue - centre + 90) % 180 - 90
    low, high = np.percentile(offsets, [2, 98])
    if high - low > 40:
        raise ValueError('Hue spread is too wide; select only the painted block face')
    start, end = math.floor(centre + low) - 4, math.ceil(centre + high) + 4
    s_low = max(25, math.floor(np.percentile(pixels[:, 1], 2)) - 20)
    s_high = min(255, math.ceil(np.percentile(pixels[:, 1], 98)) + 20)
    v_low = max(35, math.floor(np.percentile(pixels[:, 2], 2)) - 30)
    v_high = min(255, math.ceil(np.percentile(pixels[:, 2], 98)) + 30)
    hue_bands = [(start % 180, end % 180)]
    if start // 180 != end // 180:
        hue_bands = [(0, end % 180), (start % 180, 179)]
    return [[[h0, s_low, v_low], [h1, s_high, v_high]] for h0, h1 in hue_bands]


def subtract_band(band, reserved):
    """Subtract an inclusive HSV box as disjoint slabs, avoiding colour overlap."""
    lower, upper = [list(point) for point in band]
    overlap_low = [max(lower[i], reserved[0][i]) for i in range(3)]
    overlap_high = [min(upper[i], reserved[1][i]) for i in range(3)]
    if any(a > b for a, b in zip(overlap_low, overlap_high)):
        return [[lower, upper]]
    pieces = []
    for axis in range(3):
        if lower[axis] < overlap_low[axis]:
            edge = upper.copy()
            edge[axis] = overlap_low[axis] - 1
            pieces.append([lower.copy(), edge])
            lower[axis] = overlap_low[axis]
        if upper[axis] > overlap_high[axis]:
            edge = lower.copy()
            edge[axis] = overlap_high[axis] + 1
            pieces.append([edge, upper.copy()])
            upper[axis] = overlap_high[axis]
    return pieces


def calibrate_palette(palette, colour, patch):
    """Extend the selected colour and reserve the measured volume from others."""
    if colour not in palette:
        raise ValueError(f'Unknown colour: {colour}')
    result = copy.deepcopy(palette)
    fitted = fit_bands(patch)
    for name, bands in palette.items():
        if name == colour:
            continue
        remaining = copy.deepcopy(bands)
        for reserved in fitted:
            remaining = [piece for band in remaining for piece in subtract_band(band, reserved)]
        if not remaining:
            raise ValueError(f'Sample would remove all {name} ranges; select a more uniform '
                             'patch or capture both colours under better light')
        result[name] = remaining
    result[colour].extend(band for band in fitted if band not in result[colour])
    return result, fitted


def circular_bands(lower, upper, origin):
    """Convert a box in unwrapped hue coordinates to ordinary HSV bands."""
    start, end = lower[0] + origin, upper[0] + origin
    hues = [(start % 180, end % 180)]
    if start // 180 != end // 180:
        hues = [(0, end % 180), (start % 180, 179)]
    return [[[int(h0), int(lower[1]), int(lower[2])],
             [int(h1), int(upper[1]), int(upper[2])]] for h0, h1 in hues]


def calibrate_joint_palette(palette, patches):
    """Fit selected colours together, replacing broad bands with exclusive boxes.

    Split overlapping boxes using hue or saturation only. Brightness alone is
    not accepted as evidence that a dark face and bright face are different
    colours. Reject ambiguous samples rather than give their overlap to the
    first colour in selection order.
    """
    labels = sorted(patches)
    if len(labels) < 2 or any(label not in palette for label in labels):
        raise ValueError('Select at least two distinct existing palette colours')
    sample_sets = {}
    for label in labels:
        selected = patches[label]
        selected = [selected] if isinstance(selected, np.ndarray) else list(selected)
        if not selected:
            raise ValueError(f'No patches supplied for {label}')
        sample_sets[label] = [sample_pixels(patch) for patch in selected]
    samples = {}
    for label, groups in sample_sets.items():
        # Give a small distant ROI the same weight as a large nearby ROI.
        count = min(2048, min(len(group) for group in groups))
        samples[label] = np.concatenate([
            group[np.linspace(0, len(group) - 1, count, dtype=int)] for group in groups])
    # Equal class weights prevent a larger selected patch from choosing the
    # circular cut. Put that cut opposite the joint warm-colour cluster.
    means = [np.exp(pixels[:, 0] * (2j * np.pi / 180)).mean()
             for pixels in samples.values()]
    origin = int(round(np.angle(np.mean(means)) * 180 / (2 * np.pi) + 90)) % 180
    boxes, centres, points, group_points = {}, {}, {}, {}
    for label, pixels in samples.items():
        values = pixels.astype(float)
        values[:, 0] = (values[:, 0] - origin) % 180
        low, high = np.percentile(values, [2, 98], axis=0)
        if high[0] - low[0] > 40:
            raise ValueError('Selected hue groups span the circular cut; '
                             'calibrate nearby colours together')
        boxes[label] = [np.maximum([0, 25, 35], np.floor(low) - [4, 20, 30]),
                        np.minimum([179, 255, 255], np.ceil(high) + [4, 20, 30])]
        centres[label] = np.median(values, axis=0)
        points[label] = values
        group_points[label] = []
        for group in sample_sets[label]:
            group = group.astype(float)
            group[:, 0] = (group[:, 0] - origin) % 180
            group_points[label].append(group)

    def coverages(label, box):
        return [float(np.all((group >= box[0]) & (group <= box[1]), axis=1).mean())
                for group in group_points[label]]

    def coverage(label, box):
        return min(coverages(label, box))

    def cumulative_coverage(label, axis):
        curves = []
        for group in group_points[label]:
            inside = np.all((group >= boxes[label][0]) & (group <= boxes[label][1]), axis=1)
            histogram = np.bincount(group[inside, axis].astype(int),
                                    minlength=180 if axis == 0 else 256)
            curves.append(histogram.cumsum() / len(group))
        return np.asarray(curves)

    cuts = []
    for index, first in enumerate(labels):
        for second in labels[index + 1:]:
            if np.any(np.maximum(boxes[first][0][:2], boxes[second][0][:2]) >
                      np.minimum(boxes[first][1][:2], boxes[second][1][:2])):
                continue
            candidates = []
            for axis in (0, 1):
                if centres[first][axis] == centres[second][axis]:
                    continue
                a, b = sorted((first, second), key=lambda name: centres[name][axis])
                first_curves = cumulative_coverage(a, axis)
                second_curves = cumulative_coverage(b, axis)
                scores = np.minimum(first_curves.min(axis=0),
                                    (second_curves[:, -1:] - second_curves).min(axis=0))
                retained = float(scores.max())
                if retained < 0.9:
                    continue
                best = np.flatnonzero(np.isclose(scores, retained, rtol=0, atol=1e-12))
                # Pick the middle of the equally good gap, not a boundary
                # derived only from near/far pooled medians.
                threshold = int(best[len(best) // 2])
                left = [edge.copy() for edge in boxes[a]]
                right = [edge.copy() for edge in boxes[b]]
                left[1][axis] = min(left[1][axis], threshold)
                right[0][axis] = max(right[0][axis], threshold + 1)
                if np.any(left[0] > left[1]) or np.any(right[0] > right[1]):
                    continue
                spread = sum(np.diff(np.percentile(points[name][:, axis], [10, 90]))[0]
                             for name in (a, b))
                separation = abs(centres[a][axis] - centres[b][axis]) / max(spread, 1.)
                candidates.append((retained, separation, axis, a, b, threshold, left, right))
            if not candidates:
                raise ValueError(f'Cannot reliably separate {first} and {second} in hue/'
                                 'saturation. Inspect the saved patches; '
                                 'no new palette was saved.')
            chosen = max(candidates, key=lambda item: (item[0], item[1], -item[2]))
            retained, _, axis, a, b, threshold, left, right = chosen
            boxes[a], boxes[b] = left, right
            cuts.append({'colours': [a, b], 'axis': ['unwrapped_hue', 'saturation'][axis],
                         'threshold': threshold, 'minimum_sample_coverage': retained})

    if any(coverage(label, boxes[label]) < 0.9 for label in labels):
        raise ValueError('One selected view has inadequate sample coverage; '
                         'no new palette was saved')
    fitted = {label: circular_bands(*boxes[label], origin) for label in labels}
    result = copy.deepcopy(palette)
    for label in labels:
        # Replace, rather than extend, selected broad default bands. Keeping
        # the old red range here would undo the joint separation immediately.
        result[label] = fitted[label]
    for label in palette:
        if label in fitted:
            continue
        remaining = copy.deepcopy(palette[label])
        for bands in fitted.values():
            for reserved in bands:
                remaining = [piece for band in remaining
                             for piece in subtract_band(band, reserved)]
        if not remaining:
            raise ValueError(f'Joint calibration would remove all {label} ranges')
        result[label] = remaining
    report = {'method': 'joint-hsv', 'hue_origin': origin, 'cuts': cuts,
              'retained_sample_coverage': {label: coverage(label, boxes[label])
                                           for label in labels},
              'per_sample_coverage': {label: coverages(label, boxes[label]) for label in labels},
              'fitted_ranges': fitted}
    return result, fitted, report


def save_palette(output, palette):
    """Replace a complete palette atomically and retain the previous file."""
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', dir=output.parent, prefix='.colours-',
                                     suffix='.json', delete=False) as stream:
        temporary = Path(stream.name)
        try:
            json.dump(palette, stream, indent=2)
            stream.write('\n')
        except Exception:
            temporary.unlink(missing_ok=True)
            raise
    try:
        if output.exists():
            output.with_name(output.stem + '-previous.json').write_bytes(output.read_bytes())
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)


def capture_frame(topic, reliability, timeout=15.0):
    """Read one native ROS colour image without starting another camera driver."""
    from cv_bridge import CvBridge
    import rclpy
    from rclpy.node import Node
    from rclpy.qos import QoSProfile, ReliabilityPolicy
    from sensor_msgs.msg import Image

    rclpy.init(args=[])
    node = Node('calibrate_colour_frame')
    received = []

    def receive(message):
        if not received:
            received.append(message)

    qos = QoSProfile(depth=1, reliability=(ReliabilityPolicy.RELIABLE
                     if reliability == 'reliable' else ReliabilityPolicy.BEST_EFFORT))
    node.create_subscription(Image, topic, receive, qos)
    try:
        deadline = time.monotonic() + timeout
        while not received and rclpy.ok() and time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.2)
        if not received:
            raise ValueError('No colour frame. Check camera/topic/QoS, or try '
                             '--reliability best_effort')
        return CvBridge().imgmsg_to_cv2(received[0], desired_encoding='bgr8')
    finally:
        node.destroy_node()


def main():
    """Select painted faces across native images and save a trial HSV configuration."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image', type=Path, action='append',
                        help='Native image instead of ROS; repeat for near/far joint calibration')
    parser.add_argument('--topic', default='/camera/camera/color/image_raw')
    parser.add_argument('--reliability', choices=['reliable', 'best_effort'], default='reliable')
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument('--colour', help='Calibrate one colour; default: pink')
    selection.add_argument('--colours', nargs='+',
                           help='Jointly calibrate colours, for example red orange pink')
    parser.add_argument('--ranges', type=Path,
                        default=Path(__file__).resolve().parents[1] /
                        'src/perception/aero_vision/config/colours.example.json')
    parser.add_argument('--output', type=Path, default=Path.home() / 'aero-colours.json')
    parser.add_argument('--roi', nargs=4, type=int, action='append',
                        metavar=('X', 'Y', 'WIDTH', 'HEIGHT'),
                        help='Repeat per colour, then per image, to avoid a GUI')
    args = parser.parse_args()
    try:
        palette = json.loads(args.ranges.read_text())
        colours = args.colours or [args.colour or 'pink']
        if (len(set(colours)) != len(colours) or
                any(colour not in palette for colour in colours)):
            parser.error('Select distinct colours already present in the input palette')
        if args.colours and len(colours) < 2:
            parser.error('--colours requires at least two colours')
        image_count = len(args.image) if args.image else 1
        if image_count > 1 and not args.colours:
            parser.error('Multiple images require joint --colours calibration')
        if args.roi and len(args.roi) != len(colours) * image_count:
            parser.error('Supply one --roi per colour per image, in image-first order')
        frames = [(str(path), cv2.imread(str(path))) for path in args.image] if args.image else [
            ('live camera', capture_frame(args.topic, args.reliability))]
        args.output.parent.mkdir(parents=True, exist_ok=True)
        patches = {colour: [] for colour in colours}
        rectangles = {colour: [] for colour in colours}
        for frame_index, (source, frame) in enumerate(frames):
            if frame is None:
                parser.error(f'Cannot read input image: {source}')
            print(f'Image {frame_index + 1}/{image_count}: {frame.shape[1]}x{frame.shape[0]} '
                  f'from {source}', flush=True)
            sample_number = '' if image_count == 1 else f'-{frame_index + 1:02d}'
            source_path = args.output.with_name(args.output.stem + '-source' +
                                                sample_number + '.png')
            if not cv2.imwrite(str(source_path), frame):
                raise OSError(f'Could not save source image: {source_path}')
            # Filtering before cropping uses the detector's boundary neighbourhood.
            filtered = cv2.medianBlur(frame, 5)
            for index, colour in enumerate(colours):
                if args.roi:
                    x, y, width, height = args.roi[frame_index * len(colours) + index]
                else:
                    title = (f'Image {frame_index + 1}/{image_count}: select {colour.upper()}'
                             ' painted face - ENTER confirm, C cancel')
                    print(title, flush=True)
                    cv2.namedWindow(title, cv2.WINDOW_NORMAL)
                    cv2.resizeWindow(title, min(1000, frame.shape[1]),
                                     max(1, round(min(1000, frame.shape[1]) *
                                                  frame.shape[0] / frame.shape[1])))
                    x, y, width, height = cv2.selectROI(title, frame, showCrosshair=True)
                    cv2.destroyAllWindows()
                if (width < 8 or height < 8 or x < 0 or y < 0 or
                        x + width > frame.shape[1] or y + height > frame.shape[0]):
                    parser.error(f'Select a {colour} patch of at least 8x8 pixels inside image')
                suffix = f'{colour}-roi' if args.colours else 'roi'
                sample_path = args.output.with_name(args.output.stem + '-' + suffix +
                                                    sample_number + '.png')
                if not cv2.imwrite(str(sample_path), frame[y:y + height, x:x + width]):
                    raise OSError(f'Could not save calibration sample: {sample_path}')
                print(f'Saved {colour} patch: {sample_path}', flush=True)
                patches[colour].append(filtered[y:y + height, x:x + width])
                rectangles[colour].append([int(x), int(y), int(width), int(height)])
        if args.colours:
            result, fitted, report = calibrate_joint_palette(palette, patches)
            report['rectangles'] = rectangles
            report['sources'] = [source for source, _ in frames]
            report_path = args.output.with_name(args.output.stem + '-report.json')
            report_path.write_text(json.dumps(report, indent=2) + '\n')
            print(f'Saved joint calibration report: {report_path}')
        else:
            result, fitted = calibrate_palette(palette, colours[0], patches[colours[0]][0])
        save_palette(args.output, result)
        print(f'Fitted HSV bands: {json.dumps(fitted)}')
        print(f'Saved trial palette: {args.output}')
        print('Restart detection and check all selected colours together under the same lighting.')
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    except KeyboardInterrupt:
        pass
    finally:
        if not args.roi:
            cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
