# System Architecture (draft)

**Status:** Early overview (Oct–Nov). **For the PDR baseline (14 Dec) see the table at the top of
[ROS 2 System Design](ros2_system_design.md).** This page has been brought in line with it on the
computers and the network (SW-01, SW-02, SW-14); where anything else here disagrees, the ROS 2
System Design wins. Record agreed choices in the [decision log](../../decisions/decision_log.md).

**Goal:** autonomously find coloured objects, pick them up, return to the start point
and place each one in the matching coloured bin.

The full node, topic, action, message and TF design is in
[ROS 2 System Design](ros2_system_design.md). This page is the high-level overview.

## Hardware and computers

The robot has **four on-board computers** (2 Dec, SW-01) plus the operator laptop off-board.
Each runs ROS 2 Jazzy nodes, and the nodes communicate over the network using topics,
services and actions.

| Computer | Runs | Connected devices |
|---|---|---|
| Leo Rover (Raspberry Pi, LeoOS 2.5.0) | Rover drivers: `/cmd_vel`, `/merged_odom`, `/imu/data`, battery, rover camera (`/camera/...`) | Wheels, IMU, Leo Rover's built-in camera |
| Intel NUC (main computer) | Lidar driver, mapping, navigation, object tracking, MoveIt 2, mission logic, safety supervisor | Slamtec RPLidar A2M12 |
| Jetson Orin Nano (vision, 2 Dec) | `realsense2_camera` and `vision_node` | Intel RealSense D435i RGB-D camera (USB) |
| myCobot 280 Pi (built-in Raspberry Pi 4) | `pymycobot` arm bridge | Arm servos, gripper |

```
Operator laptop ── rover Wi-Fi 10.0.0.x ── Leo Rover Pi (eth0 10.3.14.1)
                                                │
   NUC 10.3.14.60 ── arm Pi 10.3.14.59 ── Jetson 10.3.14.61 ── 5-port switch (one wired LAN)
```

- **One wired robot LAN** `10.3.14.0/24` through a switch (2 Dec, SW-14); Ethernet replaced
  Wi-Fi for the NUC in Lab 5 (D8). The rover Pi keeps its Wi-Fi `LeoRover-GROUP2` (`10.0.0.1`)
  for the operator laptop, which reaches the NUC through a route and `ROS_STATIC_PEERS`.
  The earlier two-network set-up (NUC on two Ethernet links, USB-Ethernet dongle) is superseded.
- Setup: [`hardware/networking/`](../../../hardware/networking/README.md); wiring:
  [`hardware/electronics/`](../../../hardware/electronics/README.md).
- **All machines must use the same `ROS_DOMAIN_ID` (`2`, our group number) and
  `RMW_IMPLEMENTATION=rmw_fastrtps_cpp`.**
### Sensors

| Sensor | Current status | Planned connection (UoM guide) |
|---|---|---|
| Leo Rover camera | Built into the rover; published by the rover's own nodes | Rover Raspberry Pi |
| Intel RealSense RGB-D camera | Tested on its own; mounted under the front of the arm table (3 Dec) | **Jetson**, USB 3 (2 Dec, SW-02) |
| Slamtec RPLidar A2M12 | Separate from the rover; basic `/scan` test in RViz2 done | NUC, USB via the interface block (Task 6) |

