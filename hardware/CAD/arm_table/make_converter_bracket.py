"""Converter bracket v01 for the arm table (8 Dec).

Needs: pip install cadquery
Run:   python make_converter_bracket.py   (writes converter_bracket_v01 .step and .stl next to this script)

Holds the arm's 20 -> 12 V converter, a Mean Well DDR-60G-12 (DIN-rail case 52.5 W x 90 H x
54.5 D mm, 216 g; Mean Well datasheet), UPRIGHT in the arm table's front-right corner, between
the arm's base housing and the table's right edge. It replaces the 3 Dec "buck converter on the
right strip" stand-in: the RSD-60G-12 picked on 8 Dec (128 x 60 x 25 mm) had no place on the
table with more than ≈2 mm to spare, so the converter changed to the DIN-rail DDR-60G-12.

The bracket is one printed part:
- a 3 mm FOOT lying on the acrylic (x 6..38, y -112..-53);
- a 4 mm vertical PANEL at its rear (x 6..10) carrying a 52 mm piece of steel TS35 x 7.5 DIN
  rail (cut from RS 225-8317, two Ø4.5 holes drilled 30 mm apart) on 2 x M4 x 12 into M4 nuts
  trapped in the panel; the converter clips onto the rail facing forwards (terminals at the front);
- two side GUSSETS outside the converter's width;
- a 2 mm TAB under the front-right pillar's M6 screw (pillar 2, x -12, y -85): the screw goes
  through the tab, so the bracket is clamped by hardware that is already there. The existing
  M6 x 20 still engages 6.4 mm of the pillar's thread (an M6 x 25 would bottom out in its 10 mm).
One screw is enough to stop it turning: clamped by hand (≈0.5 kN) with friction ≈0.3 at r ≈6 mm it
resists ≈0.9 N·m, against ≈0.03 N·m from the 0.25 kg converter + rail 60 mm out at 2 m/s².
Clip C2 (x 41..49) stays a separate clip, in front of the foot.
Fitting: undo pillar 2's M6 screw, slide the tab under it, refit the screw with its washer, clip
the converter on the rail. No new holes in the acrylic.

Frame (as every Aero CAD script): origin on the rover plate's front edge, x forwards, y left,
z up, z = 0 on the rover plate; table top z = 83, right edge y = -114, front edge x = 80.5.
Print: foot on the bed, no supports, 4 walls, 40 % infill, PETG
(the converter runs warm; PLA softens at ≈55 °C).
"""
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent

TABLE_TOP, TABLE_EDGE_Y, TABLE_FRONT_X = 83.0, -114.0, 80.5
PILLAR2 = (-12.0, -85.0)  # front-right pillar (M6 x 20 + DIN 125 washer Ø12)
M6_HOLE = 6.5

DDR = (54.5, 52.5, 90.0)  # depth (x), width (y), height (z): Mean Well DDR-60 datasheet
RAIL_H, RAIL_W, RAIL_L = 7.5, 35.0, 52.0  # TS35 x 7.5, cut length
FOOT_T, TAB_T, PANEL_T, GUSSET_T = 3.0, 2.0, 4.0, 2.5
X_PANEL = 6.0  # panel rear face: 2 mm clear of clip C3's front face (x 4)
X_RAIL = X_PANEL + PANEL_T  # rail back
X_UNIT = X_RAIL + RAIL_H  # converter's back (DIN clip side)
X_FRONT = X_UNIT + DDR[0]  # converter's front face (terminals)
Y_UNIT = (-108.0, -108.0 + DDR[1])  # -108 .. -55.5
Z_UNIT = TABLE_TOP + FOOT_T + 4.0  # converter's bottom: 4 mm above the foot
RAIL_ZC = Z_UNIT + DDR[2] / 2  # rail centre at the converter's mid height [VERIFY its DIN clip position]
PANEL_TOP = RAIL_ZC + RAIL_W / 2 + 4.0
Y_BR = (Y_UNIT[0] - GUSSET_T, Y_UNIT[1] + GUSSET_T)  # bracket's y extent (gussets outside the unit)
FOOT_X = (X_PANEL, 38.0)  # clip C2 starts at x 41
TAB = ((-18.0, X_PANEL), (PILLAR2[1] - 7.0, PILLAR2[1] + 7.0))
RAIL_SCREWS_Y = (-81.75 - 15.0, -81.75 + 15.0)
M4_HOLE, M4_NUT_AF, M4_NUT_T = 4.5, 7.0, 3.4


