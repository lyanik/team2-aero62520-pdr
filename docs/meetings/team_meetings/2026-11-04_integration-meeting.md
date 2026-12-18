# Team Meeting – 2026-11-04

**Type:** Software integration meeting (extra, 2 hours)

**Status:** Outcomes agreed at the meeting are marked in the decisions table and applied to
the [system design](../../design/software/ros2_system_design.md) (§1, §4.3, §5.3, §16).
They are recorded in the [decision log](../../decisions/decision_log.md) ("Integration 1–12").
Working copy: the team's shared integration doc (Claude Docs).

## Attendees

-

## What we discussed

**Goal:** leave with one agreed interface (`aero_interfaces`), one agreed graph, an owner for
every node and a merge order, so nobody writes code that can't plug into the rest.

### Where the code is now

Both branches work on their own, but they can't yet connect to each other or to the
[system design](../../design/software/ros2_system_design.md).

| Branch | Who | What works | Why it doesn't connect |
|---|---|---|---|
| `feature/realsense-block-recognition` | Bowen | RGB-D colour + silhouette detection, 3D position from aligned depth, RViz markers, colour calibration scripts. Publishes `BlockDetectionArray` on `/aero/detections`. Creates `aero_interfaces` | Message differs from the design's `DetectionArray`. Positions are frame-local, no tracker yet. No bin detection |
| `feature/navigation-task-management` | Yishan | `task_manager` → `navigation_node` → `simple_path`, odometry `move_distance` / `rotate_angle`, lidar sector check, `slam_toolbox` config (ran on the rover in Lab 5), Fake Rover simulator | Waits for `/aero/detected_color` (String), which the new detector no longer publishes. Publishes straight to `/cmd_vel`, skipping `twist_mux` and the e-stop. String topics instead of actions. Hard-coded path |
| Arm | Lewis | Lab 5 grip test (block handed into the gripper) | No ROS code yet; D6 open |

Smaller issues:

- `slam_mapping.launch.py` hard-codes `~/team2-aero62520/config/...`; Bowen's guide uses
  `~/Documents/team2-aero62520`. *(Team note: remind him later.)*
- `slam_toolbox` and `lidar_obstacle_detector` read `/scan`, not `/scan_filtered`.
  *(Team note: lidar position TBC. Decided 4 Nov, confirmed 5 Nov: on top at the rear, so both
  should read `/scan_filtered`.)*
- `lidar_obstacle_detector` assumes the lidar faces backwards (`angle - π`).
  *(Team note: lidar position TBC. The lidar now faces forward on top at the rear, so the
  offset needs removing or taking from TF.)*
- Bowen's VM runs ROS 2 Lyrical; the NUC, arm and rover run Jazzy. *(Team note: Jazzy must
  be used.)*

### Proposal: the design, with the existing code slotted in

Keep the system design as the target and change it only where existing code is better.

| Node in the design | Package | Built from | Proposed owner |
|---|---|---|---|
| `object_detector` | `aero_vision` | Bowen's `vision_node`, as it is | Bowen |
| `object_tracker` | `aero_vision` | New | Bowen |
| `mission_manager` | `aero_mission` | Yishan's `task_manager`, String topics swapped for action clients | Yishan |
| Nav2 | config in `aero_bringup` | Replaces `navigation_node` + `simple_path` | Yishan |
| `approach_controller` | `aero_navigation` | Yishan's `move_distance` / `rotate_angle`, steered by detections | Yishan, with Bowen |
| `twist_mux` | config in `aero_bringup` | Existing package | TBC |
| `manipulation_server` + `arm_driver` | `aero_manipulation`, `aero_arm_driver` | New | Lewis |
| `safety_supervisor` + `operator_panel` | `aero_mission`, `aero_operator` | New; panel extends the Task 4 GUI | TBC |
| `aero_bringup` | launch + config | SLAM/Nav2 params, `twist_mux.yaml`, `mounts.yaml`, RViz | Leyla |

Retire `navigation_node` and the String topics (`/aero/detected_color`,
`/aero/task_command`, `/aero/navigation/*`). Keep `simple_path`, `wheel_controller` and
`lidar_obstacle_detector` as test tools. Fallback if Nav2 tuning runs late: wrap Yishan's
controllers in a server that provides the same `/navigate_to_pose` action.

