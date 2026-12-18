## 1. Method

This document records how the mechanical design was chosen. It goes with the CAD renderings (CADRenderings_v03), the technical drawings (TechnicalDrawings_v03) and the Design Requirements spreadsheet (DRSpreadsheet_v02). The source files, calculations and decision log are in the repo at https://github.com/lyanik/team2-aero62520-pdr (hardware/CAD, scripts/mech_calcs.py, docs/decisions/decision_log.md).

Every mechanical choice went through the same five steps, and each one is recorded in the team's decision log with its date, reasons, alternatives and risks.

1. **Drivers.** Start from the requirements (CWK3) and constraints that the mechanical design affects (Table 1), plus the team's own service rule that the battery must come out without moving anything and every structure must come off easily (11 Nov).
2. **Measure first.** Rover, arm, lidar, camera and NUC were measured in Labs 6 and 7 (plate grid, heights, wheel clearance; robot layout §1) instead of trusting drawings, then checked against the rover's official 3D model (axle positions, base_link).
3. **Generate options** for each decision, including the ones we later dropped.
4. **Evaluate** each option against weighted criteria taken from Table 1 (scores 1 = poor to 5 = good), backed by calculations (scripts/mech_calcs.py, scripts/arm_reach_estimate.py) and quick physical prototypes (printed fit coupons, a printed hole template and test prints).
5. **Decide, build, test, revise.** The layout has been revised twice when measurements or advice from staff and the module leader showed a better option (§2).

TABLE 1: Mechanical design drivers

| Driver | Source | What it means for the mechanics |
|---|---|---|
| See walls and obstacles (cones, bins) | RQ3.4, RQ4.3, RQ4.1 | Lidar scan plane must cross the wide part of the obstacles and see to both sides |
| Pick blocks from 150–250 mm platforms | RQ2.1, RQ2.1.2 | Arm base height and position give the reach |
| Find and identify blocks | RQ3.1, RQ3.2 | Camera must see the search area and the grasp zone |
| Parts don't move or come loose | RQ6.1, RQ1.2 | Stiff mounts; parts go back in the same place (taught poses, sensor positions) |
| Width ≤ 449 mm | RQ1.1.1, C5 | Nothing sticks out past the wheels |
| Physical e-stop, easy to reach | RQ5.6, RQ5.6.2, RQ10.1 | The rover's own power button (2 Dec), with nothing built over it |
| Cables secured | RQ7.2 | Routing and strain relief, room for connectors |
| University parts only; 4 h of lab a week | C4, C20 | 3D printing, laser cutting and stock hardware; quick to make and change |
| Battery comes out freely; easy to dismantle | Team rule, 11 Nov | Few screws, no glue, nothing over the battery bay |

## 2. Decision 1: where the lidar and the arm go

The lidar is a 2D sensor, so it only sees what crosses its scan plane. Its height and the arm's height compete for the front of the rover, so they were decided together. Four layouts were considered (Table 2).

TABLE 2: Layout options (weights from Table 1)

| Criterion (weight) | A: lidar low on the body front, arm on the plate (28 Oct) | B: lidar on a rear tower at ≈400 mm (4 Nov) | C: lidar on top of the camera mast | D: lidar low on the plate, arm on a table above it (11 Nov) |
|---|---|---|---|---|
| Obstacle detection (30 %) | 1: scan at 50–80 mm runs through the wheels (tops 115–140 mm) | 2: cones narrow upwards, so only their tips are seen | 1: blind below ≈0.5 m | 4: scan at 246 mm crosses the cones' wide body; pillars block 7 % of the circle |
| Reach to 150–250 mm (25 %) | 5: ≈314 mm to a 200 mm platform | 5 | 5 | 4: ≈305 mm to 200 mm; floor no longer reachable |
| Rigidity (15 %) | 3: hanger exposed to knocks | 2: tall tower wobbles and smears the map | 1: tall mast wobbles | 4: lidar on the rigid plate; table checked by calculation (§3) |
| Rear space and service (15 %) | 4 | 2: tower in the way of the rear | 4 | 5: whole rear free |
| Build effort (15 %) | 3 | 3 | 4 | 4: one print and one laser-cut part |
| **Weighted score** | **3.05** | **2.90** | **2.90** | **4.15** |

