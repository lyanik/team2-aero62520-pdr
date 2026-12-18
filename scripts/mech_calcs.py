"""Calculations behind the mechanical design optioneering (PDR, 26 Nov).

Run from the repo root: python3 scripts/mech_calcs.py
Prints: scan-plane clearances, lidar angles blocked by the pillars, payload mass and centre of
mass, and the stiffness / strength of the arm table and pillars. Inputs are the measured sizes
(robot_layout.md §1) and the CAD parameters; estimates are marked as such.
Frame: x forwards from the rover plate's front edge, y left, z up from the plate top (196 mm
above the floor).
"""
from math import atan2, degrees, pi, sqrt

PLATE_Z = 196.0
SCAN = 50.0  # lidar scan plane above the plate (13 base plate + 37 window)
LIDAR = (-40.0, 0.0)
G = 9.81

print("== Heights above the floor and clearance to the scan plane (246 mm) ==")
items = {
    "Basket top, deck level with the lidar base plate (Lab 9 sketch)": 13 + 36.2,
    "Basket top, low deck (v01 and v02)": 5 + 36.2,
    "NUC on a deck level with the base plate (rejected 25 Nov)": 13 + 38,
    "NUC on the low deck (v04 27 Nov, v05/v06 3 Dec)": 5 + 38,
    "Stack carrier underside (v01, 2 mm over the NUC)": 45,
    "Thumb-screw flange": 18,
}
for k, z in items.items():
    print(f"  {k:62s} {PLATE_Z + z:6.1f} mm  clearance {SCAN - z:+5.1f} mm")

print("\n== Lidar angles blocked by the pillars (from straight ahead, 0 deg) ==")
for name, (x, y) in {"front pillars": (-12, 85), "rear pillars": (-128, 85)}.items():
    dx, dy = x - LIDAR[0], y - LIDAR[1]
    r = sqrt(dx * dx + dy * dy)
    half = degrees(atan2(5.8, r))  # hex 10 AF, across corners 11.5
    print(f"  {name:14s} at ±{degrees(atan2(dy, dx)):5.1f} deg, {r:5.0f} mm away, each blocks ≈{2 * half:3.1f} deg")
total = 2 * 2 * degrees(atan2(5.8, 89.4)) + 2 * 2 * degrees(atan2(5.8, 122.4))
print(f"  total blocked by the 4 pillars ≈{total:.0f} deg of 360 ({total / 3.6:.1f} %)")

print("\n== Payload mass and centre of mass (x) ==")
# name: (mass kg, x mm); measured (m), datasheet (d) or estimate (e)
mass = {
    "myCobot 280 Pi (d)": (0.86, 0.0),
    "gripper (e)": (0.15, 75.0),
    "RPLidar A2M12 (m)": (0.196, -40.0),
    "lidar base plate, PETG 5 walls 40 % (calc)": (0.23, -76.0),
    "pillars 4 x M6 x 60 (e)": (0.06, -70.0),
    "acrylic table 220.5 x 209 x 10 (calc)": (0.220 * 0.209 * 0.010 * 1190, -30.0),
    "under-table camera bracket v05 + cradle (calc, check_assembly.py)": (0.056, 95.0),
    "RealSense D435i (d)": (0.10, 103.0),
    "rear deck v06 (one piece, towers), PETG 25 % (calc)": (0.11, -250.0),
    "stack carrier v01 (calc; standoffs under screws)": (0.03, -288.0),
    "bank saddle v01 + pad (calc + e)": (0.02, -86.0),
    "basket rail + tray + inserts, PLA (calc)": (0.15, -193.0),
    "table-edge clips x 5 (calc)": (0.01, -20.0),
    "Intel NUC (m)": (0.528, -286.5),
    "cables (e, not weighed)": (0.40, -150.0),
    "1 power bank, Anker Prime 26K 300W, on the saddle (d)": (0.60, -86.05),
    "Mean Well DDR-60G-12 converter (d)": (0.216, 44.8),
    "converter bracket v01 (calc) + DIN rail + M4s + WAGO split (e)": (0.065, 10.0),
    "straps S1, S2, ties, pads (e)": (0.05, -150.0),
    "screws, nuts, washers (e)": (0.06, -100.0),
    "cargo: 3 blocks in the basket (e)": (0.06, -193.0),
    "Jetson Orin Nano dev kit (d, NVIDIA forum)": (0.176, -286.3),
    "network switch TP-Link LS1005G (e)": (0.10, -286.3),
}
M = sum(m for m, _ in mass.values())
xc = sum(m * x for m, x in mass.values()) / M
print(f"  total added mass ≈{M:.2f} kg (rover payload ≈5 kg); acrylic table {mass['acrylic table 220.5 x 209 x 10 (calc)'][0]:.2f} kg")
print(f"  payload centre of mass at x ≈{xc:.0f} mm; wheel axles at x +24.2 and −280.9 (official model), midpoint −128.4 mm")
print(f"  margin to the rover's ≈5 kg payload: ≈{5 - M:.1f} kg")
print(f"  -> offset from the wheelbase centre {xc + 128.4:+.0f} mm "
      f"({(xc + 128.4) / 305.1 * 100:+.0f} % of the 305 mm wheelbase)")
