# Electrical and Wiring Overview

**Cable routing (3 Dec review; Rev C 8 Dec):** every lead's ID, ports, route, fastening points and unknowns are on the [cable-routing sheets CR-01 Rev C](../../docs/design/mechanical/cable_routing/README.md) (plan and side views projected from the CAD at 1:2).

**Status:** 8 Dec 2026. Power and networking: **one USB-C power bank** (3 Dec) and a **network switch** on the
robot; the arm's 12 V comes from a **Mean Well DDR-60G-12** (8 Dec). Options, prices and buy links are in the
[power and networking proposal](../../docs/design/electrical/power_and_networking_proposal_v02.md);
the network setup (addresses, Netplan, time sync) is in [`hardware/networking/`](../networking/README.md).
The parts are ordered next semester: until then the NUC, Jetson and arm run
from their own mains adapters on the bench.

![Wiring overview: network, USB and power](wiring_diagram.svg)

## 1. Data links

| From | To | Cable | Notes |
|---|---|---|---|
| NUC (built-in Ethernet) | Switch | Short Cat6 | NUC `10.3.14.60` |
| myCobot 280 Pi | Switch | Ethernet (≈1 m, from the front of the arm's base along the table's right edge) | Arm `10.3.14.59` (unchanged) |
| Jetson Orin Nano | Switch | Short Cat6 | Jetson `10.3.14.61` |
| Leo Rover Pi (`eth0`, inside the electronics box) | Switch | Cat6 through the electronics box's Wi-Fi antenna hole and a hole drilled in the red base plate (9 Dec), plug crimped on after | Rover Pi `10.3.14.1` on the robot LAN; its Wi-Fi stays `10.0.0.x` |
| RealSense D435i | **Jetson** | Supplied USB A→C, USB 3 port | Power comes over the same cable. In a USB 2 port it fails without an error |
| RPLidar A2M12 | NUC (a **rear** USB port: the front ports face the basket tray 3.8 mm away) | USB via the lidar's adapter board | Power over USB. If the motor stutters, add a second USB cable to the adapter's power socket |
| Operator laptop | Leo Rover Pi | Wi-Fi `LeoRover-GROUP2` | Monitoring, start command and e-stop panel. ROS 2 reaches the robot LAN with `ROS_STATIC_PEERS` (setup guide) |

## 2. Power

| Device | Supply | Needs |
|---|---|---|
| Leo Rover 1.8 | Its own battery (unchanged) | 11.1 V 5.8 Ah (≈64 Wh, pack label read 16 Dec), 8 A maximum for the whole rover. Drives only the rover |
| Intel NUC (NUC12WSKi7) | **Power bank, USB-C 1**, USB-C → 20 V barrel cable | 12–20 V DC, ≈15–40 W |
| Network switch (TP-Link LS1005G) | **Power bank, USB-A**, USB-A → 5 V barrel cable | 5 V 0.6 A, 3.7 W max |
| Jetson Orin Nano Developer Kit | **Power bank, USB-C 2**, USB-C → 20 V barrel cable (P2), then a 20 V split (2 × WAGO 221-413) on the table (P2a) | DC jack 9–20 V, 25 W default power mode |
| myCobot 280 Pi | **Power bank, USB-C 2** (same 20 V line), through a Mean Well DDR-60G-12 (9–36 V in, 12 V 5 A out, enclosed, protected) in the table's front-right corner | DC 12 V, 60 W rating; ≈10–20 W moving |
| RPLidar A2M12 | NUC USB | 5 V, 450–600 mA, up to ≈1.5 A at start-up |
| RealSense D435i | Jetson USB 3 | 5 V over USB |

The bank is an Anker Prime 26K 300W (99.75 Wh, two USB-C ports up to 140 W each, 300 W total).
Load ≈60 W working, ≈91 W high load, 135 W if the arm ran at its full rating all mission (up to ≈92 W on USB-C 2); estimated run time ≈84 / 56 / 38 min against the 25 min the mission needs (budget as in the Electrical Design Optioneering v02)
(RQ7.1). It lies on the arm table behind the arm's base in a printed saddle,
held by strap S1, its leads over the table's back edge to the rear-right pillar
([cable route](../CAD/cable_clips/README.md#route)). One bank instead of two (3 Dec) saves ≈0.6 kg
on a payload that was ≈4.8 kg against the rover's ≈5 kg. The rover's own battery can't
also carry the payload: 8 A for the whole rover including the motors, and motor dips could
reboot the NUC.

**Check before ordering** (proposal §2): the NUC's and Jetson's barrel size (5.5 × 2.5 mm
expected), the arm's barrel size and adapter voltage (for the converter's output plug), the switch's
jack, and that the bank keeps its other ports on when a second device is plugged in.

## 3. Wiring rules

- Use the fixed-voltage trigger cables only on the device they are labelled for; the arm only ever
  gets the converter's 12 V (20 V would damage it). Label both ends.
- Before connecting a device, check the voltage and polarity at its plug with a multimeter.
- Strain-relieve every cable, and keep USB 3 cables short (the RealSense disconnects easily). Cable
  route: [cable clips README](../CAD/cable_clips/README.md).
- Charge the power bank with their own USB-C charger, off the robot, supervised.

## 4. Safety

- The **physical e-stop is the rover's own power button** (decided 2 Dec,
  [decision log](../../docs/decisions/decision_log.md)): it cuts the drive at once, and the
  rover's Wi-Fi goes with it, so the safety supervisor's 2 s lost-link timeout stops the arm.
  No separate e-stop button.
- **Cutting the arm's power makes it go limp and drop.** Stow the arm low when driving, and
  test the e-stop with the arm in a low pose first.

## 5. Open questions

| Question | Who |
|---|---|
| Barrel plug sizes: NUC, Jetson, arm, switch | Read the adapters / measure |
| Output voltage on our myCobot adapter (12 V expected) | Read the adapter's label |
| Real power draw of the NUC, Jetson and arm while working | USB-C power meter or the bank's display |
| ~~Rover battery capacity~~ Done 16 Dec: the label reads 11.1 V, 5.8 Ah, 3S. The 8 A maximum is from the 1.8 specification, not the label | — |

## Sources

- Power banks, cables, switch and Jetson: see the [proposal](../../docs/design/electrical/power_and_networking_proposal_v02.md) (links and prices, 14 Dec)
- NUC input range: [Intel: input voltage ranges for NUC products](https://intel.com/content/www/us/en/support/articles/000056906.html), [Intel NUC12WS Technical Product Specification](https://www.intel.com/content/dam/support/us/en/documents/intel-nuc/NUC12WS_TechProdSpec.pdf)
- Leo Rover 1.8 battery: [RobotShop, Leo Rover v1.8 (assembled)](https://www.robotshop.com/products/leo-rover-v18-assembled)
- myCobot 280 Pi power: [The MagPi review](https://magpi.raspberrypi.com/articles/mycobot-280-pi-review), [CNX Software review](https://www.cnx-software.com/2022/11/01/review-of-mycobot-280-pi-robotic-arm-with-python-and-visual-programming/)
- RPLidar A2M12 power: [Generation Robots, RPLidar A2M12](https://generationrobots.com/en/404197-laserscanner-360-rplidar-a2m12.html)