**D was chosen** (agreed in Lab 7, suggested by staff). The scan plane sits 246 mm above the floor (plate 196 + base plate 13 + 37 to the scan window); the arm base sits 279 mm up, with joint 1 on the plate's front edge so the arm reaches past the front wheels (which stick out ≈85 mm) to a platform in front of the robot. Reach estimates with the gripper pointing down at a 30 mm cube: ≈245 mm at a 100 mm surface, ≈295 mm at 150 mm, ≈305 mm at 200 mm and ≈310 mm at 250–300 mm. The cost is that a block that falls off its platform to the floor can't be picked up again (accepted, as RQ2.3 lets the robot skip a block).

![Figure 1: Side view with manufacturer arm/gripper geometry. Everything at the rear except the switch/Jetson stack on its carrier stays below the lidar scan plane (accepted rear blind slice); arm pose illustrative](pdr_side_v02.png){width=9.5}

**Blocked angles.** From the lidar centre the four M6 pillars sit at ±72° (front) and ±136° (rear) from straight ahead and block about 7° and 5° each, ≈26° of 360° in total. These angles go into the software's scan filter (laser_filters) and will be measured with the lidar in place. What the lidar can't see (blocks, platforms, the 150 mm bins) comes from RealSense depth in the obstacle map, as in every layout.

## 3. Decision 2: the arm table and its supports

TABLE 3: Table options

| Option | For | Against | Result |
|---|---|---|---|
| 12 mm printed PETG table (first design) | Nut pockets and features in one part | ≈10 h print; a 220 mm flat part can warp | Rejected |
| **10 mm laser-cut acrylic** | Flat and stiff, cut in minutes from a DXF, stock material | Brittle, cracks if screws are overtightened | **Chosen** (staff suggestion, 11 Nov); washers under every head |
| Machined aluminium plate | Stiffest | Workshop machining time; not quick to change | Rejected (C4, C20) |
| 4 × M6 × 60 steel hex spacers as pillars | Stock parts, stiff, adjustable by swapping length | 4 slices of the scan blocked | **Chosen**; set 170 mm across and 116 mm front to back |

**Stiffness and strength check (RQ6.1).** In the worst case, the arm straight out (280 mm) holding its 250 g payload gives ≈1.9 N·m at its base, or ≈3.7 N·m doubled for fast moves and stops. Treating the acrylic (209 mm wide, 10 mm thick, I ≈ 17 400 mm⁴, E ≈ 3 GPa) as a cantilever from the front pillar line to the arm centre gives a bending stress of ≈1.1 MPa against ≈60–70 MPa for PMMA, a safety factor above 50. The arm base tilts ≈0.05°, which moves the gripper ≈0.2 mm at full reach, small next to the arm's own repeatability and the gripper's 20–45 mm opening. The rocking moment over the 116 mm pillar spacing puts ≈16 N on each pillar, and the steel spacers' sideways stiffness is ≈25 kN/mm for all four.

The weak points are therefore not the steel or the acrylic but the joints, where the M6 nuts sit in pockets in the printed base plate. The planned sway test (arm moving fast, Lab 10) checks them.

**As built (Lab 9, 25 Nov).** The base plate is on the rover with 7 of its 10 M5 screws (3 holes miss the grid nuts by a few mm) and the 4 arm holes in the acrylic had to be drilled out to Ø6 mm. Both are solid as fitted, so the team kept them. For the remaining parts, every hole that meets a part we didn't make gets ±0.5 mm of float (Ø6.0 for M5) and is checked with a thin printed template before the full part is printed.

![Figure 2: Progress in Lab 11 (9 Dec), showing the printed lidar base plate (red), M6 pillars, 10 mm acrylic table, arm, and the D435i on the under-table camera bracket (§4), with the rear deck and basket behind the table](as_built_front_lab11.jpg){width=6.5}

