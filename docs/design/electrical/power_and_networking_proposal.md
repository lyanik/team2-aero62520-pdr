# Power and Networking: Proposal for the PDR (updated 8 Dec 2026)

> **Superseded.** Use [power_and_networking_proposal_v02.md](power_and_networking_proposal_v02.md) (14 Dec 2026, thermal section added 16 Dec). Kept only as a record of the 8 Dec version.

**Status:** proposal for the Preliminary Design Review (CWK4). Staff have set two "secret
challenges" for the PDR: **powering the payload on board** and **networking every computer
together**. The brief (8 Dec) asks us to propose a solution and a Bill of Materials (BoM) for any
extra parts, working towards about **£500** (not a strict limit), sourced in the UK, preferably
from **RS, Farnell or CPC**. Staff want to see how we select components and justify the design,
approached as if from scratch.

**How this document is laid out:** requirements (§1) → options and how we scored them (§2, §3)
→ the chosen design, its power budget and its protection (§2.3–§2.6) → the network (§3) →
e-stop (§4) → the parts list with UK order codes and prices (§5).

**Team decisions:** **one power bank** on the robot (Option A1, 3 Dec), the **Jetson Orin Nano
runs the vision** alongside the NUC, robot LAN through a switch (N1). **Nothing is ordered yet:**
§5 is what we will order through the university next semester. Until then everything runs from
its mains adapter on the bench. Connector sizes and ratings were checked against the makers'
specifications and prices on the suppliers' pages on 8 Dec 2026. Items marked [VERIFY] can only be
checked on the robot once the parts arrive.

## 1. Requirements

### 1.1 What has to be powered and connected

