# Onboard Basket

Carries all three blocks back in one trip. **It is an optional add-on:** one block per trip is
the agreed failsafe, and the basket stays only if the repeatability test below passes. Design
rules are in [`printed_parts.md`, §3](../../../docs/design/mechanical/printed_parts.md#3-basket).

Printed and assembled in Lab 7 (11 Nov); **v03 (27 Nov)** shortens the rail and moves the pin so the
basket fits the rear deck v04, which keeps the battery bay clear. The basket slots together with **two screws in total**,
both holding the rail down:

1. **Rail.** A short dovetail rail (v03: 58 mm) on the rear deck's right part, across the robot.
2. **Tray.** Slides onto the rail until the rail's end hits the closed end of the tray's
   channel. That contact is the end stop.
3. **Pin.** Pushed down through the tray into the rail to lock it.
4. **Pocket inserts.** One per colour, dropped into the tray's cells. A finger notch beside
   each cell lets you lift the insert out.

## Parts

| Part | File | Size (mm) | Material | Print orientation | Qty |
|---|---|---|---|---|---|
| Rail | `basket_rail_v03` | 14 × 58 × 6 | PLA or PETG | Narrow 10 mm face on the bed | 1 |
| Tray | `basket_tray_v03` (pin hole at Y −37; the printed v02 tray works after drilling Ø5 there) | 66 × 190 × 15.2 | PLA | Bottom on the bed (channel facing down) | 1 |
| Locking pin | `basket_pin_v02` | 8 × 8 × 14.9 (5 mm shank) | PETG | Head on the bed | 1 (print 2) |
| Small insert (green, orange) | `basket_insert_small_tall_v03` | 46 × 46 × 23 | PLA, in the colour if available | Floor on the bed | 2 |
| Blue insert | `basket_insert_blue_tall_v03` | 58 × 58 × 28 | PLA | Floor on the bed | 1 |
| Assembly (checking only) | `basket_assembly_v04.step` | — | — | — | — |

Each part has a `.step` (to open and edit in Fusion 360) and a `.stl` (to print). No supports.
3 walls; 15 % infill for the inserts and 25 % for the rail and tray (Lab 7 settings: "Aero test
3w 15%" and "Aero parts 3w 25%"). Lab 7 print: rail, tray and the third insert on one PLA plate,
≈2 h 20 min; pins in PETG, ≈15 min.

**Hardware:** 2 × countersunk screws for the rail. The printed rail has M4 countersunk holes;
drill them to 5.5 mm if it has to take M5 screws.

## On the robot

**Now (v03, 27 Nov):** the rail sits on the [rear deck v04](../rear_deck/README.md) 193 mm behind
joint 1; the tray's centre is 37 mm left of the centre line, so it overhangs the battery hatch.
For a battery swap, pull the pin and slide the tray off to the left. Pockets at Y −31, +37, +105.
The basket's top is ≈237 mm above the floor, 9 mm below the lidar scan. See page 2 of the PDR
CAD renderings.

The pocket centres go into the arm poses (`config/arm_poses.yaml`).

## Key dimensions

| Item | Value | Source |
|---|---|---|
| Dovetail | 10 mm at the bottom, 14 mm on top, 6 mm high | Same profile as the coupon key |
| Rail screws | 2 × M4 × 10 countersunk, 44 mm apart (rail v03), into M4 nuts in the rear deck v06's pockets underneath | `make_basket.py`, `make_rear_deck.py` |
| Pocket centres (from the rail centre) | Green y = −68, blue y = 0, orange y = +68 mm | Blue in the middle keeps the tray within the body width |
| Pocket cells | Small: 22 mm floor, 40 mm opening. Blue: 32 mm floor, 52 mm opening | [Robot layout: basket and pockets](../../../docs/design/mechanical/robot_layout.md#basket-and-pockets) |
| Tall inserts | Side walls (Y) 20 mm (small) / 25 mm (blue), straight to half the cube's height, then widening; front and back (X): a low lip (8 / 12 mm) with a 24 mm slot above it for the gripper jaws, 4 mm lead-in | Jaw size measured 4 Nov: ≈20 mm wide, ≈25 mm thick |
| Locking pin | 5 mm, at y = +37 mm (between the blue and orange cells), 4 mm into the rail | — |
| Fit gaps (per side) | Channel over the rail 0.15, insert in its cell 0.10, pin 0.10 | PLA coupon, 4 Nov |

## Assembly notes (Lab 7)

- **The rail only fits one way round.** Its screw holes are symmetric, but the blind pin hole
  (top face, 37 mm from the centre) is on one side only. Slide in the end **without** the pin
  hole first, towards the tray's closed end.
- **The tray's pin hole prints partly closed** where it passes through the channel roof (the
  printer bridges the roof). Push the pin through, or open it with a 5 mm drill from the top.
- The tray slides on smoothly, stops at the closed end, and the PETG pin locks it.

## Open issues and tests

1. **Blue pocket and twisted cubes.** A 30 mm cube released twisted by more than about 4° sits
   up on the funnel walls (small pockets: about 5°). The gripper holds the cube square, so test
   with the arm: 10 drops per pocket. If it fails, widen the blue floor to about 34 mm and
   steepen the funnel.
2. **Gripper clearance at the table edge.** The jaws open front to back and would pass about
   4 mm from the table's back edge. Turn the gripper 90° at the pockets (jaws opening across the
   robot); the inserts' slots then need to run the other way (next insert version).
3. **Drive test:** tape the tray to the rover with cubes in the pockets and drive: sharp stops,
   turns on the spot, a bump.
4. **Repeatability:** teach the pocket poses, drive around for 5 minutes, then pick each cube out
   of its pocket 10 times. About 9 out of 10 or better: keep the basket. Otherwise, one block
   per trip.
5. Next rail version: engrave an arrow showing which end goes in first.

## Changing the design

All sizes are parameters at the top of [`make_basket.py`](make_basket.py). Edit them, run
`pip install cadquery` (once) and `python make_basket.py`, then commit the new `.step` and `.stl`
files with a new version number.
