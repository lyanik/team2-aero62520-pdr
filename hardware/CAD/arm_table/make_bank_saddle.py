"""Power-bank saddle v01 for the arm table (3 Dec, review).

Needs: pip install cadquery
Run:   python make_bank_saddle.py   (writes bank_saddle_v01 .step and .stl next to this script)

One Anker Prime 26K 300W power bank lies flat on the 10 mm acrylic arm table behind the arm's
base housing, ports to the robot's right (y-). The saddle is an OPEN frame lying on the acrylic:
- a 2 mm floor (perimeter strip + one cross rib) under the bank, with a 2 mm non-slip pad on it;
- four low L-shaped corner stops (6 mm above the pad) that stop the bank sliding in x and y but
  leave the middle of every face open (ports at the right end, any button or display on the sides);
- an ear at each end with TWO strap slots (front band and rear band). The 20 mm hook-and-loop
  strap S1 goes over the bank along y, through one slot at each end, round the table's side edges
  and under the table, so the strap captures saddle + bank to the table. Use the band AWAY from
  the bank's ports (check when the bank arrives: no plug may sit in the chosen band).
No new holes in the acrylic, no screws.

Sizes: bank 159.9 x 62.7 x 38 mm, Anker's published size for the model being bought (0.6 mm clearance per side).
Placement (robot frame, as every Aero part: origin on the rover plate's front edge, x forwards,
y left, z up, z = 0 on the rover plate; table top z = 83):
- rear stops 1 mm in front of the rear pillars' M6 washers (Ø12 at x -128, y +-85);
- front stops only at |y| > 55, so they stay clear of the arm's round base housing (r 46.3,
  rear at x ≈ -48 since the arm was turned 180°, Elephant Robotics model).

Print: floor on the bed, no supports, 3 walls, 20 % infill, PETG (PLA works; the bank runs warm
at high output).
"""
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent

TABLE_TOP, TABLE_Y = 83.0, (-114.0, 95.0)
PILLAR_REAR_X, PILLAR_Y, WASHER_R = -128.0, 85.0, 6.0  # M6 x 20 + DIN 125 washer (Ø12) on the rear pillars
ARM_HOUSING_R = 46.3  # round part of the arm's base housing (cad_scene.ARM_BASE)

BANK = (62.7, 159.9, 38.0)  # x (across the robot's length), y, z: Anker data, NOT measured
GAP = 0.6  # per side round the bank
FLOOR_T, PAD_T = 2.0, 2.0
STOP_T, STOP_H, STOP_ARM = 3.0, 6.0 + PAD_T, 16.0  # corner stops: thickness, height above the floor top, arm length
FRONT_STOP_MIN_Y = 55.0  # front stops only beyond |y| 55 (housing r 46.3)
RIM = 8.0  # floor strip under the bank's edges
STRAP_W, STRAP_SLOT_T = 22.0, 3.5  # slot for a 20 mm strap (~2 mm thick)
EAR_EXT = 8.0  # ear beyond the end stops: slot + rims

X_BACK_OUT = PILLAR_REAR_X + WASHER_R + 1.0  # -121.0: rear stops' outer face
X0 = X_BACK_OUT + STOP_T + GAP  # bank rear
X1 = X0 + BANK[0]  # bank front
Y0, Y1 = -BANK[1] / 2, BANK[1] / 2
XC = (X0 + X1) / 2
BANDS = (X0 + 14.0, X1 - 14.0)  # strap band centres: rear and front (each 22 wide)


def box(x0, x1, y0, y1, z0, h):
    return cq.Workplane("XY").box(abs(x1 - x0), abs(y1 - y0), h).translate(((x0 + x1) / 2, (y0 + y1) / 2, z0 + h / 2))


def saddle():
    xi0, xi1, yi0, yi1 = X0 - GAP, X1 + GAP, Y0 - GAP, Y1 + GAP  # inside of the stops
    z0 = TABLE_TOP
    # floor: perimeter strip + cross rib, under the bank
    f = box(xi0, xi1, yi0, yi1, z0, FLOOR_T).cut(box(xi0 + RIM, xi1 - RIM, yi0 + RIM, yi1 - RIM, z0 - 1, FLOOR_T + 2))
    f = f.union(box(xi0, xi1, -RIM / 2, RIM / 2, z0, FLOOR_T))
    # corner stops (L), on the floor's corners, outside the bank
    zs = z0
    for sy, ye in ((1, yi1), (-1, yi0)):
        for sx, xe in ((-1, xi0), (1, xi1)):
            if sx == 1 and FRONT_STOP_MIN_Y > STOP_ARM and abs(ye) - STOP_ARM < FRONT_STOP_MIN_Y:
                arm = abs(ye) - FRONT_STOP_MIN_Y  # front stops stay outside |y| 55
            else:
                arm = STOP_ARM
            # leg along x (end face) and leg along y (long face)
            f = f.union(box(xe, xe - sx * arm, ye, ye + sy * STOP_T, zs, FLOOR_T + STOP_H))
            f = f.union(box(xe, xe + sx * STOP_T, ye + sy * STOP_T, ye - sy * arm, zs, FLOOR_T + STOP_H))
            # floor under the stop's outer leg
            f = f.union(box(xe, xe + sx * STOP_T, ye + sy * STOP_T, ye - sy * arm, zs, FLOOR_T))
    # ears at both ends with two strap slots each (rear band, front band)
    for sy, ye in ((1, yi1 + STOP_T), (-1, yi0 - STOP_T)):
        ear = box(xi0 - STOP_T, xi1 + STOP_T, ye, ye + sy * EAR_EXT, z0, FLOOR_T)
        for bx in BANDS:
            ear = ear.cut(box(bx - STRAP_W / 2, bx + STRAP_W / 2, ye + sy * 2.0, ye + sy * (2.0 + STRAP_SLOT_T), z0 - 1, FLOOR_T + 2))
        f = f.union(ear)
        # end bar joining the two corner stops at floor level (stiffens the ear)
        f = f.union(box(xi0 - STOP_T, xi1 + STOP_T, ye - sy * STOP_T, ye, z0, FLOOR_T))
    return f.clean()


def bank():
    return box(X0, X1, Y0, Y1, TABLE_TOP + FLOOR_T + PAD_T, BANK[2])


if __name__ == "__main__":
    s = saddle()
    cq.exporters.export(s, str(OUT / "bank_saddle_v01.step"))
    cq.exporters.export(s, str(OUT / "bank_saddle_v01.stl"), tolerance=0.02, angularTolerance=0.1)
    bb, v = s.val().BoundingBox(), s.val().Volume()
    print(f"bank_saddle_v01: x {bb.xmin:.1f}..{bb.xmax:.1f}, y {bb.ymin:.1f}..{bb.ymax:.1f}, z {bb.zmin:.1f}..{bb.zmax:.1f}; "
          f"{v / 1000:.1f} cm3 (≈{v / 1000 * 1.27:.0f} g PETG solid)")
    print(f"bank x {X0:.1f}..{X1:.1f}, y {Y0:.1f}..{Y1:.1f}, top z {TABLE_TOP + FLOOR_T + PAD_T + BANK[2]:.1f}; "
          f"strap bands x {BANDS[0] - 10:.0f}..{BANDS[0] + 10:.0f} (rear) and {BANDS[1] - 10:.0f}..{BANDS[1] + 10:.0f} (front)")
    print(f"overlap with the bank {s.intersect(bank()).val().Volume():.2f} mm3 (must be 0); "
          f"ears within the table's y {TABLE_Y}: {TABLE_Y[0] < bb.ymin and bb.ymax < TABLE_Y[1]}")