The RealSense and RPLidar are not yet mounted on the rover. Mounting positions are
needed for TF (see below). The lidar goes **low on the rover plate, under a raised table that carries the arm**
(decided 11 Nov, replacing the 4 Nov tower at the rear); see [made parts](../mechanical/printed_parts.md#4-lidar-base-plate-pillars-and-arm-table).

### Connections to verify

Test each link on its own, in this order, before full integration.

| # | Link | What travels over it | Check |
|---|---|---|---|
| 1 | NUC ↔ Rover (switch) | NUC → rover: `/heading_controller/cmd_vel` (proposed, SW-07); rover → NUC: `/merged_odom`, `/imu/data`, `/tf` | `ros2 topic list` on the NUC shows rover topics; a slow command moves the wheels |
| 2 | NUC ↔ Arm (Ethernet) | Arm commands, `/joint_states` | Run the arm slider demo on its Pi and see its topics from the NUC (UoM guide, Task 7) |
| 3 | RealSense → Jetson (USB 3); Jetson → NUC (switch) | RGB, depth, `camera_info` on the Jetson; `/aero/detections` to the NUC | `ros2 topic hz` on the colour and depth topics (Jetson) and on `/aero/detections` (NUC) |
| 4 | RPLidar → NUC (USB) | `/scan` | `/scan` visible in RViz2 (basic test done in Lab 3) |
| 5 | Inside the NUC | Detections → mission → Nav2 / arm | Once our own nodes exist |
| 6 | TF tree | `map → odom → base_footprint → laser / camera / arm base` | `ros2 run tf2_tools view_frames` shows one connected tree |

Common multi-computer problems:

- `ROS_DOMAIN_ID` and `RMW_IMPLEMENTATION` must match on all four machines and the laptop, or topics silently disappear.
- Every robot computer is on the one switch: check each pings the others (networking README, §6).
- Clocks must agree, or TF rejects data. Check `timedatectl status` on each machine.

### Topic naming

The Leo Rover's built-in camera already uses the `/camera` namespace. Launch the RealSense
under its own namespace so the two cannot be confused:

```bash
ros2 launch aero_vision blocks.launch.py camera_namespace:=realsense camera_name:=camera
```

This starts the camera and rebuilt RGB-D detector with matching
`/realsense/camera/...` topics and depth-to-colour alignment. Without that
namespace argument, the new launch uses `/camera/camera/...`, matching the
driver defaults and the Lab 3 recording. Confirm names with `ros2 topic list`.
See the [implemented perception guide](../../testing/realsense_blocks.md) for
the three required streams, bag replay and typed output contract.

## Existing packages (not written by us)

| Job | Package |
|---|---|
| Rover driving, odometry, IMU | LeoOS (already running on the rover) |
| RGB-D camera | `realsense2_camera` |
| Lidar | `rplidar_ros` |
| Mapping and localisation | `slam_toolbox` |
| Path planning and driving to a goal | Nav2 |
| Arm control | `mycobot_280pi`, possibly with MoveIt 2 |

## Proposed Team 2 packages

| Package | Folder | Purpose |
|---|---|---|
| `aero_interfaces` (implemented) | `src/interfaces/` | `ament_cmake` package with `BlockDetection` and `BlockDetectionArray`. Manipulation actions remain future work. |
| `aero_vision` (rebuilt) | `src/perception/` | Basic colours, visible silhouettes and aligned-depth surface positions, published as `BlockDetectionArray`. The detector and depth logic run without ROS for offline checks. Tracking and bin classification remain future work. |
| `aero_manipulation` | `src/manipulation/` | `Pick` and `Place` action servers: turns an object position into arm moves. |
| `aero_arm_driver` | `src/manipulation/` | Runs on the arm's Pi; the only node that talks to the arm, using `pymycobot`. |
| `aero_navigation` | `src/navigation/` | Camera-guided final approach to an object, after Nav2 gets the rover close. |
| `aero_operator` | `src/system_integration/` | Operator panel: start, e-stop and mission status. |
| `aero_mission` | `src/system_integration/` | State machine running the task: SEARCH → APPROACH → PICK → RETURN → PLACE → repeat. |
| `aero_bringup` | `src/system_integration/` | Launch files and configuration: Nav2 and lidar parameters, sensor and arm positions (TF). |

Path planning is Nav2 configuration (in `aero_bringup`) rather than our own code; only the final approach is ours.

## Data flow

```
RealSense ──► aero_vision ──BlockDetectionArray──► aero_mission ──NavigateToPose──► Nav2 ──/cmd_vel──► Leo Rover
RPLidar ──/scan──► laser_filters ──/scan_filtered──► slam_toolbox / Nav2
aero_mission ──Pick / Place──► aero_manipulation ──► myCobot
```

| Communication type | Use for | Examples |
|---|---|---|
| Topic | Continuous data streams | Images, `/scan`, detections, odometry |
| Action | Long tasks that can succeed or fail | Drive to a pose, pick, place |
| Service | Quick one-off requests | Reset, query a status |

## Coordinate frames (TF)

The camera reports object positions relative to the camera; the arm needs them relative
to its own base. TF converts between the two, so the mounting position of the camera,
lidar and arm on the rover must be measured and published (from a URDF or static
transforms in `aero_bringup`).

Expected frames: `map → odom → base_link → camera_link / laser / arm base`.

## Suggested order of work

1. Confirm the hardware questions below.
2. Agree `aero_interfaces` so members can work on packages independently.
3. Test each subsystem with existing tools first: rover teleop (Task 4), arm slider demo
   (Task 7), SLAM with the lidar (Task 8).
4. Develop `aero_vision` against the recorded Lab 3 bag file.
5. Write `aero_mission` to connect the subsystems.

## Open questions

- Where will the RealSense be mounted? (The lidar goes on top at the rear: decided 4 Nov.)
- Will the Leo Rover camera be used at all, or only the RealSense?
- Will the arm be controlled through MoveIt 2 or directly through `mycobot_280pi`?
- How will the NUC be powered and mounted on the rover? (Options in [`hardware/electronics/`](../../../hardware/electronics/README.md).)
- Pick strategy: precalculated grasps for known object shapes, or computed at run time?

## Conventions

See the [README](../../../README.md#ros-2-development-conventions): build with plain
`colcon build` (never `--symlink-install`) and stop nodes with a `KeyboardInterrupt`
handler rather than `rclpy.shutdown()`.

## References

- [UoM Leo Rover guide](https://github.com/UoMMScRobotics/UOMDocumentationForLeoRover)
- [Lab Session 03 log](../../meetings/lab_sessions/2026-10-14_lab-session-03.md)