**Interfaces:** adopt Bowen's `BlockDetection` / `BlockDetectionArray` in place of the
design's `Detection`, add a block/bin field, and keep the rest of design §5.3.

**Rules everyone codes to:** only `twist_mux` drives the rover · long tasks are actions, no
String commands · custom types only in `aero_interfaces` · lidar users read `/scan_filtered` ·
config paths from `get_package_share_directory` · integration testing on Jazzy.

Full counts and names of nodes, topics, actions and services:
[`ros2_system_summary.xlsx`](../../design/software/ros2_system_summary.xlsx).

### Stakeholder answers that change the design

Applied to the system design on 4 Nov (commit `28e1c58`): map built during the run (S8),
bins found at the start (S2, new FIND_BINS state), blocks on raised surfaces (S7),
corridors or open space (S10), physical e-stop preferred (S4), false colour matches (S1),
no guaranteed gap around blocks (S3), orange cube below the gripper's rated width.

**Team, 4 Nov: all blocks will be on raised surfaces.** Recommended layout:
the 4 Nov layout drawing (since replaced; current layout in the [robot layout](../../design/mechanical/robot_layout.md))
(see [robot layout](../../design/mechanical/robot_layout.md)).

## Decisions


| # | Decision | Proposal | Outcome |
|---|---|---|---|
| 1 | Keep the system design as the target | Yes, adapted as above | Agreed |
| 2 | Detection message | Bowen's `BlockDetection` replaces `Detection` | Agreed, with a block/bin field added |
| 3 | How nodes command each other | Actions for long tasks, services for quick ones | Agreed |
| 4 | Velocity path | Everything through `twist_mux` | Agreed (D14) |
| 5 | Long moves | Nav2; Yishan's controllers as approach controller and fallback | Agreed (D15) |
| 6 | D6 Arm control | `pymycobot` preset poses first | Agreed |
| 7 | D1 Rover drive topic | Test next lab | Open: test in Lab 06 |
| 8 | D2 Map | Map live during the run (answered, S8) | Answered |
| 9 | D3 Search | Frontier exploration or skippable waypoints | Open |
| 10 | D4 Bins | Detect by colour and size at the start | Agreed |
| 11 | ROS distro | Jazzy everywhere for integration | Agreed (D16) |
| 12 | Arm mount height | On the rover plate, with an optional 120 mm spacer if surfaces are above ~300 mm | Agreed (D13) |

## Actions

| Action | Owner | Due |
|---|---|---|
| Point driving nodes at `/aero/cmd_vel/*`, run `twist_mux`; SLAM and obstacle detector on `/scan_filtered`; SLAM `base_frame: base_footprint`; move SLAM config into `aero_bringup` | Yishan | |
| Turn `task_manager` into `mission_manager` with action clients; `move_distance` / `rotate_angle` into `/aero/approach` | Yishan | |
| Check perception builds on Jazzy; open PR into `main` | Bowen | |
| Filter blob size in metres (20 mm cubes drop out beyond ~0.3 m today); label bins vs blocks; then `object_tracker` | Bowen | |
| `arm_driver` against `MoveJoints` / `SetGripper`; teach pocket and over-bin poses | Lewis | |
| Create `aero_bringup`; record agreed decisions | Leyla | |
| Ask customers: lowest and highest surface heights, distance of blocks from the edge | | Answered 4 Nov: ≈ rover height; small platforms, so blocks are always near the edge |

**Merge order:** Bowen's branch → interfaces PR → Yishan's branch (rebased) → `aero_bringup`
→ arm driver, then `manipulation_server`.

## Risks / Problems

- Detector currently misses 20–30 mm cubes beyond ~0.3 m.
- Lidar position TBC (team note). Decided 4 Nov, confirmed 5 Nov: on top, at the rear of the upper deck. Changed 11 Nov: low on the rover plate under a raised arm table (see the decision log).
- Surface heights unknown: decides arm mount height and camera tilt.

## Next Meeting

**Next lab tests:**

1. D1 drive topic through `twist_mux`.
2. Laptop ↔ NUC discovery through the rover.
3. Lidar blocked angles and scan direction.
4. SLAM mapping live plus one Nav2 goal.
5. Arm serial port and `send_coords` ruler test.
