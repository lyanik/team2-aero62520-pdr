# Desktop block detection (Mac, no ROS required)

The rebuilt detector recognises seven reference colours: red, orange,
yellow, green, blue, purple and pink. It describes the **visible 2D
silhouette** as circle, square, rectangle, quadrilateral, triangle or polygon.
These labels do not establish cube/cylinder identity. Multiple separated blocks
of the same colour are supported; touching same-colour blocks may merge.

## Run

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r scripts/requirements-vision-mac.txt
python scripts/debug_vision.py --camera 0
```

Allow terminal/IDE camera access in macOS Settings if prompted. Try `--camera 1`
if the wrong camera opens. Press `q` to quit and `s` to save an annotated frame.
Webcams provide **2D only**; the script does not invent distance from RGB.

```bash
python scripts/debug_vision.py --image /absolute/path/blocks.jpg
python scripts/debug_vision.py --image /absolute/path/blocks.jpg --no-display
python scripts/debug_vision.py --video /absolute/path/blocks.mp4
```

Image mode writes `annotated.jpg` and `detections.json` to
`vision_debug_output/`. Video/webcam mode writes `detections.jsonl`. Use
`--output /path/to/results` to keep separate runs. Boxes show colour and shape;
valid RGB-D results also show optical-axis depth `z` in metres.

## Tune on the actual blocks

The defaults live in `src/perception/aero_vision/aero_vision/detector.py`.
Copy `src/perception/aero_vision/config/colours.example.json` and pass it with
`--ranges /absolute/path/colours.json`. This same file can be loaded by the ROS
node through `colour_ranges_file`; tuning no longer requires editing Python.
A custom file replaces the entire palette. OpenCV HSV uses H=0..179 and S/V=0..255.

The defaults are **starting thresholds**, not lab-calibrated colour identities.
Lighting, camera white balance and shadows can shift pink/red and blue/purple.
The seven-colour palette follows the reference photos. Its initial green band
includes teal and its purple band starts at H=125 to include bluish purple;
these are provisional choices, not measurements from the photos or camera.
Black, white and grey are excluded by default to reduce floor/shadow detections.
If needed, add these bands to your custom file (and test against backgrounds):

```json
{
  "white": [[[0, 0, 200], [179, 59, 255]]],
  "grey": [[[0, 0, 50], [179, 59, 199]]],
  "black": [[[0, 0, 0], [179, 255, 49]]]
}
```

By default, a region needs at least **0.5% of the image area and 500 pixels**,
covers at most 50% of the frame, fills at
least 30% of its **rotated** rectangle, has aspect ratio at most 8 and does not
touch the frame edge. Rotated fill and aspect checks keep tilted, elongated
blocks. Relevant options:

```bash
python scripts/debug_vision.py --camera 0 --min-area-fraction 0.002 --max-aspect-ratio 10
python scripts/debug_vision.py --image /path/blocks.jpg --allow-border --max-area-fraction 0.8
```

A coloured floor, bin or unrelated coloured object can still pass these filters.
An object hidden by another object has only its visible component measured.

The detector consolidates small colour fragments inside a dominant block's
convex hull when their masks are adjacent and their hue differs by at most 18
OpenCV hue units. The dominant component supplies the colour label, so teal
reflections crossing the green/blue boundary can produce one whole-block box.
Merging keeps the original foreground mask and holes for depth sampling.
Overlapping bounding boxes alone do not trigger merging. This is a heuristic:
touching or occluded real blocks of similar colour may still be ambiguous.
The 0.5% area floor is intended for sizeable blocks; for small/distant targets,
lower `--min-area-fraction` or set it to `0` to use only `--min-area`.

## Offline RGB-D test

You need a colour frame, depth **already geometrically aligned to that colour
frame**, and the corresponding colour-camera calibration. Resizing raw depth
is not alignment. Both images and calibration must have matching dimensions.

`intrinsics.json` has the following structure; **replace every value with actual
calibration** (these numbers are only an example):

```json
{
  "width": 640, "height": 480,
  "fx": 500.0, "fy": 500.0, "cx": 320.0, "cy": 240.0,
  "distortion_model": "plumb_bob",
  "distortion": [0.0, 0.0, 0.0, 0.0, 0.0]
}
```

```bash
python scripts/debug_vision.py --image /path/colour.png \
  --depth /path/aligned_depth.png --depth-encoding 16UC1 \
  --intrinsics /path/intrinsics.json --no-display
```

`16UC1` is uint16 millimetres. `32FC1` is float32 metres (use a `.npy` file).
Units are explicit; the script rejects unknown encodings. Depth holes and
inconsistent depth retain the 2D detection with `position_m: null` and a reason
in `depth_status`. A valid `position_m` is `[x, y, z]` in the colour optical frame,
in metres: x right, y down, z forward. It is a visible-surface sample, not the
object's geometric centre or a gripper pose.

For live RealSense, ROS messages, bag replay and the hardware acceptance checks,
see [RealSense block pipeline](realsense_blocks.md).

## Regression tests

```bash
.venv/bin/python -m unittest discover \
  -s src/perception/aero_vision/test -p test_blocks.py -v
```

These synthetic checks cover the basic colour palette, same-colour instances,
rotated elongated blocks, silhouette labels, red hue wrap, missing/unstable
depth, depth units, deprojection, lens distortion, masks and calibration errors.
They do not measure accuracy on the supplied photograph or real camera data.
