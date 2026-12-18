"""Lidar base plate for the arm table over the lidar (v03, agreed 11 Nov), plus an assembly for checking.

Needs: pip install cadquery
Run:   python make_arm_table.py   (writes .step and .stl files next to this script)

The lidar sits low on the rover plate, and the arm sits on a 10 mm acrylic table held up by
4 steel pillars above it (decision log, 11 Nov). The acrylic table is cut from
arm_table_lasercut_v03.dxf (make_arm_table_lasercut.py); the under-table camera bracket and cradle come
from make_camera_bracket.py and the bank saddle from make_bank_saddle.py; this script makes:

- lidar_base_v03 (PETG): bolts to the rover grid (10 x M5 x 16 from the top). Carries the lidar
  (4 x M3 x 10 from underneath, at most 4 mm into the lidar), the 4 pillars (M6 stud through the
  plate into a captive M6 nut underneath), and 2 captive M5 nuts at the back for the lift-off
  basket deck.
- Pillars (bought): 4 x M6 x 60 male-female steel hex spacers, 10 mm stud.

Axes: origin on the FRONT EDGE of the rover's top plate, on the centre line; X forwards, Y left,
Z up, z = 0 on the top of the rover plate (196 mm above the floor).

Heights above the rover plate: base plate top 13, scan plane 13 + 37 = 50 (about 246 mm above
the floor), lidar top 54, pillar top / table underside 73 (19 mm above the lidar), arm base 83
(about 279 mm above the floor).
"""
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent

# --- rover grid: M5 nuts (Lab 7), 18.5 mm across, rows at 87/102/117/132 mm, front row at 23 mm ---
COLS = [-74.0 + i * 18.5 for i in range(9)]
BOLTS = ([(x, COLS[i]) for x in (-87.0, -117.0) for i in (1, 3, 5, 7)]
         + [(-23.0, COLS[1]), (-23.0, COLS[7])])  # front row: only the outer two, clear of the lidar
ROVER_HOLE = 6.0  # M5 clearance with ±0.5 mm of float, so all 10 screws line up
ROVER_CB_D, ROVER_CB = 9.6, 5.5  # M5 socket head 8.5 x 5; M5 x 16 then goes 8.5 mm into the nuts

# --- lidar (RPLidar A2M12: 76 mm diameter, 41 mm tall, scan window 37 mm above its base) ---
LIDAR_X, LIDAR_Y, LIDAR_D, LIDAR_H, LIDAR_SCAN = -40.0, 0.0, 76.0, 41.0, 37.0
LIDAR_HOLE_SQ = 42.0  # 4 x M3, measured 4 Nov
M3_HOLE, M3_CB_D, M3_CB = 3.4, 6.2, 4.0  # leaves 6 mm: M3 x 10 goes 4 mm into the lidar

# --- pillars: M6 x 60 male-female spacers, 10 mm stud ---
PILLARS = [(-12.0, 85.0), (-12.0, -85.0), (-128.0, 85.0), (-128.0, -85.0)]
PILLAR_L = 60.0
M6_HOLE, M6_NUT_AF, M6_NUT_POCKET = 6.5, 10.3, 5.3

# --- base plate ---
BASE_T, PAD_T, PAD_D = 10.0, 3.0, 16.0  # underside relieved 3 mm (rover screw heads), pads at bolts
BASE_X = (-152.0, -1.0)
BASE_Y = 93.0  # half width: the rover plate is about 188 mm wide
DECK_NUTS = [(-145.0, 40.0), (-145.0, -40.0)]  # captive M5 nuts for the basket deck's thumb screws
DECK_HOLE, M5_NUT_AF, M5_NUT_POCKET = 5.5, 8.3, 4.3

# --- acrylic table (for the assembly only; the part itself is the DXF) ---
TABLE_T = 10.0
TABLE_X = (-140.0, 80.5)
TABLE_Y = (-114.0, 95.0)

BASE_TOP = PAD_T + BASE_T
TABLE_Z = BASE_TOP + PILLAR_L


def box(x0, x1, y0, y1, z0, t, r=8.0):
    return (cq.Workplane("XY").workplane(offset=z0).center((x0 + x1) / 2, (y0 + y1) / 2)
            .rect(abs(x1 - x0), abs(y1 - y0)).extrude(t).edges("|Z").fillet(r))


