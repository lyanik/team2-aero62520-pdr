# Robot LAN: setup guide

**Owner:** Leyla. **Status:** to set up and test (from 2 Dec). Why this design and what to buy:
[power and networking proposal §3](../../docs/design/electrical/power_and_networking_proposal_v02.md).
Follows the module's *Software Engineering Best Practice* lecture (Paige Metcalfe, Nov 2026):
an internal wired LAN per robot through a switch, static IPs on one subnet set with Netplan on
the NUC and Pis (not on student laptops), one clock, and the network written down.

## 1. Plan

```
        rover Pi (eth0, inside the MEB) ──┐
        NUC (built-in port) ──────────────┤
        myCobot arm Pi ───────────────────┤ 5-port switch ◄── 5 V (USB)
        Jetson Orin Nano (vision) ────────┤
        spare: laptop on a cable ─────────┘
        operator laptop ── rover Wi-Fi (10.0.0.x) ── rover Pi ── wired LAN
```

| Device | Wired address | How it is set | Time |
|---|---|---|---|
| Rover Pi (LeoOS), `eth0` | **10.3.14.1/24** | [`rover_pi/20-robot-lan.yaml`](rover_pi/20-robot-lan.yaml) (Netplan); keeps its Wi-Fi access point `10.0.0.1` | chrony client of the NUC |
| NUC, built-in port | **10.3.14.60/24** | [`nuc/20-robot-lan.yaml`](nuc/20-robot-lan.yaml) (Netplan) | **chrony server** |
| myCobot 280 Pi | **10.3.14.59/24** | Already fixed (UoM guide, Task 7): no change | chrony client of the NUC |
| Jetson Orin Nano (vision, RealSense) | **10.3.14.61/24** | Netplan, as the NUC (`jetson/20-robot-lan.yaml`, to add once JetPack is installed) | chrony client of the NUC |
| Laptop on a cable (debugging) | 10.3.14.70/24 | Laptop's network settings (no Netplan) | — |
| Operator laptop on Wi-Fi | 10.0.0.x (rover DHCP) | Route + `ROS_STATIC_PEERS` (§5) | — |

