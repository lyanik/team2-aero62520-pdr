"""Run the shared detector on an image, video or webcam without ROS."""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] /
                       'src/perception/aero_vision'))

import cv2  # noqa: E402
import numpy as np  # noqa: E402
from aero_vision.detector import annotate, detect, load_ranges  # noqa: E402
from aero_vision.rgbd import CameraIntrinsics, detect_rgbd  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--image', type=Path)
    source.add_argument('--video', type=Path)
    source.add_argument('--camera', type=int)
    parser.add_argument('--ranges', type=Path, help='JSON colour-to-HSV-bands mapping')
    parser.add_argument('--min-area', type=int, default=500)
    parser.add_argument('--min-area-fraction', type=float, default=0.005,
                        help='Minimum foreground area as a fraction of the image')
    parser.add_argument('--max-area-fraction', type=float, default=0.5)
    parser.add_argument('--min-fill', type=float, default=0.3)
    parser.add_argument('--min-value', type=int, default=0,
                        help='Reject HSV V below this value (0..255); may lose dark blocks')
    parser.add_argument('--max-aspect-ratio', type=float, default=8.0)
    parser.add_argument('--depth', type=Path, help='Aligned depth PNG or .npy (image mode only)')
    parser.add_argument('--depth-encoding', choices=['16UC1', '32FC1'])
    parser.add_argument('--intrinsics', type=Path, help='Colour-camera calibration JSON')
    parser.add_argument('--allow-border', action='store_true',
                        help='Include objects touching the image edges')
    parser.add_argument('--output', type=Path, default=Path('vision_debug_output'))
    parser.add_argument('--no-display', action='store_true')
    args = parser.parse_args()
    if args.min_area < 1:
        parser.error('--min-area must be positive')
    if not 0 < args.max_area_fraction <= 1 or not 0 <= args.min_fill <= 1:
        parser.error('Area fraction must be in (0, 1]; fill must be in [0, 1]')
    if not 0 <= args.min_area_fraction <= args.max_area_fraction:
        parser.error('Minimum area fraction must be between 0 and maximum area fraction')
    if args.max_aspect_ratio < 1:
        parser.error('--max-aspect-ratio must be at least 1')
    if not 0 <= args.min_value <= 255:
        parser.error('--min-value must be between 0 and 255')
    rgbd_args = (args.depth, args.depth_encoding, args.intrinsics)
    if any(rgbd_args) and (not args.image or not all(rgbd_args)):
        parser.error('RGB-D requires --image, --depth, --depth-encoding and --intrinsics')
    try:
        ranges = load_ranges(args.ranges)
        if args.depth:
            depth = (np.load(args.depth, allow_pickle=False) if args.depth.suffix == '.npy'
                     else cv2.imread(str(args.depth), cv2.IMREAD_UNCHANGED))
            if depth is None:
                parser.error('Cannot read depth image: ' + str(args.depth))
            intrinsics = CameraIntrinsics(**json.loads(args.intrinsics.read_text()))
    except (ValueError, TypeError, OSError) as exc:
        parser.error(str(exc))
    args.output.mkdir(parents=True, exist_ok=True)
    options = dict(ranges=ranges, min_area=args.min_area,
                   min_area_fraction=args.min_area_fraction,
                   max_area_fraction=args.max_area_fraction, min_fill=args.min_fill,
                   reject_border=not args.allow_border,
                   min_value=args.min_value,
                   max_aspect_ratio=args.max_aspect_ratio)

    def process(frame):
        if args.depth:
            items = detect_rgbd(frame, depth, args.depth_encoding, intrinsics, options)
        else:
            items = detect(frame, **options)
        return annotate(frame, items), items

    if args.image:
        frame = cv2.imread(str(args.image))
        if frame is None:
            parser.error('Cannot read image: ' + str(args.image))
        output, items = process(frame)
        if not cv2.imwrite(str(args.output / 'annotated.jpg'), output):
            raise RuntimeError('Cannot write annotated image')
        (args.output / 'detections.json').write_text(json.dumps(items, indent=2))
        print(json.dumps(items, indent=2))
        if not args.no_display:
            cv2.imshow('AERO vision - press any key to close', output)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
        return

    capture = cv2.VideoCapture(str(args.video) if args.video else args.camera)
    try:
        if not capture.isOpened():
            parser.error('Cannot open source. Check the path or macOS camera permission.')
        index = 0
        with (args.output / 'detections.jsonl').open('w') as log:
            while True:
                ok, frame = capture.read()
                if not ok:
                    if index == 0:
                        raise RuntimeError('Source opened but returned no frames')
                    break
                output, items = process(frame)
                log.write(json.dumps({'frame': index, 'detections': items}) + '\n')
                index += 1
                if not args.no_display:
                    cv2.imshow('AERO vision - q: quit, s: save frame', output)
                    key = cv2.waitKey(1) & 0xFF
                    if key in (ord('q'), 27):
                        break
                    if key == ord('s'):
                        cv2.imwrite(str(args.output / f'frame_{index}.jpg'), output)
    finally:
        capture.release()
        cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
