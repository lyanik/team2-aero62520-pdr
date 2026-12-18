# Made Parts: Design Rules and Module Plan

How we design the parts we print and laser cut. The layout they fit into is in the
[robot layout](robot_layout.md); the files and print settings are in
[`hardware/CAD/`](../../../hardware/CAD/README.md) (workflow, Bambu Studio setup, laser cutting).

**Approach (staff advice, Lab 5):** make the parts **modular and slot them together**, with as
few screws as possible. **Service access (team, 11 Nov):** the battery (a box in the rear-left
bay, held by three hand screws) must slide out without moving anything, and every structure must come off easily: few screws, no
glue, and anything over the rear panels lifts off in one quick step.

## 1. Design rules

### Screws only where the load goes into the robot

- **Screwed:** parts that carry load into the rover or the arm: the lidar base plate (into the
  top plate's **M5 grid nuts**), the arm table on its pillars, and the rear deck (1 thumb
  screw).
- **Slotted:** everything else slides, drops or clips onto those: the basket tray and inserts,
  cable clips.
- The **rear half of the top plate has no threaded nuts**, so parts there fix to the lidar base
  plate (2 captive M5 nuts at its back edge), rest on feet, or use straps.

### Joint types

| Joint | Use for | Notes |
|---|---|---|
| Dovetail rail | Modules that slide on and off: the basket tray | Print the rail and the slot flat on the bed. Add a hard end stop |
| Tab and slot + locking pin | Anything that must not slide out | A printed or steel pin through both parts stops it coming loose |
| Snap-fit hook | Covers, cable clips | Keep the bend small: strain ≈ 1.5 × thickness × deflection ÷ length² under ≈1.5 % for PLA (≈3 % PETG). Print so the hook bends within the layers, not across them |
| Drop-in, keyed | Basket pocket inserts | Each insert only fits its own cell |
| Thumb screws into captive nuts | Lift-off parts (rear deck) | Removable without tools |

### Fits

For the lab Bambu P2S printers with a 0.4 mm nozzle, from the [tolerance coupons](../../../hardware/CAD/tolerance_coupon/README.md), printed 4 Nov in
PLA and PETG (0.20 mm layers, 3 walls, 15 % infill):

| Fit | Gap per side (PLA and PETG) | Notes |
|---|---|---|
| Sliding (dovetail, rail) | **0.15 mm** | Best dovetail fit; 0.25 and 0.35 mm were loose. PETG slides a little snugger and smoother |
| Sliding (round peg in a hole) | **0.15 mm** | |
| Sliding, long printed-on-printed (a sleeve or pocket deeper than ≈20 mm) | **0.3 mm** + corner reliefs + chamfered mouth | 0.15 mm on a 25 mm-deep printed sleeve needed a lot of filing (Lab 9) |
| Snug, locating (no play) | **0.10 mm** | In PLA the peg falls out of the 0.10 mm hole if shaken: add a pin or latch where a PLA part must not come out |
| Press fit (pins) | **0.05 mm** | Goes in with force |
| Clearance holes | M3 3.4 mm, M4 4.2 mm, M5 5.5 mm | Use **6.0 mm for M5** (±0.5 mm of float) where several screws must line up with the rover's grid nuts |

### Slot-together must still be repeatable

The arm picks from the basket with **taught poses** (repeatable to about ±0.5 mm), and the
software uses fixed sensor positions for TF (`mounts.yaml`). A sliding fit with play would move
the pockets or the lidar between runs. So every module needs:

1. A **hard end stop** it is pushed against.
2. A **locating feature** that holds it there: a pin, a wedge, a snap latch or one screw.

After reassembly, check one taught pose still lands in its pocket.

### Printing

- **Material:** PETG for structural parts (lidar base plate, brackets) when the lab has it; only
  PLA was in stock in December, and the bracket, cradle, rear deck and clips are designed to work in PLA (PETG preferred for the saddle and the carrier, which sit by warm devices).
  PLA is fine for the basket, inserts and covers.
- **Strength:** at least 3 walls (5 for structural parts). 30–40 % infill for structural parts,
  15–25 % for the rest.
