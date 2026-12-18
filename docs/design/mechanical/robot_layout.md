# Robot Layout

**Status:** agreed by the team in Lab 7 (11 Nov). The basket and the rear of the robot are
proposals still to be confirmed (see §3). Software design:
[ROS 2 System Design](../software/ros2_system_design.md). Decisions and their reasons:
[decision log](../../decisions/decision_log.md). Part files:
[`hardware/CAD/`](../../../hardware/CAD/README.md).

**In short:** the **lidar sits low on the rover plate** on a printed base plate, the **arm sits on
a 10 mm acrylic table** held up by 4 steel pillars above the lidar, the **RealSense hangs under the
middle of the table's front edge** on an under-table bracket (2 Dec; v05 3 Dec), the **NUC lies flat at the rear**
with the network switch and the Jetson on a stack carrier above it (not on its lid, 3 Dec review), the **basket** sits just behind the table, and **one power
bank** lies in a saddle on the table behind the arm's base (3 Dec).

![Side view of the current layout](pdr_side_v02.png)

*Side view from the CAD ([`scripts/render_cad.py`](../../../scripts/render_cad.py), the same
scene as the PDR renderings): lidar base plate, M6 × 60 pillars, acrylic table, under-table camera
bracket, bank saddle, rear deck v06 with the NUC and stack carrier; the arm, lidar, camera and rover are simplified stand-ins.*

## 1. What has to fit

