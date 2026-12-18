# RealSense coloured-block pipeline

The pipeline reports colour, visible 2D silhouette and valid visible-surface
coordinates in the colour optical frame. It does not identify a solid's 3D
shape or produce grasp poses. Colour-only detections continue when depth is
missing and explicitly have invalid positions.

## Update and start on Ubuntu

The project uses ROS 2 on Ubuntu. The NUC instructions target Jazzy; the VMware
session used Lyrical. Use the distribution actually installed on the machine.
The launcher selects `ROS_DISTRO`, or the sole `/opt/ros/*/setup.bash` if the
variable is unset. Set `AERO_ROS_SETUP` for an installation outside `/opt/ros`.
Use system Python and install dependencies with the matching distro's rosdep
and package tools; do not copy the Mac virtual environment to Ubuntu.

Stop the previous camera/detector launch. From the Ubuntu checkout, preserve
local edits before replacing the earlier hand-applied fixes:

```bash
cd ~/Documents/team2-aero62520
git stash push -u -m "vm-before-vision-update"
git switch feature/realsense-block-recognition
git pull --ff-only
bash scripts/run_vision.sh --build
```

The stash is a local backup of tracked edits and untracked files, not a request
to reapply the old patches over the new version. Ignored debug output and the
calibration file in `$HOME` are not included. Resolve any Git errors before
continuing. Subsequent starts require only:

```bash
cd ~/Documents/team2-aero62520
bash scripts/run_vision.sh
```

Use `--build` again after changing/pulling source. The copy install must be
rebuilt; sourcing `install/setup.bash` alone does not update Python code.
The script always uses plain `colcon build --packages-up-to aero_vision` and
starts one camera, one detector and optionally RViz. Stop with Ctrl+C.

Default launcher settings:

| Setting | Value |
|---|---|
| Colour/depth capture | 640x480x15 |
| Processing ceiling | 15 Hz (not a measured FPS guarantee) |
| Colour/depth reception | Reliable, with a matching camera configuration |
| Debug image and RViz Image | Reliable, queue depth 1 |
| Pending colour queue | Latest frame only |
| Colour confirmation | At least 4 of the latest 5 recent observations agree |
| HSV calibration | `$HOME/aero-colours.json` if present; otherwise default palette |
| Dark-pixel rejection | Disabled, preserving genuinely dark block faces |

The launcher enables `stabilize_colours`. New or inconsistent observations use
`colour: unknown` and a grey `colour pending` overlay until there is agreement.
This is confirmation of repeated classifier output, not a guarantee that the
classifier is correct: consistently wrong red labels still need calibration.
`--raw-colours` disables confirmation for diagnosis. The underlying ROS launch
keeps confirmation off unless `stabilize_colours:=true` is explicitly supplied.

An existing calibration file is validated before starting the camera. An
explicit `--ranges FILE` that is missing or invalid stops the launcher with a
clear error. The VM's actual measured palette stays on that VM; it is not
replaced by a synthetic example or committed to Git.

```bash
bash scripts/run_vision.sh --no-rviz
bash scripts/run_vision.sh --ranges "$HOME/another-colours.json"
bash scripts/run_vision.sh --tabletop
```

`--tabletop` opts into `config/tabletop_trial.yaml`: `min_value: 120` and
`min_fill: 0.45`. Dark pixels are removed before component extraction and depth
sampling. This can trim a connected coloured shadow, but can also lose real
dark blue, green or purple surfaces. Bright coloured glare still passes.
This profile is a test starting point, not a calibrated seven-colour preset.

## Jointly calibrate red, orange and pink

When all three warm colours are labelled red, calibrate them together in one
native frame under the same lighting. Put the three blocks apart on a neutral
background, keep the camera running and open a second terminal:

```bash
cd ~/Documents/team2-aero62520
source /opt/ros/lyrical/setup.bash  # use jazzy here on a Jazzy machine
source install/setup.bash
python3 scripts/calibrate_colour.py --colours red orange pink \
  --output "$HOME/aero-colours.json"
```

The windows ask for RED, ORANGE, then PINK. Select a small painted area within
one face for each, avoiding background, edges and glare; confirm each with
Enter. All selections use the same frozen camera frame. This is a small colour
calibration, not training a neural object detector. A few native PNGs from the
same camera, with known colours and varied angles/distances, are useful for
validation. RViz screenshots explain the scene but include display scaling.

Joint mode replaces the selected broad bands, separates overlapping boxes by
hue or saturation and checks that each retained sample set has at least 90%
coverage. It does not use brightness alone to distinguish a dark face from a
different colour, and refuses samples that cannot be separated reliably.
Selected ranges are mutually exclusive; changing the ROI selection order
does not give the overlap to a different label. Other palette colours retain
their coverage except where it conflicts with newly measured selected ranges.