def holes(body, pts, d, z0, depth):
    return body.cut(cq.Workplane("XY").workplane(offset=z0).pushPoints(pts).circle(d / 2).extrude(depth))


def hex_pockets(body, pts, af, z0, depth):
    return body.cut(cq.Workplane("XY").workplane(offset=z0).pushPoints(pts)
                    .polygon(6, af / 0.866).extrude(depth))


def lidar_base():
    b = box(*BASE_X, -BASE_Y, BASE_Y, PAD_T, BASE_T)
    for x, y in BOLTS:  # feet: pads at the bolts, the rest of the underside clears screw heads
        b = b.union(cq.Workplane("XY").center(x, y).circle(PAD_D / 2).extrude(PAD_T + 0.01))
    b = holes(b, BOLTS, ROVER_HOLE, 0, BASE_TOP)  # rover bolts, counterbored from the top
    b = holes(b, BOLTS, ROVER_CB_D, BASE_TOP - ROVER_CB, ROVER_CB)
    h = LIDAR_HOLE_SQ / 2  # lidar screws, counterbored from underneath
    lp = [(LIDAR_X + dx, LIDAR_Y + dy) for dx in (-h, h) for dy in (-h, h)]
    b = holes(b, lp, M3_HOLE, 0, BASE_TOP)
    b = holes(b, lp, M3_CB_D, PAD_T, M3_CB)
    b = b.cut(cq.Workplane("XY").workplane(offset=BASE_TOP - 0.6).center(LIDAR_X, LIDAR_Y)
              .circle(LIDAR_D / 2 + 0.5).circle(LIDAR_D / 2 - 0.5).extrude(0.6))  # lidar outline
    b = holes(b, DECK_NUTS, DECK_HOLE, 0, BASE_TOP)  # basket deck: M5 hole + nut pocket underneath
    b = hex_pockets(b, DECK_NUTS, M5_NUT_AF, PAD_T, M5_NUT_POCKET)
    b = holes(b, PILLARS, M6_HOLE, 0, BASE_TOP)  # pillars: M6 hole + nut pocket underneath
    return hex_pockets(b, PILLARS, M6_NUT_AF, PAD_T, M6_NUT_POCKET)


if __name__ == "__main__":
    parts = {"lidar_base_v03": lidar_base()}
    for name, part in parts.items():
        cq.exporters.export(part, str(OUT / f"{name}.step"))
        cq.exporters.export(part, str(OUT / f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
        bb = part.val().BoundingBox()
        print(f"{name}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
              f"{part.val().Volume() / 1000:.0f} cm3")
    # assembly with simple stand-ins for the acrylic table, lidar and pillars, for checking clearances
    table = box(*TABLE_X, *TABLE_Y, TABLE_Z, TABLE_T)
    lidar = (cq.Workplane("XY").workplane(offset=BASE_TOP).center(LIDAR_X, LIDAR_Y)
             .circle(LIDAR_D / 2).extrude(LIDAR_H))
    pillars = (cq.Workplane("XY").workplane(offset=BASE_TOP).pushPoints(PILLARS)
               .polygon(6, 10 / 0.866).extrude(PILLAR_L))
    asm = (cq.Assembly().add(parts["lidar_base_v03"], name="lidar_base", color=cq.Color("gray"))
           .add(table, name="acrylic_table", color=cq.Color("white"))
           .add(cq.importers.importStep(str(OUT / "camera_bracket_v05.step")), name="camera_bracket", color=cq.Color("gray"))
           .add(cq.importers.importStep(str(OUT / "bank_saddle_v01.step")), name="bank_saddle", color=cq.Color("green"))
           .add(cq.importers.importStep(str(OUT / "camera_cradle_v01.step")), name="camera_cradle", color=cq.Color("gray"))
           .add(cq.importers.importStep(str(OUT / "converter_bracket_v01.step")), name="converter_bracket", color=cq.Color("green"))
           .add(lidar, name="lidar", color=cq.Color("black"))
           .add(pillars, name="pillars", color=cq.Color("gray")))
    asm.save(str(OUT / "arm_table_assembly_v05.step"))
    print(f"scan plane {BASE_TOP + LIDAR_SCAN:.0f} mm above the plate, lidar top {BASE_TOP + LIDAR_H:.0f}, "
          f"table underside {TABLE_Z:.0f}, arm base {TABLE_Z + TABLE_T:.0f}")
