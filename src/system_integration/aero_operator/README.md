# aero_operator — e-stop chain

Owner: Leyla. Implements `safety_supervisor` and `operator_panel` from
[ROS 2 System Design §4.2 and §8](../../../docs/design/software/ros2_system_design.md).

```
operator_panel (laptop) --/aero/estop_request--> safety_supervisor (NUC) --/aero/estop--> twist_mux (lock)
physical button (opt.)  --/aero/estop_button---^                          \-> arm controller (Lewis)
                                                                           \-> mission_manager (Yishan)
```

| Topic / service | Type | QoS | Meaning |
|---|---|---|---|
| `/aero/estop_request` | `std_msgs/Bool` | reliable, transient local; on change + 2 Hz | Panel's request, True = stop |
| `/aero/estop_button` | `std_msgs/Bool` | reliable, transient local | Optional physical button, True = pressed |
| `/aero/estop` | `std_msgs/Bool` | reliable, transient local; on change + 2 Hz | **The** e-stop. True = everything stops |
| `/aero/estop/reason` | `std_msgs/String` | as above | `startup`, `operator`, `button`, `link_lost`, or `released` |
| `/aero/mission/start`, `/stop` | `std_srvs/Trigger` | service | Panel buttons → mission manager |

**Behaviour**
- The robot starts **stopped** (`startup`) until the panel sends a request. The panel itself
  starts with E-STOP engaged, so the operator has to press **Release** before anything moves.
- Any source asking for a stop wins. Releasing only unlocks; the mission manager must stay
  PAUSED until **Start** is pressed again (§6), so nothing moves by itself after a release.
- `operator_link_timeout_s` (**2 s** in `config/safety_supervisor.yaml` since 2 Dec; 0 = off): no panel message for that long counts as
  an e-stop. Safer, but a Wi-Fi drop then stops the run (§4.2). Note: with it off, closing the
  panel while released leaves the robot released.
- The panel shows what the **supervisor** decided, not just what was pressed, and shows
  "NO CONTACT" if it hears nothing for 1.5 s.

## Build

```bash
sudo apt install python3-tk ros-jazzy-twist-mux   # if not already installed
cd ~/team2-aero62520 && git fetch && git checkout feature/estop
colcon build --packages-select aero_operator
source install/setup.bash
```

## Bench test (one laptop, no robot)

1. `ros2 launch aero_operator estop_bench_test.launch.py` — panel window opens, red "ROBOT STOPPED (startup)"
   then "(operator)".
2. Second terminal (`source install/setup.bash` first), fake a driving command:
   `ros2 topic pub -r 10 /aero/cmd_vel/test geometry_msgs/msg/Twist "{linear: {x: 0.1}}"`
3. Third terminal: `ros2 topic echo /aero/cmd_vel/mux_test_out`
   - E-STOP engaged → nothing printed (twist_mux is locked).
   - Press **Release** → `x: 0.1` messages appear.
   - Press **E-STOP** (or Space) → messages stop. This output goes to a test topic, not the rover.
4. Physical button stand-in: `ros2 topic pub --once /aero/estop_button std_msgs/msg/Bool "{data: true}"`
   → stopped `(button)` even after Release; send `false` to clear.
5. Link loss: `ros2 run aero_operator safety_supervisor --ros-args -p operator_link_timeout_s:=2.0`
   (instead of the launch file's one), close the panel → `(link_lost)` after 2 s.
6. Unit tests: `colcon test --packages-select aero_operator && colcon test-result --verbose`

Useful while testing: `ros2 topic info -v /aero/estop` (shows QoS), `ros2 topic hz /aero/estop`.

## Still to do (integration)
- [ ] Yishan: twist_mux 4.x (Jazzy apt) defaults to `use_stamped: true` (TwistStamped inputs).
      Add `use_stamped: false` to `aero_navigation/config/twist_mux.yaml`, or switch every input to TwistStamped.
- [ ] Time the stop on the real rover with the real `twist_mux` config (target < 1 s, §8).
- [ ] Lewis: arm controller stops when `/aero/estop` is true.
- [ ] Yishan: `mission_manager` currently uses Bool **topics** `/aero/mission/start|stop` and a
      String state; the design (and this panel) use `std_srvs/Trigger` **services**. Agree which.
- [x] Physical e-stop (D11, 2 Dec): the rover's own power button. Switching it off drops the rover's
      Wi-Fi, so the 2 s lost-link timeout latches the e-stop and stops the arm. No button input needed.
- [ ] Panel → NUC across networks: check `/aero/estop_request` reaches the NUC over the rover Wi-Fi (§9).