## 4. Decision 3: the camera mount

The RealSense must see the search area ahead (RQ3.1) and the block in the grasp zone (RQ3.2), and its position must not change, because the software uses a fixed camera position (its TF) to turn pixels into arm targets.

TABLE 4: Camera mount options

| Option | For | Against | Result |
|---|---|---|---|
| On the arm's wrist | Sees the grasp from close up; can look at the basket | Uses about a third of the arm's 250 g payload; needs a moving USB 3 cable, which disconnects easily | Fallback only |
| Aluminium mast + adjustable tilt bracket (5° detents) | Angle can be tuned | Slower to make; the angle can slip and must be re-measured | Replaced 25 Nov |
| Printed mast + printed head with a fixed seat (25 Nov) | Made and fitted the same day; angle fixed by the print, so the TF is repeatable | High and behind the table edge, so in the Lab 10 test the table edge and arm base hid the gap between the rover and the block | Replaced 2 Dec |
| **Printed under-table bracket on the arm’s two front M4 screws, centred, level with the plate, 15° down (2 Dec; v05 3 Dec)** | Sees the block and the gap in front of the rover (tested by hand in Lab 10); no reprint or drilling of fitted parts; camera screwed to a printed cradle (its 2 rear M3) that is boxed into the bracket's pocket and bolted through its tripod thread, so it can't twist; fixed seat and edge stop keep the TF repeatable; two small prints, no mast | Sits in front of the arm base, so the arm can't reach straight down just in front of the plate; closer to the block, so depth needs a lower resolution (below) | **Chosen** |

