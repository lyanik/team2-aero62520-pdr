# RPLidar A2M12 characterisation (Team 2, 20 Nov 2026)

Bench tests of the lidar we fitted to the robot, run by the team in the lidar lab (Lab 2 of the
Robotic Systems course) on 20 Nov 2026. The lidar was on the bench, not on the robot, with a flat
board placed at 180° in the lidar's own frame. Data were recorded with
`ros2 topic echo /scan --csv --full-length` (driver `rplidar_ros`, `angle_compensate` off).

Files in this folder:
- `lidar_lab2_20261120_raw.zip`, the 39 raw CSV recordings (one row per scan)
- `lab2_analysis.py`, the analysis (`python3 lab2_analysis.py <csv folder> <output folder>`); rerun on 15 Dec and it reproduces `results.json`
- `results.json`, all numbers below
- `exp1_distance.png`, `exp2_material.png`, `exp3_angle.png`, `exp4_translucent.png`, `diag_4m.png`, the plots

## Results

**General.** About 14 scans per second and ≈1,100 beams per turn (≈0.33° apart). The minimum
range of 0.15 m worked. Three 2 m recordings over about 45 minutes read between 2.003 and 2.026 m.

**Experiment 1, distance (white board, face-on).**

| Set distance | Measured mean | Bias | Repeatability (1 σ) | Returns lost |
|---|---|---|---|---|
| 0.15 m | 0.164 m | +14 mm | 0.3 mm | 4 % |
| 0.2 m | 0.204 m | +4 mm | 0.7 mm | 3 % |
| 0.3 m | 0.310 m | +10 mm | 0.4 mm | 4 % |
| 0.5 m | 0.510 m | +10 mm | 0.4 mm | 4 % |
| 1 m | 1.007 m | +7 mm | 1.3 mm | 4 % |
| 2 m | 2.016 m | +16 mm | 3.5 mm | 4 % |
| 3 m | 3.041 m | +41 mm | 2.2 mm | 5 % |
| 6 m | 6.189 m | +189 mm | 17 mm | 10 % |
| 4 m, 8 m | not usable | | | 88 %, 68 % |

The board was mostly not seen at 4 m and 8 m. `diag_4m.png` shows other objects in the scene
around 4 m, so the 4 m result is a setup problem rather than a limit of the sensor. Spread grows
roughly in proportion to distance (fit from 0.2 to 6 m, σ ∝ d^0.98).

**Experiment 2, dark surface.** A black board reads the same distance as a white one (within
≈10 mm at 1 and 2 m) but is noisier (σ ≈5.6 mm against 1.0 mm at 1 m).

**Experiment 3, angled surface (board at 2 m).** Returns fall as the board turns away. White
gives ≈48 returns per scan face-on, 38 at 45°, 28 at 60° and 15 at 75°. Black gives only 12 at 45°
and 8 at 75°, and at 75° its points scatter (≈190 mm about the fitted line).

**Experiment 4, see-through and thin sheets (1 m).** A clear plastic lid is mostly invisible.
On its own, 35 % of beams return from it. With a board 2 m behind it, 30 % of beams reach the
board through the lid and none return from the lid; turned to 30° or 60°, no beams return at all.
Paper is seen 95 % of the time face-on and at 30°, and 86 % at 60°.

## What this means for the design

- Up to 3 m, distances are good to a few centimetres, which is enough for the costmaps and SLAM in the lab arena.
- Dark or angled bins and platforms give few returns, and clear objects can be missed. This supports assumption A15 and is why depth from the RealSense is proposed for obstacles the lidar misses.
- Still to test with the lidar fitted on the robot: the blocked angles behind the pillars, and that the turned-round mount (yaw π) is right in RViz (decision log, 30 Nov).
