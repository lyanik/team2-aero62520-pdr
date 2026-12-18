# Mechanical design review: evidence used (3 Dec 2026)

What the review branch took as authoritative, where sources disagreed, and what is still assumed.
Results: [`assembly_checks.md`](assembly_checks.md) (generated), fit tests:
[`assembly_fit_tests.md`](assembly_fit_tests.md), decision: [decision log, 3 Dec review](../../decisions/decision_log.md).

## Evidence classes

| Class | Used for |
|---|---|
| **Measured** (lab notes, READMEs) | Rover plate top 196 mm and back edge −305 mm; M5 grid; battery bay edge ≈31 mm left of centre and its three hand screws; NUC 38 mm on its feet, 0.528 kg; lidar scan window 37 mm, 0.196 kg; arm inserts 10 deep on a 45 mm square; table and base plate as fitted (25 Nov: arm holes re-drilled Ø6, 3 of 10 base-plate screws not fitted) |
| **Manufacturer / official model** | Arm base housing 98.5 × 92.6 × 80.9 and URDF chain (Elephant Robotics); RealSense 90 × 25 × 25, rear M3 3 deep (Intel); switch 90 × 72 × 23 (TP-Link); bank 159.9 × 62.7 × 38 (Anker); Jetson board 100 × 79 × 21 incl. feet (NVIDIA); rover 6.5 kg, ≈5 kg payload, axles (Fictionlab, `leo_description`) |
| **Assumption** | Jetson mounting-hole pattern, hole size and underside (placeholders); kit envelope 103 × 90.5 × 35 (JetsonHacks); rover CoM between the axles, height unknown; cable diameters; port positions on the bank, NUC rear, switch, Jetson, arm; buck converter and splitter sizes; plate right edge ≈ −94 mm |
| **Proposed change** | Camera bracket v05, rear deck v06, stack carrier v01, bank saddle v01, cable routes CR-01 Rev B |

## Contradictions found and how they were resolved

| Topic | Sources | Taken |
|---|---|---|
| Camera bracket lowest point | README: 10 mm above the scan; generator docstring: 4 mm | CAD: **4.2 mm** (bracket); low-head bolt 6.1; a socket-head bolt would be 3.5 |
| Bolt into the camera | README ≈3.7 mm | CAD: 4.0 mm |
| Arm screw to acrylic edge | CAD 58.0 mm; holes re-drilled Ø6 on 25 Nov | Laser-cut file 58.0; re-drill shifts it ≤0.8 mm → slots ±2 mm, no measurement needed |
| NUC overhang behind the plate | Docs ≈35 mm; script used −310 | ≈42 mm from the measured −305 edge |
| Rear deck v05 gusset | Generator vs basket tray | 5 mm overlap → fixed in v06 |
| Jetson size | NVIDIA 100 × 79 × 21; JetsonHacks 103 × 90.5 × 35 | Board from NVIDIA, envelope from JetsonHacks (worst case); measure |
| Arm base orientation in the scene | Docs: turned 180°, ports forwards; `cad_scene.py` drew the square side at the back | Scene fixed (square side forwards) |
| Payload mass | Docs 4.15 kg | ≈4.55 kg with new mounts, fasteners, 0.4 kg cables (estimate) and cargo |
| PR #26 sheets | Schematic, "not to scale"; mount concepts only | Replaced by CR-01 Rev B; concepts turned into CAD where the evidence allowed |