**Geometry check.** The camera centre is 274 mm above the floor, 103 mm ahead of the rover plate's front edge (23 mm ahead of the acrylic), tilted 15° down and facing straight ahead. Blocks sit on 150–250 mm platforms. A block on a 200 mm platform at the arm's reach (≈250 mm ahead of the plate's front edge) is ≈22° below the camera's horizontal (7° below its axis) and ≈0.16 m away; on a 150 mm platform it is ≈37° below horizontal, just inside the colour image's ±21° and the depth's ±29°. The D435i's minimum depth distance scales with resolution (≈0.27 m at 1280 × 720, ≈0.18 m at 848 × 480, ≈0.13 m at 640 × 480), so the depth stream runs at **640 × 480**. The bracket's lowest point is 4.2 mm above the lidar scan plane (6.1 mm for the low-head bolt; a socket-head bolt would stand 3.5 mm above it), so the lidar's view is unchanged; its screw holes are slotted ±2 mm because the arm holes in the acrylic were re-drilled. The camera and bracket are collision objects in MoveIt; the arm reaches over them to the block.

## 5. Decision 4: carrying the blocks

TABLE 5: Collection options

| Option | For | Against | Result |
|---|---|---|---|
| **One block per trip in the gripper** | Each block handled once; camera sees every step | Three return trips in the 20-minute run | **Failsafe, built first** (5 Nov, module leader's advice) |
| Onboard basket, all three blocks in one trip | One return trip, so faster | Relies on taught pocket poses staying accurate after driving | Optional add-on, kept only if it passes the repeatability test |

The basket is designed to pass that test. It has one pocket per colour, always in the same place, tall side walls (20 / 25 mm) so cubes can't bounce out (RQ1.2), a low lip with a 24 mm slot so the jaws can reach down around the cube, and a dovetail rail with a hard end stop and a locking pin so the tray always returns to the same place. **To pass**, the pocket poses are re-taught, the robot drives for 5 minutes, and at least 9 out of 10 picks per pocket must succeed. If the gripper must turn 90° at the pockets to clear the table's back edge (4 mm clearance as drawn), the inserts turn with it (v04 tray, 76 mm pitch).

## 6. Decision 5: the rear deck, NUC and basket mount (new for the PDR)

The rear half of the rover plate has **no threaded nuts**, and the battery is a box in the **rear-left bay**, held by three hand screws, which the team takes out often to swap. The rear deck, NUC alone and basket were initially kept **below the scan plane** (50 mm above the plate). The later switch/Jetson stack crosses it and introduces the rear blind sector described below. Fixing parts to the rover's rear panel screws was ruled out first, because they are the battery's own screws and the panels round it.

TABLE 6: Rear layout options (battery access weighted highest, because batteries are swapped often)

| Criterion (weight) | R1: flat deck level with the lidar base plate (Lab 9 sketch) | R2: one low deck over the whole rear, NUC in a window (v01, 26 Nov) | R3: low deck beside the battery bay, NUC on the deck (v02 27 Nov; v03 30 Nov) |
|---|---|---|---|
| Battery access (35 %) | 3: 2 screws, but the NUC still needs its own mount | 2: strap off, NUC out, 2 thumb screws, deck off | 5: loosen the battery's three hand screws, slide it back and lift it out; with the basket, pull its pin and slide the tray off first |
| Scan clearance (25 %) | 2: basket top 245.2 mm, 0.8 mm under the scan | 5: basket 8.8 mm, NUC 12 mm clear | 4: basket 8.8 mm, NUC 7 mm clear |
| Rigidity and repeatability (15 %) | 4 | 4 | 4: clamped on the base plate's captive nuts; NUC in corner lips; tray on its pinned rail |
| Parts and build effort (15 %) | 4 | 4 | 4: one print (≈134 cm³, v06 with the carrier towers) |
| Footprint (10 %) | 5 | 4 | 3: NUC overhangs the back by ≈35 mm, tray the left side by ≈38 mm (inside the wheels) |
| **Weighted score** | **3.25** | **3.55** | **4.25** |

**R3 was chosen** (rear_deck_v06, drawings sheet 5) after the team confirmed how often the battery comes out (27 Nov). **Nothing sits over the battery or the three hand screws that hold it** (two at its front, under the red plate's back edge, one at the back), which are loosened for every swap. The deck lies on the rover plate 3.4 mm right of the battery bay and carries the NUC and the basket rail. A riser along its front edge steps up 13 mm, and one 6 mm flange lies across the lidar base plate's back strip, held by an M5 × 16 thumb screw into the right-hand captive nut and a peg in the left-hand nut's hole, which stops the deck turning. The 2 Dec prints (v03 with a built-in bar printed unsupported, which drooped, then a separate bar) were cut about and flimsy, so v05 (3 Dec) was made in one piece with supports painted only under the flange; v06 (3 Dec review, replacing the unprinted v05) adds four towers for the stack carrier, moves the strap groove off the overhang (v05 left a 2 mm web there) and trims a gusset that hit the basket tray. The bay was re-measured on 2 Dec (153 mm from the red plate's back edge to the top plate's back edge, from ≈31 mm left of centre; the front-inner screw is turned by hand from under the red plate's edge). To swap the battery, loosen the three screws, slide it back and lift it out. The NUC, deck and cables never move.

![Figure 3: Rear view. The battery bay (yellow) stays clear; NUC on rear deck v06, switch and Jetson on the stack carrier; basket tray on a short rail. Light cables are Ethernet, dark USB/power; connector positions on bought devices are illustrative](pdr_rear_v02.png){width=8.5}

**NUC.** Stands on the 5 mm deck (top 239 mm, 7 mm under the scan), turned so its 111 mm side runs across the robot and fits right of the battery bay. Four corner lips locate it; nothing rests on its lid. It overhangs the plate's back edge by ≈42 mm (back edge measured at −305 mm), level with the rear wheels (official rover model). On a deck level with the base plate its top would be at 247 mm, above the scan; on its side it would cross the scan too.

**Power bank, switch and Jetson (3 Dec).** Only one layer fits below the scan behind the pillars, and after the NUC only ≈75 × 118 mm is free, where the basket is. Two banks (159.9 × 62.7 × 38 mm, 600 g each) beside the red plate were considered and dropped, because the black rocker extrusions run there at plate height and pivot against the body, and two banks put the payload at ≈4.8 kg against the rover's ≈5 kg. So the robot carries **one bank**, lying on the arm table behind the arm's base (top 321 mm, on the body, in the middle of the wheelbase) in a 13 g open **bank saddle** (low corner stops, non-slip pad, strap slots; drawings sheet 12). Strap S1 goes through the saddle's slots and round the table, so bank and saddle are captured without new holes. It is a collision box in the arm's planning scene. The arm's 20 → 12 V converter (Mean Well DDR-60G-12, 52.5 × 90 × 54.5 mm, 216 g, chosen 8 Dec) stands upright on a short DIN rail in a printed **converter bracket** (sheet 14) in the table's front-right corner, 9 mm clear of the arm's base; a 2 mm tab under the front-right pillar's existing M6 screw holds it (no new holes). The flat RSD-60G-12 considered first (128 × 60 × 25 mm) had ≈2 mm to spare anywhere on the table. The switch and the Jetson sit on an open **stack carrier** (sheet 13) on four deck towers 2 mm above the NUC, so no mounting load goes through the NUC's lid or the Jetson's connectors, fan or heatsink; strap S2 holds the switch and carrier. The Jetson's hole pattern (92 × 58 mm, M2.5) comes from NVIDIA's carrier-board layout files, so the carrier is released (9 Dec). The stack reaches above the scan, but the team does not need the view straight behind.

**Basket (optional).** The rail is cut to 58 mm (basket rail v03) and sits only on the deck's right part; the tray (v03, pin hole moved; the printed v02 tray is reused by drilling one hole) overhangs the battery bay on the left, 38 mm past the body side, inside the wheels. Pockets are 193 mm behind joint 1 at Y −31, +37 and +105 mm; the farthest is ≈220 mm from joint 1, inside reach.

**Physical e-stop (2 Dec).** A printed holder for a 22 mm mushroom button on the table's rear-right corner was designed (27 Nov) and then dropped, because the lecturer confirmed the rover's built-in power button can be the physical e-stop (Lab 10). It cuts the drive at once. The NUC, Jetson and arm run on their own power bank, so switching the rover off also drops its Wi-Fi, and the software e-stop stops the arm within 2 s (decision log, 2 Dec). No extra part, wiring or holes.

**Cable management (table-edge clip v03, sheet 11; cable ties).** The arm's base is turned 180° (3 Dec), so its Ethernet and 12 V leave the front of the base, above the camera; they are tied so they don't move and lead up and to the side, clear of the lens. The arm's Ethernet and the RealSense cable run together along the table's right edge (Ø12 clip loops) and down the **rear-right pillar** to the rear stack; the bank's cables to the NUC, Jetson and switch leave over the table's back edge and join them at the same pillar, never in the clips; the arm's 12 V runs across the table's front from the converter; the lidar (mounted turned 180°, TF yaw π) leaves from its back, low on the base plate. Cables run down the pillars because the pillars already block those lidar angles; a cable hanging anywhere else between the table and the base plate would cut a new blind slice into the scan. Printed clips push onto the acrylic's edge (no glue, no new holes; their jaws bend ≈1 %, safe in PLA), and the robot uses 5 clips, ≈20 cable ties and 2 straps in all. The bundle's width can enlarge the pillar's shadow in the scan, so the fitted routes get a scan check. Every route, fastening point and unknown port position is on cable-routing sheets CR-01 Rev C. Nothing crosses the battery bay. The rover's Ethernet socket is inside its sealed electronics box and leaves through the antenna hole or a drilled cover (to choose next lab), then through a notch in the deck's front edge to the switch.

## 7. Decision 6: how the parts are made and joined

**Making.** Flat, stiff or large parts are laser cut from acrylic (the arm table); parts with nut pockets, angles or fits are printed in PETG (structural) or PLA (basket) on the lab's Bambu P2S (256 mm cube build volume). All parts are generated by parameterised CadQuery scripts, so a measured change (for example the camera angle) is one number and a reprint.

**Joining (rules in printed_parts.md).** Screws are used only where load goes into the rover or the arm (M5 screws into the rover grid, 4 × M6 for the table, 4 × M4 for the arm, and one thumb screw plus a locating peg for the rear deck). Everything else slots, drops or clips on. Every module has a hard end stop and a locating feature (pin, tab or screw), because the taught basket poses and the sensor positions (TF) assume it returns to the same place (RQ6.1).

TABLE 7: Fits measured with printed tolerance coupons (4 Nov, PLA and PETG, 0.2 mm layers)

| Fit | Gap per side | Used for |
|---|---|---|
| Sliding (dovetail, peg in hole) | 0.15 mm | Basket tray on its rail |
| Snug, locating | 0.10 mm | Pocket inserts in the tray; locking pin |
| Press | 0.05 mm | Pins |
| Clearance with float | Ø6.0 for M5 | Any hole that must line up with the rover's grid nuts |

## 8. Mass and balance

The added parts weigh ≈4.75 kg with mounts, fasteners, ≈0.4 kg of cables (estimated, not weighed) and three blocks of cargo (arm 0.86, power bank 0.60, acrylic table 0.55, NUC 0.53, lidar base plate 0.23, converter 0.22, lidar 0.20, Jetson 0.18; scripts/check_assembly.py), ≈0.25 kg under the rover's ≈5 kg payload (two banks would have exceeded it); the parts are weighed as they arrive. Their centre of mass sits ≈36 mm ahead of the middle of the wheelbase. Without the NUC, deck and basket at the rear it would be ≈71 mm ahead, so putting the NUC at the very rear balances the arm at the front. This fore–aft figure is not a tipping check. With the arm held straight out forwards, sideways or backwards the static margin to the nearest wheel line stays 127–150 mm (6.5 kg rover, its CoM assumed between the axles), which corresponds to tipping on roughly an 18–25° slope depending on the unmeasured CoM height; a push test and a 10° ramp test confirm it on the robot.

## 9. Verification and open items

TABLE 8: Mechanical tests (each feeds the Verification Matrix)

| Test | Requirement | Pass mark | When |
|---|---|---|---|
| Lidar view test with walls, cones and bins on every side; measure the blocked angles | RQ3.4 | Objects seen all round except the filtered slices | Lab 10 |
| Reach from the table to a block on 150, 200 and 250 mm boxes | RQ2.1.2 | Pick at all three heights | Lab 10 |
| Sway with the arm moving fast on the table | RQ6.1 | No visible sway; no screw loosens | Lab 10 |
| Camera view from the under-table bracket: block on 150, 200 and 250 mm platforms at the arm's reach | RQ3.2 | Block and the gap to the rover in view; valid depth on the block at 640 × 480 | Lab 11 |
| Rear deck fit (flange screwed to one nut, peg in the other, flat on the plate); battery slides out with the deck, NUC, stack carrier and strap S2 in place | Team rule; RQ6.1 | Battery out without touching anything else, in under 30 s | Done with v03 (2 Dec); repeat with v06 |
| Width with every part fitted | RQ1.1.1 | ≤ 449 mm (widest part is the wheels; the tray reaches 132 mm left of the centre line) | Inspection |
| Basket drive and repeatability test | RQ1.2 | 9 / 10 picks per pocket after 5 minutes of driving | Before keeping the basket |
| E-stop (press the rover's power button with the arm moving) | RQ5.6.2 | Wheels stop at once; arm stops within 2 s | After fitting |
| Cables (drive 5 min, move the arm through its range, swap the battery) | RQ7.2 | No cable pulls, rubs or shows in the scan; nothing unplugged for the swap | After fitting the clips |

**Open items and risks.** The rear deck was printed and fitted (2 Dec), the NUC fits and the battery still slides out. The sensor positions (TF) use the rover's official model, in which base_link sits 131 mm behind the plate's front edge at its top surface, so each CAD position gets +0.131 m in x, to be checked once in RViz. The basket is still optional.