no_nuc = {k: v for k, v in mass.items() if "NUC" not in k and "deck" not in k and "basket" not in k}
m2 = sum(m for m, _ in no_nuc.values())
x2 = sum(m * x for m, x in no_nuc.values()) / m2
print(f"  without the rear items (NUC, deck, basket): x ≈{x2:.0f} mm ({x2 + 128.4:+.0f} mm from the centre)")

print("\n== Arm table and pillars: loads from the arm (estimates) ==")
m_arm, m_pay, reach = 0.86, 0.25, 0.28
M_static = m_arm * G * reach / 2 + m_pay * G * reach  # arm straight out, payload at full reach
M_dyn = 2.0 * M_static  # factor 2 for fast moves and stops
print(f"  base moment: arm straight out with 250 g ≈{M_static:.2f} N·m static, ≈{M_dyn:.1f} N·m with a x2 dynamic factor")
# acrylic table as a plate cantilevered from the front pillar line (x = -12) to the arm centre (x = 0)
E_pmma, b, t = 3000.0, 209.0, 10.0  # N/mm^2, mm
I = b * t ** 3 / 12
sigma = M_dyn * 1000 * (t / 2) / I
theta = M_dyn * 1000 * 12.0 / (E_pmma * I)
print(f"  acrylic table: I = {I:.0f} mm^4, bending stress ≈{sigma:.1f} MPa (PMMA ≈60–70 MPa: factor > 50)")
print(f"  tilt at the arm base ≈{degrees(theta):.3f} deg -> ≈{theta * 280:.2f} mm at full reach (280 mm)")
# pillars: hex 10 AF steel spacers, fixed-guided (both ends clamped)
s_af, d_hole, L, E_st = 10.0, 5.0, 60.0, 200000.0
I_hex = 5 * sqrt(3) / 144 * s_af ** 4 - pi * d_hole ** 4 / 64
k = 12 * E_st * I_hex / L ** 3
F_lat = m_arm * 5.0  # arm mass x 5 m/s^2 (fast move), sideways
print(f"  pillars: I = {I_hex:.0f} mm^4 each, lateral stiffness ≈{4 * k / 1000:.0f} kN/mm for all 4;"
      f" {F_lat:.1f} N sideways -> {F_lat / (4 * k) * 1000:.2f} µm (negligible)")
F_ax = M_dyn / 0.116
print(f"  rocking: {M_dyn:.1f} N·m over the 116 mm pillar spacing -> ≈{F_ax:.0f} N on a pillar pair "
      f"(≈{F_ax / 2:.0f} N each): far below an M6 screw's ≈5 kN and the nut pocket's pull-out")
print("  -> the stiff path is steel and acrylic; the compliant parts are the PETG plate under the nuts "
      "and the screw joints. Check by test: the arm doesn't sway on the pillars when it moves fast.")

print("\n== Rear deck v06: battery access and screws ==")
print("  battery access: loosen its 3 hand screws, slide it back, lift it out (basket fitted: pull the pin, slide the tray off first); nothing else moves")
print("  one 6 mm flange on the base plate's 13 mm back strip; M5 x 16 thumb screw: 6 flange + 10 into the plate"
      " -> tip 3 mm above the rover plate, full nut engagement; peg in the left-hand hole")