- **Orientation:** lay layers across the load; thin vertical pins and hooks snap along the
  layers. Put flat faces on the bed so no supports are needed; any face that faces down must be
  at 45° or steeper, or anchored at both ends (a bridge). Holes through a bridged roof print
  partly closed: drill them out.
- **Screw heads:** leave room for every head the part meets, along the path the part slides in
  on, not only where it ends up (camera clamp v02 missed this).
- **Size:** the P2S build volume is 256 × 256 × 256 mm; keep parts under about 250 mm.
- **Flat, stiff or large parts:** laser cut them from acrylic instead (faster, flatter, no
  warping). Washers under every screw head; don't overtighten.

## 2. Module plan

| Module | Made by | Fixes to | Screws | Status |
|---|---|---|---|---|
| **Lidar base plate** | PETG print | Top plate, front half: grid rows at 87 and 117 mm + front row | 10 × M5 | Printed and fitted (25 Nov) |
| **Pillars** | Bought (lab boxes) | Captive M6 nuts in the lidar base plate | — | In hand |
| **Arm table** | Laser-cut 10 mm acrylic | 4 pillars | 4 × M6 (+ 4 × M4 for the arm) | Cut and fitted (25 Nov) |
| **Under-table camera bracket** + cradle | PETG (PLA works) print | Under the acrylic's front edge, centred on the arm, web against the edge | 0 extra: the arm's 2 front M4 screws (M4 × 20 + washer) through ±2 mm slots; 2 × M3 × 5 + one 1/4"-20 × 3/8" low-head bolt for the camera | `camera_bracket_v05` + `camera_cradle_v01`: to print (slots take 56–60 mm screw-to-edge; the cut file gives 58.0). Fixed 15° down |
| Basket rail, tray, pin, inserts | PLA (pin PETG) | Basket deck | 2 (rail) | Printed and assembled (11 Nov) |
| **Rear deck** (NUC seat, carrier towers, basket rail), clear of the battery bay | Print, one piece (v06, PETG or PLA) | Flange on the back of the lidar base plate (thumb screw in the right captive M5 nut, peg in the left one); lies on the rover plate beside the bay | 1 thumb screw (M5 × 16) | `rear_deck_v06`: to print (3 Dec review). Replaces v05 (never printed): towers, one strap groove off the overhang, gusset clear of the basket tray |
| NUC mount | Part of the rear deck: corner lips; nothing on its lid | Rear deck | 0 | Designed 27 Nov; lid kept free 3 Dec review |
| Cable clips | PLA print + cable ties | Table edges (clips), pillar, deck slots, towers (ties) | 0 (push on) | `table_edge_clip_v03`: Ø12 loop; fit-test 1, then 4 more (C1–C5, CR-01 Rev C) |
| Power bank | `bank_saddle_v01`: open frame, low corner stops, pad, strap slots; strap S1 round the table | Arm table | 0 | Print when the bank arrives and its size/ports are checked. The side brackets (v01, 3 Dec) were dropped: they sat beside the moving rockers |
| Arm's 12 V converter (Mean Well DDR-60G-12) | `converter_bracket_v01`: foot, panel with a 52 mm steel DIN rail (2 × M4 × 12 into trapped nuts), side gussets, 2 mm tab | Arm table's front-right corner; tab under pillar 2's existing M6 × 20 (6.4 mm still in the thread) | 0 extra in the acrylic | Print when the converter arrives (8 Dec): check where its DIN clip sits and which terminals are in/out |
| Switch and Jetson | `stack_carrier_v02`: switch corner stops, Jetson standoffs | 4 towers on rear deck v06, 2 mm above the NUC | 4 M2.5 inserts + standoffs; strap S2; ties K1/K2 | **Released 9 Dec** (Jetson holes 92 × 58, M2.5, from NVIDIA's board layout): print. Above the scan, behind the basket (blind spot accepted) |

Parts and assembly: [`hardware/CAD/arm_table/`](../../../hardware/CAD/arm_table/README.md) (base
plate, table, camera bracket, bank saddle, converter bracket), [`hardware/CAD/rear_deck/`](../../../hardware/CAD/rear_deck/README.md) (deck, stack carrier) and [`hardware/CAD/basket/`](../../../hardware/CAD/basket/README.md).

## 3. Basket

An optional add-on: one block per trip is the failsafe, and the basket stays only if a
re-taught pocket pose still works after the rover has been driven around (about 9 out of 10
picks). Module leader's advice (4 Nov): don't rely on hard-coded poses, because the arm will
likely shift.

**Build:** a dovetail **rail** across the robot; a **tray** that slides onto it against the closed
end of its channel and locks with a **pin**; three **pocket inserts** that drop into the tray,
68 mm apart (green, blue, orange; blue in the middle keeps the 190 mm tray within the body
width). The inserts have high side walls (20 mm small, 25 mm blue) and a low lip with a 24 mm
slot front and back for the jaws. Pocket sizes and the software sequence are in the
[robot layout](robot_layout.md#basket-and-pockets).

**Position (27 Nov, agreed 2 Dec):** behind the arm table, 193 mm behind joint 1, on a 58 mm rail on the
[rear deck v06](../../../hardware/CAD/rear_deck/README.md); the tray overhangs the battery bay and
slides off to the left over the battery bay; top ≈237 mm, 9 mm below the lidar scan.

**Open design points** (details and tests in the
[basket README](../../../hardware/CAD/basket/README.md)):
- **Gripper orientation at the pockets:** turn the gripper 90° (jaws opening across the robot)
  so it clears the table's back edge. The inserts' jaw slots then need to run the other way,
  and the high walls go front and back, where braking pushes the cubes. The open jaws then
  stick out sideways, so the pockets need about 76 mm between centres (a ≈205 mm tray).
- **Blue pocket:** a cube released twisted by more than about 4° sits on the funnel walls; test
  with the arm, and widen the floor to ≈34 mm if needed.
- Drive test and repeatability test still to do.

## 4. Lidar base plate, pillars and arm table

**Decided 11 Nov** (team, suggested by staff; reasons in the
[decision log](../../decisions/decision_log.md) and the [robot layout](robot_layout.md#2-why-this-layout)).

- **Lidar base plate** (PETG, 151 × 186 × 13 mm): bolts to the rover grid with 10 × M5 × 16.
  The lidar screws on from underneath (4 × M3 × 10: 4 mm into the lidar, the datasheet
  maximum), centred 40 mm behind the plate's front edge. Pockets underneath hold 4 M6 nuts for
  the pillars and 2 M5 nuts for the basket deck. The underside is relieved 3 mm, with feet at
  the bolts, to clear the rover's screw heads.
- **Pillars:** 4 × M6 × 60 male–female steel hex spacers, 85 mm either side of the centre line,
  12 and 128 mm behind the front edge.
- **Arm table** (laser-cut 10 mm acrylic, 220.5 × 209 mm): the arm screws on from underneath
  (4 × M4; the front two, M4 × 20, through the camera bracket), then the table screws down onto the pillars (4 × M6 × 20 + washers). Joint 1
  sits on the rover's front edge.
- **Under-table camera bracket** (v05, 3 Dec): hangs under the acrylic's front edge on the arm's two front
  screws (the arm's base leaves no room on top) and holds
  the D435i level with the plate, 15° down, centre 274 mm above the floor. Change `TILT` in `make_camera_bracket.py` for another angle.

| Height above the floor | mm |
|---|---|
| Rover plate | 196 |
| Lidar scan plane | ≈246 |
| Top of the lidar | ≈250 |
| Table underside | ≈269 |
| Arm base | ≈279 |

**Blocked angles** (for `laser_filters`): the front pillars at about ±69° and the rear pillars
at about ±134° from straight ahead, and the arm when it reaches down in front. Measure them
with the lidar in place. **Nothing at the rear may cross the scan plane** (≈246 mm above the
floor): keep it wholly below or well above.

**Tests:** lidar view in this position (walls, cones and bins on every side); the arm doesn't
sway on the pillars; the arm reaches a block on a 200 mm box from the table.

**Software impact** (recorded in the [ROS 2 system design](../software/ros2_system_design.md)):
`laser_filters` removes the pillar and arm angles (`/scan` → `/scan_filtered`, used by
`slam_toolbox` and Nav2); `base_link → laser` in `mounts.yaml` uses the lidar's position on the
base plate (upright, no `inverted` option); obstacles below the scan come from RealSense depth.