On success, the previous palette is backed up as `aero-colours-previous.json`
and the new complete palette is replaced atomically. The source image,
per-colour ROI PNGs and `aero-colours-report.json` record the samples, cuts and
coverage. A failed fit leaves the old palette untouched. These checks concern
the selected pixels, not unmeasured lighting or views; test the blocks together
at other orientations before relying on their labels.

Restart the main launch to load the result:

```bash
bash scripts/run_vision.sh
```

For offline calibration, add `--image /path/to/native.png`. To avoid a GUI,
repeat `--roi X Y WIDTH HEIGHT` once per colour, in the same order as
`--colours`. A reference phone photo cannot establish D435i HSV values.

### Include the distance where classification fails

A palette fitted to nearby paint may fail when distance, boundary mixing,
lighting or automatic camera adjustments change the observed pixels. Capture
native samples at both the near distance and the distance that fails. Keep
the three blocks separated and in view in both images. In a sourced second
terminal, run each capture after positioning the camera/blocks:

```bash
python3 scripts/capture_colour_frame.py --output "$HOME/near.png"
# Reposition to the distance that gives the wrong labels, then capture:
python3 scripts/capture_colour_frame.py --output "$HOME/far.png"
python3 scripts/calibrate_colour.py --colours red orange pink \
  --image "$HOME/near.png" --image "$HOME/far.png" \
  --output "$HOME/aero-colours.json"
```

Select red, orange and pink within the first image, then the same three within
the second image. The tool weights each ROI equally even when the distant
patch has fewer pixels, and requires at least 90% coverage in every retained
sample set individually. It searches hue/saturation cut points from all views,
not only their pooled medians. It rejects genuinely inseparable colour samples
rather than widening red to absorb them. The report records per-sample coverage.
Repeated `--roi` arguments use image-first, then colour order.

The source masks still require the configured area/fill limits; small distant
objects may disappear below `min_area`/`min_area_fraction`. Colour confirmation
does not lower those thresholds or recover colours absent from the samples.

## Calibrate one colour

The default pink band covers magenta-like H=150..169. Coral/salmon pink can
occupy the red/orange sector instead. Use a native D435i image under the actual
lighting; phone/reference photos cannot establish its HSV measurements.

Keep the main launch running. In a second terminal:

```bash
cd ~/Documents/team2-aero62520
source /opt/ros/lyrical/setup.bash  # use jazzy here on a Jazzy machine
source install/setup.bash
python3 scripts/calibrate_colour.py --colour pink --output "$HOME/aero-colours.json"
```

Select a small painted area within one pink face, avoiding edges, background,
white dots and glare, then press Enter. Look for the final `Saved trial palette`
message. The repository script replaces the earlier `/tmp/calibrate_pink.py`
and in-place patch commands; those temporary files are no longer required.

The fitter retains a dominant circular hue cluster before fitting S/V limits,
so sparse noisy/reflected pixels do not stretch the colour model into other
hues. It requires at least 60% of usable coloured pixels and 64 samples in the
cluster. It handles H=179/0 wraparound, adds measured bands and subtracts their
HSV volume from other colours. It refuses a sample that removes an entire
other colour. This does not make physically overlapping colour distributions
separable by HSV alone. Test a real pink and red block together afterward.

Source and ROI PNGs are saved beside the output before fitting, including on
fit failure. Inspect `~/aero-colours-roi.png` if a mixed patch is rejected.
The last valid palette is not overwritten by a failed fit. GUI/EGL warnings
alone do not explain a deliberate colour-cluster rejection.

Restart the main launch to load the saved palette:

```bash
bash scripts/run_vision.sh
```

Optional calibration modes:

```bash
# Previously captured native pixels, without ROS input:
python3 scripts/calibrate_colour.py --image /tmp/aero-colour.png \
  --colour pink --output "$HOME/aero-colours.json"
# Preserve other colours from an existing calibrated palette:
python3 scripts/calibrate_colour.py --ranges "$HOME/aero-colours.json" \
  --colour green --output "$HOME/aero-colours.json"
```

Use `--reliability best_effort` if the existing camera only offers Best Effort.
The default input palette is located relative to the script; the default output
is `~/aero-colours.json`, matching the launcher.
A custom palette replaces the complete mapping. Parameters and palette files
are read at startup, so restart after edits. No model weights are required.

## Inspect images and throughput

The debug overlay uses an unfiltered copy of the original colour image, with
contrasting boxes and scale-aware white labels on dark backgrounds. It does
not sharpen camera pixels or alter detection/depth measurements. At startup,
the new node logs `Preview uses scale-aware white labels on dark backgrounds`.
If the displayed style differs, inspect the installed module and rebuild:

