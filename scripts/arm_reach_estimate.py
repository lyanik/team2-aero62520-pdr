"""Estimate how far the myCobot 280 Pi can reach along the floor.

Samples random joint angles within the joint limits, keeps poses where the
gripper points (nearly) straight down with its tip at grasp height, and
reports the largest horizontal distance from the arm's base axis (joint 1).
DH parameters are from the UoM Leo Rover guide, Task 7. Random sampling
slightly underestimates the true maximum.

Usage: python3 scripts/arm_reach_estimate.py
"""
import numpy as np

# (d, a, alpha, offset) in mm and rad
DH = [(131.22, 0, np.pi / 2, 0), (0, -110.4, 0, -np.pi / 2), (0, -96, 0, 0),
      (63.4, 0, np.pi / 2, -np.pi / 2), (75.05, 0, -np.pi / 2, np.pi / 2),
      (45.6, 0, 0, 0)]
LIMITS = np.radians([165, 165, 165, 165, 165, 175])

GRIPPER_LENGTH = 110   # mm, flange to pad tips (label size 110 x 90 x 60 mm)
BASE_HEIGHTS = (0, 210, 230)  # mm, arm mounting face above the floor
GRASP_HEIGHT = 15      # mm, middle of a 30 mm cube


def tip_and_axis(q):
    T = np.eye(4)
    for (d, a, alpha, offset), qi in zip(DH, q):
        th = qi + offset
        ct, st, ca, sa = np.cos(th), np.sin(th), np.cos(alpha), np.sin(alpha)
        T = T @ np.array([[ct, -st * ca, st * sa, a * ct],
                          [st, ct * ca, -ct * sa, a * st],
                          [0, sa, ca, d],
                          [0, 0, 0, 1]])
    tip = T @ np.array([0, 0, GRIPPER_LENGTH, 1])
    return tip[:3], T[:3, 2]


def main():
    rng = np.random.default_rng(0)
    samples = rng.uniform(-LIMITS, LIMITS, size=(400000, 6))
    samples[:, 0] = 0
    down = []
    for q in samples:
        tip, z_axis = tip_and_axis(q)
        if z_axis[2] < -0.97:  # within about 14 degrees of straight down
            down.append(tip)
    tips = np.array(down)
    radial = np.hypot(tips[:, 0], tips[:, 1])
    for base in BASE_HEIGHTS:
        ok = np.abs(tips[:, 2] + base - GRASP_HEIGHT) < 6
        if ok.any():
            print(f'Base {base} mm above floor: reach about {radial[ok].max():.0f} mm '
                  'from the base axis')
        else:
            print(f'Base {base} mm above floor: cannot reach the floor')


if __name__ == '__main__':
    main()
