# Physical fit and assembly tests (3 Dec review)

The CAD checks ([`assembly_checks.md`](assembly_checks.md)) use nominal geometry and stand-ins. Nothing
here is "verified" until the matching box below is ticked on the robot. Record results, photos and
any measured value in the lab log and, if a dimension changes, in the part's generator.

## A. Before printing

Nothing blocks a print any more. Every size is set by a file we already have or a product we are
buying, and the parts carry clearance for it:

| Item | Source used | Why no measurement |
|---|---|---|
| Arm front screws to the acrylic's front edge | `arm_table_lasercut_v03.dxf` (58.0 mm) | The bracket's slots (±2 mm) cover the Ø6 re-drill of 25 Nov (≤0.8 mm shift) |
| Rover plate's right edge | Fictionlab spec: upper mounting platform 299 × 183 mm (edge at y −91.5); team estimate ≈188 | Right towers stand on 5 mm of deck 3–8 mm past it (spec) or 0.5–5 mm (≈188): compressive, not load-critical |
| Switch | TP-Link LS1005G datasheet, 90 × 72 × 23 | 0.6 mm per side in the stops; every face open for ports |
| Power bank | Anker Prime 26K 300W, 159.9 × 62.7 × 38 | 0.6 mm per side; two strap bands, pick the one away from the ports when fitting |
| Clip cables | Standard RJ45 Ethernet + the RealSense's own USB cable | Ø12 loop; print one clip first anyway |
| Jetson mounting holes, hole size, underside | NVIDIA carrier-board design files P3768 A04 (9 Dec): 92 × 58, Ø2.75 (M2.5); M.2 slots underneath | Taken from the layout; only the standoff length is checked at the bench |

## B. Part fit (each new print)

- [ ] **Bracket v05**: slides under the table on the two front M4 screws; web flat against the acrylic's edge; screws pass the slots without forcing; tightened with washers, it does not rock. Camera + cradle drop in; low-head bolt seats fully **before** it bottoms in the camera (it should turn freely to the head); camera level side to side.
- [ ] **Lidar scan with the bracket fitted**: nothing new in the front of the scan (bracket 4.2 mm, bolt 6.1 mm, clip loops 6 mm above the scan plane nominally).
- [ ] **Clip v03 (one)**: pushes onto the acrylic edge by hand, holds D1 + D2 without crushing, comes off without cracking. Then print four more.
- [ ] **Rear deck v06**: flange flat on the red plate, peg in the left nut hole, thumb screw finger-tight; NUC drops between the lips; NUC lid **below** the tower tops (nominal 2 mm: a straight edge across two towers must clear a 1.5 mm drill shank laid on the lid); basket tray slides on and off without touching the gusset.
- [ ] **Battery** with deck + NUC (+ carrier and S2 later) fitted: all three hand screws turn by finger; battery slides back and lifts out; refit.
- [ ] **Carrier v01**: drops over all four tower keys; no contact with the NUC's lid (paper slip test); switch sits in its stops; Jetson on its standoffs with no strain on the board; S2 tight over the switch; K1/K2 fitted. Jetson fan and the NUC's vents unobstructed.
- [ ] **Converter bracket v01 (once the DDR-60G-12 arrives)**: tab slides under pillar 2's washer and the M6 × 20 goes back in by hand and tightens fully; rail screwed on, converter clips onto it and sits square; ≥5 mm to the arm's base housing and clip C2; the converter does not rock when pushed by hand; terminals reachable with a screwdriver from the front.
- [ ] **Saddle v01 (once the bank arrives)**: bank drops in on the pad; stops clear of the arm's base housing and the rear pillars' washers; S1 through the band away from the ports; bank and saddle do not move when pushed by hand.

## C. Assembly and system tests

- [ ] **Cables** labelled at both ends per CR-01 sheet 4; every power output measured (voltage, polarity) before connecting; converter's 12 V metered before P4 goes on.
- [ ] **Table removal**: unplug D1, D2, P1, P2a, P3 at the rear devices, release T-ties, lift the table off and refit without pulling any lead.
- [ ] **Drive test**: 5 hard starts, stops and turns on the lab floor; nothing has moved (mark positions with a pen first); no strap or tie presses a port, the fan or a vent.
- [ ] **Arm sweep** (MoveIt scene with the bank + saddle, stack and camera as boxes; slow speed, hand on the e-stop): camera view pose, a block on a 200 mm platform ahead and to the right, all three pockets above and down. No contact with cables, bank, saddle, stack or camera. The nominal check found only 8–24 mm clearance at the pockets.
- [ ] **Lidar**: with every cable fitted, measure the blocked angles (pillars + bundle at the rear-right pillar) and enter them in `laser_filters`.
- [ ] **Stability**: arm straight out forwards, to each side and backwards (no block, then a block): push gently at the top of the arm, then on a 10° ramp; no wheel lifts.
- [ ] **Thermal**: after 25 min of the mission workload, with the basket fitted, the air beside each device is within its limit (Jetson and bank 35 °C, NUC and switch 40 °C) and neither computer slows down through overheating (RQ7.5, [limits and heat estimate](../electrical/power_and_networking_proposal_v02.md)); the PETG/PLA parts by the bank and stack not softened; recheck screw tightness on the bracket after a week (creep).
- [ ] **Mass**: weigh the robot with everything fitted; payload ≤ 5 kg (estimate ≈4.75 kg, only ≈0.25 kg margin).
