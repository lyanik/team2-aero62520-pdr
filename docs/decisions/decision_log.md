# Engineering Decision Log

## YYYY-MM-DD – Decision title

### Decision
What did we decide?

### Reason
Why did we choose this?

### Alternatives Considered
What other options did we consider?

### Risks / Limitations
What problems could this choice cause?

### Owner
Who is responsible for following this up?

## 2026-10-21 – Object colours: green, orange and blue

### Decision
Use one cube each in green (20.0 mm, 5 g), orange (19.7 mm, 6 g) and blue (29.8 mm, 17 g).

### Reason
The customer lets each team pick 3 colours, with one matching bin per colour, and exact shades
are not guaranteed. Green, orange and blue are well spread around the colour wheel, so they are
hard to confuse with each other or with the grey floor and black nets. Cubes are simple to
grasp, and all three fit the gripper (0 to about 42 mm opening).

### Alternatives Considered
Red (close to orange and pink, and harder to detect because its hue wraps around), pink (close
to red), purple (close to blue and dark in dim light), yellow (can wash out in bright light).

### Risks / Limitations
Colours still need checking with the RealSense under the lab lighting. The gripper label
rates it for objects 20–45 mm wide: the blue cube (29.8 mm) is well inside this, but the green
cube (20.0 mm) is at the minimum and the orange cube (19.7 mm) just below it. Test both with
the powered gripper; if they slip, use thicker printed finger pads or switch to larger objects
in the same colours.

**Update (28 Oct, Lab 5):** with the powered arm, the gripper clamped and released all three
cubes held at the gripper by hand, so the gripper-width risk is closed for now. Picking from
the floor and from the basket pockets is still to be tested.

### Owner
Team 2 (perception: colour test once the NUC is set up)

## 2026-10-21 – Collect all objects first, using an onboard basket

### Decision
The robot collects all three objects into a 3D-printed basket on the rover, then returns to
the start point once and places each object in its matching bin.

### Reason
One trip out and one back saves driving time in the 20-minute run, and the run is assessed
on success first, then time. The customers said retrieving all three blocks in one go is up
to us, and placed no restrictions on how objects are held or transported (stakeholder
session 1; see the transcript in `coursework/CWK3_design_requirements_analysis/`).

### Alternatives Considered
Delivering each object to its bin as soon as it is picked up (three return trips).

### Risks / Limitations
- The basket goes at the back of the rover, but every pocket must be within the arm's
  reach (rated 280 mm), so as close behind the arm as practical. Joint 1 turns ±165°, so the arm must be mounted turned
  so both the front and the basket are within its range.
- Each object is handled twice (pick and store, then unload and place), doubling the chances
  of a failed grasp.
- One pocket per colour lets the mission track what it carries without needing to look.

**Update (4 Nov, Lab 6; agreed 5 Nov):** replaced as the first plan by one block per trip.
The basket is a later option, only if time allows and it passes the repeatability test (see
the 4 Nov entry below).

### Owner
Suggested from the charter roles: Lewis/Bowen (hardware: arm mount/basket), Yishan (software:
mission state machine)

## 2026-10-26 – Store and unload blocks with taught arm poses, not the camera