- **Why 10.3.14.x:** the arm already lives there, and it must not be 10.0.0.x, which is the rover's
  Wi-Fi network (the lecture's example uses 10.0.0.x; on our robot that would clash).
- The NUC keeps the same address it used on the USB-Ethernet dongle, now on its built-in port:
  the dongle is no longer needed.
- **ROS settings, the same on every computer** (in each `~/.bashrc`):
  `export ROS_DOMAIN_ID=<ours>` and `export RMW_IMPLEMENTATION=rmw_fastrtps_cpp` (the labs use
  Fast DDS everywhere). `ROS_AUTOMATIC_DISCOVERY_RANGE` stays at its default, `SUBNET`.

## 2. Rover Pi

```bash
ssh pi@10.0.0.1                                  # over the rover Wi-Fi
sudo cp -r /etc/netplan ~/netplan_backup         # backup first
cat /etc/netplan/*.yaml                          # STOP if eth0 is already configured somewhere
```
From a computer with this repo (or paste the file contents):
```bash
scp hardware/networking/rover_pi/20-robot-lan.yaml hardware/networking/rover_pi/90-robot-lan.conf \
    hardware/networking/rover_pi/chrony-robot-lan.conf pi@10.0.0.1:~
```
On the Pi:
```bash
sudo cp ~/20-robot-lan.yaml /etc/netplan/ && sudo chmod 600 /etc/netplan/20-robot-lan.yaml
sudo netplan try                                 # press Enter within 120 s to keep it
sudo cp ~/90-robot-lan.conf /etc/sysctl.d/ && sudo sysctl --system
```
`netplan try` undoes the change by itself if the Pi stops answering. The Wi-Fi access point is how
we reach the Pi, so never edit its Wi-Fi settings.

## 3. NUC

```bash
ip link                                          # wired interface name, e.g. enp86s0
cd ~/team2-aero62520/hardware/networking/nuc
sed -i 's/enp86s0/<your interface>/' 20-robot-lan.yaml   # only if the name differs
sudo cp 20-robot-lan.yaml /etc/netplan/ && sudo chmod 600 /etc/netplan/20-robot-lan.yaml
sudo netplan try
```
Remove the old dongle connection if it exists: `nmcli connection show`, then
`sudo nmcli connection delete <name>`.

## 4. One clock (chrony)

Several computers stamp the same data (rover odometry and TF on the Pi, scans and images on the
NUC), so their clocks must agree or fresh data looks old or "from the future". The NUC is the
time server; it works with no internet.

| Where | Do |
|---|---|
| NUC | `sudo apt install chrony`, copy [`nuc/chrony-robot-lan.conf`](nuc/chrony-robot-lan.conf) to `/etc/chrony/conf.d/robot-lan.conf`, `sudo systemctl restart chrony` |
| Rover Pi, arm Pi | `sudo apt install chrony` (needs internet once: connect the device to a network first), copy their `chrony-robot-lan.conf` to `/etc/chrony/conf.d/robot-lan.conf`, `sudo systemctl restart chrony` |
| Check (on each Pi) | `chronyc sources`: `10.3.14.60` marked `^*`; `chronyc tracking`: offset of a few ms or less |

## 5. Operator laptop on the rover Wi-Fi

```bash
sudo ip route add 10.3.14.0/24 via 10.0.0.1      # reach the wired LAN through the rover Pi
export ROS_STATIC_PEERS=10.3.14.60               # find the NUC's nodes across the two subnets
```
On the NUC: `export ROS_STATIC_PEERS=<laptop's 10.0.0.x>` (`ip a` on the laptop). Only light
traffic crosses Wi-Fi: e-stop, mission state, a light RViz view (no raw images).
The route is temporary (gone after a reboot), which is right for a student laptop.

## 6. Tests

Record the results in the lab log.

| # | Test | Pass |
|---|---|---|
| 1 | From the NUC: `ping -c 3 10.3.14.1` and `ping -c 3 10.3.14.59` | Replies, < 2 ms |
| 2 | NUC and a Pi: `ros2 multicast receive` on one, `ros2 multicast send` on the other | Message received |
| 3 | On every computer: `echo $ROS_DOMAIN_ID $RMW_IMPLEMENTATION`, `ros2 doctor --report` | Same values; no network errors |
| 4 | NUC: `ros2 topic list` | Rover topics (e.g. `/merged_odom`) and the arm's topics, together |
| 5 | Pis: `chronyc sources` | Synced to 10.3.14.60 |
| 6 | Laptop on Wi-Fi: `ros2 topic list`, `ros2 topic echo /aero/estop` | Robot topics visible; e-stop state arrives |
| 7 | Reboot everything | Tests 1, 4, 5 pass again with no manual steps |

## 7. If it doesn't work

- **No ping:** cable / switch power; `ip a` shows the address on the right interface; `netplan get`.
- **Ping works, no topics:** a firewall blocking DDS. Check `sudo ufw status`; if active, open the
  DDS ports on each computer: `sudo ufw allow 7400:7500/udp` and
  `sudo ufw allow in proto udp to 224.0.0.0/4` (UoM
  [networking notes](https://github.com/UoMMScRobotics/UOMDocumentationForLeoRover/blob/main/Further_reading/Networking.md)).
- **Different domain IDs or RMWs** between computers: fix in `~/.bashrc`, open a new terminal.
- **Laptop sees nothing over Wi-Fi:** the route (§5), `ip_forward` on the Pi (§2), `ROS_STATIC_PEERS`
  on both ends.

## 8. Undo

- Rover Pi: `sudo rm /etc/netplan/20-robot-lan.yaml /etc/sysctl.d/90-robot-lan.conf && sudo netplan apply`
  (or restore `~/netplan_backup`).
- NUC: `sudo rm /etc/netplan/20-robot-lan.yaml && sudo netplan apply`.
- chrony: delete `/etc/chrony/conf.d/robot-lan.conf` and restart chrony.