```bash
python3 -c 'import aero_vision.detector as d; print(d.__file__)'
```

Save a lossless native source image without overlays or resizing:

```bash
python3 scripts/capture_colour_frame.py --output /tmp/aero-colour.png
```

The JSON sidecar records source encoding, dimensions, frame and timestamp.
Compare at 100% size with the RViz view. A 640x480 image enlarged to a large
window gains no scene detail. If the source is blurred, check illumination,
lens cleanliness, camera model and model-specific focus/distance limits.
With a glossy backlit table, coloured reflections and dark faces can become
separate detections. Diffuse light and a matte neutral background help; higher
resolution or clearer label drawing alone does not remove these false positives.

The node logs measured `vision` and `RGB-D` FPS, mean processing milliseconds,
colour/depth input rates, calibration receipt rate, matched timestamp gaps and
replaced pending colour frames every five seconds. Successful-pair gaps do not
describe the unmatched frames. In separate sourced terminals, compare:

```bash
ros2 topic hz /aero/detections
ros2 topic hz /aero/vision/debug_image
ros2 topic hz /camera/camera/depth/image_rect_raw
ros2 topic hz /camera/camera/aligned_depth_to_color/image_raw
ros2 topic info /camera/camera/aligned_depth_to_color/image_raw --verbose
```

The node also logs `Loaded colour palette: <path or built-in defaults>` and
whether confirmation is enabled. Check the actual running node when a saved
file seems to have no effect:

```bash
ros2 param get /vision_node colour_ranges_file
ros2 param get /vision_node stabilize_colours
```

Ctrl+C between sequential rate measurements. Image reception rate is not
RViz render FPS. Fast detection with slow image reception suggests a different
bottleneck from slow detection itself. Raw depth fast but aligned depth slow
narrows investigation to alignment/delivery. The VMware session's logs showed
roughly 12–14 FPS depth and 5–9 FPS RGB-D after Reliable depth reception, versus
mostly 1–3 FPS received depth before the change; Reliable debug images also
improved the user's preview. These observations do not establish NUC accuracy,
all-colour calibration or guaranteed performance on another machine.

A Best Effort publisher cannot serve a Reliable subscriber. A warning on
`debug_image` about incompatible `RELIABILITY` means that connection receives
no images. The installed publisher/preset now both use Reliable. Reliable
transport can still add latency under load; queue depth 1 does not bound all
middleware buffering. The node skips annotation, JSON and marker construction
when their respective outputs have no subscribers.

## Advanced launch and camera profiles

The launcher is a convenience preset. Use the underlying launch directly for
existing-camera, namespace, bag replay and other experiments:

```bash
ros2 launch aero_vision blocks.launch.py start_camera:=false start_rviz:=true
ros2 launch aero_vision blocks.launch.py camera_namespace:=realsense start_camera:=false
```

`start_camera:=false` does not reconfigure an existing driver. Check that it
actually publishes the reliability requested by the detector. `params_file`
selects detector YAML; launch arguments for topics, `require_depth`, stream
reliability and `processing_rate_hz` override the corresponding YAML settings.
Use `ros2 run aero_vision vision_node --ros-args -p ...` for arbitrary topic names.

`colour_profile` and `depth_profile` independently override capture profiles;
both inherit `camera_profile` by default. For a camera supporting 720p colour,
compare `colour_profile:=1280x720x15 depth_profile:=640x480x15` only as a separate
performance test. Aligned depth and colour calibration must match the larger
colour dimensions, so aligned-depth traffic increases too. Check the actual
`Open profile` logs and advertised constraints rather than assuming success:

```bash
ros2 param describe /camera/camera rgb_camera.color_profile
```