| Device | Power input | Load (our estimate) | Network |
|---|---|---|---|
| Intel NUC 12 Pro (NUC12WSKi7) | **12–20 V DC ±5 %**, jack for a **5.5 × 2.5 mm** plug, centre positive, 10 A max; the i7 ships with a 120 W 20 V adapter ([Intel TPS §4.1.1.5, Table 1](https://www.intel.com/content/dam/support/us/en/documents/intel-nuc/NUC12WS_TechProdSpec.pdf)) | 15–40 W, ≈60 W short peaks | Built-in gigabit Ethernet |
| myCobot 280 Pi | **12 V, 3–5 A, plug 5.5 × 2.1 mm** ([Elephant 280 Pi docs, first installation](https://docs.elephantrobotics.com/docs/mycobot_280_pi_en/2-BasicSettings/4.FirstTimeInstallation/4-FirstTimeInstallation.html)); power input 12 V 5 A ([product parameters](https://docs.elephantrobotics.com/docs/mycobot_280_pi_en/1-ProductInformation/2.ProductParameter/2-ProductParameters.html)). Its USB-C port powers only the Raspberry Pi, not the arm | 8 W still, 10–20 W moving, 60 W peak | Its own Raspberry Pi, Ethernet; fixed `10.3.14.59` |
| NVIDIA Jetson Orin Nano Developer Kit (vision) | DC jack, **9–20 V**, 5.5 × 2.5 mm; bundled 19 V adapter ([NVIDIA guide](https://docs.nvidia.com/jetson/orin-nano-devkit/user-guide/latest/howto.html)) | 7–25 W (25 W mode) | Gigabit Ethernet |
| RealSense D435i | 5 V over USB from the Jetson | ≈2 W (inside the Jetson's figure) | USB to the Jetson |
| RPLidar | 5 V over USB from the NUC | ≈3 W (inside the NUC's figure) | USB to the NUC |
| Leo Rover 1.8 | Own battery, 11.1 V ≈55 Wh, **8 A max for the whole rover** ([electronics README](../../../hardware/electronics/README.md)) | motors | Raspberry Pi 4: Wi-Fi access point + one RJ45 port inside the electronics box (MEB) |
| TP-Link LS1005G switch (new) | **5 V 0.6 A** ([TP-Link](https://www.tp-link.com/uk/business-networking/soho-switch-unmanaged/ls1005g/)); TP-Link's 5 V 0.6 A adapter has a **3.5 × 1.35 mm** plug ([TP-Link support](https://community.tp-link.com/en/home/forum/topic/708242)) | ≤3.7 W | — |
| Operator laptop | Mains | — | Rover Wi-Fi |

### 1.2 What the solution must do

**Must (pass/fail):**

- **P1** Supply the NUC with 12–20 V, the Jetson with 9–20 V and the arm with 12 V at up to 5 A, all at once.
- **P2** Run the whole payload for the **25 min mission** at its peak load, with at least 50 % energy margin (tests, retries, a cold battery).
- **P3** Keep the total payload under the rover's **≈5 kg** limit.
- **P4** Be safe to build, use and charge in the university lab: no exposed lithium cells, protected against short circuit and over-current, nothing that needs a lithium-pack safety approval.
- **P5** Not draw on the rover's own battery (8 A limit shared with the motors; motor current dips would reboot the NUC).
- **N1** Put the rover Pi, NUC, arm Pi and Jetson on one network so ROS 2 discovery works between all four, with the arm's commands and the camera data on a wired link.
- **N2** Let the operator laptop reach the robot without a cable while it drives.

**Should (scored):** low mass, little build time, low cost, parts from RS, Farnell or CPC, the
power state of charge visible at a glance, easy to swap or charge between runs.

## 2. Power

### 2.1 Options considered

| Option | What it is |
|---|---|
| **A1** | **One high-power USB-C Power Delivery (PD) power bank.** Cables with a trigger chip ask the bank for a fixed 20 V; a 20 → 12 V converter feeds the arm. |
| A2 | Two USB-C PD banks: bank 1 for the NUC, Jetson and switch; bank 2 for the arm on a 12 V trigger cable. |
| B | Custom **4S Li-ion pack** (14.4 V nominal, 16.8 → ≈13 V) with a BMS, main fuse, a fuse per branch, XT60 connectors and a balance charger; the NUC and Jetson straight off the pack, the arm through a 12 V converter. |
| B2 | Custom **4S LiFePO₄ pack** (12.8 V nominal, 14.6 → ≈10 V): safer chemistry, but its voltage falls below the NUC's 12 V minimum for the last part of a charge, so the NUC would need a boost converter. |
| C | The rover's own battery through a Leo PowerBox. |

### 2.2 Selection

Option C fails **P5** (55 Wh and 8 A shared with the motors) and was rejected. B and B2 pass the
must-haves only once a lithium-pack safety approval (**P4**) is obtained, so they were scored with
that cost included. Scores are 1 (poor) to 5 (best); the weighted total is out of 5.

| Criterion (weight) | A1 one bank | A2 two banks | B 4S Li-ion | B2 4S LiFePO₄ |
|---|---|---|---|---|
| Safety in the lab (30 %): certified cells, BMS and charger built in | 5 | 5 | 2 | 3 |
| Run-time margin (20 %) | 4 | 5 | 5 | 4 |
| Mass (20 %) | 4 | 2 | 4 | 2 |
| Build and integration effort (15 %) | 4 | 5 | 1 | 2 |
| Cost (15 %) | 4 | 3 | 4 | 3 |
| **Weighted score** | **4.30** | 4.10 | 3.15 | 2.85 |

**A1 chosen.** A bank has the cells, protection (BMS), charger and charge display built in and
certified, so we build no lithium pack. A2 doubles the run time we don't need (A1 already gives
more than twice the mission's energy, §2.4) for ≈0.6 kg more and brackets beside the moving
rockers. A custom pack is cheaper per Wh but adds the safety approval, a fire-safe charging bag and
the most wiring time; it is the fallback if staff prefer it.

**Choosing the bank.** It needs two USB-C ports that can each give **20 V at 5 A (100 W)** at the
same time (the NUC on one, the Jetson and arm on the other), close to the **100 Wh** limit (more
energy per kg; above 100 Wh a bank needs special handling), and a display. The **Anker Prime 26K
300W (A110A)** has two 140 W USB-C ports, 300 W in total, 20 V⎓5 A on each port, 99.75 Wh, ≈600 g
and a built-in screen. None of RS, Farnell or CPC stocks a USB-C PD bank of this power (their
banks stop at about 20–65 W), so it comes from a UK retailer (Argos, Currys or Anker UK).

### 2.3 Chosen design (A1)

```
                     Anker Prime 26K 300W (99.75 Wh)
   USB-C 1 ── 20 V PD cable (5 A) ──────────────────────────────► NUC  (12–20 V)
   USB-C 2 ── 20 V PD cable (5 A) ─► 2.5 mm socket → terminals
                                        │
                                  WAGO 221-413 (+) and (−)
                                   ├─► 2.5 mm plug → Jetson Orin Nano (9–20 V)
                                   └─► Mean Well DDR-60G-12 (in 9–36 V)
                                          12 V 5 A out ─► 5.5 × 2.1 mm plug → myCobot 280 Pi
   USB-A ──── USB → 5 V cable, 3.5 × 1.35 mm tip ─────────────────► TP-Link LS1005G switch
```

- **USB-C 1 → NUC.** A PD cable with a built-in trigger asks for a fixed 20 V; the NUC accepts
  12–20 V, so it needs nothing else. Intel ships the i7 with a 120 W adapter, sized for the whole
  kit including devices powered from its USB and Thunderbolt ports; ours powers only the lidar from
  USB, so its ≈60 W peaks sit inside the port's 100 W. The cable must be **5 A and e-marked**: without the e-marker
  a PD source limits the cable to 3 A (60 W), below the NUC's peaks.
- **USB-C 2 → Jetson and arm.** One 20 V PD cable ends in a 2.5 mm socket-to-terminal adaptor. Two
  3-way WAGO lever connectors (+ and −) split it: one branch to the Jetson through a 2.5 mm
  plug-to-terminal adaptor, the other to the arm's converter. Lever connectors are rated 24 A and
  can be undone; we found no ready-made 5.5 × 2.5 mm splitter from a UK supplier.
- **20 → 12 V converter: Mean Well DDR-60G-12** (8 Dec). It accepts **9–36 V**, gives
  **12 V 5 A (60 W)**, the arm's full rating (a 12 V trigger cable is limited to 3 A by PD), is 91 %
  efficient (typical, datasheet), fully enclosed, with short-circuit, over-load (constant current), over-voltage and
  input reverse-polarity protection. It is 52.5 × 90 × 54.5 mm and 216 g, and clips onto a 52 mm
  piece of DIN rail in a printed bracket in the arm table's front-right corner
  ([converter bracket v01](../../../hardware/CAD/arm_table/README.md)). The Mean Well RSD-60G-12
  (same input, output and protection, 128 × 60 × 25 mm, 290 g, £48.48) was picked first, but the
  mechanical check found no place on the table for it with more than ≈2 mm to spare; the DDR is
  smaller, 74 g lighter and £9.68 cheaper. Unbranded buck boards are lighter still but are not sold
  by RS, Farnell or CPC and have no rated protection or datasheet.
- **USB-A → switch.** The switch takes 5 V 0.6 A; the bank's USB-A port gives up to 22.5 W.
- **Wire:** 0.75 mm² two-core from lab stock for the short runs between the adaptors, the WAGOs
  and the converter (rated about 6 A; the most it carries is 5 A).

### 2.4 Power budget and run time

Same figures as the Electrical Design Optioneering v02 (Table 2). Estimated power at the bank's outputs;
each computer row includes its USB sensor. Arm loads of 15, 20 and 60 W are divided by an assumed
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

- **Usable energy:** 99.75 Wh × 0.85 (conversion losses and unavailable capacity, an assumption)
  ≈ **84.8 Wh**. Run time = 60 × 84.8 / total W.
- **Per port:** USB-C 2 reaches 91.7 W (4.58 A at 20 V) in the stress case, inside its 100 W (20 V ×
  5 A) but with only ≈8 W spare. USB-C 1 stays at 40 W; the NUC's short turbo peaks (up to ≈60 W)
  also fit inside its 100 W.
- **Mission:** the working case uses ≈30 % of the usable energy and the high-load case ≈45 %, so one
  bank meets **P2**. The stress case (arm at its full rating for the whole 25 min) still finishes,
  with ≈34 % left.
- The loads are estimates [VERIFY: log both USB-C ports during simultaneous boot, lidar spin-up and
  a loaded lift; read the bank's display over a 25 min run].

### 2.5 Protection and safety

- **Battery:** the bank's own BMS (over-charge, over-discharge, over-current, short circuit,
  temperature). No bare cells on the robot.
- **Each USB-C port:** a PD source supplies only what it agreed with the cable (here 5 A) and cuts
  out above it, so the port is the over-current protection for its branch. The wiring after it is
  rated above 5 A, so **no extra fuses** are needed on the 20 V side.
- **Arm branch:** the DDR-60G-12 limits its own output (constant-current over-load and short-circuit protection), so
  a jammed arm cannot pull more than about 6 A at 12 V.
- **Connectors:** all plugs keyed by barrel size and polarity (centre positive, as on every device's
  own adapter); the WAGOs and adaptor terminals are colour-coded red/black and checked with a
  meter before first power-up.
- **Charging:** off the robot, with a USB-C PD charger, never unattended. The bank is ≤100 Wh.
- **Checked against the makers' specifications (8 Dec):**
  1. NUC: 5.5 × 2.5 mm, 12–20 V ±5 %, centre positive (Intel). The 20 V PD cable fits.
  2. Arm: 12 V, 3–5 A, 5.5 × 2.1 mm (Elephant). The converter's 5 A covers the top of that
     range and the 2.1 mm plug adaptor fits.
  3. Jetson: 9–20 V, 5.5 × 2.5 mm (NVIDIA). The 2.5 mm plug adaptor fits.
  4. Switch: 5 V 0.6 A; TP-Link's adapter for its 5 V 0.6 A switches is 3.5 × 1.35 mm, one of
     the eight tips on the USB cable.
- **To test once the parts arrive [VERIFY]** (not in any datasheet):
  1. The arm's real current while moving, read on the bank's display.
  2. That the bank keeps the NUC's port on when another device is plugged in. Anker says the bank
     shares power between its ports as devices are connected, which could briefly reset a port. If
     it does, plug everything in before switching the NUC on.

### 2.6 Mounting

The bank lies flat on the arm table behind the arm's base, ports to the right, on rubber pads and
held by one hook-and-loop strap round it and the table (3 Dec), so it comes off to charge. The
WAGOs sit on the arm table's right strip; the converter stands upright on its DIN rail in the
printed converter bracket in the table's front-right corner, held by the front-right pillar's M6 screw. Cables run down the rear-right pillar
([layout](../mechanical/robot_layout.md), [cable route](../../../hardware/CAD/cable_clips/README.md)).
The bank is within the arm's reach, so it is a collision box in the arm's planning scene.
**Mass:** payload ≈4.75 kg with the converter and its bracket (`check_assembly.py`), ≈0.25 kg under the rover's ≈5 kg (**P3**).

## 3. Networking

### 3.1 Options and selection

| Option | What it is |
|---|---|
| **N1** | A small unmanaged gigabit switch on the robot: rover Pi, NUC, arm Pi and Jetson each on a cable; the laptop on the rover's Wi-Fi. |
| N2 | Everything on the rover's Wi-Fi (the NUC, arm Pi and Jetson join its access point). |
| N3 | No switch: USB-Ethernet dongles on the NUC, one per computer, with the NUC routing between them. |

| Criterion (weight) | N1 switch | N2 Wi-Fi only | N3 dongles on the NUC |
|---|---|---|---|
| Latency and reliability (35 %) | 5 | 2 | 3 |
| Setup effort (20 %) | 4 | 4 | 2 |
| Power draw (15 %) | 4 | 5 | 3 |
| Mass and space (15 %) | 4 | 5 | 3 |
| Cost (15 %) | 4 | 5 | 3 |
| **Weighted score** | **4.35** | 3.75 | 2.80 |

**N1 chosen.** N2 fails requirement N1: the arm's commands and the camera data would go over the
rover Pi's Wi-Fi, which is not a strong access point, and drops would stop the arm. It stays as
the fallback. N3 uses up the NUC's USB ports (the lidar needs one) and makes the NUC a router.

**Choosing the switch:** unmanaged (no setup), gigabit, **5 V USB-powerable** so it can run from
the bank's USB-A port with no converter, fanless, small. The **TP-Link LS1005G** is 5 ports,
5 V 0.6 A (3.7 W max), 90 × 72 × 23 mm, from RS. Five ports: four computers and one spare for a
laptop on a cable when debugging.

### 3.2 Design

- **Wiring:** rover Pi (inside the MEB), NUC, arm Pi and Jetson → switch, on four 0.5 m slim Cat6
  leads (slim for a tight bend radius on the pillar).
- **Addresses:** static IPs on one subnet, set with Netplan: rover Pi `eth0` **10.3.14.1**, arm
  **10.3.14.59**, NUC **10.3.14.60**, Jetson **10.3.14.61**. One subnet, so ROS 2 discovery works
  between all four; the NUC is also the robot's **time server (chrony)**. Setup guide and config:
  [`hardware/networking/`](../../../hardware/networking/README.md).
- **Operator laptop:** on the rover's Wi-Fi, a different subnet from the wired one. For ROS 2
  discovery across the two, `ROS_STATIC_PEERS` (Jazzy) is set to the NUC's address on the laptop
  and the laptop's on the NUC. Only light traffic crosses Wi-Fi (e-stop, mission state, a light
  RViz view). [VERIFY in the lab]
- **Into the MEB:** through the unused Wi-Fi antenna hole (blue cap) or a hole drilled in our MEB
  cover. The antenna hole is smaller than an RJ45 plug, so the bare cable goes through and a plug
  is crimped on inside (crimper and RJ45 plugs from lab stock).

## 4. Emergency stop

The **rover's own power button** is the physical e-stop (lecturer, Lab 10, 2 Dec): it cuts the
drive at once. The NUC and the arm are on the bank, so:

- switching the rover off also drops its Wi-Fi; the operator panel goes quiet and after **2 s**
  the safety supervisor engages the software e-stop (`/aero/estop`, `operator_link_timeout_s: 2.0`)
  and stops the arm;
- the arm's own power switch is the hardware fallback (cutting it makes the arm go limp: stow it
  low first).

No extra parts are needed for the e-stop.

## 5. Bill of materials (A1 + N1, to order next semester)

Prices from the supplier's page on 8 Dec 2026. RS, Farnell and CPC list prices without VAT; the
bank's retail price includes VAT (£179.99 → £149.99 ex VAT). The same table, with formulas, is
the **"Power & Network"** sheet of the BoM spreadsheet
(`2026_12_18_Team2_CWKDesign_BillOfMaterials_v02.xlsx`).

| # | Item | Why this one | Supplier, order code | Qty | Unit £ ex VAT | Line £ ex VAT |
|---|---|---|---|---|---|---|
| 1 | Anker Prime Power Bank 26K 300W (A110A) | §2.2 | [Argos 780/4209](https://www.argos.co.uk/product/7804209) (or Anker UK, Currys) | 1 | 149.99 | 149.99 |
| 2 | USB-C PD → 5.5 × 2.5 mm barrel cable, 20 V, 5 A e-marked (Adafruit 5452) | Fixed 20 V for the NUC; one for the Jetson + arm | [Pimoroni](https://shop.pimoroni.com/) / [The Pi Hut](https://thepihut.com/) | 2 | 5.21 | 10.42 |
| 3 | 2.5 mm DC socket → 2-way terminal, 5 A (CLB-JL-8114) | End of the 20 V cable into the split | [CPC CN21425](https://cpc.farnell.com/clever-little-box/clb-jl-8114/dc-barrel-socket-2-5x5-5mm-push/dp/CN21425) | 1 | 2.76 | 2.76 |
| 4 | 2.5 mm DC plug → 2-way terminal, 5 A (CLB-JL-8113) | Into the Jetson | CPC CN21423 | 1 | 2.91 | 2.91 |
| 5 | WAGO 221-413 lever connectors, 3-way (pack of 10) | Splits 20 V (+ and −) | [RS 883-7548](https://uk.rs-online.com/web/p/terminal-blocks/8837548) | 1 | 5.36 | 5.36 |
| 6 | Mean Well DDR-60G-12, 9–36 V → 12 V 5 A | §2.3; fits the table (RSD-60G-12 did not) | [RS 175-7796](https://uk.rs-online.com/web/p/din-rail-power-supplies/1757796) | 1 | 38.80 | 38.80 |
| 6a | Steel DIN rail TS35 × 7.5, 100 mm (cut to 52 mm, 2 holes drilled) | Holds the converter in its printed bracket | [RS 225-8317](https://uk.rs-online.com/web/p/din-rails/2258317) | 1 | 3.53 | 3.53 |
| 7 | 2.1 mm DC plug → 2-way terminal, 5 A (CLB-JL-8111) | Into the arm | CPC CN21422 (alt. Farnell 2381873, CLB-JL52, pack of 10, £8.33) | 1 | 2.73 | 2.73 |
| 8 | TP-Link LS1005G 5-port gigabit switch | §3.1 | [RS 275-3530](https://uk.rs-online.com/web/p/network-switches/2753530) | 1 | 17.98 | 17.98 |
| 9 | USB-A → 5 V DC barrel cable, 8 tips incl. 3.5 × 1.35 mm, 3 A (T115DK) | Switch from the bank's USB-A | CPC CS37504 | 1 | 3.23 | 3.23 |
| 10 | Slim Cat6 patch lead, 0.5 m (StarTech N6PAT50CMGRS) | Four computers → switch | [RS 196-3837](https://uk.rs-online.com/web/p/cat6-cables/1963837) | 4 | 3.63 | 14.52 |
| 11 | VELCRO One-Wrap back-to-back strap, 20 mm × 25 m | Bank and NUC stack (≈1.7 m used); skip if the lab has some | [RS 198-5461](https://uk.rs-online.com/web/p/hook-loop-tapes/1985461) | 1 | 40.64 | 40.64 |
| 12 | Rubber non-slip pads, Ø8 mm (pack of 100) | Under the bank, between NUC, switch and Jetson | [RS 491-974](https://uk.rs-online.com/web/p/anti-slip-pads/0491974) | 1 | 11.43 | 11.43 |
| | **Total** | | | | | **£304.30 ex VAT (≈£365.16 inc VAT)** |

**From lab stock (no cost):** 0.75 mm² two-core wire, RJ45 plugs and crimper, cable ties.

**Optional:** a USB-C PD charger for the bank if the lab has none ≥65 W: StarTech 65 W USB-C PD
(20 V 5 A), [RS 847-693](https://uk.rs-online.com/web/p/ac-dc-adapters/0847693), £37.11 ex VAT
(charges the bank in about 1.5–2 h). With it the total is **£341.41 ex VAT (≈£410 inc VAT)**,
inside the £500 guide.

## 6. Next steps

1. Order through the university next semester; until then everything runs from mains adapters.
2. When the parts arrive: check polarity with a meter, then run the two tests in §2.5.
3. Set up the robot LAN and test ROS 2 between all four computers ([setup guide](../../../hardware/networking/README.md)).
