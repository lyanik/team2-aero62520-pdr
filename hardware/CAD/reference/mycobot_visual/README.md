# myCobot visual reference

Source: [Elephant Robotics mycobot_ros2](https://github.com/elephantrobotics/mycobot_ros2/tree/03e6f94e522c84ee8a07e8c08c0860b976169717/mycobot_description), commit `03e6f94e522c84ee8a07e8c08c0860b976169717`.

The scene uses `mycobot_280_pi_adaptive_gripper.urdf` and its arm/gripper visual meshes. The supplied BSD license is retained in `LICENSE`. `manifest.json` records SHA-256 checksums of the pinned assets. Download the approximately 30 MB source cache with:

```sh
python scripts/fetch_visual_models.py
```

The cache is excluded from Git; the generated PDFs and PNGs are committed. Run the fetcher before rendering on a fresh checkout.

## Import details

- `scripts/vendor_arm.py` reads every Collada file's asset unit: the files mix metres and millimetres. URDF origins are converted from metres to the millimetre CAD frame.
- The upstream `joint5.dae` contains a broken material reference. The loader maps it to the file's existing `Material_001-material` in memory so the link imports. Cached source files are unmodified.
- Joint origins, visual offsets and gripper mimic joints come from the URDF. The factory mounting plate (`g_base`) is omitted because the acrylic table replaces it.
- The base housing is rotated 180 degrees with its ports facing forward. Display joint angles are `(2.8, -0.55, 1.25, -0.70, 0, 0)` radians; gripper controller is `-0.35` radians.
- Base envelope checked: approximately 98.47 × 92.64 × 80.90 mm. All 14 visual links are required to be nonempty and within a plausible per-link size range.

This is a manufacturer **visual reference**, not a calibrated model of this exact unit or a verified carry pose. Verify the adaptive-gripper variant on the physical robot. Other bought parts remain simplified envelopes. Cable diameters, connector locations, supports and paths are nominal presentation geometry, not a collision or bend-radius check.

## Rebuild the presentation pack

From the repository root, in an environment with the dependencies in `scripts/requirements-render.txt`:

```sh
python scripts/fetch_visual_models.py
python scripts/render_cad.py
python scripts/build_optioneering.py
```

The part STLs under `hardware/CAD/` must exist; regenerate them using their existing part scripts if needed. VTK uses the host graphics backend for offscreen rendering (tested on macOS). A headless Linux host may require a compatible VTK EGL/OSMesa build or a virtual display. The optioneering builder accepts Arial on macOS or Liberation Sans on Linux. Existing coursework v01 filenames are retained to keep the submission index valid; the PDF revision date identifies this drawing refresh.

The eight drawing pages are overview, rear access, side heights, routing plan, camera detail, arm/gripper detail, data connectivity and power-routing concept. The separate cable-routing supplement is in [draft PR #26](https://github.com/lyanik/team2-aero62520/pull/26).
