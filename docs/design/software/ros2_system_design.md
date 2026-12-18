# ROS 2 System Design (draft)

**PDR baseline, 14 Dec 2026 (resolves Mila's review items SW-01 to SW-15):** this document now
describes one preliminary design baseline. Where an older part of the text disagrees, this block
and the sections it names win. Owners and task numbers are from the PDR Gantt chart
(`2026_12_18_Team2_CWKDesign_GanttChart_v01.pdf`).

| ID | Baseline | Status | Owner (Gantt task) |
|---|---|---|---|
| SW-01 | **Four on-board computers:** rover Pi, NUC, Jetson Orin Nano, myCobot 280 Pi; operator laptop off-board (§2) | Agreed (2 Dec); power, network and BoM cover all four | Leyla / Lewis (3.2, 3.7) |
| SW-02 | `realsense2_camera` and `vision_node` run on the **Jetson** (the RealSense is on the Jetson's USB); only detections cross to the NUC (§2, §3, §4) | Agreed (2 Dec) | Leyla (3.6) |
| SW-03 | The detector is **`aero_vision/vision_node`** (on main). "object_detector" is the role it fills, not a second node | Implemented | Mila / Bowen (4.4) |
| SW-04 | `BlockDetection` on main has **no `kind` field**: colour, shape, bbox, `position_valid`, `position`, `depth_status`. Block/bin classification is **planned** (§5.3) | Implemented (no `kind`); `kind` planned | Mila / Bowen (4.4) |
| SW-05 | `object_tracker` runs on the **NUC** (needs the SLAM map and TF) | Proposed, not written | Mila / Bowen (4.5) |
| SW-06 | Arm bridge between `arm_controller` (NUC) and `pymycobot` (arm Pi, `10.3.14.59`) | **TBC** | Lewis (7.1) |
| SW-07 | `twist_mux` output → **`/heading_controller/cmd_vel`** (Lab 3: `heading_controller` already publishes `/cmd_vel` to the firmware) (§8) | Proposed baseline, [VERIFY] on the rover | Yishan / Leyla (8.3) |
| SW-08 | Stop path: rover power button (drive) + operator panel → `safety_supervisor` → `/aero/estop` → `twist_mux` lock, mission pause, arm stop (§8) | Proposed pathway: bench-tested only; arm stop needs the arm controller to obey `/aero/estop`; stop time not yet measured (target < 1 s) | Leyla / Yishan (8.4, 8.9); arm: Lewis (7.1) |
| SW-09 | RealSense topics keep the launch default **`/camera/camera/...`**; the Leo camera is `/camera/image_raw` on the rover Pi (different topics, easy to confuse) | Implemented (`blocks.launch.py`) | Leyla (3.6); Mila / Bowen (4.4) |
| SW-10 | Lidar per D10 (11 Nov): on the rover plate under the arm table, 40 mm behind the plate's front edge, scan ≈246 mm above the floor, **turned 180°** (cable out of the back) so `base_link→laser` yaw = π (§7). Rear-tower and mast positions are superseded | Agreed; [VERIFY] in RViz | Leyla / Lewis / Tobi (2.2); Yishan / Tobi (5.2) |
| SW-11 | A detection may have **no valid 3D**: consumers use `position` only when `position_valid` is true and check `depth_status` (§4.2, §5.3) | Implemented in `vision_node` | Mila / Bowen (4.4) |
| SW-12 | On main: only `BlockDetection` and `BlockDetectionArray`. Every other custom interface in §5.3 (and `BlockCandidate`) is **proposed** | — | Yishan / Leyla (8.3) |
| SW-13 | Rover camera search: a bearing-only `BlockCandidate` on `/aero/vision/block_candidate` from the rover camera (refactor v3/v4 sheet), feeding the DISCOVER state | Proposed; host to confirm (Jetson suggested, with the rest of vision) | Mila / Bowen (4.3) |
| SW-14 | **One wired robot LAN**, `10.3.14.0/24`, through the switch; the laptop joins the rover Wi-Fi and reaches the NUC through the rover Pi (route + `ROS_STATIC_PEERS`) (§2, §9). NUC-on-Wi-Fi and USB-Ethernet-dongle text is superseded | Agreed (2 Dec); set up and test in the lab | Leyla / Lewis (3.2, 3.7) |
| SW-15 | Refactor sheet **v4** (`team2_ros2_refactor_v4.xlsx`) brings v3 in line with SW-02 to SW-13 | Needs Bowen's review before approval | Bowen / Tobi (10.1) |

**Implementation update, 28 Oct 2026:** the rebuilt `aero_vision/vision_node`
now publishes `aero_interfaces/msg/BlockDetectionArray` on `/aero/detections`.
It implements basic-colour and visible-silhouette detection plus aligned-depth
surface sampling. Colour drives detection without waiting for depth; compatible
aligned depth is selected by capture time when available, otherwise 3D is invalid.
Colour CameraInfo is independently cached with geometry checks. The detector
does not implement bin classification or tracking. The
[implemented interface and launch guide](../../testing/realsense_blocks.md)
is authoritative for the current perception code. The wider graph and message
design below remain proposals for future integration.

**Status:** Draft for team review — not yet agreed. Builds on the
[system architecture draft](system_architecture.md) and the topics we measured in
[Lab Session 03](../../meetings/lab_sessions/2026-10-14_lab-session-03.md).
Items marked **[VERIFY]** must be checked on the real robot; items marked **[TBC]**
depend on the customers' answers to the
[stakeholder questions](../../../coursework/CWK3_design_requirements_analysis/stakeholder_sessions/stakeholder_questions.md).
Record agreed choices in the [decision log](../../decisions/decision_log.md).

**Updated 28 Oct (Lab 5):** the NUC is now wired to the rover by Ethernet (D8). The rover topics found in Lab 5 are in §4.1 and §17. See the
[Lab Session 05 log](../../meetings/lab_sessions/2026-10-28_lab-session-05.md).

**Updated 11 Nov (Lab 7, team decision):** the lidar now sits **low on the rover plate, under a
raised table that carries the arm** (D10, D13). Scan plane ≈246 mm above the floor; the 4 table
pillars and the arm are masked by `laser_filters`. The RealSense is on a printed clamp in the
middle of the table's front edge, 15° down (2 Dec; until then on a mast beside the arm). See the [decision log](../../decisions/decision_log.md) and
[`hardware/CAD/arm_table/`](../../../hardware/CAD/arm_table/README.md).

**Updated 4 Nov (stakeholder answers):** the
[session 2 answers](../../../coursework/CWK3_design_requirements_analysis/stakeholder_sessions/stakeholder_questions.md#session-2-28-oct)
change four things. (1) The robot builds its map **during** the run (S8), so there is no
saved map and no localisation mode. (2) The bin layout is not known in advance but stays
fixed during the run (S2), so the robot finds the bins at the start. (3) Blocks may be on
**raised surfaces** (S7). (4) The arena may have corridors, open space or both (S10), so
the search no longer relies on fixed waypoints. A physical e-stop is preferred (S4): it is the
rover's own power button (decided 2 Dec, §8). The
sections changed are §4, §6, §8, §11–§17. The team confirmed on 4 Nov that **all blocks are on
raised surfaces**, none on the floor (see the [robot layout](../mechanical/robot_layout.md)).

**Updated 8 Nov (D6 changed to MoveIt 2):** the arm is controlled with **MoveIt 2** instead of
`pymycobot` preset poses, building on Lewis's MoveIt setup (kinematic chain `link1` →
`link6_flange`; planning groups `arm` and `gripper`). `manipulation_server` gives MoveIt a
target position from the camera, MoveIt works out the joint angles (inverse kinematics) and
plans the path, and the arm's controller follows it through
`arm_controller/follow_joint_trajectory`. Our own `arm_driver` actions (`MoveJoints`,
`MoveToPose`, `SetGripper`) are dropped. `/aero/pick`, `/aero/place` and `/aero/stow` do not
change, so the mission manager is not affected. Changed: §1, §3, §4, §5, §7, §9.3, §10–§12,
§14. Items marked [VERIFY with Lewis] depend on how Lewis's setup drives the real arm.

**Updated 9 Nov (Lewis's answers):** `arm_controller` runs with ROS 2 Jazzy and MoveIt 2 on
Lewis's laptop for now; on the robot it moves to the NUC with `move_group`. The myCobot 280 Pi
moves the motors with Elephant Robotics' `pymycobot` API, and the gripper opens and closes
through the same API (`set_gripper_value()`). Still to confirm: how `arm_controller`'s
commands reach `pymycobot` on the Pi. Lewis tests the e-stop and the named states in
simulation on Wed 11 Nov, then on the real arm.

**Updated 4 Nov (integration meeting):** the
[integration meeting](../../meetings/team_meetings/2026-11-04_integration-meeting.md) fitted
the existing code into this design. Bowen's `BlockDetection` / `BlockDetectionArray` replace the
design's `Detection` / `DetectionArray` (§5.3), with a block/bin field added. Yishan's
`task_manager` becomes `mission_manager`, Nav2 replaces `navigation_node` and `simple_path`, and
his `move_distance` / `rotate_angle` become the `approach_controller` (§4.3). The String topics
are retired. The rules every package codes to are in §1, owners and the merge order in §4.3.
The sections changed are §1, §4.3, §5.1, §5.3, §10, §16 and §17.

Counts and names of every node, topic, action, service and interface:
[`ros2_system_summary.xlsx`](ros2_system_summary.xlsx). Rendered graph:
[`ros2_graph.png`](ros2_graph.png) (predates the 14 Dec baseline: the Mermaid graph in §3 is current).

This document defines every node, topic, service, action, message and coordinate frame
in the system, so each member can build and test one package on their own and have it
plug into the rest.

## 1. Design principles

1. **Reuse before writing.** Drivers, mapping and path planning come from existing
   packages (LeoOS, `realsense2_camera`, `rplidar_ros`, `slam_toolbox`, Nav2, `twist_mux`).
   We write only perception, manipulation, the fine approach and the mission logic.
2. **One owner per hardware device.** Only one node talks to each device. In particular,
   only the `pymycobot` bridge on the arm Pi opens the arm's serial port, so the Elephant `slider_control`
   example must never run at the same time.
3. **Heavy data stays on the NUC.** Raw images (about 27 MB/s for 640×480 RGB at 30 Hz)
   never cross Wi-Fi. Only small messages go to the rover and the operator laptop.
4. **SI units and REP-103 frames in every message** (metres, radians, x forward). MoveIt
   and the arm's controller work in radians and metres; any conversion to the arm's own units
   happens in the `pymycobot` bridge.
5. **Our topics live under `/aero/...`,** so `ros2 topic list` shows at a glance what is
   ours. The arm uses MoveIt's and the controller's standard names (`/joint_states`,
   `/compute_ik`, `/arm_controller/...`), so the MoveIt config works without remapping.
6. **Every long task is an action** (can report progress, succeed, fail or be cancelled),
   streams are topics, and quick requests are services. No String topics as commands.
7. **Only `twist_mux` drives the rover.** Every driving node publishes on its own
   `/aero/cmd_vel/*` input, never straight to `/cmd_vel` (§8).
8. **Custom message, action and service types live only in `aero_interfaces`.**
9. **Lidar users read `/scan_filtered`**, not `/scan`, so the angles the table pillars and arm block are
   already removed (D10).
10. **No hard-coded paths.** Config files are found with `get_package_share_directory`, so the
    code runs wherever the repo is cloned.
11. **ROS 2 Jazzy everywhere.** Integration testing is done on Jazzy, the version on the NUC,
    the rover and the arm.

## 2. Computers and what runs where

| Computer | Network | Runs |
|---|---|---|
| **Leo Rover Pi** (LeoOS 2.5.0, Jazzy) | Wi-Fi AP `LeoRover-GROUP2`, `10.0.0.1`; robot LAN `eth0` `10.3.14.1` | LeoOS nodes only (we only add its robot LAN address) |
| **Intel NUC** (Ubuntu 24.04, Jazzy) | Robot LAN `10.3.14.60` (built-in port, through the switch) | Lidar driver, TF mounts, SLAM, Nav2, `twist_mux`, object tracker, manipulation logic, MoveIt 2 (`move_group`), approach controller, mission manager, safety supervisor, run logger, time server |
| **Jetson Orin Nano** (JetPack 7.2 = Ubuntu 24.04, Jazzy) | Robot LAN `10.3.14.61` | `realsense2_camera` (RealSense on its USB) and `vision_node` (team decision, 2 Dec); proposed: the rover-camera candidate detector (SW-13) |
| **myCobot 280 Pi** (Ubuntu 24.04, Jazzy, `pymycobot` installed) | Robot LAN `10.3.14.59` | `pymycobot` bridge only: moves the motors and the gripper (`set_gripper_value()`), reads joint angles. How `arm_controller` reaches it: **TBC** (Lewis, 7.1) |
| **Operator laptop** (Ubuntu 24.04, Jazzy) | Rover Wi-Fi | Operator panel (start, e-stop, status), RViz2, teleop for testing |

All machines: `ROS_DOMAIN_ID=2`, `RMW_IMPLEMENTATION=rmw_fastrtps_cpp`, plain
`colcon build` (see the [README conventions](../../../README.md#ros-2-development-conventions)).

**One wired robot LAN (2 Dec, SW-14).** The rover Pi, NUC, Jetson and arm Pi are all on
`10.3.14.0/24` through the switch. The **rover Pi** is the only machine on both networks: it
keeps its Wi-Fi access point (`10.0.0.1`) and forwards between the two. The operator laptop
joins the rover Wi-Fi, adds a route to `10.3.14.0/24` through `10.0.0.1`, and finds the NUC's
nodes with `ROS_STATIC_PEERS` (and the NUC the laptop's). The laptop talks only to the NUC
(operator panel ↔ safety supervisor and mission manager); nothing on the laptop talks to the arm
directly. See [§9](#9-networking-and-time) and [`hardware/networking/`](../../../hardware/networking/README.md).

## 3. ROS 2 graph

Rectangles are nodes, grouped by computer. Arrows are topics unless labelled
*action* or *service*. Dashed arrows are optional or debug-only. No arrow joins the
laptop to the arm Pi: they are on different subnets, so everything between them goes
through a NUC node.

Colours show the work: **orange** nodes are ours to write, **blue** are existing
packages we only configure (launch files and parameters), **grey** already run on the
rover and need no work. Nodes marked *proposed* are not on main yet (SW-12, SW-13).

```mermaid
flowchart LR
  subgraph LAP["Operator laptop"]
    OP["operator_panel"]
    RVIZ["rviz2"]
    TELE["teleop (testing)"]
  end

  subgraph JET["Jetson Orin Nano"]
    RS["realsense2_camera"]
    DET["vision_node<br/>(object_detector role)"]
    CAND["rover-camera candidate<br/>(proposed, SW-13)"]
  end

  subgraph NUC["Intel NUC"]
    LID["rplidar_node"]
    FILT["laser_filters<br/>(mask pillar and arm angles)"]
    TFS["static TF publishers<br/>(sensor and arm mounts)"]
    SLAM["slam_toolbox"]
    NAV["Nav2<br/>(bt_navigator, planner,<br/>controller, behaviors)"]
    MUX["twist_mux"]
    TRK["object_tracker<br/>(proposed)"]
    APR["approach_controller"]
    MAN["manipulation_server"]
    MG["MoveIt 2<br/>(move_group)"]
    ACTL["arm_controller<br/>(ros2_control)"]
    MIS["mission_manager"]
    SAFE["safety_supervisor"]
    LOG["run logger<br/>(ros2 bag record)"]
  end

  subgraph ROVER["Leo Rover Pi (LeoOS)"]
    HC["heading_controller"]
    FW["firmware bridge"]
    ODF["odom_filter / imu_filter"]
    LCAM["rover camera"]
  end

  subgraph ARM["myCobot 280 Pi"]
    ARMD["pymycobot bridge<br/>(motors, set_gripper_value)"]
  end

  RS -- "color/image_raw<br/>aligned_depth_to_color/image_raw<br/>color/camera_info" --> DET
  LCAM -. "/camera/image_raw (compressed)" .-> CAND
  CAND -. "/aero/vision/block_candidate" .-> MIS
  DET -- "/aero/detections" --> TRK
  DET -- "/aero/detections" --> APR
  DET -. "/aero/vision/debug_image" .-> RVIZ
  TRK -- "/aero/objects" --> MIS
  TRK -. "/aero/objects/markers" .-> RVIZ

  LID -- "/scan" --> FILT
  FILT -- "/scan_filtered" --> SLAM
  FILT -- "/scan_filtered" --> NAV
  SLAM -- "/map + TF map→odom" --> NAV
  ODF -- "/merged_odom + TF odom→base_footprint" --> NAV

  MIS == "action /navigate_to_pose, /spin" ==> NAV
  MIS == "action /aero/approach" ==> APR
  MIS == "action /aero/pick, /aero/place<br/>service /aero/stow" ==> MAN
  MAN == "service /compute_ik, planning" ==> MG
  MG == "action /arm_controller/follow_joint_trajectory<br/>gripper command" ==> ACTL
  ACTL -- "joint commands [VERIFY with Lewis]" --> ARMD
  ARMD -- "joint angles" --> ACTL
  ACTL -- "/joint_states" --> MG
  ACTL -- "/joint_states" --> MAN

  NAV -- "/aero/cmd_vel/nav" --> MUX
  APR -- "/aero/cmd_vel/approach" --> MUX
  TELE -. "/aero/cmd_vel/teleop" .-> MUX
  MUX -- "/heading_controller/cmd_vel [VERIFY]" --> HC
  HC -- "/cmd_vel" --> FW

  OP == "service /aero/mission/start, /stop" ==> MIS
  OP -- "/aero/estop_request" --> SAFE
  SAFE -- "/aero/estop" --> MUX
  SAFE -- "/aero/estop" --> ACTL
  SAFE -- "/aero/estop" --> MIS
  MIS -- "/aero/mission/state" --> OP
  FW -- "/firmware/battery_averaged" --> MIS
  MIS -- "/aero/mission/state" --> LOG

  subgraph KEY["Key"]
    K1["We write this"]
    K2["Existing package:<br/>we configure it"]
    K3["Already on the robot:<br/>no work"]
  end

  classDef ours fill:#ffd8a8,stroke:#c2410c,stroke-width:2px,color:#111
  classDef config fill:#d0e2ff,stroke:#1d4ed8,color:#111
  classDef existing fill:#e5e7eb,stroke:#6b7280,color:#111
  class OP,DET,TRK,CAND,APR,MAN,MIS,SAFE,ARMD,K1 ours
  class RVIZ,TELE,RS,LID,FILT,TFS,SLAM,NAV,MUX,LOG,K2 config
  class HC,FW,ODF,LCAM,K3 existing
```

## 4. Node catalogue

### 4.1 Existing nodes (configure, don't write)

| Node | Package | Computer | Subscribes | Publishes / provides | Our configuration |
|---|---|---|---|---|---|
| LeoOS nodes (`firmware`, `heading_controller`, `odom_filter`, `imu_filter`, …) | LeoOS | Rover | `/heading_controller/cmd_vel`, `/cmd_vel` | `/merged_odom`, `/imu/data`, `/firmware/battery_averaged`, `/tf` (`odom→base_footprint` [VERIFY]), `/tf_static` and `/robot_description` (rover URDF, seen in Lab 5) | None. **Never use** the per-wheel topics `/firmware/wheel_*/cmd_velocity` and `cmd_pwm_duty` (seen in Lab 5): only `twist_mux` drives the rover. The rover camera (`/camera/image_raw`, …) only sends images to subscribers, so it costs no bandwidth unless viewed; disable it only to save the rover Pi's CPU. `rosbridge` (`/client_count`, `/connected_clients`) serves the Leo web UI, which can also drive the rover: keep it closed during runs |
| `realsense2_camera` | `realsense2_camera` | Jetson | — | `/camera/camera/color/image_raw`, `/camera/camera/color/camera_info`, `/camera/camera/aligned_depth_to_color/image_raw`, TF `camera_link→…_optical_frame` | `align_depth.enable:=true` (so a colour pixel maps straight to a depth value); point cloud off unless Nav2 needs it; 640×480 at 15 Hz is enough |
| `rplidar_node` | `rplidar_ros` | NUC | — | `/scan` (`sensor_msgs/LaserScan`, frame `laser`) | RPLidar A2M12 launch, serial port, `frame_id: laser`. Mounted upright on a printed base plate on the rover plate, under the arm table, centred 40 mm behind the plate front edge; scan plane ≈246 mm above the floor (D10); mounted turned 180° (cable out of the back), so the yaw in `mounts.yaml` is π (§7) [VERIFY in RViz] |
| `scan_filter` | `laser_filters` | NUC | `/scan` | `/scan_filtered` | Angular-bounds filter removing the angles the 4 arm-table pillars (≈±69° and ±134°) and the arm block (measured with the lidar in place, arm in its carry pose), plus a minimum-range filter for hits on the robot itself |
| `static_transform_publisher` ×3 | `tf2_ros` | NUC | — | `base_link→laser`, `base_link→camera_link`, `base_link→link1` (arm base) | Values in `aero_bringup/config/mounts.yaml`, measured once sensors are mounted |
| `slam_toolbox` | `slam_toolbox` | NUC | `/scan_filtered`, TF | `/map`, TF `map→odom` | **Mapping mode for the whole run**: the robot must build its own map during the assessed run (S8), so there is no saved map and no localisation mode. The map starts at the robot's start pose. `base_frame: base_footprint` |
| Nav2 | `nav2_bringup` | NUC | `/scan_filtered`, `/map`, TF, `/merged_odom` | Actions `/navigate_to_pose`, `/spin`, `/backup`; velocity on `/aero/cmd_vel/nav` | Differential-drive controller (e.g. Regulated Pure Pursuit), `robot_base_frame: base_footprint`, low max speed (≈0.2 m/s), costmaps from `/scan_filtered` plus RealSense depth (the lidar scans at ≈400 mm, so bins and raised surfaces, S7, come from depth). Bins at the start go in as a keep-out zone; forwards-only driving and some footprint padding. `allow_unknown: true` in the planner, because the map is still being built (S8). Footprint = the real outline with arm and basket, so it fits narrow corridors (S10). Output remapped from `cmd_vel` to `/aero/cmd_vel/nav` |
| `twist_mux` | `twist_mux` | NUC | `/aero/cmd_vel/{teleop,approach,nav}`, lock `/aero/estop` | One rover command topic [VERIFY, see §8] | Priorities: teleop 100 > approach 50 > nav 10; each input times out after 0.5 s; `/aero/estop` lock at priority 255 |
| MoveIt 2 `move_group` | `moveit_ros_move_group` + `aero_moveit_config` | NUC (Lewis's laptop while developing) | `/joint_states`, TF | Trajectories to `/arm_controller/follow_joint_trajectory`; gripper command | Service `/compute_ik`; planning. Kinematic chain `link1` → `link6_flange`; planning groups `arm` (named state `home` = all joints 0; add `stow`, `carry`, `over_bin`) and `gripper` (`open`, `closed`). The NUC runs it because the arm Pi is too slow |
| `arm_controller` (+ gripper controller) | `ros2_control`, config in `aero_moveit_config` | NUC (Lewis's laptop while developing) | `/aero/estop` | `/joint_states` | Action `/arm_controller/follow_joint_trajectory`; gripper command | Sends joint commands to the `pymycobot` bridge on the Pi. Must stop the arm (cancel the trajectory) as soon as `/aero/estop` is true; Lewis tests this on 11 Nov |
| `pymycobot` bridge | [VERIFY with Lewis] | Arm Pi | joint and gripper commands [VERIFY with Lewis] | joint angles | — | Elephant Robotics' `pymycobot` API: moves the motors, opens and closes the gripper with `set_gripper_value()`. The only thing that opens the arm's serial port |
| `rviz2` | `rviz2` | Laptop | Map, scan, TF, markers, debug image | — | Saved config `aero_bringup/rviz/aero.rviz` |
| run logger | `ros2 bag record` | NUC | `/aero/*`, `/joint_states`, `/tf`, `/tf_static`, `/scan`, `/map`, `/rosout` | `.mcap` file per run | No raw images (too large; record them only for perception tests) |

### 4.2 Team 2 nodes (to write)

| Node | Package | Computer | Subscribes | Publishes | Provides | Uses |
|---|---|---|---|---|---|---|
| `vision_node` (object_detector role) | `aero_vision` | Jetson | colour image, aligned depth, colour `camera_info` (time-synchronised) | `/aero/detections`, `/aero/vision/debug_image` | — | — |
| rover-camera candidate (proposed, SW-13) | `aero_vision` | Jetson (to confirm, 4.3) | `/camera/image_raw/compressed` (rover Pi) | `/aero/vision/block_candidate` (`BlockCandidate`, bearing only) | — | — |
| `object_tracker` (proposed; Mila / Bowen, 4.5) | `aero_vision` | NUC | `/aero/detections`, TF | `/aero/objects`, `/aero/objects/markers` | — | TF (`camera→map`) |
| `approach_controller` | `aero_navigation` | NUC | `/aero/detections`, TF | `/aero/cmd_vel/approach` | action `/aero/approach` | — |
| `manipulation_server` | `aero_manipulation` | NUC | `/joint_states`, TF | — | actions `/aero/pick`, `/aero/place`; service `/aero/stow` | MoveIt 2 (`/compute_ik`, planning, named states) |
| `mission_manager` | `aero_mission` | NUC | `/aero/objects`, `/aero/estop`, `/firmware/battery_averaged`, TF | `/aero/mission/state` | services `/aero/mission/start`, `/aero/mission/stop` | actions `/navigate_to_pose`, `/spin`, `/aero/approach`, `/aero/pick`, `/aero/place`; service `/aero/stow` |
| `safety_supervisor` | `aero_operator` | NUC | `/aero/estop_request` | `/aero/estop` | — | — |
| `operator_panel` | `aero_operator` | Laptop | `/aero/mission/state` | `/aero/estop_request` | — | services `/aero/mission/start`, `/aero/mission/stop` |

What each node does:

- **`vision_node`** (the object_detector role; on main) — converts each RGB frame to HSV, thresholds each colour
  (ranges in `config/colours.yaml`), keeps blobs within a size range, reads the median
  aligned-depth value inside each blob and deprojects the blob centre with the camera
  intrinsics into a 3D point in `camera_color_optical_frame`. Labels each detection as an
  object or a bin by its size (bins are 205 mm cubes, blocks 20–30 mm). This is needed
  because the bin layout is not known in advance (S2). Rejects blobs whose size or
  silhouette doesn't match a block, since our colours may still appear on obstacles (S1).
  *Implemented:* `vision_node` publishes `BlockDetectionArray` with colour, shape and, when depth
  allows, a 3D surface point. It has **no `kind` field yet**: block/bin classification by size is
  planned (SW-04). **A detection may have no valid 3D** (SW-11): every consumer uses `position`
  only when `position_valid` is true, and reads `depth_status` for the reason. Publishes an annotated debug image for
  tuning. Stateless, so it can be developed entirely against the Lab 3 bag file.
- **`object_tracker`** — the robot's memory of the world. Transforms each detection into
  `map` (using the image time stamp), matches it to a known object within about 0.15 m,
  smooths its position and gives each object a stable ID. Only reports an object after it
  has been seen several times (`times_seen`), to filter one-off false colour matches.
  Ignores detections inside the
  bin areas and inside the gripper (an object being carried), so delivered or carried
  objects don't reappear as new targets. Knows geometry only — task status lives in the
  mission manager.
- **`approach_controller`** — Nav2 stops within roughly 0.1–0.2 m of a goal, but the arm only
  reaches about 0.28 m from its own base, so the last part is done with the camera.
  Turns to face the chosen object, then creeps forward (≤ 0.1 m/s) using live detections
  until the object is inside the grasp zone (defined in `base_footprint`), or fails on
  timeout or when the object is lost. Stops if `/scan_filtered` shows an obstacle closer
  than a set distance, because blocks have no guaranteed clear space around them (S3).
- **`manipulation_server`** — turns "pick object X at this point" into arm moves through
  MoveIt 2: transform the point into the arm base frame (`link1`), check it is reachable
  **including its height** (blocks may be on raised surfaces, S7, so the target `z` is not
  always floor level; `/compute_ik` failing means out of reach), open the gripper, move above
  it, descend, close, lift, check the gripper actually holds something (gripper position not
  fully closed), then move to the carry pose. `Place` moves to the over-bin pose, opens and
  returns to the stow pose. Fixed poses (`home`, `stow`, `carry`, `over_bin`, gripper `open`
  / `closed`) are named states in the MoveIt config (SRDF), not hard-coded joint angles in
  our code.
- **MoveIt 2 and the arm's controller** (replace our own `arm_driver`, D6 changed 8 Nov) —
  MoveIt works out the joint angles and plans the path; the arm's controller follows it
  through `arm_controller/follow_joint_trajectory` and publishes joint states. On the arm Pi,
  `pymycobot` moves the motors and the gripper (`set_gripper_value()`); it is the only thing
  that opens the serial port. The arm must stop immediately when `/aero/estop` is true: not yet
  implemented or verified on the real arm (SW-08; Lewis, 7.1; validation Leyla / Yishan, 8.4).
- **`mission_manager`** — the state machine in §6. Decides what happens next, calls the
  other actions, retries or skips failed objects, and reports progress.
- **`safety_supervisor`** — the single source of the e-stop. Takes requests from the
  operator panel and publishes one latched `/aero/estop` on the NUC, which reaches
  `twist_mux`, the mission manager and the arm driver. This is also what gets the e-stop
  across from the laptop's network to the arm's. A lost operator link (no request message
  for 2 s) counts as an e-stop: on since 2 Dec, because the physical e-stop is the rover's
  power button (§8) and switching the rover off drops its Wi-Fi.
- **`operator_panel`** — extends our Task 4 GUI controller: a **Start** button, a large
  **E-STOP** button, and a status line showing the mission state and delivered count.

### 4.3 Existing code, owners and merge order (agreed 4 Nov)

The design stays the target. Existing code is slotted in where it fits, and the design changes
only where the code is better.

| Node in the design | Package | Built from | Owner |
|---|---|---|---|
| `vision_node` (object_detector role) | `aero_vision` | Bowen's `vision_node`, as it is (on main) | Mila / Bowen (4.4) |
| `object_tracker` | `aero_vision` | New | Mila / Bowen (4.5) |
| `mission_manager` | `aero_mission` | Yishan's `task_manager`, with its String topics swapped for action clients | Yishan |
| Nav2 | config in `aero_bringup` | Replaces `navigation_node` and `simple_path` | Yishan, with Tobi |
| `approach_controller` | `aero_navigation` | Yishan's `move_distance` / `rotate_angle`, steered by detections | Yishan, with Bowen |
| `twist_mux` | config in `aero_bringup` | Existing package | TBC |
| `manipulation_server`, MoveIt 2 config | `aero_manipulation`, `aero_moveit_config` | New; MoveIt config from Lewis's Setup Assistant work (D6 changed 8 Nov) | Lewis |
| `safety_supervisor`, `operator_panel` | `aero_mission`, `aero_operator` | New; the panel extends the Task 4 GUI | TBC |
| `aero_bringup` | launch + config | SLAM and Nav2 parameters, `twist_mux.yaml`, `mounts.yaml`, RViz | Leyla |

**Retired:** `navigation_node` and the String topics `/aero/detected_color`,
`/aero/task_command` and `/aero/navigation/*`.
**Kept as test tools only:** `simple_path`, `wheel_controller` and `lidar_obstacle_detector`.
**Fallback** if Nav2 tuning runs late: wrap Yishan's controllers in a server that provides
the same `/navigate_to_pose` action, so the mission manager does not change.

**Merge order into `main`:** Bowen's branch (`feature/realsense-block-recognition`) → the
`aero_interfaces` PR → Yishan's branch (`feature/navigation-task-management`, rebased) →
`aero_bringup` → arm driver, then `manipulation_server`.

**Fixes needed before merging:**
- Yishan, with Tobi: drive through `/aero/cmd_vel/*` and `twist_mux`; SLAM and the obstacle detector on
  `/scan_filtered`; SLAM `base_frame: base_footprint`; SLAM config moved into `aero_bringup`
  (it hard-codes `~/team2-aero62520/config/...` today); `lidar_obstacle_detector` assumes a
  backward-facing lidar (`angle - π`): the lidar is now upright at the rear, facing forward
  (D10, 4 Nov), so remove the offset or set it from TF.
- Bowen: check the perception code builds on Jazzy (his VM runs a different distro); filter
  blob size in metres (20 mm cubes drop out beyond about 0.3 m today); fill the new block/bin
  field; then write `object_tracker`.

## 5. Interfaces

### 5.1 Topics

| Topic | Type | Publisher → subscribers | Rate | QoS |
|---|---|---|---|---|
| `/camera/camera/color/image_raw` | `sensor_msgs/Image` | realsense → detector | 15 Hz | sensor data |
| `/camera/camera/aligned_depth_to_color/image_raw` | `sensor_msgs/Image` | realsense → detector | 15 Hz | sensor data |
| `/camera/camera/color/camera_info` | `sensor_msgs/CameraInfo` | realsense → detector | 15 Hz | sensor data |
| `/scan` | `sensor_msgs/LaserScan` | rplidar → scan_filter | 5–10 Hz | sensor data |
| `/scan_filtered` | `sensor_msgs/LaserScan` | scan_filter → slam_toolbox, Nav2 | 5–10 Hz | sensor data |
| `/map` | `nav_msgs/OccupancyGrid` | slam_toolbox → Nav2, RViz | on change | reliable, transient local |
| `/merged_odom` | `nav_msgs/Odometry` | rover → Nav2 | ≈20 Hz [VERIFY] | default |
| `/aero/detections` | `aero_interfaces/BlockDetectionArray` | detector → tracker, approach | ≤15 Hz | sensor data |
| `/aero/vision/debug_image` | `sensor_msgs/Image` (view compressed) | detector → laptop | 2 Hz | best effort |
| `/aero/objects` | `aero_interfaces/TrackedObjectArray` | tracker → mission | 2 Hz | reliable, transient local |
| `/aero/objects/markers` | `visualization_msgs/MarkerArray` | tracker → RViz | 2 Hz | default |
| `/aero/cmd_vel/nav` | `geometry_msgs/Twist` | Nav2 → twist_mux | ≈20 Hz | default |
| `/aero/cmd_vel/approach` | `geometry_msgs/Twist` | approach → twist_mux | 10 Hz | default |
| `/aero/cmd_vel/teleop` | `geometry_msgs/Twist` | teleop → twist_mux | 10 Hz | default |
| `/aero/estop_request` | `std_msgs/Bool` | operator panel → safety supervisor | on change + 2 Hz repeat | reliable, transient local |
| `/aero/estop` | `std_msgs/Bool` | safety supervisor → twist_mux, arm driver, mission | on change + 2 Hz repeat | reliable, transient local |
| `/aero/mission/state` | `aero_interfaces/MissionState` | mission → panel, logger | on change + 1 Hz | reliable, transient local |
| `/joint_states` | `sensor_msgs/JointState` | `arm_controller` → MoveIt, manipulation, `robot_state_publisher` (so the arm appears in `/tf` and RViz) | ≈10 Hz [VERIFY] | default |
| `/firmware/battery_averaged` | `std_msgs/Float32` [VERIFY type] | rover → mission | ≈1 Hz | default |

### 5.2 Actions and services

| Name | Type | Server | Client | Purpose |
|---|---|---|---|---|
| `/navigate_to_pose` | `nav2_msgs/action/NavigateToPose` | Nav2 | mission | Drive to a pose on the map |
| `/spin` | `nav2_msgs/action/Spin` | Nav2 | mission | Turn on the spot to look around while searching |
| `/aero/approach` | `aero_interfaces/action/Approach` | approach_controller | mission | Final camera-guided approach to an object |
| `/aero/pick` | `aero_interfaces/action/Pick` | manipulation_server | mission | Pick one object |
| `/aero/place` | `aero_interfaces/action/Place` | manipulation_server | mission | Drop the held object into the bin |
| `/aero/stow` | `std_srvs/srv/Trigger` | manipulation_server | mission | Fold the arm into its driving pose (start of run, after errors) |
| `/compute_ik` | `moveit_msgs/srv/GetPositionIK` | MoveIt `move_group` | manipulation | Joint angles for a gripper pose (fails if out of reach) |
| `/arm_controller/follow_joint_trajectory` | `control_msgs/action/FollowJointTrajectory` | `arm_controller` | MoveIt | Move the arm along a planned trajectory |
| gripper command | [VERIFY with Lewis] | gripper controller → `pymycobot` `set_gripper_value()` on the Pi | MoveIt / manipulation | Open or close the gripper (`gripper` planning group) |
| `/aero/mission/start` | `std_srvs/srv/Trigger` | mission | operator panel | Single start command |
| `/aero/mission/stop` | `std_srvs/srv/Trigger` | mission | operator panel | End the mission early and stop |

### 5.3 Custom interfaces (`aero_interfaces`, `ament_cmake`)

Agree these first: once they are fixed, every package can be developed separately.

**Implemented on main (SW-12):** `BlockDetection` and `BlockDetectionArray` only, exactly as
below. Everything after them in this block is **proposed**: `TrackedObject(Array)`,
`MissionState`, `Approach`, `Pick`, `Place`, and the `BlockCandidate` message in the refactor
sheet. The block/bin `kind` agreed on 4 Nov is **planned, not implemented** (SW-04): it will be
added to `BlockDetection` when the size check is written, and `TrackedObject.kind` waits for it.

```text
# ===== IMPLEMENTED (src/interfaces/aero_interfaces/msg) =====
# msg/BlockDetection.msg — one thing seen in one camera frame
# A frame-local observation: index is NOT a persistent tracking ID.
uint32 index
string colour                     # "green", "orange", "blue" (chosen 21 Oct)
string shape                      # visible 2D silhouette, not a 3D solid classification
int32[4] bbox                     # [x, y, width, height] in colour-image pixels
float64[2] centre_px
uint32 area_px
bool position_valid               # position is meaningful only if true
geometry_msgs/Point position      # visible-surface point, metres, in the array's colour
                                  # optical frame (x right, y down, z forward); not a grasp pose
string depth_status               # ok, insufficient_depth, unstable_depth, depth_unavailable,
                                  # calibration_unavailable, depth_error
float32 depth_valid_fraction
uint32 depth_samples

# msg/BlockDetectionArray.msg
std_msgs/Header header            # original colour-image capture time and colour optical frame
BlockDetection[] detections       # an empty array is a valid observation of no targets

# ===== PROPOSED (not on main) =====
# Planned addition to BlockDetection (SW-04): uint8 KIND_BLOCK=0, KIND_BIN=1; uint8 kind

# msg/TrackedObject.msg — the tracker's memory of one object
uint32 id
uint8 kind                        # planned (SW-04): BlockDetection.KIND_*
string colour
geometry_msgs/Point position      # in the array's header.frame_id ("map")
uint32 times_seen
builtin_interfaces/Time last_seen

# msg/TrackedObjectArray.msg
std_msgs/Header header
TrackedObject[] objects

# msg/MissionState.msg
std_msgs/Header header
string state                      # IDLE, INIT, SEARCH, ..., FINISHED, STOPPED (see §6)
uint32 target_id
string target_colour
uint32 delivered
uint32 failed
float32 elapsed_s
string message                    # human-readable reason, e.g. "grasp missed, retry 1/2"

# action/Approach.action
uint32 object_id
float32 standoff                  # target distance from base_footprint to object, metres
---
bool success
string message
---
float32 distance_remaining

# action/Pick.action
uint32 object_id
string colour
geometry_msgs/PointStamped target # any frame; the server transforms it to link1 (arm base)
---
uint8 ERR_NONE=0
uint8 ERR_OUT_OF_REACH=1
uint8 ERR_GRASP_MISSED=2
uint8 ERR_ARM_FAULT=3
uint8 ERR_ESTOP=4
bool success
uint8 error_code
string message
---
string phase                      # OPEN, PRE_GRASP, DESCEND, CLOSE, LIFT, VERIFY, CARRY

# action/Place.action
string colour
string drop_pose                  # named state in the MoveIt config (SRDF), e.g. "over_bin"
---
bool success
string message
---
string phase

# MoveJoints, MoveToPose and SetGripper were dropped on 8 Nov (D6): MoveIt 2 and the
# arm's controller use standard interfaces instead (§5.2).
```

## 6. Mission state machine

**Strategy (agreed 5 Nov, D7):** one block per trip, as the failsafe. The camera guides the
pick, the robot carries the block in the gripper to its matching bin, places it, then goes
back for the next. The onboard basket (decided 21 Oct) is kept as an option for later: if time
allows and the pocket repeatability test passes, `carry_mode: basket` in `mission.yaml` turns
on the STORE and UNLOAD states below, so all three are collected before one trip back.
`carry_mode: single` is the default.

```mermaid
stateDiagram-v2
  [*] --> IDLE
  IDLE --> INIT: /aero/mission/start
  INIT --> FIND_BINS: self-check passed
  INIT --> STOPPED: self-check failed
  FIND_BINS --> SEARCH: three bins located
  FIND_BINS --> STOPPED: bins not found
  SEARCH --> SELECT_TARGET: undelivered block known
  SEARCH --> FINISHED: search done, or time up
  SELECT_TARGET --> GO_TO_OBJECT
  GO_TO_OBJECT --> APPROACH: navigate_to_pose OK
  GO_TO_OBJECT --> SELECT_TARGET: failed
  APPROACH --> PICK: in grasp zone
  APPROACH --> SELECT_TARGET: failed
  PICK --> SELECT_TARGET: failed (retry, or skip after N tries)
  PICK --> GO_TO_BIN: success (single)
  GO_TO_BIN --> PLACE
  PLACE --> SEARCH: colours still missing
  PLACE --> FINISHED: all three delivered
  FINISHED --> [*]

  PICK --> STORE: success (basket mode)
  STORE --> SELECT_TARGET: colours still missing (basket mode)
  STORE --> RETURN_TO_BINS: all collected, or time to head back (basket mode)
  RETURN_TO_BINS --> UNLOAD
  UNLOAD --> GO_TO_BIN: block still in basket
  PLACE --> UNLOAD: basket mode
```

From **any** state: `/aero/estop` true → **PAUSED** (cancel active goals, wait for the
e-stop to be released and Start pressed again); `/aero/mission/stop` or localisation lost
(TF `map→base_footprint` older than 1 s) → **STOPPED**. When the time left drops below the
time needed to drive back and place (`return_margin_s` in `mission.yaml`): if a block is
being carried, go to **GO_TO_BIN** and place it, then **FINISHED**; in basket mode, go to
**RETURN_TO_BINS** with whatever has been collected.

**Inventory:** the mission keeps a record of each colour: `not_found`, `known`,
`carried` (in the gripper, or in its basket pocket in basket mode), `delivered` or `failed`. It is published in
`/aero/mission/state`, so the operator can see what the robot is carrying.

| State | What happens | Calls |
|---|---|---|
| INIT | Wait for TF `map→base_footprint`, fresh `/scan`, `/aero/detections` and `/joint_states`; battery above threshold; gripper (and basket) empty; arm to stow pose. The map starts here, at the start pose (S8) | `/aero/stow` |
| FIND_BINS | The bins are next to the robot at the start, but their layout is not known in advance (S2). Turn on the spot, detect the three bins by colour and size, and save each bin's position in `map`. They are not moved during the run, so this is done once | `/spin` |
| SEARCH | Explore the arena while it is being mapped: frontier exploration, or rough waypoints that are skipped when Nav2 can't reach them (layout unknown, may have corridors: S8, S10; decision D3). Spin at each stop, and also look at raised surfaces (S7) | `/navigate_to_pose`, `/spin` |
| SELECT_TARGET | Pick the nearest known block whose colour is not yet delivered | — |
| GO_TO_OBJECT | Drive to a pre-grasp pose ≈0.4 m from the object, facing it | `/navigate_to_pose` |
| APPROACH | Camera-guided final approach | `/aero/approach` |
| PICK | Grasp; on failure retry up to `max_pick_attempts` (default 2), then mark the colour failed and move on | `/aero/pick` |
| STORE | *Basket mode only.* Put the block in its colour's basket pocket (re-taught pose per pocket) and mark it carried | `/aero/place` (target: basket pocket) |
| RETURN_TO_BINS | *Basket mode only.* Drive back to the start point, where the bins are | `/navigate_to_pose` |
| UNLOAD | *Basket mode only.* Take the next carried block from its pocket | `/aero/pick` (source: basket pocket) |
| GO_TO_BIN | Carrying the block in the gripper, drive to a drop pose worked out from that bin's position saved in FIND_BINS (bins are 205 mm cubes with a 150 mm opening) | `/navigate_to_pose` |
| PLACE | Drop into the bin, mark the colour delivered, stow the arm | `/aero/place` |
| FINISHED | Publish `state: FINISHED` (the operator's mission-complete indication) | — |

## 7. Coordinate frames (TF)

```text
map                                (slam_toolbox)
└── odom                           (LeoOS odom_filter [VERIFY])
    └── base_footprint             (LeoOS)
        └── base_link              (LeoOS rover URDF)
            ├── laser              (our static TF, mounts.yaml; on the rover plate under the arm table, ≈246 mm up)
            ├── camera_link        (our static TF, mounts.yaml)
            │   └── camera_color_optical_frame   (realsense2_camera)
            └── link1              (arm base; our static TF, mounts.yaml)
                └── … link6_flange (MoveIt / robot_state_publisher, from /joint_states)
```

- Nav2 and `slam_toolbox` use `base_footprint` as the robot frame, matching `/merged_odom`.
- `link1` is the arm's base frame in Lewis's MoveIt config (base link of the kinematic chain).
  Check it sits where the URDF says on the real arm [VERIFY with a ruler test: send a known
  pose through MoveIt, measure].
- Accurate mount values matter most for `base_link→camera_link` and `base_link→link1`:
  a 1 cm error there becomes a 1 cm grasp error.

## 8. Velocity, safety and e-stop

- Exactly one node (`twist_mux`) sends velocity to the rover. Nav2, the approach controller
  and teleop each publish on their own input topic.
- **`twist_mux` output: `/heading_controller/cmd_vel` (proposed baseline, SW-07).** Lab 3
  found `heading_controller` publishing `/cmd_vel` (read by the firmware) and subscribing
  `/heading_controller/cmd_vel`. Publishing to `/cmd_vel` as well would give it two
  publishers that fight. [VERIFY] on the stand (`ros2 topic info -v /cmd_vel`, then drive) before
  the first autonomous trial (Yishan / Leyla, 8.3; also a pre-trial check in the Roles document).
- **Software e-stop (proposed pathway, SW-08):** the operator panel sends `/aero/estop_request`;
  the safety supervisor on the NUC publishes `/aero/estop`, which locks `twist_mux` (rover stops
  at once), pauses the mission and should make the arm controller stop. Target: all motion stops
  within 1 s. **Status:** the panel → supervisor → `twist_mux` lock chain is implemented
  (`aero_operator`) and bench-tested only; the arm stops only once its controller obeys
  `/aero/estop` (Lewis, 7.1); the stop time on the real robot is not yet measured (Leyla /
  Yishan, 8.4; sign-off milestone 8.9). It is not claimed as verified for the PDR.
- **Command timeouts:** each `twist_mux` input times out after 0.5 s, so if a node crashes
  the rover stops instead of carrying on with its last command.
  The rover also has its own command timeout of about 0.5 s (measured 16 Dec, [Lab 12](../../meetings/lab_sessions/2026-12-16_lab-session-12.md)).
- The software e-stop goes over Wi-Fi and is **not** a safety-rated stop: the rover and arm
  power switches remain the primary emergency stop, per lab safety rules.
- **Physical e-stop (S4, D11, decided 2 Dec):** the **rover's own power button**, as the
  lecturer confirmed in Lab 10. It cuts the drive at once. The NUC, Jetson and arm run on
  the payload power bank, so they stay on, but the rover's Wi-Fi goes off with it: the safety
  supervisor sees no operator message for 2 s and latches `/aero/estop`, which stops the arm
  and pauses the mission. No extra button, wiring or printed part.

## 9. Networking and time

### 9.1 Networks

```text
 Operator laptop ── Wi-Fi 10.0.0.x (rover's access point) ── Leo Rover Pi
                                                                  │ eth0 10.3.14.1
 Intel NUC 10.3.14.60 ── myCobot 280 Pi 10.3.14.59 ── Jetson 10.3.14.61 ── 5-port switch
```

The NUC was first connected over Wi-Fi, which dropped out intermittently in Lab 5, so the robot
is wired (D8). Since 2 Dec every computer on the robot plugs into a small switch on one subnet,
10.3.14.0/24, set with Netplan; the NUC is the time server (chrony). Setup guide:
[`hardware/networking/`](../../../hardware/networking/README.md); wiring:
[`hardware/electronics/`](../../../hardware/electronics/README.md).

| Link | Carries | Risk |
|---|---|---|
| NUC ↔ rover (switch) | `/tf`, `/merged_odom`, velocity commands, battery | Low. A loose cable stalls localisation and stops driving (the `twist_mux` timeout stops the rover) |
| NUC ↔ arm (switch) | Arm actions, joint states, e-stop | Low |
| Laptop ↔ NUC (Wi-Fi to the rover, then Ethernet) | Start/stop, e-stop request, mission state, RViz data | Keep RViz light: no raw images or point clouds. The rover Pi forwards between Wi-Fi and Ethernet (`hardware/networking/rover_pi/90-robot-lan.conf`); laptop route + `ROS_STATIC_PEERS` [VERIFY in the lab, test 6] |
| NUC ↔ Jetson (switch) | Detections, camera TF | Low; keep images on the Jetson |
| Rover Pi → Jetson (switch) | Rover camera images for the candidate detector (proposed, SW-13) | Use the compressed topic |
| Laptop ↔ arm | **Nothing** — the laptop talks only to the NUC | — |

### 9.2 Clock synchronisation

**Optional (Lab 5):** staff said the rover's clock can be left as it is. Keep this plan in
reserve in case TF or SLAM shows time-stamp errors.

TF, SLAM and the detector all compare time stamps made on different computers. If the
clocks disagree by more than a few tens of milliseconds, the result is "extrapolation into
the future" errors, dropped scans and objects placed in the wrong spot on the map. The
rover's Wi-Fi has no internet, so the machines can't get time from the internet either.

- Run `chrony` on the NUC as the **time server** for the robot.
- Make the rover Pi, arm Pi and Jetson `chrony` clients of the NUC over the wired LAN (the
  laptop, if needed, over Wi-Fi through the rover Pi).
- Check before every run: `chronyc tracking` on each client should show an offset of a few
  milliseconds at most. Add this to the mission manager's self-check if possible.

### 9.3 Software on each machine

- Build the **same commit** of `aero_interfaces` on the NUC, the Jetson, the arm Pi and the laptop.
  If the message definitions differ between machines, the nodes silently fail to talk.
  The rover Pi only uses standard messages, so it doesn't need it.
- On the arm Pi, build only the `pymycobot` bridge (`colcon build --packages-select ...`);
  the Pi is too slow to build everything. MoveIt runs on the NUC.
- Make sure nothing else on the arm Pi opens the serial port: don't start the Elephant
  `slider_control` example at boot.
- `ros2 doctor --report` on every machine before integration tests (the UoM guide's
  networking page covers the common discovery problems).

## 10. Packages and launch files

| Package | Folder | Build type | Contents |
|---|---|---|---|
| `aero_interfaces` | `src/interfaces/` (as created on Bowen's branch) | `ament_cmake` | Messages, actions and services in §5.3 |
| `aero_vision` (started) | `src/perception/` | `ament_python` | `vision_node` (on main), `object_tracker` and the rover-camera candidate detector (proposed) |
| `aero_navigation` | `src/navigation/` | `ament_python` | `approach_controller` |
| `aero_manipulation` | `src/manipulation/` | `ament_python` | `manipulation_server` |
| `aero_moveit_config` | `src/manipulation/` | `ament_cmake` | Lewis's MoveIt config from the Setup Assistant: URDF/SRDF, planning groups and named states, controllers yaml, launch. Not in the repo yet |
| `aero_mission` | `src/system_integration/` | `ament_python` | `mission_manager` |
| `aero_operator` | `src/system_integration/` | `ament_python` | `operator_panel`, `safety_supervisor` (moved here 18 Nov so the e-stop can be built and tested on its own; owner Leyla) |
| `aero_bringup` | `src/system_integration/` | `ament_python` | Launch files, `config/`, `rviz/`, `systemd` service files |
| `aero_simulation` | `simulation/` | `ament_python` | Robot xacro with our sensors, Gazebo world, spawn launch (§15); the arm uses MoveIt's mock hardware |

`aero_bringup/config/`: `mounts.yaml`, `colours.yaml`, `nav2_params.yaml`,
`slam_params.yaml`, `twist_mux.yaml`, `mission.yaml` (waypoints, start zone, drop poses,
retries, time limit). Arm poses (stow, carry, over_bin) are named states in `aero_moveit_config`.

| Launch file | Run on | Starts |
|---|---|---|
| `sensors.launch.py` | NUC | RPLidar, static TFs |
| `aero_vision/blocks.launch.py` (on main) | Jetson | `realsense2_camera` + `vision_node` (`/camera/camera/...`) |
| `navigation.launch.py` | NUC | `slam_toolbox`, Nav2, `twist_mux` |
| `perception.launch.py` | NUC | `object_tracker` (proposed) |
| `nuc.launch.py` | NUC | All of the above + MoveIt `move_group`, `arm_controller`, `robot_state_publisher`, `approach_controller`, `manipulation_server`, `mission_manager`, `safety_supervisor`, run logger |
| `arm.launch.py` | Arm Pi | `pymycobot` bridge (motors, gripper) |
| `operator.launch.py` | Laptop | `operator_panel`, RViz2 |
| `sim.launch.py` | Any laptop | Gazebo world + simulated robot + `nuc.launch.py` with simulated time and the arm stand-in |

Each subsystem launch file runs on its own, so it can be tested without the rest.

## 11. How each package is tested before integration

| Package | Test without the full robot |
|---|---|
| `aero_vision` | Play back the Lab 3 bag (`ros2 bag play`); check detections and the debug image in RViz |
| `aero_moveit_config` + `aero_manipulation` | Arm on the bench, NUC on Ethernet; call `/aero/pick` with a hand-typed point; time the e-stop |
| Navigation | Start `slam_toolbox` in mapping mode with no saved map, then send `navigate_to_pose` goals from RViz's "2D Goal Pose" into partly mapped areas. Repeat with pop-up walls set as a corridor |
| `aero_navigation` | Object on the floor **and on a raised surface**, rover started 0.5 m away; call `/aero/approach`. Repeat with an obstacle close to the block |
| `aero_mission` | Run against small stub action servers that return success or failure on demand, so every branch of §6 is exercised before the hardware is ready |

## 12. Start-of-run setup and bringup

**Starting the software.** The NUC and the arm Pi start their launch files at boot with a
`systemd` service each (`aero-nuc.service` → `nuc.launch.py`, `aero-arm.service` →
`arm.launch.py`), so nobody has to SSH in and type commands at the demo. The laptop runs
`operator.launch.py` by hand. Driver nodes are launched with `respawn=True` so a crashed
driver restarts by itself.

**Where the robot starts.** The customers place the robot, and the bins next to it (Q4).
There is no saved map (S8): `slam_toolbox` starts a new map when the mission starts, so
the start pose is the map's origin and nothing needs setting in RViz. The robot then
finds the bins (FIND_BINS, §6).

**Timing on the day (Q10):** a fixed preparation time in the lab, 5 minutes to move to the
arena, then the 20-minute run. No practice run in the arena, so everything must start
from cold within those 5 minutes.

**Pre-run checklist** (the operator panel shows each item green or red, and only offers
Start when all are green):

1. All three computers up; `chrony` offsets of a few milliseconds.
2. `slam_toolbox` running with an empty map; TF `map→base_footprint` is fresh.
3. `/scan`, `/aero/detections` and `/joint_states` are arriving; MoveIt `move_group` is up.
4. Arm in the stow pose, gripper open.
5. Rover battery above the threshold, and the power bank on the robot charged (read its display).
6. Rover powered on and the software e-stop released; run logger recording.

## 13. Failure handling

How each node failure is noticed and what the robot does. Every node that is watched must
publish even when there is nothing to report (e.g. the detector publishes empty arrays),
so that silence always means "dead".

| Failure | Detected by | Response |
|---|---|---|
| Camera stops or is unplugged | No `/aero/detections` for 2 s | Stop driving, wait up to 5 s for the driver to respawn, otherwise STOPPED |
| Lidar stops | `/scan` older than 1 s | Pause; resume when scans return, otherwise STOPPED |
| Localisation lost | TF `map→base_footprint` older than 1 s, or a jump of more than 0.3 m | STOPPED (stop safely rather than drive blind) |
| Path blocked / Nav2 goal fails | `navigate_to_pose` result | Retry once from a different side of the object, then skip the object |
| Object lost during the approach | `/aero/approach` fails | Back up 0.2 m (Nav2 `backup`), look again; skip after 2 tries |
| Grasp missed | `/aero/pick` returns `ERR_GRASP_MISSED` | Retry up to 2 times, then skip the object |
| Object out of reach | `/aero/pick` returns `ERR_OUT_OF_REACH` | Repeat the approach once, then skip |
| Object dropped while driving | `Place` checks the gripper first and finds it empty | Mark the object as dropped and go back to SEARCH; the tracker will find it again on the floor |
| Bins not all found at the start | FIND_BINS sees fewer than three bins after a full turn | Drive a short way and look again; otherwise STOPPED (nowhere to deliver) |
| False block (our colour on an obstacle, S1) | Wrong size or shape, or seen only once | Tracker ignores it; if a pick fails on it twice, mark that position as not an object |
| Waypoint or frontier unreachable | `navigate_to_pose` fails | Skip it and go to the next (layout unknown, S10) |
| Arm driver dies or faults | Arm action timeout / `ERR_ARM_FAULT` | Try to stow; if that fails, STOPPED (the task is impossible without the arm) |
| Wi-Fi drop between NUC and rover | Rover TF goes stale | Pause until it returns. [VERIFY] that the rover stops on its own when commands stop arriving |
| Mission manager crashes | — | `twist_mux` input timeouts stop the rover; the arm holds still |
| Battery low | `/firmware/battery_averaged` below threshold | Place any block being carried (GO_TO_BIN, PLACE; in basket mode RETURN_TO_BINS and unload), then FINISHED |
| Time nearly up | Elapsed time + estimated return time ≥ limit | Place any block being carried, then FINISHED (partial marks possible) |
| E-stop | `/aero/estop` | PAUSED (§6) |

## 14. Calibration

Most grasp errors will come from calibration, not code. Each procedure below stores its
result in a config file, so it only needs repeating when something is moved.

| What | How | Stored in | Repeat when |
|---|---|---|---|
| Camera intrinsics | Factory calibration from the RealSense; nothing to do | Camera | Never |
| Sensor mounts on the rover | Start from CAD values. Check the lidar by facing a straight wall: the scan should be a straight line square to the robot in RViz | `mounts.yaml` | A bracket moves |
| **Camera mount** (`base_link→camera_link`) | The camera is in front of the arm, angled down, so every depth point and detection is converted into `base_link` through this TF; an error here moves every block. (1) The printed front camera clamp (2 Dec) fixes the camera centred on the arm, 15° down, against the acrylic's front edge. (2) Take x, y, z from the CAD and check them with a ruler. (3) Read pitch and roll from the D435i's own IMU with the robot standing still (more accurate than a protractor). (4) Put a cube at a measured spot on the floor (e.g. 250 mm ahead, 50 mm left), check its position in `base_link` in RViz, and adjust the values until they match. Rough sizes: 1° of tilt error ≈ 1 cm at 0.5 m and ≈ 2 cm at 1 m | `mounts.yaml` | The clamp is reprinted (another `TILT`) or slid along the edge |
| **Camera → arm** (most important) | Release the arm's servos so it can be moved by hand (`pymycobot` can do this), place a small object in view, move the gripper onto it and read the arm's position. Compare with the position the camera reports through TF. Repeat at 5–6 spots across the grasp zone and adjust the camera mount values until the error is under 1 cm. Worth a small script in `aero_manipulation` | `mounts.yaml` | Camera or arm is moved |
| Colour thresholds | The detector's HSV ranges are ROS parameters, so they can be tuned live with `rqt_reconfigure` while watching the debug image; record a bag under the arena's lighting to tune offline | `colours.yaml` | Lighting or objects change |
| Arm named states (stow, carry, over bin) | Move the arm by hand with servos released (or in MoveIt's RViz plugin) and read the joint angles | Named states in `aero_moveit_config` (SRDF) | Mount or bins change |
| Gripper values | Read the gripper value closed on nothing and closed on each object, and set the "holding something" threshold between them. The gripper is rated 20–45 mm and the orange cube is 19.7 mm, so it may read almost closed: test it with the powered gripper | `aero_moveit_config` (gripper states) and `manipulation_server` parameters | Gripper or objects change |
| Drop pose relative to a bin | Place a bin, drive to where the arm can drop into it, and record that pose **relative to the bin** (not to the map), because the bin layout is only known on the day (S2) | `mission.yaml` | Arm or basket changes |

There is no practice run in the demonstration arena (Q10). It is the netted arena in our
lab with the same lighting (Q3), so tune the colour thresholds there beforehand.

## 15. Simulation

The robot is only available in one lab session a week, so a simulation lets people test
navigation and mission logic at home.

**What Leo provides:** `leo_simulator` (Gazebo, released for Jazzy) spawns the Leo Rover
with its own camera and bridges `/cmd_vel`, `/odom`, `/tf`, `/imu/data_raw`,
`/joint_states` and the camera to ROS, with a few example worlds.

**What we add** (package `aero_simulation` in `simulation/`):

- **Robot model:** a xacro that includes Leo's `leo_sim.urdf.xacro` and adds a lidar and an
  RGB-D camera at the same frames and positions as `mounts.yaml`.
- **Spawn launch file:** based on Leo's, with extra bridge entries that publish on the
  **real robot's topic names** (`/scan`, `/camera/camera/...`; remap `/odom` to
  `/merged_odom`), so our nodes run unchanged. In simulation there is no
  `heading_controller`, so `twist_mux` outputs straight to `/cmd_vel`.
- **World `aero_arena.sdf`:** walls, coloured cubes and bins, sized to our lab arena
  (about 6 m × 3.5 m, paced out; Q1, S10). Make a few layouts (corridors, open, mixed),
  put some cubes on raised blocks (S7), and vary the bin layout (S2).
- **Arm stand-in:** no arm physics. MoveIt runs with the mock hardware the Setup Assistant
  generates, so `arm_controller` follows trajectories and publishes joint states without the
  real arm. Picks succeed if the object is within reach (and can remove the cube from the world).
  A failure-rate parameter makes picks fail on purpose to test the retry logic.
- `sim.launch.py`: Gazebo + spawn + `nuc.launch.py` with `use_sim_time:=true` and the
  arm stand-in.

**Good for:** Nav2 tuning, the mission state machine end to end, the approach controller and
the tracker. **Not a substitute for:** real colours and lighting, grasping, Wi-Fi and
timing. Those still need the robot.

## 16. Decisions needed

| # | Decision | Options | Recommendation | Depends on |
|---|---|---|---|---|
| D1 | Rover command topic | `/cmd_vel` or `/heading_controller/cmd_vel` | Lab test (§8) | Lab 4 |
| D2 | Map | Map during the run, or map beforehand and localise | **Answered (S8): map during the run.** No saved map is allowed | — |
| D3 | Search strategy | Fixed waypoints + spin, or frontier exploration | Frontier exploration (e.g. `explore_lite`), or rough waypoints skipped when blocked. The layout is unknown and may have corridors (S8, S10) | Exploration test in the lab arena |
| D4 | Bin positions | Fixed in config, detected by colour, or marked with tags | **Agreed 4 Nov: detect by colour and size at the start (FIND_BINS).** Layout not known in advance (S2); tags not allowed (Q9) | Detector needs an object/bin field |
| D5 | Camera mount | Fixed on the rover, or on the arm's wrist | Fixed on a printed clamp in the middle of the arm table's front edge, 15° down (2 Dec; was a mast beside the arm; see the [robot layout](../mechanical/robot_layout.md)) | Camera view test |
| D6 | Arm control | `pymycobot` moves (our driver), or MoveIt 2 | Agreed 4 Nov: `pymycobot` preset poses first. **Changed 8 Nov: MoveIt 2** (Lewis's setup). The camera gives the target and MoveIt works out the joint angles, so picks don't rely on hard-coded poses (module leader's advice, 4 Nov) | MoveIt and `arm_controller` on the NUC; `pymycobot` on the Pi moves the motors and gripper. Still to confirm how the commands reach the Pi [VERIFY with Lewis] |
| D7 | Objects per trip | One, or several | Decided 21 Oct: collect all three into the onboard basket. **Changed (proposed 4 Nov, agreed 5 Nov):** the module leader advised against relying on hard-coded poses (the arm will likely shift). One block per trip first, as the failsafe; the basket only if time allows and the pocket repeatability test passes (see [3D-printed parts, §3](../mechanical/printed_parts.md#3-basket)) | Basket repeatability test |
| D8 | NUC ↔ rover link | Rover Wi-Fi, direct Ethernet, or a wired switch joining rover Pi, NUC and arm (§9.1) | **Decided 28 Oct: direct Ethernet** (Wi-Fi dropped out in Lab 5) | — |
| D9 | Mission framework | Hand-written state machine, or a behaviour tree library | Hand-written Python state machine (small, easy to debug) | — |
| D11 | Physical e-stop | Power-cutting button, a button read by `safety_supervisor`, or the rover's own power button | **Decided 2 Dec: the rover's own power button** (lecturer, Lab 10), with the 2 s lost-link e-stop on so the arm stops too (§8) | — |
| D12 | Raised blocks | Camera tilt and arm reach for blocks above the floor | **Team, 4 Nov: all blocks are on raised surfaces. Customers, 4 Nov: the surfaces are roughly rover height (≈200 mm)**, so the arm on the rover plate reaches them at its best reach (≈310 mm). Each block is on a small raised platform, not much bigger than the block itself (roughly 10–20 cm across), so it is always near the edge; the platforms are below the lidar scan, so they come from camera depth. Check camera view and arm reach | Reach test at ≈200 mm |
| D13 | Arm mount height | On the rover plate, or raised on a spacer | **Changed 11 Nov: on a table on 4 pillars above the lidar, base ≈279 mm above the floor** (replaces 4 Nov: on the rover plate). Reach to a block on a 200 mm platform ≈300 mm; can no longer reach the floor (see the [decision log](../../decisions/decision_log.md)) | Surface heights (D12) |
| D14 | Velocity path | Each node to `/cmd_vel`, or all through `twist_mux` | **Agreed 4 Nov: everything through `twist_mux`** (§1, §8) | — |
| D15 | Long moves | Nav2, or our own controllers | **Agreed 4 Nov: Nav2**; Yishan's controllers as the approach controller and the fallback (§4.3) | Nav2 tuning |
| D16 | ROS 2 distro | Jazzy, or mixed | **Agreed 4 Nov: Jazzy everywhere** for integration | — |
| D10 | Lidar position | Top of the camera mast, low at the front of the body, or on top at the rear | **Changed 11 Nov: low on the rover plate, under the arm table, scan ≈246 mm** (replaces the 4 Nov tower at the rear, ≈400 mm): sees the wide bodies of cones, still above the wheels, no tower. Pillar and arm angles masked by `laser_filters`; bins and raised surfaces from RealSense depth | Lidar view test in the new position |

## 17. Robot checks for the next lab

Lab 06 (4 Nov) order, from the integration meeting: D1 drive topic through `twist_mux` ·
laptop ↔ NUC discovery through the rover · lidar blocked angles and scan direction · SLAM
live plus one Nav2 goal · arm serial port and `send_coords` ruler test.

1. Which topic actually drives the wheels (D1), and whether the rover stops by itself when
   commands stop arriving. Lab 5: `/cmd_vel` is `geometry_msgs/Twist` with 1 publisher and
   1 subscriber; run `ros2 topic info -v /cmd_vel` to name them. In one Lab 5 test the wheel
   velocities read zero while `x = 0.1` was being published repeatedly: check whether the
   wheels actually turned.
2. Who publishes `odom→base_footprint` and the rover URDF frames (`ros2 run tf2_tools view_frames`).
3. The message type and rate of `/firmware/battery_averaged` and `/merged_odom`.
4. ~~RPLidar model and the RealSense model~~ Done: RPLidar A2M12, RealSense D435i (Lab 4).
5. ~~Clock offsets~~ In Lab 5 the rover's clock was about two weeks behind. Staff said to
   leave it, so `chrony` (§9.2) is optional; set it up only if TF or SLAM starts dropping data.
6. ~~Ethernet link to the rover~~ Done in Lab 5 (D8).
7. Arm: `pymycobot` serial port and baud rate on the Pi, gripper type, and a ruler test of
   `send_coords` against the real gripper position.
8. Lidar view test in its new position (on the plate, under the arm table): walls, cones and
   dustbins visible on every side, and the angles the pillars and arm block (see [made parts, §4](../mechanical/printed_parts.md#4-lidar-base-plate-pillars-and-arm-table)).
9. Raised blocks (S7): put a cube on a box at a few heights and check the camera sees it from
   the pre-grasp pose and the arm can reach it.
10. Bins (S2): place the three bins next to the robot in different layouts and check the
    detector labels them as bins, not blocks.
