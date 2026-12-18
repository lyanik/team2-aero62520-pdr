"""Laser-cutting file for the arm table: 10 mm acrylic (v03, 11 Nov).

Needs: pip install ezdxf
Run:   python make_arm_table_lasercut.py   (writes arm_table_lasercut_v03.dxf and an SVG preview)

The table is cut from one 10 mm acrylic sheet on the workshop's laser cutter (Laserscript
LS1690, RDWorks, DXF in mm). The lidar base plate and mast collar are 3D printed
(make_arm_table.py).

Pillar holes match lidar_base_v03 (make_arm_table.py); the arm holes were checked against the
arm's inserts with a printed template in Lab 7.
Two holes at the front-right corner are from the old mast collar (no longer used); they are already cut, so they stay in the file.
Layers: CUT (red, cut through), ENGRAVE (blue, light vector score: arm base outline, mast
outline and a front arrow, to help assembly; can be skipped).

Coordinates in the file: origin at the rover plate's front edge on the centre line, as in the
other scripts, then shifted so the sheet's bottom-left corner is at (0, 0). +X = forwards.
Clearance holes are drawn at their final size: the laser's kerf (≈0.2 mm) only makes them
slightly larger, which is fine for clearance holes.
"""
from pathlib import Path

import ezdxf

OUT = Path(__file__).parent

T = 10.0  # acrylic thickness
X0, X1 = -140.0, 80.5
Y0, Y1 = -114.0, 95.0
R = 8.0  # corner radius

ARM_HOLES = [(dx, dy) for dx in (-22.5, 22.5) for dy in (-22.5, 22.5)]  # M4 into the arm's inserts
PILLARS = [(-12.0, 85.0), (-12.0, -85.0), (-128.0, 85.0), (-128.0, -85.0)]  # M6 x 60 spacers
MAST = (45.0, -95.0)  # 20 x 20 extrusion: M5 up into its tapped end
COLLAR_HOLES = [(MAST[0] - 22.0, MAST[1]), (MAST[0] + 22.0, MAST[1])]  # old mast collar holes (already cut)
HOLES = ([(p, 4.3) for p in ARM_HOLES] + [(p, 6.5) for p in PILLARS] + [(MAST, 5.5)]
         + [(p, 4.3) for p in COLLAR_HOLES])
ARM_BASE = 155.0

SHIFT = (-X0, -Y0)


def s(x, y):
    return (x + SHIFT[0], y + SHIFT[1])


def rounded_rect(msp, x0, y0, x1, y1, r, layer):
    b = 0.41421356  # bulge for a 90 degree arc
    pts = [(x0 + r, y0, 0), (x1 - r, y0, b), (x1, y0 + r, 0), (x1, y1 - r, b),
           (x1 - r, y1, 0), (x0 + r, y1, b), (x0, y1 - r, 0), (x0, y0 + r, b)]
    msp.add_lwpolyline([(*s(x, y), bulge) for x, y, bulge in pts], format="xyb", close=True,
                       dxfattribs={"layer": layer})


def square(msp, cx, cy, a, layer):
    h = a / 2
    msp.add_lwpolyline([s(cx - h, cy - h), s(cx + h, cy - h), s(cx + h, cy + h), s(cx - h, cy + h)],
                       close=True, dxfattribs={"layer": layer})


def main():
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    doc.layers.add("CUT", color=1)  # red
    doc.layers.add("ENGRAVE", color=5)  # blue
    msp = doc.modelspace()

    rounded_rect(msp, X0, Y0, X1, Y1, R, "CUT")
    for (x, y), d in HOLES:
        msp.add_circle(s(x, y), d / 2, dxfattribs={"layer": "CUT"})

    square(msp, 0, 0, ARM_BASE, "ENGRAVE")
    square(msp, *MAST, 20.0, "ENGRAVE")
    msp.add_lwpolyline([s(MAST[0] - 30, MAST[1] - 15), s(MAST[0] + 30, MAST[1] - 15), s(MAST[0] + 30, MAST[1] + 15),
                        s(MAST[0] - 30, MAST[1] + 15)], close=True, dxfattribs={"layer": "ENGRAVE"})
    # arrow pointing forwards (+X), near the back edge
    ax, ay = -120.0, 0.0
    msp.add_lwpolyline([s(ax, ay), s(ax + 30, ay)], dxfattribs={"layer": "ENGRAVE"})
    msp.add_lwpolyline([s(ax + 22, ay + 6), s(ax + 30, ay), s(ax + 22, ay - 6)],
                       dxfattribs={"layer": "ENGRAVE"})

    dxf = OUT / "arm_table_lasercut_v03.dxf"
    doc.saveas(dxf)
    print("wrote", dxf, f"sheet {X1 - X0:.1f} x {Y1 - Y0:.1f} mm, {T:.0f} mm acrylic")

    # SVG preview (y flipped for screen)
    w, h = X1 - X0, Y1 - Y0
    el = []
    path = (f'M {R} 0 H {w - R} A {R} {R} 0 0 1 {w} {R} V {h - R} A {R} {R} 0 0 1 {w - R} {h} '
            f'H {R} A {R} {R} 0 0 1 0 {h - R} V {R} A {R} {R} 0 0 1 {R} 0 Z')
    el.append(f'<path d="{path}" fill="none" stroke="red" stroke-width="0.4"/>')
    for (x, y), d in HOLES:
        sx, sy = s(x, y)
        el.append(f'<circle cx="{sx}" cy="{h - sy}" r="{d / 2}" fill="none" stroke="red" stroke-width="0.4"/>')
    for cx, cy, a in [(0, 0, ARM_BASE), (*MAST, 20.0)]:
        sx, sy = s(cx - a / 2, cy + a / 2)
        el.append(f'<rect x="{sx}" y="{h - sy}" width="{a}" height="{a}" fill="none" stroke="blue" stroke-width="0.4"/>')
    sx0, sy0 = s(ax, ay)
    el.append(f'<path d="M {sx0} {h - sy0} h 30 m -8 -6 l 8 6 l -8 6" fill="none" stroke="blue" stroke-width="0.4"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" '
           f'viewBox="0 0 {w} {h}">' + "".join(el) + "</svg>")
    (OUT / "arm_table_lasercut_v03.svg").write_text(svg)


if __name__ == "__main__":
    main()