| Item | Size | Mass | Power | Notes |
|---|---|---|---|---|
| Leo Rover top plate | ≈310 × 188 mm; **M5** press-in nuts on the front half (§1, measured) | — | — | Payloads can also bolt to the rover's V-slot extrusions |
| myCobot 280 Pi | No separate base plate: the grey base housing (98.5 × 92.6 × 80.9 mm, Elephant Robotics' model; the 155 mm flat base it came with is not used) stands straight on the acrylic table, with 4 × M4 brass inserts underneath, 10 mm deep, on a 45 mm square | 0.86 kg | 12 V, 5 A supply | Reach 280 mm; payload 250 g. Cables (Ethernet, power) leave the base on its port side, which faces **forwards** since the arm was turned 180° (3 Dec) |
| myCobot adaptive gripper (`myCobot_gripper_ag`) | 110 × 90 × 60 mm | — | From the arm | Clamp width 20–45 mm; max 150 g. Jaws ≈75 mm wide outside when open; each jaw ≈20 mm wide, ≈25 mm thick |
| Intel NUC 12 Pro, NUC12WSKi7 (Core i7, Iris Xe graphics) | 117 × 112 × 37 mm (Intel; 38 on its feet; the Lab 4 measurement of 116 × 111 was 1 mm short) | 0.528 kg (measured) | 20 V input (power supply label) | Heaviest box after the arm |
| Intel RealSense D435i | ≈90 × 25 × 25 mm (datasheet) | ≈0.1 kg | USB 3 from the Jetson | 1/4-20 tripod thread and M3 holes for mounting |
| Slamtec RPLidar A2M12 | 76 mm diameter, 41 mm tall (Slamtec) | 0.196 kg (measured, with cable and USB adapter) | USB from the NUC | 4 × M3 on a ≈42 mm square (screws ≤4 mm into the lidar, per the datasheet); scan window 37 mm above its base (measured). Matches the UoM guide's `view_rplidar_a2m12_launch.py` |
| TP-Link LS1005G network switch | 90 × 72 × 23 mm (TP-Link) | ≈0.1 kg | 5 V 0.6 A | Robot LAN (decided 2 Dec) |
| Jetson Orin Nano Developer Kit | 103 × 90.5 × 35 mm with its fan (JetsonHacks; NVIDIA lists 100 × 79 × 21) | 0.176 kg (NVIDIA) | 9–20 V DC jack, 25 W mode | Vision computer (2 Dec) |
| Anker Prime 26K 300W power bank | 159.9 × 62.7 × 38 mm (Anker) | 0.60 kg | — | Payload power (one bank, 3 Dec) |
| Mean Well DDR-60G-12 (arm's 20 → 12 V converter, 8 Dec) | 52.5 × 90 × 54.5 mm (Mean Well) | 0.216 kg | 9–36 V in, 12 V 5 A out | Upright on a DIN rail in converter bracket v01, table's front-right corner |
| Cables, straps | — | ≈0.3–0.5 kg | — | — |

### Measured rover dimensions

| Item | Measurement | Notes |
|---|---|---|
| Overall width, including wheels | 449 mm | Customer: nothing may stick out further than the wheels |
| Overall length | 412 mm | |
| Top plate height above the floor | 196 mm | |
| Body width | ≈189 mm (130 mm from each wheel's outer edge to the body) | |
| Front wheels beyond the front of the body | 80 mm | |
| Body underside above the floor | 140 mm | |
| Wheels | ≈125 mm diameter; top ≈115 mm, up to ≈140 mm at full rocker travel | |
| **M5 nut grid** (front half) | 9 columns at ≈18.5 mm (148 mm first to last), first column 20 mm from the side; 4 rows at 87, 102, 117 and 132 mm from the front edge (15 mm pitch); front row of 7 at 23 mm, in line with columns 2–8. Screws go 10 mm into the nuts | Some positions have no nut; the ones we use are listed in the [arm table README](../../../hardware/CAD/arm_table/README.md) |
| Rear half of the top plate | **No threaded nuts**: a middle cover with plain holes and two Leo panels held by screws | Anything here needs its own fixing |
| **Battery bay** | The **rear-left bay**: the battery is a whole box, its lid flush with the top plate, held by **three screws that are only loosened by hand** (two at the front, the inner one just behind the red plate at ≈(−153, +38) mm, turned from under the plate's edge; one at the back). Bay from the red plate's back edge to the top plate's back edge (153 mm), from ≈31 mm left of the centre line to the left edge (re-measured 2 Dec). Swap: loosen the three, slide the battery back, lift it out | Nothing may sit over the bay |
| Leo front camera | Just below the top plate's front edge | The arm table's overhang cuts off the top of its view; we don't rely on it |

**Mass budget:**

| Item | Mass | Source |
|---|---|---|
| myCobot 280 Pi arm | 0.86 kg | Datasheet |
| Intel NUC | 0.528 kg | Measured |
| RPLidar A2M12 | 0.196 kg | Measured |
| RealSense D435i | ≈0.1 kg | Datasheet |
| Gripper | ≈0.1–0.2 kg | Estimate, not weighed |
| Acrylic table (0.55 kg), lidar base plate (0.23), pillars, camera bracket, basket, rear deck, carrier, saddle, clips | ≈1.3 kg | Calculated from CAD volumes (`check_assembly.py`) |
| Jetson, switch | ≈0.28 kg | NVIDIA / estimate |
| 1 power bank + straps + pads | ≈0.65 kg | Anker / estimate |
| Converter (DDR-60G-12) + bracket + DIN rail + WAGO split | ≈0.28 kg | Mean Well / CAD / estimate |
| Cables | ≈0.4 kg | Estimate |
| Fasteners, standoffs, inserts | ≈0.06 kg | Estimate |
| Cargo (3 blocks) | ≈0.06 kg | Estimate |
| **Total** | **≈4.75 kg** (`check_assembly.py`; `mech_calcs.py` 4.77) | **≈0.25 kg under the rover's ≈5 kg payload: weigh the parts as they arrive** |

The arm, table and power bank are at the front and middle, the NUC stack at the rear: the payload's centre of mass is ≈36 mm ahead of the middle of the wheelbase (`mech_calcs.py`). The rover's payload is about 5 kg (Fictionlab). With two banks on board (2 Dec plan) the total was ≈4.8 kg, a ≈0.2 kg margin; one bank (3 Dec) brings it to ≈4.15 kg, ≈0.9 kg under; with the mounts, cables and cargo counted and the enclosed 12 V converter (8 Dec) it is ≈4.75 kg, ≈0.25 kg under. If more is needed later, the next biggest saving is the 10 mm acrylic table (0.55 kg).

## 2. Why this layout

**Blocks are on raised surfaces about the rover's height.** All blocks sit on small platforms
(roughly 10–20 cm across) about 200 mm high (customers, 28 Oct and 4 Nov). With the arm base
at about 279 mm and the gripper pointing straight down at a 30 mm cube,
`scripts/arm_reach_estimate.py` gives:

| Surface height | Reach from the arm's base axis |
|---|---|
| Floor | Not reachable |
| 100 mm | ≈245 mm |
| 150 mm | ≈295 mm |
| 200 mm | ≈305 mm |
| 250–300 mm | ≈310 mm |
| 350 mm | ≈285 mm |

These are upper limits at the edge of the joint ranges, ignoring self-collision, so leave some
margin. With the arm on the rover plate (base ≈210 mm) the reach to a 200 mm platform was about
314 mm, so raising the arm costs very little; what it loses is the floor.

**The arm overhangs the front.** Joint 1 sits on the plate's front edge, so the base overhangs
by about 78 mm. The front wheels stick out a further 80 mm, which leaves the arm room to reach
a platform in front of the wheels. The approach controller has to stop the rover with the
block in that zone (system design, §4.2).

**The lidar sits low, under the arm.** It is a 2D sensor and only sees what crosses its scan
plane, which is about **246 mm** above the floor:
- **Above the wheels** (≤140 mm), so it sees ahead and to both sides. (A mount low on the
  body's front, 50–80 mm up, was blocked by the wheels.)
- **Low enough to cross the wide part of the obstacles.** They are traffic cones and dustbins;
  a cone narrows towards the top, so a scan at 400 mm would only catch its tip.
- **On the rigid plate**, so it can't wobble and smear the map, and nothing on the rear has to
  fit round a tower.
- The 4 pillars and the arm (when it reaches down in front) block narrow slices: front pillars
  ≈±69°, rear pillars ≈±134° from straight ahead. These go into `laser_filters`. These angles are in the robot frame; the lidar is turned 180° (its cable leaves the back, 30 Nov), so in the lidar's own raw angles add 180° (front pillars ≈±111°, rear pillars ≈±46°) unless the filter runs after the TF.
- **Anything at the rear must stay below or well above the scan plane**, or the robot is blind
  behind it. The robot drives forwards only, so a blind spot behind is acceptable: the switch and
  Jetson on the stack carrier over the NUC (3 Dec) block a slice straight behind; the team agreed the back view
  isn't needed.

What the lidar misses, and what covers it:
- **Blocks, platforms and bins** are below the scan or too small: RealSense depth goes into
  Nav2's obstacle map, so anything in front of the robot is covered.
- The bins are always next to the start point, so they can go into the map as a keep-out zone.
- To avoid clipping things at the sides: drive forwards only and pad the robot's outline in Nav2.

**The camera goes at the front, in front of the arm.** A camera behind the arm can't see past it
to an object just in front of the rover. Until 2 Dec the RealSense sat on a 20 × 20 mm mast at
the table's front-right corner, high up and 30° down; in the Lab 10 test (2 Dec) the table edge
and arm base hid the gap between the rover and a block on a platform. Held at the middle of the
table's front edge, level with the acrylic and a little tilted down, it saw the block and the
gap, so it now sits there on a printed **under-table camera bracket** (15° down). Blocks are on
150–250 mm platforms, close to the camera's height (274 mm), so a small tilt is enough; the
Leo's own camera does the searching (25 Nov).

**Everything comes apart easily.** The battery must slide out without moving anything, and every structure
comes off with few screws (team requirement, 11 Nov): the table with 4 screws, the lidar base
plate with 10, the rear deck with 1 thumb screw.

**Alternatives considered** (details in the decision log):
- *Arm on the rover plate, lidar on a tower at the rear* (4 Nov): sees only the tops of cones,
  the tower can wobble and gets in the way of the rear.
- *Lidar low at the front of the body* (28 Oct): blocked by the wheels.
- *Lidar on top of the mast*: blind to anything lower than about 0.5 m; a tall mast wobbles.
- *Camera on the arm's wrist*: uses about a third of the arm's payload and needs a moving USB 3
  cable. Fallback if the fixed camera can't see the grasp zone.

## 3. Layout

| Zone | What goes there | How it is mounted |
|---|---|---|
| **Front half of the plate** | RPLidar A2M12 | On the printed **lidar base plate** (PETG), bolted to the M5 grid; lidar centred 40 mm behind the plate's front edge |
| **Above the lidar** | myCobot 280 Pi | On the **10 mm acrylic table** on 4 × M6 × 60 steel pillars; joint 1 on the plate's front edge, base ≈279 mm above the floor. Mount the arm turned so joint 1's zero faces the side (it turns ±165°), so the front and the basket behind are both in range |
| **Table, middle of the front edge** | RealSense D435i | Printed **under-table camera bracket v05** (3 Dec): a plate under the acrylic, centred on the arm, held by the arm's two front M4 screws (slotted ±2 mm; web against the acrylic's edge) (nothing on top of the acrylic; the arm's base housing, 98.5 × 92.6 mm, ends ≈30 mm behind the edge); camera screwed to a printed **cradle** (its 2 rear M3), the cradle boxed into the bracket's pocket and bolted through its tripod thread, fixed 15° down, centre 274 mm above the floor, 23 mm ahead of the acrylic |
| **Just behind the table** | Onboard **basket** (staying, 3 Dec; one block per trip is the failsafe) | Short rail (58 mm) 193 mm behind joint 1 on the **rear deck v05** (3 Dec); the tray overhangs the battery bay and slides off to the left. Top ≈237 mm, 9 mm below the scan |
| **Rear** | Intel NUC, network switch, Jetson | NUC **flat on the rear deck v06's right half**, clear of the battery bay, 117 mm along the robot, overhanging the plate's back edge by ≈42 mm, in four corner lips (nothing on its lid). **Stack carrier v02** on four deck towers 2 mm above the NUC carries the **switch** (corner stops) and the **Jetson** on standoffs; strap S2 over the switch, ties K1/K2 at the front (3 Dec review; carrier released 9 Dec with the Jetson's holes from NVIDIA's board layout). Top ≈309 mm, above the scan: it blocks a slice straight behind, which the team accepts. Never moves for a battery swap |
| **Arm table, behind the arm's base** | Power bank | In the printed **bank saddle v01** (open frame, low corner stops, 2 mm pad), x −117 … −55 (≈8 mm behind the arm's base housing; saddle 1 mm clear of the rear pillars' washers), ports to the right; strap S1 through the saddle's slots round the table's side edges. Top 321 mm. In the arm's reach behind the base: a collision box in MoveIt. 20 V split (2 × WAGO 221-413) on the table's right strip. Not on the rocker extrusions: they pivot, so anything there would move against the body |
| **Arm table, front-right corner** | Arm's 12 V converter (Mean Well DDR-60G-12) | Upright on a 52 mm DIN rail in the printed **converter bracket v01** (8 Dec); the bracket's 2 mm tab sits under the front-right pillar's existing M6 × 20, so no new holes. 9 mm clear of the arm's base, 8.5 mm behind the table's front edge, top 376 mm above the floor (a collision box in MoveIt). Terminals face forwards: P2b in, P4 out to the arm's front socket |
| **Rover body** | Physical e-stop | The **rover's own power button** (2 Dec): cuts the drive; switching the rover off also makes the software e-stop stop the arm within 2 s. No separate button or holder |

![Rear: battery bay, rear deck, NUC and basket](pdr_rear_v02.png)

*Rear deck v06 with the NUC, stack carrier and the basket tray, clear of the battery bay
([`scripts/render_cad.py`](../../../scripts/render_cad.py)).*

**Things to watch:**
- **Keep the footprint simple for navigation.** Nothing may stick out past the wheels (449 mm),
  and the arm's carry pose should stay inside the outline.
- **Gripper at the basket:** with the jaws opening front to back, they pass about 4 mm from the
  table's back edge. Turn the gripper 90° at the pockets (jaws opening across the robot).
- The camera and its bracket sit just in front of the arm base: add them as a collision object in
  MoveIt. The arm reaches over them to a block on a platform; it can't reach straight down just
  in front of the plate.
- The power bank (63 × 160 × 38 mm, x −117 … −55 on its saddle) sits right behind the arm's base:
  add it as a collision box too. Moves to the basket go over it; the arm's links clear its top
  (z 125) at joint 2's height, but reaching DOWN into the pockets the forearm passes close: the
  nominal IK check (`assembly_checks.md` §7) finds poses with 8–24 mm clearance to the NUC, stack and
  bank; let MoveIt plan with the bank, saddle, stack and camera as collision objects.
- The RealSense's minimum depth distance shrinks with resolution (≈0.27 m at 1280 × 720,
  ≈0.13 m at 640 × 480); a block at the arm's reach is ≈0.16 m from the camera, so run depth at
  640 × 480.
- The arm's stow and carry poses must not block the camera's view or the lidar.
- Keep the RealSense USB 3 cable short and strain-relieved; it disconnects easily. Its USB-C socket is on the camera's own right end (under a cover): the cable goes back onto the table's front-right corner and along the right edge. Cable: USB-C to USB-A (USB 3 data), about 1 m, to the Jetson.
- Acrylic cracks if screws are overtightened: washers under every head.

### Basket and pockets

The basket is bolted to the robot, so each pocket is always in the same place relative to the
arm, and **no camera is needed at the basket**: the arm uses saved poses for each pocket.

- **One pocket per colour, always the same one** (green, blue, orange). When the camera
  identifies a block, the arm puts it in that colour's pocket and the mission records it as
  stored.
- **Saved poses** in `config/arm_poses.yaml`, not in the code: "above" (about 40 mm over the
  pocket) and "down" (gripping height) for each pocket. Moving the basket only means re-teaching.
- **Storing:** above the pocket → down → open → lift. **Unloading:** above → down → close →
  lift → over the matching bin → open.
- **Checking a grasp without a camera:** after closing, read the gripper's position. If it closed
  all the way, the jaws are empty: retry, or skip that block.

| Pocket | Floor | Walls |
|---|---|---|
| Blue (30 mm cube) | ≈32 mm square | 25 mm side walls; 12 mm lip front and back with a slot for the jaws |
| Green and orange (20 mm cubes) | ≈22 mm square | 20 mm side walls; 8 mm lip front and back with a slot for the jaws |

Pockets in a row across the robot, 68 mm apart (green, blue, orange). Parts, test results and
open issues: [`hardware/CAD/basket/`](../../../hardware/CAD/basket/README.md).

**Fallback:** if storing and unloading prove unreliable, carry one block at a time in the
gripper and deliver it straight to its bin.

### Mount positions for the software (TF)

The software places every sensor reading and arm target on the robot through fixed positions
(static transforms in `mounts.yaml`, [system design §7](../software/ros2_system_design.md#7-coordinate-frames-tf)).
They come from this layout, so they are kept here with the CAD and in version control. A 1 cm
error here becomes a 1 cm error in where the robot thinks a block is.

**Axes (REP-103):** x forwards, y left, z up; metres and radians. Rotations are roll (about x),
pitch (about y, positive tips the front **down**) and yaw (about z, positive turns **left**).

**CAD origin:** the rover top plate's **front edge, on the centre line, on its top surface**
(196 mm above the floor). The arm-table scripts in
[`hardware/CAD/arm_table/`](../../../hardware/CAD/arm_table/README.md) use the same origin and
axes, so the values below are read straight from them.

| Frame (child of `base_link`) | What it is | x | y | z | roll | pitch | yaw | Source / status |
|---|---|---|---|---|---|---|---|---|
| `laser` | RPLidar A2M12, centre of the scan plane (in `base_link`: x 0.091) | −0.040 | 0.000 | 0.050 | 0 | 0 | **π** | CAD (`make_arm_table.py`: lidar at x −40 mm; scan window 37 mm above the base plate's 13 mm top). Yaw π: the lidar is mounted with its cable straight out of the back, so its 0° points backwards (team, 30 Nov). Check once in RViz: an object straight ahead should appear ahead of `base_link` |
| `link1` | myCobot 280 base, on the joint 1 axis, underside of the base (in `base_link`: x 0.131) | 0.000 | 0.000 | 0.083 | 0 | 0 | ±π/2 [VERIFY] | CAD (arm centred on the table's origin; table top 13 + 60 + 10 mm). Joint 1's zero faces the side (§3), so ±π/2 depending on the side; the base was turned 180° on 3 Dec, which adds π to whatever it was. Check where `link1` sits in Lewis's MoveIt URDF [VERIFY with Lewis] |
| `camera_link` | RealSense D435i (frame as defined by `realsense2_camera`; in `base_link`: x ≈0.234) | ≈0.103 | ≈0.018 | ≈0.078 | 0 | ≈0.26 (15° down) | 0 | Under-table camera bracket v05 + cradle (`make_camera_bracket.py`; same camera pose as v02–v04): camera body centre at x 103.1, y 0, z 78 mm (274 mm above the floor), facing straight ahead, 15° down. `camera_link` sits on the left imager, ≈17.5 mm left of the body centre (`realsense2_description`) [TBC: check in RViz] |

**CAD origin → `base_link` (from the official rover model, 27 Nov).** The Leo Rover's own model
([`leo_description`](https://github.com/LeoRover/leo_common-ros2/tree/ros2/leo_description), the one
LeoOS publishes as `/robot_description`; listed in the
[UoM Leo Rover guide](https://github.com/UoMMScRobotics/UOMDocumentationForLeoRover), Task 3) puts:
- `base_link` **131 mm behind the top plate's front edge**, on the centre line, **at the plate's
  top surface** (the chassis mesh's top plate sits 0–2 mm below `base_link`; front edge at x 0.131,
  back edge at x −0.1775);
- `base_link` 197.8 mm above `base_footprint` (the ground). We measured the plate top at 196 mm:
  they agree within 2 mm;
- the rocker pivots at x +0.0026, and the wheel axles at x +0.1552 and −0.1499 from `base_link`
  (wheelbase 305 mm), 135.3 mm below it.

So **each value in `mounts.yaml` = table value + (0.131, 0, 0)**, for example the lidar at
(0.091, 0, 0.050). Check once in RViz with the rover model loaded: our parts should sit on its
top plate [VERIFY ±2 mm in the next lab].

**Rules that keep these values right:**
- **One source for each transform.** Our added parts come only from `mounts.yaml`; the rover's
  own frames only from LeoOS. Don't add the same frame in both places.
- **Mounts go back in the same place.** Slot-together parts locate on holes and tabs, not sliding
  fits (see [3D-printed parts](printed_parts.md)), and the camera tilt uses detents. If a part is
  moved or remade, update the table and `mounts.yaml` together, then re-check (below).
- **Check after assembly:** `ros2 run tf2_tools view_frames` shows one connected tree; a straight
  wall in front of the robot appears straight and square in RViz (lidar); a cube at a measured
  spot appears there in RViz (camera, [system design §14](../software/ros2_system_design.md#14-calibration)).

**Cables:** the lidar and RealSense connect by USB, and the lidar's USB permission resets every
time it is replugged (Lab 08). Clip and strain-relieve both cables so they can't work loose while
driving, and leave room to plug a screen and keyboard into the NUC for debugging.

## 4. Power

| Load | Estimated power | Supply (3 Dec: one bank carried) |
|---|---|---|
| Rover drive, Leo electronics | ≈10–40 W | Rover battery (11.1 V, ≈64 Wh, 8 A max) |
| Intel NUC + lidar | ≈15–40 W | Power bank, USB-C 1 (20 V cable) |
| Jetson Orin Nano + RealSense | ≈10–25 W | Power bank, USB-C 2 (20 V cable + WAGO split) |
| Network switch | ≤3.7 W | Power bank, USB-A (5 V cable) |
| myCobot 280 Pi | ≈10–20 W moving, 60 W peak | Power bank, USB-C 2, through a Mean Well DDR-60G-12 (20 → 12 V, 5 A) |

The rover's battery can't also carry the payload: 8 A for the whole rover including the motors,
it would last well under an hour, and motor dips could reboot the NUC. So the payload runs on
**one USB-C power bank** (Anker Prime 26K 300W, 99.75 Wh):
options and buy links in the [power and networking proposal](../electrical/power_and_networking_proposal_v02.md).
≈35–90 W in total → ≈1–2.4 h, far above the 25 min mission. It lies on the arm table behind the
arm's base (§3), on the rover's body, so it moves with nothing. Physical e-stop: the rover's own
power button (decision log, 2 Dec).

**Wiring:** [`hardware/electronics/README.md`](../../../hardware/electronics/README.md).

## 5. Parts we make

| Part | How | Status |
|---|---|---|
| Arm table | Laser-cut 10 mm acrylic | Cut and fitted (25 Nov) |
| Lidar base plate | PETG print | Printed and fitted (25 Nov) |
| Basket (rail, tray, pin, pocket inserts) | PLA (pin PETG) | Printed and assembled (11 Nov) |
| Rear deck (NUC seat, carrier towers, basket rail), clear of the battery bay | Print, one piece; 1 thumb screw + a locating peg | `rear_deck_v06` to print (3 Dec review): replaces v05 (never printed) |
| NUC, switch and Jetson mount | NUC in the deck's corner lips; `stack_carrier_v02` on the towers (switch stops, Jetson standoffs), strap S2 | Carrier released 9 Dec (Jetson holes from NVIDIA's board layout): print; pick the standoff length at the bench |
| Power bank mount | `bank_saddle_v01` (open frame, pad) + strap S1 round the table | Print when the bank arrives (check its size and ports) |
| RealSense mount | Print, fixed 15° seat (repeatable by design; reprint with another `TILT` to change it) | `camera_bracket_v05` + `camera_cradle_v01`: under the acrylic's front edge on the arm's front screws (slotted), camera screwed solid; to print (slots take 56–60 mm screw-to-edge; the cut file gives 58.0) |
| Cable clips (table edge) + cable ties on the pillars | PLA print | `table_edge_clip_v03`: fit-test 1, then print 4 ([cable routing CR-01 Rev C](cable_routing/README.md)) |
| Converter mount | PETG print + 52 mm DIN rail | `converter_bracket_v01` (8 Dec): print when the converter arrives; check its DIN-clip height and terminals |

Design rules (fits, materials, few screws, service access) are in
[3D-printed parts](printed_parts.md); the CAD workflow and laser cutting are in
[`hardware/CAD/README.md`](../../../hardware/CAD/README.md).

## 6. Checks before and after assembly

1. **Done:** rover, arm and sensor measurements (§1); the arm table's hole positions checked
   against the rover grid and the arm with a printed template (11 Nov).
2. **Lidar view test** in its position on the plate: walls, cones and bins visible on every
   side; measure the angles the pillars and arm block.
3. **Reach test:** from the table, the arm reaches a cube on a 200 mm box in front of the
   wheels, and the basket pockets behind.
4. **Stiffness:** the arm doesn't sway on the pillars when it moves fast.
5. **Camera view test:** done by hand on 2 Dec (Lab 10): the mast lost the gap to the block, the
   front edge didn't. Repeat with the printed bracket: blocks on 150, 200 and 250 mm platforms at
   the arm's reach, in view with valid depth at 640 × 480.
6. **Basket:** drive test with cubes in the pockets, then the repeatability test
   ([basket README](../../../hardware/CAD/basket/README.md)).

## 7. Open questions

| Question | Who / where |
|---|---|
| Power and networking parts (power bank, network switch, 12 V converter, cables, straps): listed in the PDR, ordered through the university next semester | Leyla, Lewis ([proposal](../electrical/power_and_networking_proposal_v02.md)) |
| Basket kept or one block per trip? | Team, after the basket tests |
| Camera tilt on the under-table bracket (15° chosen from the hand test) | Camera view test with the printed bracket |
| ~~Jetson mounting holes~~: done 9 Dec from NVIDIA's design files ([rear deck README](../../../hardware/CAD/rear_deck/README.md#jetson-mounting-holes-from-nvidias-design-files-9-dec)); standoff length at the bench | Leyla |

## Sources

- [Leo Rover specification](https://www.leorover.tech/documentation/specification) (plate, battery, payload)
- [Leo Rover: additional board computer](https://www.leorover.tech/integrations/additional-bc) (Ethernet link, PowerBox)
- [Leo Rover: RPLidar integration](https://www.leorover.tech/integrations/rplidar)
- [Slamtec RPLidar A2 specifications](https://www.slamtec.com/en/lidar/a2spec)
- [myCobot 280 Pi product parameters](https://docs.elephantrobotics.com/docs/mycobot_280_pi_en/1-ProductInformation/2.ProductParameter/2-ProductParameters.html)
- [UoM Leo Rover guide, Task 7](https://github.com/UoMMScRobotics/UOMDocumentationForLeoRover/blob/main/Task07_Manipulator_Setup/ArmSetup.md) (DH parameters)
- [Laserscript LS1690](https://www.laserscript.net/?p=15572) (workshop laser cutter)
