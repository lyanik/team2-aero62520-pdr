# CAD and 3D Printing

**Mechanical pack (3 Dec review; 8 Dec converter bracket):** [cable-routing sheets CR-01 Rev C](../../docs/design/mechanical/cable_routing/README.md), TechnicalDrawings v03 (16 sheets incl. two assembly sheets), [nominal assembly checks](../../docs/design/mechanical/assembly_checks.md) and the [physical fit-test checklist](../../docs/design/mechanical/assembly_fit_tests.md).

Part designs and design rules are in
[`docs/design/mechanical/printed_parts.md`](../../docs/design/mechanical/printed_parts.md).
This page covers the workflow and how files are stored.

## Tools

| Step | Tool | Runs on |
|---|---|---|
| CAD | **Fusion 360** (university licence) | **Windows and macOS only, not Linux.** Use a Windows or Mac laptop or a lab PC. On Linux, use Onshape (in the browser) or FreeCAD and share STEP files |
| Slicing | **Bambu Studio** | Windows, macOS and Linux |
| Printing | Lab's enclosed **Bambu Lab P2S** printers, 0.4 mm nozzle; build volume 256 × 256 × 256 mm | — |

SolidWorks (also licensed) is Windows-only. Pick one CAD tool for the team, Fusion 360, so
everyone can open everyone's files.

## Workflow

1. **Reference models.** Download STEP models of the parts we design around, then check
   their key dimensions against our measurements (robot layout §1):
   - Leo Rover: Fictionlab publishes CAD for the rover [VERIFY the version matches our 1.8]
   - Slamtec RPLidar A2M12
   - Intel RealSense D435i
   - myCobot 280 Pi and its adaptive gripper (Elephant Robotics)

   If you download them, put them in `hardware/CAD/reference/` with the source link.
2. **Design in Fusion 360.** Keep the master files in the team's Fusion hub. Build each part
   around the reference models, and follow the design rules (fits, end stops, few screws).
3. **Export** each part to `hardware/CAD/<part>/`:
   - `.step` for editing in other CAD tools
   - `.3mf` (or `.stl`) for printing
4. **Slice in Bambu Studio:**
   1. Import the `.3mf`, `.stl` or `.step`.
   2. Pick our printer and filament (PETG or PLA) and orient the part (see the printing rules).
   3. Add supports only where needed, then slice and check the preview layer by layer.
   4. Choose **Export plate sliced file** and save it to a **USB stick** (staff confirmed
      the lab printers use USB, not microSD). Plug it into the printer's USB port by the screen
      and start the print from the touchscreen (Files).
   5. Use a printer loaded with the right filament. Filaments move between printers (28 Oct:
      printer 2 PLA, printer 9 PETG; 4 Nov: the PETG was on a different printer), so check the
      spool label and the spool icon on the touchscreen. If the printer shows a red **!** on
      *Match the Filament*, its spool type doesn't match the file: fix the type (pencil next
      to *Ext*) only if the spool really is that material.
5. **Record** the print settings (material, walls, infill, orientation, supports) and the
   result in the part's README, so the part can be reprinted the same way.

**Print the tolerance test coupon first**
([`tolerance_coupon/`](tolerance_coupon/README.md)), on the same printer and filament, and
update the fit values in `printed_parts.md`.

## Laser cutting

Flat parts (the arm table) are laser cut from acrylic on the workshop's **Laserscript LS1690**
(1600 × 900 mm bed, 80 W CO2; cuts plastics and wood, not metal). Send a **DXF in mm** with the
cut lines on a layer named CUT and any engraving on ENGRAVE. The cutter needs training and
supervision, and the keys are held by the technicians, so ask them to cut it or to supervise.

## First-time setup in Bambu Studio

1. **Install** Bambu Studio from Bambu Lab's website:
   - Windows/macOS: the installer
   - Linux: the AppImage or Flatpak
2. **Choose the region**, then **skip signing in** if you like. The lab printers are used
   with files on a USB stick, so you don't need to connect to them over the network.