Never resize raw depth as a substitute for geometric alignment. The university
[RealSense guide](https://github.com/UoMMScRobotics/UOMDocumentationForLeoRover/blob/main/Task06_Using_Sensors/RealSenseCamera.md)
and [upstream ROS wrapper](https://github.com/realsenseai/realsense-ros/tree/ros2-master)
cover driver installation, USB 3 and camera parameters.

## Input, output and depth contract

| Input | Default topic |
|---|---|
| Colour | `/camera/camera/color/image_raw` |
| Geometrically aligned depth | `/camera/camera/aligned_depth_to_color/image_raw` |
| Colour calibration | `/camera/camera/color/camera_info` |

| Output | Type |
|---|---|
| `/aero/detections` | `aero_interfaces/msg/BlockDetectionArray` |
| `/aero/vision/detections_json` | `std_msgs/msg/String`, schema version 1 |
| `/aero/vision/debug_image` | `sensor_msgs/msg/Image` |
| `/aero/vision/markers` | `visualization_msgs/msg/MarkerArray` |

```bash
ros2 topic echo /aero/detections --once
ros2 topic echo /aero/vision/detections_json --once
ros2 interface show aero_interfaces/msg/BlockDetection
```

The array header retains colour capture time and optical frame. `index` is a
frame-local index, not a tracking ID. Detections include colour, visible 2D
shape, bounding box `[x,y,width,height]`, centre/area in pixels, position validity
and depth sampling diagnostics. Optical coordinates are x right, y down, z
forward in metres. z is optical-axis depth, not Euclidean range. The position
is a measured surface point, not a geometric centre or grasp pose.

With confirmation enabled, the published colour can be `unknown`. Consumers
must allow that state before selecting a colour bin. Diagnostic JSON includes
`colour_raw` (this frame's classifier label), `colour_status` (`pending` or
`confirmed`) and `colour_votes`. Votes are counts, not model probabilities.
Agreement is based on short-lived, unambiguous box overlap, independent of
list index. Ambiguous merges/splits, frame/dimension changes and gaps over
0.4 seconds reset the associated history. At most five votes within one second
are used. An isolated wrong label can be suppressed; prolonged uncertainty
becomes unknown instead of indefinitely holding the old class.

All boxes, centroids and depth values remain this frame's measurements. No
observation is emitted for a currently missing object, and a previous valid
point is never copied when depth becomes invalid. The internal colour history
does not establish persistent object identity or smooth geometry.

The latest colour is consumed at most once. It uses the closest available,
unused depth within 50 ms with matching frame and dimensions; depth history is
bounded to 10 images. Depth is never reused or substituted from the raw-depth
topic. CameraInfo is cached independently; its timestamp need not match each
image, but dimensions, optical frame, distortion and unbinned/uncropped geometry
must be compatible. Colour subscription depth is 1; depth/info subscriptions
retain 5 samples for arrival jitter. This is not a queue of old detection frames.

Missing usable depth/calibration normally publishes 2D results with invalid
positions. `require_depth:=true` disables that fallback. Check `position_valid`
and capture time before using coordinates: invalid typed positions are the ROS
default `[0,0,0]`, not a measurement. JSON uses `position_m: null`, `depth_status`
and `mode: rgb` or `rgbd`. Empty results mean no candidates; absent colour means
no new observations. No stale 3D point or origin marker is displayed.

Depth sampling uses an eroded measured component mask. Zero, nonfinite and
out-of-range depth is excluded. Defaults require at least 20 valid pixels and
25% coverage; a 90th–10th percentile spread above 0.12 m rejects inconsistent
surfaces. A genuine pixel near the centroid and median depth is deprojected
with the colour intrinsics/distortion model. These provisional limits need
hardware validation. RViz markers are replaced each observation, expire after
one second, and use display-symbol sizes rather than physical object sizes.
The fixed frame defaults to `<camera_name>_color_optical_frame`.

## Bag replay and checks

Record colour, aligned depth and calibration together, outside the repository:

```bash
ros2 bag record -o /path/outside/repo/block_test \
  /camera/camera/color/image_raw \
  /camera/camera/aligned_depth_to_color/image_raw \
  /camera/camera/color/camera_info
```

Stop the live driver, then start the detector before playback in separate
sourced terminals so a one-off calibration message is received:

```bash
ros2 launch aero_vision blocks.launch.py start_camera:=false use_sim_time:=true
ros2 bag play /path/outside/repo/block_test --clock
```

Run hardware-independent tests with pytest, and actual package checks on Ubuntu:

```bash
python3 -m pytest src/perception/aero_vision/test/test_blocks.py \
  src/perception/aero_vision/test/test_calibration.py \
  src/perception/aero_vision/test/test_frame_buffer.py \
  src/perception/aero_vision/test/test_colour_calibration.py \
  src/perception/aero_vision/test/test_shadow_gate.py \
  src/perception/aero_vision/test/test_colour_stability.py \
  src/perception/aero_vision/test/test_run_vision.py
colcon test --packages-select aero_vision
colcon test-result --verbose
```

ROS QoS, scheduling and marker tests skip on machines without ROS. Synthetic
checks cover masks, hue wrap, calibration, noisy patches, dark-pixel rejection,
metadata geometry and missing/stale depth. They do not measure real-camera
accuracy. Before using outputs for grasping, record all seven colours under
lab lighting, touching/occluded/separated blocks, glare/distractors/empty floors,
measured surface-depth error, depth holes, camera disconnects and bag replay.
A camera-to-robot transform at capture time and a grasp planner are still needed.