### Decision
The arm puts each block into, and takes it out of, its colour's pocket in the basket using
saved joint-angle poses taught by hand, with no camera. Each colour always uses the same
pocket. The poses live in a configuration file (e.g. `config/arm_poses.yaml`). Details are in
the [robot layout](../design/mechanical/robot_layout.md#basket-and-pockets).

### Reason
The RealSense faces forward and cannot see the basket behind the arm, and we cannot buy a
second camera. The basket is fixed to the robot, so the pocket positions never change
relative to the arm, and the myCobot repeats a pose to about ±0.5 mm. Vision is only needed
for things that change between runs: finding the blocks and lining up with the bins.

### Alternatives Considered
- A second, rear-facing camera: we cannot buy parts, and it adds another sensor to integrate.
- Putting the basket in front of the camera: it would block the camera's view of the arena
  and the grasp zone.
- Carrying one block at a time in the gripper (no basket): kept as the fallback.

### Risks / Limitations
- A block that lands tilted or off-centre may not be where the saved pose expects.
  Mitigation: sloped pocket walls that funnel the block into the centre.
- A failed grasp is not seen by a camera. Mitigation: read the gripper's position after
  closing; fully closed means empty.
- If the basket or arm mount moves, the poses must be re-taught.

**Update (4 Nov, Lab 6):** the module leader advised strongly against relying on hard-coded
arm poses, because the arm will likely shift. Taught pocket poses are only kept if they pass
the basket repeatability test (see the 4 Nov entries below).

### Owner
Suggested from the charter roles: Lewis (arm poses, mounting), Bowen(?) (basket design/CAD), Yishan (mission software)

## 2026-10-28 – Wired Ethernet link between the NUC and the rover

### Decision
Connect the NUC to the Leo Rover's Ethernet port instead of the rover's Wi-Fi (system design
decision D8). The rover gives the NUC a `10.0.0.x` address. The arm gets its own link through
a USB-Ethernet adapter on the NUC (`10.3.14.60` ↔ `10.3.14.59`).

### Reason
Over Wi-Fi the connection dropped out intermittently in Lab 5, and topics stopped arriving.
The NUC rides on the rover, so a cable is short and doesn't depend on interference from the
other teams' rovers.

### Alternatives Considered
- Staying on Wi-Fi, with power saving turned off on the NUC.
- An Ethernet switch joining the rover, NUC and arm on one network (needs a network
  reconfigured and a powered switch).

### Risks / Limitations
- The NUC's built-in port is now used by the rover, so the arm needs a USB-Ethernet adapter
  [VERIFY one is available].
- The operator laptop still uses the rover's Wi-Fi. [VERIFY] it can reach the NUC through the rover.

### Owner
Suggested from the charter roles: Yishan (software), Leyla (documentation)

## 2026-10-28 – RPLidar low at the front of the body

> **Superseded on 4 Nov** by [RPLidar on top, at the rear of the upper deck](#2026-11-04--rplidar-on-top-at-the-rear-of-the-upper-deck): at this height the wheels block most of the sides.

### Decision
Mount the RPLidar A2M12 low at the front of the rover body, with its scan plane just below the
body underside (target ≈50–80 mm above the floor [VERIFY]), on a printed hanger fixed to the
body, not the rockers or wheels. This replaces the plan to put it on top of the camera mast
(system design decision D10).

### Reason
The lidar is a 2D sensor and only sees what crosses its scan plane. On top of the mast it
would miss anything below about 0.5 m, and the customers say obstacles could be anything
(bins, traffic cones, pop-up walls). Low at the front, it scans at the height where the robot
would hit something. Below the body, the scan passes underneath it, so only the wheels block it.

### Alternatives Considered
- Top of the camera mast: an almost 360° view, but blind to low obstacles, and the mast wobbles.
- Ahead of the front wheels: fewer blocked angles, but it would sit in the arm's grasp zone.
- Under the middle of the body: good view, but needs fixing points under the body.

### Risks / Limitations
- The wheels block some angles; these must be measured and masked (`laser_filters`).
- Overhangs such as tabletops are invisible to a low lidar, so RealSense depth must go into
  Nav2's obstacle map.
- The mount must stay clear of the wheels at full rocker travel and of the grasp zone, and is
  more exposed to knocks.
- Depends on the body underside height and fixing points, which are not measured yet.

### Owner
Suggested from the charter roles: Lewis (hardware: mount), Yishan (software: SLAM and scan filter)

## 2026-11-04 – RPLidar on top, at the rear of the upper deck

> **Superseded on 11 Nov** by [RPLidar low on the rover plate, arm on a raised table above it](#2026-11-11--rplidar-low-on-the-rover-plate-arm-on-a-raised-table-above-it): a lower scan sees more of the obstacles, and the tower is no longer needed.

### Decision
Mount the RPLidar A2M12 upright on a printed tower at the rear of the upper deck, behind the
colour pockets, with its scan plane at about 400 mm [VERIFY once the deck height is fixed].
This replaces the 28 Oct decision to mount it low at the front (system design D10).
Agreed by the team on 4 Nov and confirmed on 5 Nov.

### Reason
- Measuring the rover in Lab 6 showed that at 50–80 mm the scan runs straight through the
  wheels (wheel tops ≈115 mm, up to ≈140 mm at full rocker travel; body underside 140 mm).
  The wheels would block most of the left and right, and the lidar is the only sensor that
  looks sideways (the RealSense and the rover's camera face forward).
- The obstacles are large (traffic cones, dustbins, much bigger than the rover), and the arena
  walls are far higher than the robot, so a high scan plane still sees them.
- From the top, only the camera mast and the arm block a narrow slice ahead, and SLAM gets an
  almost 360° view of the walls.

### Alternatives Considered
- Low at the front (28 Oct): sees low obstacles, but blind to most of the sides.
- On top of the camera mast: higher than needed, the mast wobbles, and the arm blocks the rear.
- Under the upper deck beside the NUC: lower scan, but the deck legs and arm base block more.

### Risks / Limitations
- The bins (150 mm cubes) and raised surfaces (about rover height) are below the scan. RealSense
  depth goes into Nav2's obstacle map; the bins at the start go into the map as a keep-out
  zone; the robot drives forwards only, with some footprint padding.
- The tower must stay clear of the arm's path to the pockets and leave the e-stop easy to hit.
- The lidar view test on top (walls, cones and bins on every side; blocked angles) still needs doing.

### Owner
Suggested from the charter roles: Lewis (hardware: tower), Yishan (software: SLAM and scan filter)

## 2026-10-28 – Printed parts: modular and slot-together, designed in Fusion 360

### Decision
Design printed parts as modules that slot together, using screws only where load goes into
the rover or the arm. Design in Fusion 360 (university licence), slice in Bambu Studio and
print from a USB stick (GTA, 28 Oct). Design rules: [`printed_parts.md`](../design/mechanical/printed_parts.md);
workflow: [`hardware/CAD/README.md`](../../hardware/CAD/README.md).

### Reason
GTA advice (Lab 5): fewer screws make parts quicker to fit and change. Modules can be
reprinted one at a time, and large parts must be split anyway to fit the printer.

### Alternatives Considered
SolidWorks (also licensed, Windows only); Onshape or FreeCAD for members on Linux.

### Risks / Limitations
- Fusion 360 does not run on Linux, so CAD work is done on Windows or Mac machines.
- Slot-together parts can have play. The basket (taught poses) and sensor mounts (TF) need
  hard end stops and a locating pin or latch so they return to the same place.

### Owner
Suggested from the charter roles: Lewis (hardware), with the team

## 2026-11-04 – One block per trip first, as the failsafe

### Decision
Build one block per trip first: the camera guides the pick, and the robot carries the block in
the gripper and drops it straight into its matching bin, then goes back for the next one. The
onboard basket (21 Oct) becomes a later option, kept only if a re-taught pocket pose passes the
repeatability test (re-teach, drive 5 minutes, 10 picks per pocket). The mission state machine in
the [system design](../design/software/ros2_system_design.md) (§6, D7) is updated to match.
Proposed on 4 Nov after the module leader's advice; **agreed by the team on 5 Nov**: get one
block per trip working first, then add the basket only if time allows and it passes the test.
One block at a time stays as the failsafe.

### Reason
- The module leader (4 Nov) advised strongly against relying on hard-coded arm poses, because
  the arm will likely shift. He said one block at a time is simplest and he wasn't sure a
  basket would work.
- Each block is handled once instead of twice (pick and store, then unload and place), so
  there are fewer chances of a failed grasp.
- The camera can see the grasp and the bin, while the basket behind the arm is out of its view.

### Alternatives Considered
- Collect all three into the basket first (21 Oct): one trip back, so faster, but it depends on
  taught pocket poses staying accurate.
- Putting the RealSense on the arm so it can see the pockets: suggested by the module leader,
  but more complex.

### Risks / Limitations
- Three return trips take longer in the 20-minute run, and the run is scored on success first,
  then time.
- The mission state machine and the drop into the bin must work for every block.

### Owner
Suggested from the charter roles: Lewis (arm), Yishan (mission software)

## 2026-11-04 – If the basket is kept, turn the gripper 90° at the pockets (v04 tray)

### Decision
Only if the basket stays in the design: the gripper turns 90° at the pockets so the jaws close
left and right and the high pocket walls face front and back. The pockets move to about 76 mm
between centres (from 68 mm), on a new v04 tray of about 205 mm; the v03 tall inserts stay the
same, turned 90°. Details are in [3D-printed parts, §3](../design/mechanical/printed_parts.md#3-basket).

### Reason
The v01 pockets are shallow and cubes may bounce out while driving, so the v03 inserts have
high walls. Braking and starting push the cubes forwards and backwards, so the high walls
need to be at the front and back.

### Alternatives Considered
Keeping the current orientation on the v02 tray (68 mm spacing), with the high walls at the
sides instead of the front and back, where braking and starting push the cubes.

### Risks / Limitations
- The open jaws stick out sideways, so the wider spacing makes the tray longer, and every
  pocket must still be within the arm's reach.
- Not designed yet; waits for the v03 drive test (stops, turns, a bump) and the team's decision
  on the basket.

### Owner
Suggested from the charter roles: Lewis/Bowen (basket CAD)

## 2026-11-04 – Integration 1: keep the system design as the target

### Decision
Keep the [system design](../design/software/ros2_system_design.md) as the target, and change it only where the existing code is better. The existing branches are slotted into the design's nodes (see the meeting's node table). From the [4 Nov software integration meeting](../meetings/team_meetings/2026-11-04_integration-meeting.md), decision 1. Agreed.

### Reason
Both code branches worked on their own but could not connect to each other or to the design. One agreed graph, with an owner for every node and a merge order, stops people writing code that can't plug into the rest.

### Alternatives Considered
Rewriting the design around the existing code.

### Risks / Limitations
`navigation_node` and the String topics are retired, so existing code needs reworking (`simple_path`, `wheel_controller` and `lidar_obstacle_detector` stay as test tools).

### Owner
Team 2; Leyla (`aero_bringup`, documentation)

## 2026-11-04 – Integration 2: Bowen's BlockDetection message replaces Detection

### Decision
Use Bowen's `BlockDetection` / `BlockDetectionArray` (published on `/aero/detections`) in place of the design's `Detection`, with a field added to say whether it is a block or a bin. The rest of design §5.3 stays. From the [4 Nov software integration meeting](../meetings/team_meetings/2026-11-04_integration-meeting.md), decision 2. Agreed.

### Reason
Bowen's detector already publishes it and works. The block/bin field is needed because bins are now found by colour and size at the start (decision 10).

### Alternatives Considered
Keeping the design's `Detection` and changing the detector.

### Risks / Limitations
Positions are frame-local and there is no tracker yet; `object_tracker` still needs writing.

### Owner
Bowen

## 2026-11-04 – Integration 3: actions for long tasks, services for quick ones

### Decision
Nodes command each other with ROS 2 actions for long tasks (e.g. `/navigate_to_pose`, `/aero/approach`, `/aero/pick`) and services for quick ones. No String commands. Custom types only in `aero_interfaces`. From the [4 Nov software integration meeting](../meetings/team_meetings/2026-11-04_integration-meeting.md), decision 3. Agreed.

### Reason
Actions give feedback, results and cancelling, which the mission manager needs. The String topics in the first branch had none of these.

### Alternatives Considered
String topics (as in `feature/navigation-task-management`).

### Risks / Limitations
Every node needs reworking to the agreed interfaces before integration.

### Owner
Yishan (`mission_manager`), with all node owners

## 2026-11-04 – Integration 4: all velocity commands through twist_mux (D14)

### Decision
Every driving node publishes on its own `/aero/cmd_vel/*` topic, and only `twist_mux` drives the rover (priorities teleop > approach > nav, with the `/aero/estop` lock on top). From the [4 Nov software integration meeting](../meetings/team_meetings/2026-11-04_integration-meeting.md), decision 4. Agreed; system design D14.

### Reason
The first navigation branch published straight to `/cmd_vel`, skipping `twist_mux` and the e-stop. One path means the e-stop and priorities always apply.

### Alternatives Considered
Each node publishing to `/cmd_vel` directly.

### Risks / Limitations
Which rover topic `twist_mux` publishes to is still open (decision 7, D1).

### Owner
Yishan

## 2026-11-04 – Integration 5: Nav2 for long moves (D15)

### Decision
Use Nav2 for long moves. Yishan's `move_distance` / `rotate_angle` controllers become the `approach_controller` (`/aero/approach`) and the fallback. From the [4 Nov software integration meeting](../meetings/team_meetings/2026-11-04_integration-meeting.md), decision 5. Agreed; system design D15.

### Reason
Nav2 replaces the hard-coded path in `navigation_node` + `simple_path` and works with the live map.

### Alternatives Considered
Our own controllers for all moves.

### Risks / Limitations
Nav2 tuning may run late. Fallback: wrap Yishan's controllers in a server that provides the same `/navigate_to_pose` action.

### Owner
Yishan, with Bowen (approach controller)

## 2026-11-04 – Integration 6: arm control with pymycobot preset poses first (D6)

### Decision
Control the arm with `pymycobot` preset poses first; MoveIt 2 only if collisions become a problem. From the [4 Nov software integration meeting](../meetings/team_meetings/2026-11-04_integration-meeting.md), decision 6. Agreed; system design D6.

### Reason
Simplest way to get the arm moving; there was no ROS code for the arm yet.

### Alternatives Considered
MoveIt 2.

### Risks / Limitations
The module leader (4 Nov, Lab 6) advised against relying on hard-coded poses because the arm will likely shift, so picks are camera-guided (see the one-block-per-trip decision above).

**Update (8 Nov):** replaced by MoveIt 2 (see the 8 Nov entry below).

### Owner
Lewis

## 2026-11-04 – Integration 7: rover drive topic (D1) — open

### Decision
Not decided yet: test whether to drive the rover through `/cmd_vel` or `/heading_controller/cmd_vel`. From the [4 Nov software integration meeting](../meetings/team_meetings/2026-11-04_integration-meeting.md), decision 7. Open: test planned for Lab 6.

### Reason
The choice depends on how the rover firmware behaves (turning, and whether it stops by itself when commands stop).

### Alternatives Considered
`/cmd_vel` or `/heading_controller/cmd_vel`.

### Risks / Limitations
Not recorded in Lab 6; carried over to the next lab.

### Owner
Yishan

## 2026-11-04 – Integration 8: map built live during the run (D2)

### Decision
The robot builds its map with SLAM during the assessed run. A saved map is only for testing. From the [4 Nov software integration meeting](../meetings/team_meetings/2026-11-04_integration-meeting.md), decision 8. Answered by the customers (S8); system design D2.

### Reason
The customers said no saved map is allowed.

### Alternatives Considered
Mapping beforehand and localising.

### Risks / Limitations
SLAM live plus one Nav2 goal still needs testing on the rover.

### Owner
Yishan

## 2026-11-04 – Integration 9: search strategy (D3) — open

### Decision
Not decided yet: frontier exploration, or rough waypoints that are skipped when blocked. From the [4 Nov software integration meeting](../meetings/team_meetings/2026-11-04_integration-meeting.md), decision 9. Open.

### Reason
The layout is unknown and may have corridors (S8, S10).

### Alternatives Considered
Frontier exploration (e.g. `explore_lite`) or skippable waypoints.

### Risks / Limitations
Needs an exploration test in the lab arena. Yishan has since written frontier-based exploration on `feature/navigation-refactor` (Lab 6 log).

### Owner
Yishan

## 2026-11-04 – Integration 10: bins detected by colour and size at the start (D4)

### Decision
At the start, the robot turns on the spot, detects the three bins by colour and size, and saves each bin's position (new FIND_BINS state). From the [4 Nov software integration meeting](../meetings/team_meetings/2026-11-04_integration-meeting.md), decision 10. Agreed; system design D4.

### Reason
The bin layout is not known in advance (S2) and tags are not allowed (Q9).

### Alternatives Considered
Fixed bin positions in config; markers or tags.

### Risks / Limitations
The detector needs the block/bin field (decision 2).

### Owner
Bowen (detection), Yishan (FIND_BINS state)

## 2026-11-04 – Integration 11: ROS 2 Jazzy everywhere (D16)

### Decision
Use ROS 2 Jazzy for all integration and testing. From the [4 Nov software integration meeting](../meetings/team_meetings/2026-11-04_integration-meeting.md), decision 11. Agreed; system design D16.

### Reason
The NUC, arm and rover run Jazzy; Bowen's VM ran ROS 2 Lyrical.

### Alternatives Considered
Mixed distros.

### Risks / Limitations
Perception must be checked to build on Jazzy before the PR into `main`.

### Owner
Bowen (perception build check), all

## 2026-11-04 – Integration 12: arm on the rover plate, optional 120 mm spacer (D13)

> **Superseded on 11 Nov** by [RPLidar low on the rover plate, arm on a raised table above it](#2026-11-11--rplidar-low-on-the-rover-plate-arm-on-a-raised-table-above-it): the arm now sits on a table about 85 mm above the plate.

### Decision
Mount the arm on the rover plate, with an optional 120 mm spacer if surfaces are above about 300 mm. From the [4 Nov software integration meeting](../meetings/team_meetings/2026-11-04_integration-meeting.md), decision 12. Agreed; system design D13.

### Reason
The customers said the surfaces are about rover height (≈200 mm), so the arm on the plate reaches them at its best reach.

### Alternatives Considered
A permanent spacer.

### Risks / Limitations
A reach test at ≈200 mm is still needed.

### Owner
Lewis

## 2026-11-08 – Arm control with MoveIt 2 (D6 changed)

### Decision
Control the myCobot 280 with MoveIt 2 instead of `pymycobot` preset poses. This replaces
Integration 6 (4 Nov). `manipulation_server` gives MoveIt a target from the camera, MoveIt
works out the joint angles (inverse kinematics, `/compute_ik`) and plans the path, and the
arm's controller follows it through `arm_controller/follow_joint_trajectory`. Fixed poses
(home, stow, carry, over-bin, gripper open/closed) are named states in the MoveIt config.
Our own `arm_driver` actions (`MoveJoints`, `MoveToPose`, `SetGripper`) are dropped.
`/aero/pick`, `/aero/place` and `/aero/stow` stay the same, so the mission manager is not
affected. Applied to the [system design](../design/software/ros2_system_design.md) on 8 Nov.

### Reason
- MoveIt is more adaptive: the arm goes to wherever the camera sees the block, instead of
  only to poses saved in advance. The blocks' positions change between runs, and the module
  leader advised against relying on hard-coded poses because the arm will likely shift.
- Lewis already has it working: MoveIt Setup Assistant config (chain `link1` →
  `link6_flange`, planning groups `arm` and `gripper`), and a physical pick-and-place onto a
  printed tray in Lab 6.
- MoveIt also plans collision-free paths and reports when a target is out of reach.

### Alternatives Considered
`pymycobot` preset poses with our own `arm_driver` (Integration 6, 4 Nov).

### Risks / Limitations
- **Update 9 Nov (Lewis):** `arm_controller` runs with MoveIt 2 on his laptop for now (the
  NUC on the robot). On the arm Pi, `pymycobot` moves the motors and the gripper
  (`set_gripper_value()`). Still to confirm how the controller's commands reach `pymycobot`.
- The e-stop must still stop the arm straight away. Lewis tests it, and the named states, in
  simulation on 11 Nov, then on the real arm.
- `move_group` must run on the NUC (the arm Pi is too slow), and the camera → arm
  calibration matters more, because picks now follow the camera's position directly.
- The MoveIt config needs to be in the repo (`aero_moveit_config`) and added to the merge order.

### Owner
Lewis (MoveIt config, arm), Leyla (system design)

## 2026-11-10 – Mission behaviours and requirement wording (CWK3)

### Decision
Agreed by the whole team (Yishan, Lewis, Bowen; Mila to review the updated CONOPS):
1. The robot checks its own systems before the start and shows whether it is ready (new RQ5.8).
2. It looks at a block again from close up to confirm its colour before picking it up.
3. It retries a failed pick-up up to 3 times, then skips the block; it also skips a block it cannot reach (RQ2.3).
4. It shows the result on the monitoring laptop at the end (RQ5.5).
5. Obstacles: moving around them stays a requirement (RQ4.3); avoiding contact becomes a goal (RQ4.3.1, "should").
6. Assumptions A19–A22 and A26 reduced to the underlying assumptions; layout details go in the PDR.

The "(proposed)" labels have been removed from the CONOPS.

### Reason
- Close-up colour check: the depth camera only recognises a block reliably at short range (Yishan).
- Light contact with obstacles is not penalised by the customers (C21), so "avoid touching" as a
  strict requirement would fail on any brush.
- The Week 4 slides say design choices belong in the PDR, not the assumptions.

### Risks / Limitations
- Self-check needs nodes that check the drive, arm and sensors (Yishan).
- Pick-up failure detection still has to be worked out (Yishan).

### Owner
Yishan (software), Leyla (CONOPS), Yishan and Bowen (requirements)

## 2026-11-11 – Collection method stays open in the requirements

### Decision
The requirements and the rest of the CWK3 spreadsheet stay neutral on how blocks are carried, so
they hold whether the robot brings blocks back one at a time or collects all three in onboard
baskets first. The CONOPS keeps one block per trip as the baseline with baskets as the option
(D7, 5 Nov). Which method we use is decided by testing and recorded in the PDR.

### Reason
- Yishan pointed out that requirements written for one method could fail the Semester 2
  traffic-light check if we build the other.
- The customers allow any collection method (session 2, S6), and the Week 4 slides put design
  choices in the PDR, not the requirements.
- With baskets each block is handled four times (platform to basket, basket to bin) instead of
  twice, so neither method is clearly less risky yet.

### Owner
Whole team; Yishan (basket tests), Leyla (CONOPS)

## 2026-11-11 – RPLidar low on the rover plate, arm on a raised table above it

### Decision
Agreed by the team in Lab 7, from a layout the GTA suggested (another team used it):
1. The RPLidar A2M12 sits **low on the rover plate**, on a printed base plate bolted to the
   rover's grid (M5 nuts), centred 40 mm behind the plate's front edge. Scan plane about **246 mm**
   above the floor.
2. The arm sits on a printed **table on 4 pillars** (M6 × 60 steel hex spacers) above the lidar.
   Arm base about **281 mm** above the floor, joint 1 on the rover's front edge (overhanging
   about 78 mm, as before).
3. The **RealSense stays on a 20 × 20 mm mast** at the front right, beside the arm; the mast
   socket is part of the arm table.
4. The rear of the top plate is free for the NUC, the e-stop and the basket (if kept).

CAD: [`hardware/CAD/arm_table/`](../../hardware/CAD/arm_table/README.md) (v02). This replaces
the 4 Nov lidar tower at the rear and Integration 12 (arm on the rover plate). System design
D10 and D13 updated.

### Reason
- **Sees more of the obstacles.** The obstacles are traffic cones and dustbins. A cone gets
  narrower towards the top, so at 400 mm (the tower) a 450 mm cone shows only its tip; at about
  246 mm the scan crosses its wide body.
- **Still clear of the wheels.** The wheel tops are at 115 mm, 140 mm at full rocker travel, so a
  scan at about 246 mm sees ahead and to both sides. (The low front mount of 28 Oct was at
  50–80 mm, through the wheels.)
- **Stiffer and simpler.** The lidar is on the rigid plate instead of a tall tower that could
  wobble and smear the map, and nothing on the rear deck has to fit around a tower.
- **The arm still reaches the platforms.** Reach estimate (`scripts/arm_reach_estimate.py`, gripper
  pointing down) to a block on a 200 mm platform: about 300 mm with the base at about 281 mm,
  against about 314 mm on the plate.
- The blocks and platforms were never seen by the lidar in either layout (too small or below the
  scan); they come from RealSense depth in both.

### Alternatives Considered
- Lidar on a tower at the rear of the upper deck, scan at about 400 mm (4 Nov): sees only the
  tops of cones; the tower can wobble and gets in the way of the deck.
- Lidar low at the front of the body (28 Oct): blocked by the wheels.

### Risks / Limitations
- **The arm can no longer reach the floor**, so a block that falls off a platform can't be picked
  up again.
- **Stiffness:** the arm sits on 4 pillars. Steel M6 spacers set wide apart (170 mm across,
  116 mm front to back) and a 12 mm PETG table; check that the arm doesn't sway when it moves.
- **Blocked angles:** the 4 pillars (about ±69° and ±134° from straight ahead) and the arm when it
  reaches down in front. These go into `laser_filters`; measure them with the lidar in place.
- **The rear deck must not cross the scan plane** (about 246 mm above the floor, 50 mm above the
  plate): anything there sits wholly below or well above it, or the robot is blind behind (it
  drives forwards only, so this is acceptable if needed).
- The lidar sits under the table, so the table comes off to reach it.
- Still to do: the lidar view test in the new position (walls, cones and bins on every side), and
  a check that the arm reaches a block on a 200 mm box from the table.

### Owner
Whole team; Leyla (CAD and docs), Lewis (arm, mechanical), Yishan (scan filter, SLAM)
- **Update 11 Nov (manufacturing):** at the GTA lead's suggestion the table is laser-cut from
  10 mm acrylic on the workshop laser cutter (flatter, faster than a ≈10 h print); the lidar base
  plate stays 3D printed in PETG for its nut pockets and feet. Files in
  [`hardware/CAD/arm_table/`](../../hardware/CAD/arm_table/README.md) (v03).

## 2026-11-11 – Rear of the robot: basket behind the arm table, NUC flat at the rear

### Decision
1. If the basket is kept, its rail runs across the robot about 185 mm behind the arm's joint 1,
   just behind the acrylic table, with the basket top (≈232 mm above the floor) below the lidar
   scan. The gripper turns 90° at the pockets to clear the table's back edge (v04 idea).
2. **The NUC lies flat at the very rear**, overhanging the back of the top plate by about 25 mm (≈15 mm in the first sketch; the basket
   has to start behind the lidar base plate's back edge)
   (option A in [`basket_placement_v03.png`](../design/mechanical/basket_placement_v03.png)); its
   top stays below the scan.
3. **Requirements for everything on the rear:** the **battery hatch** (a rear corner panel) must
   stay reachable, and every structure must come off easily (few screws, no glue, no cable ties
   through the structure).

### Reason
Option A keeps the whole scan clear; the small overhang is still well inside the wheels.

### Risks / Limitations
- **The rear half of the top plate has no threaded nuts** (measured in Lab 7), so the basket
  rail and NUC need their own fixing: to be designed (for example a lift-off rear deck held by a
  few thumb screws to the grid or to the rover's panel screws).
- The basket and NUC sit over the rear panels; they must lift off without tools, or with one
  quick step, to reach the battery.

### Owner
Leyla (layout, CAD), whole team to confirm


## 2026-11-18 – E-stop chain: one safety supervisor, operator panel, starts engaged

### Decision
1. **One node, `safety_supervisor` on the NUC, is the only publisher of `/aero/estop`**
   (`std_msgs/Bool`, True = stop). It combines the operator panel's request, an optional
   physical button (`/aero/estop_button`) and an optional lost-link timeout; any one of them
   stops the robot. `twist_mux` locks on it (priority 255), and the arm and mission manager
   must listen to it.
2. **The robot starts stopped** (`start_engaged: true`) until the operator presses Release.
3. **Lost-link timeout is off by default** (`operator_link_timeout_s: 0`); it can be turned on
   per run.
4. `/aero/estop` is **latched** (reliable + transient local) and repeated at 2 Hz.
5. `safety_supervisor` lives in **`aero_operator`** with the operator panel, not in
   `aero_mission` as first planned.
6. The panel calls **`/aero/mission/start` and `/stop` as `std_srvs/Trigger` services**, as in
   the system design. `mission_manager` currently uses Bool topics: to agree with Yishan.

### Reason
- A single source means the rover, arm and mission can never disagree about whether the robot
  is stopped, and it is the one node that relays the laptop's request across to the arm's
  network.
- Starting stopped means nothing moves after a crash or restart until a person decides it should.
- The timeout is safer but a Wi-Fi drop would end the run, so it stays a choice to make once
  the Wi-Fi in the arena has been tried.
- Latching lets a node that starts late (e.g. the arm controller) get the current state at once;
  the repeat covers lost messages over Wi-Fi.
- Keeping the supervisor out of `aero_mission` let the e-stop be built, tested and merged on its
  own, without waiting for Yishan's unmerged branch.
- Bench test on 18 Nov ([Lab 08](../meetings/lab_sessions/2026-11-18_lab-session-08.md)):
  Release lets commands through `twist_mux`, E-STOP blocks them straight away.

### Alternatives Considered
- Each node listening to the panel directly: no single state, and the request would not reach
  the arm's subnet.
- Lost-link timeout on by default: rejected for now (see above).
- Start/Stop as Bool topics (current `mission_manager`): a service tells the panel whether the
  mission manager received and accepted the command.

### Risks / Limitations
- **Not a safety-rated stop:** it goes over Wi-Fi. The rover and arm power switches stay the
  primary emergency stop (lab safety rules); physical button still open (D11).
- With the timeout off, closing the panel while released leaves the robot released.
- Untested on the real rover (stop time target < 1 s) and on the arm (no arm code in the repo
  yet).
- `twist_mux` 4.x on Jazzy expects `TwistStamped` by default; every `twist_mux` config needs
  `use_stamped: false` or its plain `Twist` inputs are dropped.

### Owner
Leyla (`aero_operator`); Yishan (`twist_mux`, `mission_manager`), Lewis (arm stop) to integrate

## 2026-11-25 – Printed camera mast with a fixed 30° / 15° camera head; NUC stays off the basket deck

### Decision
1. The RealSense stands on a **printed 20 × 20 mm mast** (`camera_mast_v01`) in the mast collar,
   not an aluminium extrusion.
2. The camera sits on a **printed head** (`camera_head_v02`) with a **fixed** seat: **30° down,
   15° in** (towards the grasp zone), 38 mm ahead of the mast. The head pins through one of
   3 holes: camera centre ≈440 / 450 / 460 mm above the floor. Used: the **middle hole (≈450 mm)**.
3. The **basket deck** sits with its top level with the lidar base plate's top; the **NUC sits
   directly on the rover's top plate**, not on the deck.

### Reason
- The mast and head could be designed, printed and fitted the same day, so image capture can
  start now.
- A fixed angle makes the camera TF repeatable: no tilt to read off or knock.
- At ≈450 mm and 30° down, a block on a 200 mm platform within reach is ≈46° below the camera
  and ≈0.33 m away (beyond the ≈0.28 m minimum depth), and the floor ahead stays in view. The
  grasp zone is ≈25° in from the camera; 15° in puts it near the image centre.
- On the deck, the NUC's top would be ≈252 mm above the floor, above the lidar scan (≈246 mm).

### Alternatives Considered
- Aluminium extrusion with an adjustable tilt bracket (detents every 5°): more flexible, but
  slower to make and the angle can slip.
- Camera pointing straight ahead (head v01): the grasp zone sat near the edge of the image.
- NUC on the deck with the basket: crosses the scan plane.

### Risks / Limitations
- The arm can hit the camera when it reaches towards it: mast and camera go into the arm's
  planning scene as collision boxes ([Lab 09](../meetings/lab_sessions/2026-11-25_lab-session-09.md)).
- One 1/4"-20 screw holds the camera; it can twist if loose.
- Changing the angle means reprinting the head (`TILT` / `YAW` in `make_camera_mast.py`).

### Owner
Leyla (design, assembly); Mila (image capture with this camera position)

## 2026-11-26 – Rear deck: one lift-off part for the basket, NUC and e-stop (proposal)

### Decision (proposed by Leyla for the PDR; team to confirm)
1. Everything behind the arm table sits on **one printed rear deck** (`rear_deck_v01`): a 5 mm PETG
   plate lying on the rear of the rover plate, with two tabs that step up onto the lidar base
   plate and clamp to its 2 captive M5 nuts with thumb screws.
2. The deck carries the **basket rail** (moved to 191 mm behind joint 1), a **window that locates
   the NUC** (the NUC still stands on the rover plate, held by a hook-and-loop strap) and the
   **e-stop holder** (`estop_holder_v01`) at its rear-right corner, facing backwards.
3. This changes point 3 of the 25 Nov decision: the deck is **not** level with the base plate's top.

CAD: [`hardware/CAD/rear_deck/`](../../hardware/CAD/rear_deck/README.md). Options and scores:
[mechanical optioneering §6](../design/mechanical/mechanical_optioneering.md).

### Reason
- With the deck level with the base plate, the basket top is ≈245 mm above the floor, 0.8 mm under
  the lidar scan; on the low deck it is ≈237 mm (9 mm clear).
- One part over the battery hatch: strap off, NUC out, 2 thumb screws, deck off. No tools.
- The NUC window locates the NUC without putting it on the deck (which would cross the scan).
- A backward-facing e-stop at the rear keeps its head (≤ Ø40) below the scan; pointing up, its body
  and head would cross it.

### Alternatives Considered
- Flat deck level with the base plate's top (Lab 9 sketch): simplest, but no scan margin.
- Separate mounts on the rover's rear panel screws: those screws hold the battery hatch.
- E-stop on the arm table: above the scan but inside the arm's workspace, and it comes off with the table.

### Risks / Limitations
- The 2 tab flanges need small supports when printed.
- The deck may rock on the rear panel screw heads: check on the robot; thin rubber pads if needed.
- The rail moved 6 mm back: re-teach the pocket poses if the basket is used.
- The e-stop button must be checked against the holder (22 mm hole, head Ø40 or smaller).

### Owner
Leyla (design); Lewis (e-stop wiring); team to confirm

## 2026-11-27 – Rear deck v02: keep the battery hatch clear (proposal; replaces 26 Nov)

### Decision (proposed by Leyla; team to confirm)
1. **Nothing fixed over the battery hatch** (rear-left corner panel): the rear deck becomes
   L-shaped (`rear_deck_v02`), a front strip with both thumb-screw tabs plus a right-hand part
   beside the hatch.
2. The **NUC stands on the deck's right half** (top 239 mm, 7 mm under the scan), in corner lips,
   with a strap in a groove under the deck. It never moves for a battery swap.
3. The **basket rail is cut to 58 mm** (v03) on the deck's right part; the tray overhangs the hatch
   and slides off to the left after pulling its pin (pin hole moved to Y −37; the printed tray is
   reused by drilling one hole).
4. The **e-stop moves to the arm table's rear-right corner**, facing backwards, above the scan,
   held by the rear-right pillar's M6 × 25 and a lip over the table edge (`estop_holder_v02`).
5. **Cable route:** every cable leaves the table by the rear-right pillar (printed pillar and
   table-edge clips, `cable_clips/`) and runs along the deck's right edge to the NUC.

### Reason
- The battery is swapped often; with v01 every swap meant unstrapping and lifting out the NUC
  and taking the deck off. With v02 it is: lift the hatch (basket: pull the pin, slide the tray off first).
- The low deck (5 mm) lets the NUC sit on it and still clear the scan by 7 mm.
- Cables on the pillars use angles the lidar can't see anyway.

### Alternatives Considered
- v01 (26 Nov): one deck over the whole rear: 4 steps for every battery swap.
- E-stop at the rear (blocked by the NUC and the hatch) or beside the basket (no room for its contact block).

### Risks / Limitations
- The hatch edges were measured roughly: check before printing.
- NUC overhangs the back by ≈35 mm; the tray overhangs the left side by ≈38 mm (inside the wheels).
- The e-stop comes off with the table (only to reach the lidar): unplug it at the NUC end.
- Pocket poses change: re-teach them.

### Owner
Leyla (design); Lewis (e-stop wiring); team to confirm


## 2026-11-30 – Lidar mounted turned 180°; arm and lidar cables leave from their backs

### Decision
1. The RPLidar A2M12 is mounted with its cable straight out of the back, so its 0° points to
   the robot's rear: the `laser` frame's yaw in `base_link` is **π** (was "0 or π, verify").
2. The **lidar USB** leaves the back of the lidar, runs low and straight back on the base plate
   (below the scan), then right to the rear-right pillar and on to the NUC.
3. The **arm's Ethernet and 12 V** leave the back of its base, run straight back across the table
   to the back edge, then along the edge in table-edge clips to the rear-right pillar.

### Reason
- How the parts are fitted on the robot (team, 30 Nov). Cables straight out of the back are the
  shortest route to the NUC and keep them out of the arm's working area in front.

### Alternatives Considered
- Lidar turned to put its cable at the side: would put the cable in the scan's path between pillars.

### Risks / Limitations
- `laser_filters` angles in the lidar's raw frame shift by 180° (robot_layout.md §lidar).
- Check once in RViz that an object straight ahead appears ahead of `base_link`.

### Owner
Leyla (design); software team (TF, laser_filters)

## 2026-11-30 – Rear deck v03: keep the battery hatch's corner screw clear (replaces v02's left tab)

### Decision
1. **Hatch measured** from tape photos: 158–310 mm behind the plate's front edge, from 25 mm left
   of the centre line to the left edge (69 mm wide), with a small tab at its front-inner corner
   reaching ≈144 mm and a screw at ≈(−153, +38) mm. The team undoes that screw for every swap.
2. **Rear deck v03:** the front strip and the left-hand thumb-screw tab are gone. The deck lies on
   the rover plate only right of the hatch; one tab clamps to the base plate's right-hand captive
   nut (1 thumb screw), and a 5 mm bar on top of the red base plate runs to a Ø5 peg in the
   left-hand nut's hole, which stops the deck turning.

### Reason
- v02's front strip and left tab sat over the hatch's corner screw, so the deck would have had to
  come off for every battery swap. v03 leaves the screw and the hatch open.

### Alternatives Considered
- Keep both thumb screws and notch the strip round the screw: the left thumb screw's head would
  still sit next to the hatch screw.
- Reprint the red base plate with new nuts further right: the team doesn't want to reprint the
  front parts.

### Risks / Limitations
- From photos (±3 mm). The bar end and peg pad stay ≥4.5 mm from the screw's axis: check a driver
  reaches it with the deck fitted before the final print.
- One thumb screw instead of two: the peg and bar take the turning load; check the deck doesn't
  lift at the left when the NUC strap is tightened.

### Owner
Leyla (design); team to confirm

## 2026-12-02 – RealSense moved from the mast to a clamp on the table's front edge

### Decision
The RealSense D435i moves off the printed mast and camera head (front-right corner, ≈450 mm up,
30° down, 15° in) onto a new printed **front camera clamp v01**: slid onto the middle of the
acrylic table's front edge, centred on the arm, camera level with the plate (centre 274 mm above
the floor, 23 mm ahead of the acrylic), fixed 15° down, facing straight ahead.

### Reason
- Lab 10 test (2 Dec): from the mast, even at its lowest, the camera lost the gap between the
  rover and a block on a platform in front; the table edge and the arm base hide it.
- Held by hand at the middle of the front edge, level with the plate and a little tilted down,
  it saw the block and the gap clearly. Blocks sit on 150–250 mm platforms, close to the
  camera's new height, so a small tilt is enough; the Leo's own camera does the searching.
- The clamp needs no reprint or drilling of fitted parts (acrylic, base plate, collar).

### Alternatives Considered
- Lower the head on the mast: still behind the table edge (tested: same problem).
- Reprint the acrylic table with a camera cut-out: unnecessary; the clamp does the same.
- Camera at the front-right corner: off to the side of the grasp; the team chose centred.

### Risks / Limitations
- The camera sits in front of the arm base: it is a MoveIt collision object, and the arm can't
  reach straight down just in front of the plate (blocks are on platforms, further out).
- Closer to the block (≈0.16 m at the arm's reach): depth must run at 640 × 480 (min ≈0.13 m)
  rather than 1280 × 720 (≈0.27 m).
- Tilt from a hand test: check with the printed clamp on 150, 200 and 250 mm platforms; reprint
  with another `TILT` if needed. `camera_link` TF changes (robot_layout.md).

### Owner
Leyla (design); team tested it (2 Dec); Bowen (vision) for the resolution and TF

## 2026-12-02 – Rear deck v04: the bar becomes a separate part (deck_bar_v01)

### Decision
The bar that runs across the red base plate to the locating peg is split off the rear deck into
its own part, `deck_bar_v01`. It lies on the deck's tab flange under the same thumb screw (now
M5 × 20) and steps down to a foot with the peg. `rear_deck_v04` is v03 without the bar.

### Reason
- The v03 print (2 Dec, PLA) failed at the bar: it sat 13 mm above the bed as a long overhang,
  with the peg hanging under it, and drooped into loose strands. The rest of the deck printed well
  and the NUC sits in its lips.
- Printed upside down, the separate bar has no overhang and needs no supports (≈10 min).

### Alternatives Considered
- Reprint v03 with tree supports under the bar: a whole new deck for one feature, and the bar
  would still be a support-dependent overhang.

### Risks / Limitations
- The printed v03 is kept: cut its bar off flush with the tab flange and file it smooth.
- The thumb screw is now M5 × 20 (bar 5 + flange 5 + plate 13).

### Owner
Leyla

## 2026-12-02 – NUC pocket corrected to the NUC 12 Pro's real size (117 × 112 mm)

### Decision
The rear deck's NUC corner lips are set for Intel's size for the NUC 12 Pro slim (NUC12WSKi7,
"K" chassis): 117 × 112 × 37 mm, with the 117 mm side along the robot and 0.5 mm clearance per
side. The deck's right edge moves 2 mm right (3 mm past the rover plate) to make room.

### Reason
- The printed v03 deck (2 Dec) was drawn for 116 × 111 mm (Lab 4 tape measurement); the NUC sat
  on top of its lips. The team's tape now reads ≈117 × 112, matching Intel's chassis size.

### Alternatives Considered
- Reprint now: not needed; the printed deck fits once the lips' inside faces are filed back
  ≈0.5–1 mm with the NUC turned so its 117 mm side runs along the robot.

### Risks / Limitations
- PLA prints inner sizes slightly small: 0.5 mm per side (was 0.3) in the CAD.

### Owner
Leyla

## 2026-12-02 – Camera screwed solid: clamp v02 + camera cradle v01

### Decision
The RealSense is screwed to a small printed L-shaped cradle with its 2 rear M3 threads (on the
bench), the cradle drops into a pocket in the front clamp (back face, seat and 2 cheeks) and one
1/4"-20 × 3/8" bolt goes up through the clamp seat and the cradle into the camera's tripod thread.

### Reason
- Team (2 Dec): the camera must not pivot. Clamp v01 held it on the tripod bolt alone, with only
  a back stop against twisting one way.
- The rear M3 screws can't be reached with the camera on the clamp (the acrylic edge is right
  behind them), so they go into the cradle at the bench instead.

### Alternatives Considered
- Tape or glue: removable tape is a stopgap; glue would craze the acrylic and stick to the lab's
  camera.
- Moving the camera ≈20 mm further out to leave room for a hex key behind it: more overhang past
  the wheels and further from the arm's reach.

### Risks / Limitations
- The bolt head sits in a counterbore; the clamp's lowest point is 4 mm above the lidar scan
  plane (check the scan for hits on it).

### Owner
Leyla

## 2026-12-02 – Physical e-stop = the rover's own power button; lost-link timeout on (2 s)

### Decision
1. The **rover's built-in power button** is the robot's physical e-stop (lecturer's hint, Lab 10).
   No separate 22 mm e-stop button or printed holder is needed.
2. The NUC, Jetson and arm have their own power (power banks), so the button does not cut them.
   The arm is stopped by the software e-stop: `operator_link_timeout_s` is now **2 s**. Switching
   the rover off also turns off its Wi-Fi, the operator panel goes quiet, and after 2 s the safety
   supervisor engages `/aero/estop`, which the arm controller must obey.

### Reason
- Uses a part that is already on the robot, by design, instead of adding wiring.
- One press stops everything: the wheels at once (no power), the arm within ≈2 s (link loss).
- Changes the 18 Nov choice (timeout off): with the button as the e-stop, link loss must stop the robot.

### Risks / Limitations
- A Wi-Fi drop during a run now also stops the robot (mission paused: Release, then Start).
- Depends on the arm controller stopping on `/aero/estop` (Lewis, not yet tested).
- The arm's own power switch stays the hardware fallback for the arm (it goes limp: stow it low first).

### Owner
Leyla (`aero_operator`); Lewis (arm stop on `/aero/estop`)

## 2026-12-03 – Print check: camera clamp v04, table-edge clip v02, cable ties on the pillars

### Decision
1. **Camera clamp v04** replaces the edge clamp before it is printed: a plate **under** the
   acrylic, held by the **arm's two front M4 screws** (M4 × 20 + washers instead of M4 × 16), with
   the web in front of the edge and the camera pocket in front of that. Nothing sits on top of the
   acrylic. The pocket keeps v03's fixes: channels for the cradle's 2 M3 heads and cheek inner
   faces at 45°. The cradle (v01) is unchanged; its screws are **M3 × 5** (2 mm into the camera's
   3 mm threads). The camera position is unchanged (centred, 274 mm, 15° down).
2. **Table-edge clip v02**: 10.0 mm jaw gap with smaller bumps, so the jaws bend ≈1 % going on.
3. **No printed pillar clip**: cable ties hold the cables to the pillars.
4. The old mast collar is dropped from the design (it holds nothing since the camera moved).

### Reason
- The arm's own screws locate the plate the same way every time, with no grub screw, no new
  holes and nothing on top of the acrylic. (Corrected 3 Dec: v04 was first made because the Lab 7
  note's 155 × 155 mm "arm base" seemed to reach the edge; that is the maker's flat base plate. The
  arm's own housing is 98.5 × 92.6 mm, ≈30 mm behind the edge, so v03 would also have fitted; v04
  is kept for the reasons above.)
- v02's pocket had no room for the M3 heads: with the camera screwed on, the cradle could not
  drop in. Its upper cheek would have printed over air and sagged into the cradle's 0.3 mm gap.
- Only PLA is in stock. Snapping the pillar clip over the steel hex spreads its arms ≈1.5 mm
  (≈9 % strain at the root), which cracks PLA; the v01 edge clip bent up to ≈1 mm on a thick sheet.
- M3 × 6 through the 3 mm cradle would reach the bottom of the camera's 3 mm threads.

### Risks / Limitations
- Fitting or removing the camera clamp means taking out the arm's two front screws (the arm
  stays on its back two). The clamp's lowest point is 4 mm above the lidar scan plane.

### Owner
Leyla

## 2026-12-03 – Payload layout: power banks over the wheels, switch and Jetson on the NUC, arm turned 180°

### Decision
1. **Arm base turned 180°** (team): joint 1 couldn't reach every pose turning clockwise. Its
   Ethernet and 12 V now leave the front of the base; the cables are tied so they don't move.
2. **Basket stays.** **The back view isn't needed** (team): the lidar may be blocked straight behind.
3. **Network switch and Jetson stacked on the NUC** under one hook-and-loop strap: no printed part.
4. **One power bank each side**, on a printed bracket (`bank_bracket_v01`, ≈24 cm³) beside the
   red plate, outside the rover plate's edge, over the wheels, held by two of the red plate's own
   rover screws (M5 × 25) and a strap. Bank top 10 mm below the scan, inside the wheel track.
5. **Banks re-paired** (2 Dec: NUC + switch / Jetson + arm): **right bank: NUC + Jetson + switch**,
   all at the rear right; **left bank: arm**. No power cable crosses the robot.
6. **Table-edge clip v03** (Ø12 loop): 8 clips, ≈20 cable ties, 3 straps.

### Reason
- Behind the pillars only one layer fits below the scan, and after the NUC only ≈75 × 118 mm is
  free, where the basket is; the Jetson, switch and two banks need about four times that.
- The space beside the red plate is empty (the wheels are 71 mm below the plate) and keeps the
  banks low and in the middle of the wheelbase. Stacking on the NUC uses no plastic.
- Run times stay far above the 25 min mission (≈1.2–3 h right, ≈4–8 h left).

### Risks / Limitations
- **Payload ≈4.8 kg against the rover's ≈5 kg** (estimates): weigh the parts as they arrive; the
  left bank (arm only) could be a smaller one if needed.
- The stack (top ≈297 mm) sits behind the basket: add it to MoveIt as a collision object.
- The switch sits between the NUC and the Jetson: check neither runs hot.
- The arm's `link1` TF changes by π (robot layout §3, TF table).

### Owner
Leyla

## 2026-12-03 – One power bank on the arm table; rear deck v05 in one piece

### Decision
Changes points 4–6 of the entry above, the same day:
1. **One power bank** (Option A1), flat on the arm table behind the arm's base, under one strap
   round it and the table, on a non-slip pad (no printed part). The printed bank brackets are
   dropped and deleted. Nothing has been ordered yet: the PDR lists one bank, and the parts are
   ordered next semester.
2. **Power from the one bank:** USB-C 1, 20 V → NUC; USB-C 2, 20 V → Jetson and a **20 → 12 V 5 A
   buck converter → arm** (through a barrel splitter); USB-A, 5 V → switch.
3. **Rear deck v05: one piece.** The deck, riser and the flange across the red plate are one print
   (supports painted under the flange only); M5 × 16 thumb screw + locating peg. Replaces the
   2 Dec deck print and the deck bar, which misprinted and were cut about.
4. **Two 20 mm straps** round the NUC, switch and Jetson, either side of the Jetson's fan, with
   non-slip pads between the layers.
5. **5 table-edge clips** (the arm's 12 V no longer runs along the left edge).

### Reason
- **Weight:** two banks put the payload at ≈4.8 kg against the rover's ≈5 kg. One bank (and no
  brackets) brings it to ≈4.15 kg, ≈0.9 kg of margin (`mech_calcs.py`).
- **Rockers:** the black extrusions beside the body, at about plate height, pivot relative to the
  body. A bank on a bracket there would sit beside a moving part: at best a rub, at worst it limits
  the rocker's travel. On the table the bank is on the body and moves with nothing.
- One bank is enough: ≈35–90 W, ≈1–2.4 h against the 25 min mission; peak ≈130 W, inside 140 W per
  USB-C port and 300 W per bank. The buck converter gives the arm its full 60 W, which the 12 V
  trigger cable (3 A) didn't.
- A one-piece deck is stiffer than a deck plus a bar, and is printed new rather than repaired.

### Risks / Limitations
- The bank is inside the arm's reach behind its base: add it to MoveIt's planning scene.
- If the bank drops every port when a second device is plugged in, plug everything in before
  switching the NUC on.
- The straps press on the Jetson: they must bear on its heatsink, not its connectors, and leave
  the fan open. Check where they land when the Jetson arrives.
- CoM rises (bank top 317 mm above the floor); fine on the flat arena floor.

### Owner
Leyla

## 2026-12-03 – Mounting review: stack carrier off the NUC, bank saddle, under-table camera bracket v05, cable routing Rev B

### Decision (proposed on the review branch; **agreed by the team 14 Dec**)
1. **Switch and Jetson leave the NUC's lid.** Rear deck **v06** (v05 was never printed) has four
   towers beside the NUC; an open **stack carrier v01** sits on them 2 mm above the NUC, with
   corner stops for the switch and standoffs for the Jetson. One strap (S2) over the switch and two
   releasable ties (K1/K2) hold it. **Carrier not released** until the Jetson's mounting holes,
   hole size and underside are measured: NVIDIA does not publish them.
2. **Bank saddle v01**: an open frame with low corner stops, a non-slip pad and strap slots; strap S1
   goes through the slots and round the table, capturing saddle and bank. Printed when the bank
   arrives and its size and ports are checked.
3. **Under-table camera bracket v05** (renamed from "front camera clamp v04"): M4 holes slotted ±2 mm,
   web registered on the acrylic's front edge, low-head 1/4" bolt.
4. **Cable routing CR-01 Rev B**: views projected from the CAD; lidar to a NUC rear port; bank
   leads over the table's back edge and on top of S1; ties at the towers.
5. NUC keeps its corner lips (no new NUC part).

### Reason
- v05 put the switch and Jetson's weight and two straps' tension through the NUC's lid and over the
  Jetson's heatsink; the carrier uses the Jetson's own mounting holes and keeps loads off both.
- v05's rear strap groove left a 2 mm web where the deck overhangs the plate under the NUC; v06 has
  one groove over the supported plate. v05's gusset also overlapped the basket tray by 5 mm
  (found by `scripts/check_assembly.py`).
- The arm holes in the acrylic were re-drilled Ø6 (25 Nov), so the CAD's 58.0 mm screw-to-edge
  distance is not reliable; slots and an edge datum make the camera position independent of it.
- A 1/4" socket head (6.35 mm) would stand 3.5 mm above the lidar scan; a low head keeps 6 mm.
- The NUC's front ports face the basket tray 3.8 mm away.

### Risks / Limitations
- Nominal CAD only: the fit tests in `docs/design/mechanical/assembly_fit_tests.md` decide.
- The arm reaching down into the pockets has only 8–24 mm nominal clearance to the stack, NUC and
  bank (capsule model): MoveIt must plan with them as collision objects.
- Stack top rises to ≈307 mm (placeholder Jetson underside); payload estimate ≈4.55 kg (≈0.45 kg margin).

### Owner
Leyla

## 2026-12-08 – Arm's 12 V converter: Mean Well DDR-60G-12 on a printed bracket in the table's front-right corner

### Decision (proposed 8 Dec; **agreed by the team 14 Dec**)
1. The arm's 20 → 12 V converter is a **Mean Well DDR-60G-12** (RS 175-7796, £38.80 ex VAT):
   9–36 V in, 12 V 5 A out, 92 %, enclosed, with short-circuit, over-load, over-voltage and input
   reverse-polarity protection; 52.5 × 90 × 54.5 mm, 216 g. It replaces the Mean Well RSD-60G-12
   (128 × 60 × 25 mm, 290 g) put in the BoM earlier on 8 Dec.
2. It stands upright, terminals forwards, on a 52 mm piece of steel DIN rail (cut from RS 225-8317)
   in a printed **converter bracket v01** in the arm table's **front-right corner**. The bracket's
   2 mm tab goes under the front-right pillar's existing M6 × 20 (still 6.4 mm in the thread), so
   there are no new holes in the acrylic and no new screw.
3. The 20 V split (2 × WAGO 221-413) stays on the table's right strip. P2b runs inboard of pillar 2
   to the converter; P4 crosses the table's front to the arm's socket (cable sheets CR-01 Rev C).

### Reason
- `scripts/check_assembly.py` found no place on the arm table for the RSD-60G-12 with more than
  ≈2 mm to spare: flat, it is longer than the gap between the bank saddle and the table's front edge
  and runs into pillar 2; on its side beside the arm's base it leaves ≈2 mm each side once held;
  on top of the bank it must come off for every charge and the arm passes 10 mm from it on the way
  to the basket; under the table it is blocked by the lidar, the rear deck's flange and the battery
  hatch screw's finger space; the rear stack is full.
- The DDR-60G-12 has the same input, output and protections, and in the front-right corner it is
  9.2 mm from the arm's base, 5 mm from clip C2 and ≥33 mm from the arm in the forward picks
  (nominal capsule check). It is also 74 g lighter and £9.68 cheaper.

### Risks / Limitations
- Payload estimate now ≈4.75 kg, only ≈0.25 kg under the rover's ≈5 kg: weigh parts as they arrive.
- Check on the real unit where its DIN clip sits (bracket assumes mid-height) and which terminals
  are input and output.
- The converter's top is 376 mm above the floor, in the arm's workspace: a MoveIt collision object.

### Owner
Leyla

## 2026-12-09 – Stack carrier released: Jetson holes from NVIDIA's carrier-board design files

### Decision
The stack carrier v01 is released for printing. The Jetson Orin Nano developer kit's mounting holes
are taken from NVIDIA's **carrier board reference design files (P3768 A04, 20 Mar 2023)**: four
non-plated **Ø2.75 mm (M2.5)** corner holes on a **92 × 58 mm** rectangle, 4 mm in from both short
edges and the edge opposite the I/O edge, 17 mm in from the I/O edge. The carrier's bosses move to
that pattern (Ø7, M2.5 heat-set inserts); the Jetson goes on ≈30 mm M2.5 standoffs.

### Reason
- NVIDIA's carrier spec gives the board size only; the layout file has the holes exactly, so no
  measurement is needed for the carrier's geometry.
- The board's underside carries the M.2 Key-M slots (4.2 mm connectors) and the Wi-Fi card, so a
  7 mm underside allowance is used (stack top ≈309 mm, 2 mm higher than the placeholder).

### Risks / Limitations
- The standoff length is still picked at the bench: the board must sit ≥ 2 mm above strap S2.

### Owner
Leyla

## 2026-12-09 – Rover Ethernet through the antenna hole; basket rail cut from the old rail

### Decision
- The rover Pi's Ethernet leaves the electronics box through its unused **Wi-Fi antenna hole** and
  comes up through a **hole drilled in the printed base plate** beside the rear-right pillar (plug
  crimped on after threading). No new electronics box cover.
- The basket rail v03 is made from the **printed v02 rail, cut to 58 mm** (original end kept as the end
  stop), with new holes marked through the rear deck's rail holes and the pin hole drilled through the
  tray, instead of printing a new rail.
- Stack carrier **v02**: the switch stops run down to the bed (Bambu Studio flagged v01's stops as
  floating over the frame windows).

### Reason
- Staff's suggestion (Lab 10); the antenna hole needs no drilling of the rover itself, and the
  base-plate hole keeps the cable short and below the lidar scan.
- Reuses parts already printed; drilling through the deck and tray makes the holes line up with the
  parts they meet, whatever the cut length.

### Risks / Limitations
- The base-plate hole broke into the adjacent M5 counterbore: that bolt is left loose or out. Add the
  hole to the CAD if the plate is reprinted.
- Hand-drilled rail holes may sit ±1 mm off: re-teach the pocket poses.

### Owner
Leyla

## 2026-12-14 – Mechanical design agreed for the PDR

### Decision
The team agreed the mechanical design as issued in the PDR pack: MechanicalDesignOptioneering v03,
CADRenderings v03, TechnicalDrawings v03 (16 sheets) and cable-routing sheets CR-01 Rev C. This
confirms the open mechanical proposals: the 3 Dec mounting review (rear deck v06, stack carrier,
bank saddle, under-table camera bracket v05, cable clips) and the 8 Dec converter (Mean Well
DDR-60G-12 on converter bracket v01). Stack carrier released 9 Dec from NVIDIA's board layout.

### Still open (does not change the design)
- Fit tests in `docs/design/mechanical/assembly_fit_tests.md`, and the parts bought next semester
  (bank, converter): the saddle and the converter bracket are printed once those arrive.

### Owner
Leyla