def box(x0, x1, y0, y1, z0, h):
    return cq.Workplane("XY").box(abs(x1 - x0), abs(y1 - y0), h).translate(((x0 + x1) / 2, (y0 + y1) / 2, z0 + h / 2))


def bracket():
    z0 = TABLE_TOP
    b = box(FOOT_X[0], FOOT_X[1], TABLE_EDGE_Y + 2.0, Y_BR[1], z0, FOOT_T)  # foot
    b = b.union(box(TAB[0][0], TAB[0][1], TAB[1][0], TAB[1][1], z0, TAB_T))  # tab under pillar 2's screw
    b = b.union(box(X_PANEL, X_RAIL, Y_BR[0], Y_BR[1], z0, PANEL_TOP - z0))  # panel
    for y0 in (Y_BR[0], Y_UNIT[1]):  # gussets: triangles in the x-z plane, outside the converter
        g = (cq.Workplane("XZ", origin=(0, y0 + GUSSET_T, 0))
             .polyline([(X_RAIL, z0 + FOOT_T), (X_RAIL + 30.0, z0 + FOOT_T), (X_RAIL, z0 + 60.0)]).close()
             .extrude(GUSSET_T))
        b = b.union(g)
    # holes: M6 through the tab; M4 through the panel with nut pockets on its back face
    b = b.cut(cq.Workplane("XY").workplane(offset=z0 - 1).center(*PILLAR2).circle(M6_HOLE / 2).extrude(FOOT_T + 2))
    for y in RAIL_SCREWS_Y:
        b = b.cut(cq.Workplane("YZ").workplane(offset=X_PANEL - 1).center(y, RAIL_ZC).circle(M4_HOLE / 2).extrude(PANEL_T + 2))
        b = b.cut(cq.Workplane("YZ").workplane(offset=X_PANEL - 0.01).center(y, RAIL_ZC).polygon(6, M4_NUT_AF / 0.866)
                  .extrude(M4_NUT_T))
    return b.clean()


def rail():
    return box(X_RAIL, X_UNIT, -81.75 - RAIL_L / 2, -81.75 + RAIL_L / 2, RAIL_ZC - RAIL_W / 2, RAIL_W)


def converter():
    return box(X_UNIT, X_FRONT, Y_UNIT[0], Y_UNIT[1], Z_UNIT, DDR[2])


if __name__ == "__main__":
    b = bracket()
    cq.exporters.export(b, str(OUT / "converter_bracket_v01.step"))
    cq.exporters.export(b, str(OUT / "converter_bracket_v01.stl"), tolerance=0.02, angularTolerance=0.1)
    bb, v = b.val().BoundingBox(), b.val().Volume()
    print(f"converter_bracket_v01: x {bb.xmin:.1f}..{bb.xmax:.1f}, y {bb.ymin:.1f}..{bb.ymax:.1f}, z {bb.zmin:.1f}..{bb.zmax:.1f}; "
          f"{v / 1000:.1f} cm3 (≈{v / 1000 * 1.27:.0f} g PETG solid)")
    print(f"converter x {X_UNIT:.1f}..{X_FRONT:.1f} (front {TABLE_FRONT_X - X_FRONT:.1f} mm behind the table edge), "
          f"y {Y_UNIT[0]:.1f}..{Y_UNIT[1]:.1f}, z {Z_UNIT:.1f}..{Z_UNIT + DDR[2]:.1f}; rail centre z {RAIL_ZC:.1f}")
    print(f"overlap bracket/converter {b.intersect(converter()).val().Volume() if b.intersect(converter()).vals() else 0:.2f} mm3 (must be 0)")
