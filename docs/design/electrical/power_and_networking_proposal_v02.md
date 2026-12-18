# Power and networking proposal for the PDR

**Team 2 · AERO62520 · CWK4 · Updated 14 December 2026**

We propose one Anker Prime 26K power bank for the payload and a five-port Ethernet switch for
the four onboard computers. The Leo Rover keeps its own drive battery. The NUC runs the mission
software and the Jetson Orin Nano processes the camera data.

**Status** — The team uses mains adaptors on the bench. The mobile system still needs testing.
The 8 December brief gives a £500 guide and favours UK sourcing through RS, Farnell or CPC.
Section 5 lists proposed purchases through the university. No parts have been ordered.

**Revision** — This proposal follows BoM v06 and the v02 electrical block diagram and optioneering
report. The 20 V split now uses pre-wired Tensility leads. The two WAGO connectors and the
20 V to 12 V arm converter stay in the same positions in the circuit.

## 1. Requirements

### 1.1 What has to be powered and connected

| Device | Power input | Load (our estimate) | Network |
|---|---|---|---|
| Intel NUC 12 Pro (NUC12WSKi7) | [12–20 V DC ±5%, 5.5 × 2.5 mm, centre positive](https://dlcdnets.asus.com/pub/ASUS/NUC/NUC_12_Extreme_Compute_Element/NUC12WS_TPS_ver1.6.pdf?model=NUC12WSKI7). The i7 ships with a 120 W adaptor. | 25–40 W including lidar. Check start-up peaks. | Gigabit Ethernet |
| myCobot 280 Pi | [12 V, 5 A](https://docs.elephantrobotics.com/docs/mycobot_280_pi_en/2-BasicSettings/4.FirstTimeInstallation/4-FirstTimeInstallation.html). Confirm plug dimensions against the supplied adaptor (§2.5). | 15–20 W moving, 60 W rated including gripper for the stress case | Arm Pi on Ethernet, `10.3.14.59` |
| NVIDIA Jetson Orin Nano Developer Kit | [J16, 9–20 V, 3.5 A maximum, centre positive](https://developer.nvidia.com/downloads/assets/embedded/secure/jetson/orin_nano/docs/jetson_orin_nano_devkit_carrier_board_specification_sp.pdf). Proposed plug 5.5 × 2.5 × 9.5 mm. | 15–25 W including camera, subject to measurement | Gigabit Ethernet |
| RealSense D435i | USB 3 from the Jetson | Included in Jetson estimate | USB to Jetson |
| RPLIDAR A2M12 | Rear USB port on the NUC | Included in NUC estimate | USB to NUC |
| Leo Rover 1.8 | Own 11.1 V, 5.8 Ah battery (about 64 Wh), read from the fitted pack label on 16 December. This matches the [v1.8 specification](https://docs.fictionlab.pl/leo-rover/1.8/documentation/specification), which also lists an 8 A total limit. | Drive and rover electronics | Rover Pi provides Wi-Fi and Ethernet inside the electronics box (MEB) |
| TP-Link LS1005G switch | [5 V, 0.6 A adaptor](https://www.tp-link.com/uk/business-networking/soho-switch-unmanaged/ls1005g/). Check the fitted revision and tip. | 3.7 W maximum used for budgeting | Five gigabit ports |
| Operator laptop | Mains | — | Rover Wi-Fi |

### 1.2 What the solution must do

**Essential requirements**

- **P1** Supply the NUC with 12–20 V, the Jetson with 9–20 V and the arm with 12 V at up to 5 A, all at once.
- **P2** Run the payload for the **25-minute mission**. Our design target is usable energy of at least 1.5 times the estimated mission demand at sustained peak load (§2.4).
- **P3** Keep the total payload under the rover's **≈5 kg** limit.
- **P4** Use an enclosed supply with no exposed cells or need for separate lithium-pack approval. Verify short-circuit and overcurrent protection for each branch and follow university lab requirements for use and charging.
- **P5** Power the payload independently of the rover battery to avoid sharing the 8 A limit with the motors.
- **N1** Put the rover Pi, NUC, arm Pi and Jetson on one network so ROS 2 discovery works between all four, with the arm's commands and the camera data on a wired link.
- **N2** Let the operator laptop reach the robot without a cable while it drives.

**Selection criteria** — Low mass, little build time, low cost, parts from RS, Farnell or CPC, the
power state of charge visible at a glance, easy to swap or charge between runs.

## 2. Power

### 2.1 Options considered

| Option | What it is |
|---|---|
| **A1** | **One high-power USB-C Power Delivery (PD) power bank.** Cables with a trigger chip ask the bank for a fixed 20 V. A 20 → 12 V converter feeds the arm. |
| A2 | Two banks, with the arm on a separate supply. This would still need a converter because the selected bank supplies only 3 A at 12 V. |
| B | Custom **4S Li-ion pack** (14.4 V nominal, 16.8 → ≈13 V) with a BMS, main fuse, a fuse per branch, XT60 connectors and a balance charger. The pack supplies the NUC and Jetson directly and the arm through a 12 V converter. |
| B2 | Custom **4S LiFePO₄ pack** (12.8 V nominal, 14.6 → ≈10 V). Its voltage falls below the NUC's 12 V minimum for the last part of a charge, so the NUC would need a boost converter. |
| C | The rover's own battery through a Leo PowerBox. |

### 2.2 Selection

Option C conflicts with P5 because the motors and payload would share the rover supply.
Options B and B2 would need a lab safety review before use. The scores below compare the design
options on a scale from 1 (poor) to 5 (best). A high score alone does not demonstrate compliance.

| Criterion (weight) | A1 one bank | A2 two banks | B 4S Li-ion | B2 4S LiFePO₄ |
|---|---|---|---|---|
| Safety in the lab (30 %): certified cells, BMS and charger built in | 5 | 5 | 2 | 3 |
| Run-time margin (20 %) | 4 | 5 | 5 | 4 |
| Mass (20 %) | 4 | 2 | 4 | 2 |
| Build and integration effort (15 %) | 4 | 5 | 1 | 2 |
| Cost (15 %) | 4 | 3 | 4 | 3 |
| **Weighted score** | **4.30** | 4.10 | 3.15 | 2.85 |

**A1 chosen provisionally.** The single bank includes a charge display and battery protection.
The estimated 4.75 kg payload leaves 0.25 kg for variation and fixings. A second identical bank
would take the estimate to at least 5.35 kg before adding its mount. A custom pack would require
additional wiring, protection and charging arrangements.

The [Anker Prime 26K 300W A110A](https://www.anker.com/uk/products/a110a-anker-prime-26k-300w-power-bank) stores 99.75 Wh nominally and weighs about
600 g. The design uses the 20 V, 5 A profile on each USB-C lead. The 140 W port rating applies
at 28 V, outside the proposed computer input ranges. Confirm the negotiated outputs with both
USB-C ports and USB-A active. Section 5 uses the team's Argos quote for comparison.

### 2.3 Chosen design (A1)

```text
Anker Prime 26K (99.75 Wh)
├── USB-C 1 → Adafruit 5452 (20 V) → NUC → rear USB → RPLIDAR
├── USB-C 2 → Adafruit 5452 (20 V) → Tensility 10-01094 inline socket
│   └── Two WAGO 221-413 connectors (positive and return)
│       ├── Tensility 10-03914 → Jetson J16 → USB 3 → RealSense
│       └── Mean Well DDR-60G-12 → 12 V, 5 A rated → myCobot → gripper
└── USB-A → T115DK (5 V) → TP-Link LS1005G
```

**USB-C 1 supplies the NUC.** The [Adafruit 5452](https://www.adafruit.com/product/5452) requests 20 V and is
E-marked for 5 A. The 100 W available at that profile exceeds the 40 W high-load estimate
but falls below the i7’s 120 W mains adaptor rating. Measure the peak during boot and lidar start-up.

**USB-C 2 supplies the Jetson and arm converter.** The 20 V trigger lead plugs into a
[Tensility 10-01094](https://www.tensility.com/products/10-01094) inline socket. Its wire ends feed two
[WAGO 221-413 connectors](https://www.wago.com/gb/installation-terminal-blocks-and-connectors/splicing-connector-with-levers/p/221-413), one for positive and one for return.
Each joins the incoming lead to the converter input and the [10-03914](https://www.tensility.com/products/10-03914)
Jetson lead. Both pre-wired leads are rated for 48 V DC. This avoids soldering, mounting a
panel socket or cutting the trigger cable. The earlier 12 V adaptors are unsuitable on this branch.

**Arm supply.** The enclosed [Mean Well DDR-60G-12](https://www.meanwell.com/Upload/PDF/DDR-60/DDR-60-SPEC.PDF) accepts 9–36 V
and supplies 12 V at up to 5 A. A direct 12 V trigger on this bank would give only 36 W
against the arm’s 60 W rating. The converter has no spare output current at full rated load.
The 216 g unit measures 52.5 × 90 × 54.5 mm and fits the
[printed DIN-rail bracket](../../../hardware/CAD/arm_table/README.md). The larger RSD-60G-12
left only about 2 mm clearance in the layout study. The proposed CLB-JL-8111 goes on the
12 V output only, subject to the plug check in §2.5.

**USB-A supplies the switch.** The T115DK lead carries 5 V. Confirm the tip, polarity and
current capacity against the actual switch. Use the proposed 0.75 mm² lab cable for the short
converter runs after checking its rating, termination and routing.

### 2.4 Power budget and run time

Table 2 of Electrical Design Optioneering v02 gives these estimates at the bank’s outputs.
Each computer row includes its USB sensor. Arm loads of 15, 20 and 60 W are divided by an assumed
converter efficiency of **0.90** (the DDR-60G-12 datasheet gives 91 % typical), and the switch is taken
at its full 3.7 W throughout.

| Load | Port | Working | High load | Rated arm (stress) |
|---|---|---|---|---|
| NUC + lidar | USB-C 1 | 25.0 W | 40.0 W | 40.0 W |
| Jetson + camera | USB-C 2 | 15.0 W | 25.0 W | 25.0 W |
| Arm, through the converter | USB-C 2 | 16.7 W | 22.2 W | 66.7 W |
| Switch | USB-A | 3.7 W | 3.7 W | 3.7 W |
| **Total at the bank's outputs** | | **60.4 W** | **90.9 W** | **135.4 W** |
| Energy over 25 min | | 25.2 Wh | 37.9 Wh | 56.4 Wh |
| Estimated run time | | 84 min | 56 min | 38 min |

- **Usable energy** — 99.75 Wh × 0.85 (conversion losses and unavailable capacity, an assumption)
  ≈ **84.8 Wh**. Run time = 60 × 84.8 / total W.
- **Port loading.** At rated arm load, USB-C 2 supplies an estimated 25 + 60 / 0.90 = 91.7 W
  (4.58 A at 20 V). That leaves 8.3 W before cable losses. Check the complete Jetson and camera
  load during a lift. USB-C 1 supplies an estimated 40 W in this case.
- **Mission margin.** The stress case needs about 56.4 Wh in 25 minutes. P2 calls for
  1.5 × 56.4 ≈ 84.6 Wh, just below the assumed 84.8 Wh usable energy. This leaves only about
  0.2 Wh above the target. At 76 Wh usable, the payload could run for about 34 minutes under
  this load but would miss the 50% energy margin. Verify actual energy use before claiming P2.

### 2.5 Protection and checks before connection

The bank provides battery protection and the converter includes overload and short-circuit
protection. The 5 A USB-C profile describes the negotiated supply. It does not establish how
quickly a fault on either branch will disconnect. Check fault protection against the cables,
connectors and loads on both sides of the converter. Confirm whether branch fuses or other
protection are needed before energising the assembly. Add any required parts to the BoM.

| Interface | Check and decision |
|---|---|
| Trigger leads and WAGOs | Check polarity and continuity with power disconnected. Match the strip length to the WAGO gauge. Secure the leads against movement. Check both outputs with suitable test loads before connecting the computers. |
| Jetson J16 | Adafruit warns that the tip voltage can be 0.25–0.5 V above nominal. Verify centre-positive polarity and 9–20 V at start-up, no load, light load and full load. If the feed can exceed 20 V, keep the Jetson disconnected and use a regulated supply within range. |
| Arm | The [installation guide](https://docs.elephantrobotics.com/docs/mycobot_280_pi_en/2-BasicSettings/4.FirstTimeInstallation/4-FirstTimeInstallation.html) lists a 5.5 × 2.1 mm plug. The [product page](https://docs.elephantrobotics.com/docs/mycobot_280_pi_en/1-ProductInformation/2.ProductParameter/2-ProductParameters.html) describes a 6.5 × 2.0 mm socket. Check the supplied adaptor’s dimensions and polarity before ordering. Verify the converter’s 12 V output before connecting the arm. |
| Switch | The specified 5 V, 0.6 A adaptor corresponds to 3 W. TP-Link lists 3.7 W maximum consumption. Retain 3.7 W for the budget and confirm the fitted switch revision, tip, polarity and lead rating. |

Measure the arm current on the 12 V branch. The bank display combines the Jetson and converter
loads on USB-C 2. Check converter temperature during sustained operation. Charge the bank off
the robot under supervision using a suitable USB-C PD charger.

### 2.6 Mounting

Strap S1 holds the power bank in the padded saddle (ID21a) behind the arm. The WAGOs sit on
the right of the table. The converter stands on a 52 mm DIN rail in the front-right bracket
(ID21b). On the rear deck, strap S2 secures the switch and carrier. The Jetson sits on four
M2.5 standoffs above the switch on stack carrier v02 (ID19). The carrier mounts on deck towers.

Route the cables down the rear-right pillar and keep the battery hatch accessible. Include the
bank in the arm’s planning scene. See the [layout](../mechanical/robot_layout.md) and
[cable route](../../../hardware/CAD/cable_clips/README.md). The assembly estimate is 4.75 kg.
Weigh the complete assembly with both leads and all fixings against the approximate 5 kg limit.

### 2.7 Heat and temperature (added 16 December 2026)

Almost all the power these devices draw ends up as heat, so the budget in §2.4 also gives a first
heat estimate. **These are estimates. Nothing has been temperature tested yet.**

| Where the heat is released | Working | High load | Rated arm (stress) |
|---|---|---|---|
| NUC (row includes the lidar) | 25.0 W | 40.0 W | 40.0 W |
| Jetson (row includes the camera) | 15.0 W | 25.0 W | 25.0 W |
| Switch | 3.7 W | 3.7 W | 3.7 W |
| **Rear stack, upper estimate** | **43.7 W** | **68.7 W** | **68.7 W** |
| Arm converter losses at 0.90 efficiency | 1.7 W | 2.2 W | 6.7 W |
| Power bank losses, upper estimate | 10.7 W | 16.0 W | 23.9 W |

- The rear stack is slightly overestimated because the lidar and camera sit elsewhere on the robot.
- The bank row treats the whole 15 % allowance in §2.4 as heat. Part of that allowance is
  capacity the bank never delivers, so the real loss should be lower.
- The arm's own heat stays in the arm and is not counted here.

**Manufacturers' operating temperatures (surrounding air)**

| Device | Range | Margin in a 25 °C room (assumed) |
|---|---|---|
| Jetson Orin Nano Developer Kit | [0–35 °C](https://forums.developer.nvidia.com/t/jetson-orin-nano-super-dev-kit-survival-and-operating-temperature/370802) (NVIDIA, quoting the carrier board specification) | **10 °C** |
| Anker power bank | [0–35 °C](https://service.anker.com/eu/article-description/Power-Bank-Safety-Guide) (Anker's general power bank guide, which does not name the A110A) | **10 °C** |
| Intel NUC 12 Pro | [0–40 °C](https://www.rentex.com/wp-content/uploads/2023/07/Intel-NUC12-Specs.pdf) (Intel product brief) | 15 °C |
| TP-Link LS1005G | [0–40 °C](https://www.tp-link.com/sa/products/details/ls1005g.html) | 15 °C |
| Mean Well DDR-60G-12 | [−40 to 85 °C](https://www.meanwell.com/Upload/PDF/DDR-60/DDR-60-SPEC.PDF), with less output at high temperature (see its derating curve) | Large |

**What this means.** The rear stack is the main risk. The switch sits just above the NUC, the Jetson sits
above the switch, and the basket is in front of them, so the Jetson may draw in air already warmed by
the NUC. Keeping the air in the stack within 10 °C of the room needs about 3.6 L/s of fresh air
when working and 5.7 L/s at high load (heat ÷ (1.2 kg/m³ × 1005 J/kg K × 10 K)). The design has to
let that air through, and only a test can show that it does.

**Already in the design**

- The stack carrier is an open frame that keeps the switch and Jetson off the NUC's lid.
- The Jetson stands on ≈30 mm standoffs with its fan and heatsink clear.
- Straps and ties stay off the fans and vents.
- The bank sits in an open saddle held by one 20 mm strap. Anker says not to cover the bank in use.
- The converter is enclosed and stands upright, away from the rear stack.
- PETG is preferred for parts beside warm devices, because PLA softens at about 55–60 °C.

**Planned test (RQ7.5).** Run the mission software for 25 minutes with every part fitted, including
the basket. Record the room temperature, the air beside each device, `sensors` on the NUC and
`tegrastats` on the Jetson. It passes if the air stays inside every range above and neither computer
slows down or shuts down through overheating.

**If it fails**, in this order, lower the Jetson's power mode, open up the space between the basket and
the stack, then add a small fan. A fan would need adding to the power, mass and parts lists.

## 3. Networking

### 3.1 Options and selection

| Option | What it is |
|---|---|
| **N1** | An unmanaged gigabit switch connects the rover Pi, NUC, arm Pi and Jetson by cable. The laptop uses the rover’s Wi-Fi. |
| N2 | Everything on the rover's Wi-Fi (the NUC, arm Pi and Jetson join its access point). |
| N3 | The NUC routes traffic between USB Ethernet adaptors, one per connected computer. |

| Criterion (weight) | N1 switch | N2 Wi-Fi only | N3 dongles on the NUC |
|---|---|---|---|
| Latency and reliability (35 %) | 5 | 2 | 3 |
| Setup effort (20 %) | 4 | 4 | 2 |
| Power draw (15 %) | 4 | 5 | 3 |
| Mass and space (15 %) | 4 | 5 | 3 |
| Cost (15 %) | 4 | 5 | 3 |
| **Weighted score** | **4.35** | 3.75 | 2.80 |

**N1 chosen.** The switch keeps onboard traffic wired. A Wi-Fi-only design would put arm commands
and camera traffic on the operator link. Option N3 would require the NUC to route traffic and
use several USB ports alongside the lidar.

The TP-Link LS1005G measures 90 × 72 × 23 mm and has five unmanaged gigabit ports.
The four onboard computers leave one spare port for a wired laptop during debugging.
The proposed USB-A supply is subject to the checks in §2.5.

### 3.2 Design

- **Wiring** — rover Pi (inside the MEB), NUC, arm Pi and Jetson → switch, on four 0.5 m slim Cat6
  leads (slim for a tight bend radius on the pillar).
- **Addresses** — static IPs on one subnet, using Netplan. Rover Pi `eth0` **10.3.14.1**, arm
**10.3.14.59**, NUC **10.3.14.60**, Jetson **10.3.14.61**. Verify ROS 2 discovery on
  the wired subnet. The NUC is the proposed time server (chrony). See the
  [`hardware/networking/`](../../../hardware/networking/README.md).
- **Operator laptop** — on the rover's Wi-Fi, a different subnet from the wired one. For ROS 2
  discovery across the two, `ROS_STATIC_PEERS` (Jazzy) is set to the NUC's address on the laptop
  and the laptop's on the NUC. Only light traffic crosses Wi-Fi (e-stop, mission state, a light
  RViz view). [VERIFY in the lab]
- **Into the MEB** — route the rover lead through the antenna opening and red plate. Check
  clearance and strain relief. If a plug must be fitted after routing, confirm that the plug
  matches the slim cable and test the completed link.

## 4. Emergency stop

The team uses the rover power button as the physical drive stop. Switching off the rover
removes drive power and Wi-Fi. The separately powered NUC, Jetson and arm remain energised.

The proposed safety supervisor calls `/aero/estop` after two seconds without an operator message
(`operator_link_timeout_s: 2.0`). This is the intended timeout. Measure the actual time to
standstill during a controlled link-loss test with the arm low and the area clear. Check access
to the rover button. Loss of arm power can release a held block.

## 5. Bill of materials (A1 and N1)

The line numbers and prices follow **Power & Network** in
`2026_12_18_Team2_CWKDesign_BillOfMaterials_v06.xlsx`. Lines 3 and 4 use DigiKey UK estimates
checked on 14 December 2026. The other team quotes date from 8 December. Prices exclude delivery.
Retail prices were converted to ex VAT. Confirm prices and university purchasing routes before ordering.

| # | Item | Why this one | Supplier, order code | Qty | Unit £ ex VAT | Line £ ex VAT |
|---|---|---|---|---|---|---|
| 1 | [Anker Prime 26K 300W (A110A)](https://www.anker.com/uk/products/a110a-anker-prime-26k-300w-power-bank) | Payload supply | [Argos 780/4209](https://www.argos.co.uk/product/7804209) | 1 | 149.99 | 149.99 |
| 2 | [Adafruit 5452, 20 V, 5 A E-marked](https://www.adafruit.com/product/5452) | One lead per USB-C port | [The Pi Hut 5452](https://thepihut.com/collections/maker-store/products/20v-5a-usb-c-3-1-pd-to-5-5mm-barrel-jack-cable-1-2m-with-e-mark) | 2 | 5.21 | 10.42 |
| 3 | [Tensility 10-01094 inline socket, 5.5 × 2.5 mm, 915 mm, 18 AWG, 48 V DC, 8 A](https://www.tensility.com/products/10-01094) | USB-C 2 to the WAGO split | [DigiKey UK 839-10-01094-ND](https://www.digikey.co.uk/en/products/detail/tensility/10-01094/3507716) | 1 | 2.85 | 2.85 |
| 4 | [Tensility 10-03914 plug, 5.5 × 2.5 × 9.5 mm, 915 mm, 20 AWG, 48 V DC, 7 A](https://www.tensility.com/products/10-03914) | WAGO split to Jetson J16 | [DigiKey UK 839-10-03914-ND](https://www.digikey.co.uk/en/products/detail/tensility-international-corp/10-03914/14308756) | 1 | 2.97 | 2.97 |
| 5 | [WAGO 221-413, three-way, pack of 10](https://www.wago.com/gb/installation-terminal-blocks-and-connectors/splicing-connector-with-levers/p/221-413) | One for positive and one for return | [RS 883-7548](https://uk.rs-online.com/web/p/terminal-blocks/8837548) | 1 | 5.36 | 5.36 |
| 6 | [Mean Well DDR-60G-12, 9–36 V to 12 V, 5 A](https://www.meanwell.com/Upload/PDF/DDR-60/DDR-60-SPEC.PDF) | 12 V arm supply | [RS 175-7796](https://uk.rs-online.com/web/p/dc-dc-converters/1757796) | 1 | 38.80 | 38.80 |
| 7 | [CLB-JL-8111, 5.5 × 2.1 mm, 12 V, 5 A max.](https://docs.rs-online.com/c7b2/0900766b8168eb6e.pdf#page=2) | 12 V arm only. Confirm fit | [CPC CN21422](https://cpc.farnell.com/clever-little-box/clb-jl-8111/dc-barrel-plug-2-1x5-5mm-push/dp/CN21422) | 1 | 2.73 | 2.73 |
| 8 | [TP-Link LS1005G](https://www.tp-link.com/uk/business-networking/soho-switch-unmanaged/ls1005g/) | Four devices, one spare port | [RS 275-3530](https://uk.rs-online.com/web/p/network-switches/2753530) | 1 | 17.98 | 17.98 |
| 9 | [Electrovision T115DK, eight tips](https://static.electrovision.co.uk/downloads/publications/leadsdec25up/leadsdec25up.pdf#page=4) | Switch supply. Confirm tip | [CPC CS37504](https://cpc.farnell.com/electrovision/t115dk/usb-to-dc-plug-set/dp/CS37504) | 1 | 3.23 | 3.23 |
| 10 | [StarTech N6PAT50CMGRS, slim Cat6, 0.5 m](https://media.startech.com/cms/pdfs/n6pat50cmgrs_datasheet.pdf) | One per onboard computer | [RS 196-3837](https://uk.rs-online.com/web/p/cat6-cables/1963837) | 4 | 3.63 | 14.52 |
| 11 | [VELCRO VEL-OW64140, 20 mm × 25 m](https://uk.rs-online.com/web/p/hook-loop-tapes/1985461) | S1 for the bank and S2 for the switch and carrier | [RS 198-5461](https://uk.rs-online.com/web/p/hook-loop-tapes/1985461) | 1 | 40.64 | 40.64 |
| 12 | [RND 455-00578, Ø8 mm, pack of 100](https://uk.rs-online.com/web/p/anti-slip-pads/0491974) | Power-bank saddle ID21a | [RS 491-974](https://uk.rs-online.com/web/p/anti-slip-pads/0491974) | 1 | 11.43 | 11.43 |
| 13 | [RS PRO TS35 × 7.5 mm DIN rail, 100 mm cut to 52 mm](https://uk.rs-online.com/web/p/din-rails/2258317) | Converter bracket ID21b | [RS 225-8317](https://uk.rs-online.com/web/p/din-rails/2258317) | 1 | 3.53 | 3.53 |

**Estimated total** — £304.45 ex VAT or **£365.34 including 20% VAT**. This leaves £134.66
against the £500 guide. The estimate includes the full strap roll. Check lab stock first.

The lab can supply 0.75 mm² two-core wire, RJ45 plugs, a crimper and cable ties at no extra cost.

**Optional charger** — If the lab has no suitable USB-C PD charger of at least 65 W, allow
£37.11 ex VAT for the [StarTech 165LU-USB-C-CHARGER, 65 W](https://media.startech.com/cms/pdfs/165lu-usb-c-charger_datasheet.pdf)
([RS 847-693](https://uk.rs-online.com/web/p/ac-dc-adapters/0847693)). Including the charger brings the estimate to **£341.56 ex VAT
or £409.87 including VAT**. Charging time depends on the negotiated power and battery state.

## 6. Next steps

1. Check the fitted battery, arm adaptor and switch before ordering. Review branch protection
   and confirm that the proposed parts can be sourced through the university.
2. Check the interfaces in §2.5. Record voltage and current during simultaneous boot, lidar
   start-up and a loaded lift with all three bank outputs active. Check for resets and dropouts.
3. Follow the [network setup guide](../../../hardware/networking/README.md). Verify ROS 2
   discovery, the laptop return route and the loss-of-link response in §4.
4. Weigh the complete payload. Run a 25-minute mission moving three blocks, one per trip.
   Record minimum voltage, peak current, energy used and remaining charge on both supplies.
   Compare the measured results with §2.4 and the P2 target.
5. During the same 25-minute run, record the temperatures and compare them with the limits in §2.7.