3. **Add the printer.** In the printer selection, pick the **same model as the lab printers**
   (**Bambu Lab P2S**; you can check *Settings → Device* on the printer's touchscreen) and the
   **nozzle size** fitted (0.4 mm). A file sliced for the wrong model or nozzle can be rejected
   by the printer or print badly.
4. **Add the filaments.** Pick the filament types on the spool labels: Bambu PLA (Basic or Matte)
   and Bambu PETG (HF or Basic), whichever is on the printer you use. Use "Generic PLA" or "Generic PETG"
   if the brand isn't listed.
5. **Set the plate type** to match the build plate in the printer, for example Textured PEI.
   It sets the bed temperature.
6. **Check the default process** is 0.20 mm Standard. Then set:
   - walls to 3 (4 for structural parts)
   - infill to 15 % for tests, or 30–40 % for structural parts

   Save it with the save icon next to the process name as a **User Preset** (for example
   "Aero test 3w 15%"), so it appears under *User presets* next time.

**On the lab's Linux PCs**, Bambu Studio is installed as a Flatpak. Open it with
`flatpak run com.bambulab.BambuStudio`. When importing several STL files, answer **No** to
"Load these files as a single object with multiple parts?". If you clicked Yes, right-click
the object and choose *Split → To objects*. To copy a part, right-click it and choose
*Clone* (Ctrl+K). Export with *File → Export → Export plate sliced file* (Ctrl+G), not
*Print plate*.

**Before each print:**
- Check the filament in the printer matches the one in Bambu Studio.
- Check the plate is clean (no grease, no leftover prints).
- Watch the first layer.

## Parts

| Folder | What | Status |
|---|---|---|
| [`arm_table/`](arm_table/README.md) | Acrylic arm table (laser cut), printed lidar base plate, under-table camera bracket v05 + camera cradle v01, bank saddle v01 | Table and base plate fitted (25 Nov); bracket and cradle to print; saddle when the bank arrives |
| [`basket/`](basket/README.md) | Onboard basket: rail, tray, pin, pocket inserts | Printed and assembled 11 Nov (optional add-on) |
| [`rear_deck/`](rear_deck/README.md) | Rear deck v06 (NUC, carrier towers, basket rail; battery bay kept clear) + Stack carrier v02 (switch and Jetson) | Deck and carrier to print (carrier released 9 Dec from NVIDIA's board layout) |
| [`cable_clips/`](cable_clips/README.md) | Table-edge cable clip v03 and the cable route | Clip to print (1 to fit-test, then 4 more) |
| [`tolerance_coupon/`](tolerance_coupon/README.md) | Fit test pieces for the P2S printers | Done 4 Nov; the fit gaps are in `printed_parts.md` |

Mounts (3 Dec review): the switch and Jetson sit on the stack carrier on four deck towers, 2 mm above
the NUC (no load on its lid); the power bank sits in an open saddle captured by strap S1; the NUC
keeps its corner lips. Hook-and-loop straps stay where they help (S1, S2).

## Print now (checked 3 Dec review)

Checked in the CAD (`scripts/check_assembly.py`): no overlaps with the acrylic, camera, cradle, screws,
red base plate, NUC, basket or bank; nothing overhangs more than 45° in the orientation below except
small hole ceilings and the rear deck's flange (supported). This is a nominal check, not a fit test:
do the fit tests in
[`assembly_fit_tests.md`](../../docs/design/mechanical/assembly_fit_tests.md) after.

| Part | File | Material | Orientation on the bed | Supports | Settings | Qty | Hardware | Before printing |
|---|---|---|---|---|---|---|---|---|
| Under-table camera bracket v05 | `arm_table/camera_bracket_v05.stl` | PETG (PLA works) | Lying on either 70 mm side face | None | 4 walls, 40 % infill | 1 | 2 × M4 × 20 + DIN 125 washers (arm front screws); 1/4"-20 × 3/8" low-head bolt (head ≤ 3.5 tall) | — (slots cover the 25 Nov re-drill) |
| Camera cradle v01 | `arm_table/camera_cradle_v01.stl` | PETG or PLA | Back plate's rear face down | None | 4 walls, 40 % infill | 1 | 2 × M3 × 5 socket/button head | — |
| Rear deck v06 | `rear_deck/rear_deck_v06.stl` | PETG (PLA works) | Bottom face down (as exported) | **Painted, only under the flange and the peg** (tree, touching the bed) | 4 walls, 25 % infill, brim | 1 | 1 × M5 × 16 thumb screw; 2 × M4 × 10 csk + nuts (rail); strap S2; 2 releasable ties | — (replaces v05, never printed) |
| Table-edge clip v03 | `cable_clips/table_edge_clip_v03.stl` | PLA or PETG | Flat (the U on the bed) | None | 100 % infill | 1, then 4 | — | Fit one on the acrylic with D1 + D2 first |

**Later:** `arm_table/bank_saddle_v01.stl` (PETG, floor on the bed, 3 walls, 20 %, no supports; strap S1, 2 mm
pad) once the bank is bought (Anker's published size; pick the strap band away from its ports when fitting), and
`arm_table/converter_bracket_v01.stl` (PETG) once the converter is bought.

| Stack carrier v02 | `rear_deck/stack_carrier_v02.stl` | PETG (PLA for a fit test) | Underside down (as exported) | None | 3 walls, 25 % infill | 1 | 4 × M2.5 heat-set inserts, 4 × M2.5 M–F standoffs ≈30 mm, 4 × M2.5 × 6 + washers | Released 9 Dec (Jetson holes from NVIDIA's P3768 layout) |

The STL files are exported in the robot's frame, not in their print orientation: in Bambu Studio
use **Lay on face** (F) and pick the face named above.

## Folder layout

```text
hardware/CAD/
├── README.md               (this file)
└── <part_name>/            e.g. arm_table/, basket/
    ├── README.md           (purpose, print settings, test results)
    ├── make_<part>.py      (the script that generates the files, where there is one)
    ├── <part_name>_v01.step
    └── <part_name>_v01.stl (or .3mf, or .dxf for laser cutting)
```

- Name files `<part_name>_vNN.<ext>`. When a design changes, give the new files a new version
  number and **delete the superseded files** (git history keeps them), so each folder only holds
  what we would make today.
- Keep files small: export STEP and STL/3MF, not whole Fusion archives. Ask the team before
  committing anything over a few MB.


## Assembly presentation drawings (3 Dec refresh)

The renderer now uses [pinned manufacturer arm/gripper visual models](reference/mycobot_visual/README.md), continuous cable routes (from `scripts/cable_routes.py`, the same polylines as the cable-routing sheets CR-01 Rev C), and separate assembly, detail and connection views. Run `scripts/fetch_visual_models.py` before rendering. Socket positions on bought devices are still illustrative.
