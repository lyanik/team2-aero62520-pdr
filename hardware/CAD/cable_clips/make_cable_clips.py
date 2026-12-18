"""Printed table-edge cable clip (v03, 3 Dec): no glue, no new holes.

Needs: pip install cadquery
Run:   python make_cable_clips.py   (writes table_edge_clip_v03 .step and .stl next to this script)

table_edge_clip_v03: pushes onto the 10 mm acrylic table's edge; an open loop underneath (or on
top, turned over) holds the cables along the edge. Print lying flat (the U on the bed): the jaws
bend within the layers, not across them. 100 % infill, no supports, PLA or PETG.

v03 (3 Dec): loop 8 -> 12 mm, for the arm's Ethernet + the RealSense USB together (≈11 mm).
v02 (3 Dec, print check; only PLA in stock): jaw gap 10.0 mm with 0.4 mm bumps at the tips, so
pushing it on bends each jaw ≈0.4-0.6 mm (≈1 % strain, safe in PLA) for a 10.0-10.4 mm sheet. v01
(9.9 mm gap, 0.6 mm bumps) bent each jaw up to ≈1 mm on a thick sheet. The v01 pillar clip is
dropped: snapping it sideways over the steel hex spreads its arms ≈1.5 mm, which cracks PLA; cable
ties round the pillars do the same job.
"""
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent
H = 8.0  # clip height (thickness as printed)
WALL = 2.0
LOOP_D, LOOP_OPEN = 12.0, 5.5  # cable loop: inner diameter and snap-in opening
BUMP = 0.4  # bump radius at each jaw tip (it stands 0.4 mm into the gap)


def loop_at(x, y=0.0, down=False):
    """Open ring for cables centred at (x, y); its opening faces +X, or -Y if down."""
    ring = cq.Workplane("XY").center(x, y).circle(LOOP_D / 2 + WALL).circle(LOOP_D / 2).extrude(H)
    gap = (cq.Workplane("XY").center(x, y - LOOP_D / 2).rect(LOOP_OPEN, LOOP_D) if down
           else cq.Workplane("XY").center(x + LOOP_D / 2, y).rect(LOOP_D, LOOP_OPEN)).extrude(H)
    return ring.cut(gap)


def table_edge_clip():
    t = 10.0  # jaw gap: the acrylic's nominal thickness (the bumps grip)
    depth = 12.0
    u = (cq.Workplane("XY").polyline([(0, 0), (depth + WALL, 0), (depth + WALL, t + 2 * WALL), (0, t + 2 * WALL),
                                      (0, t + WALL), (depth, t + WALL), (depth, WALL), (0, WALL)]).close().extrude(H))
    # small bumps at the jaw tips so it clicks on
    for y in (WALL, t + WALL):
        u = u.union(cq.Workplane("XY").center(1.0, y).circle(BUMP).extrude(H))
    loop = loop_at((depth + WALL) / 2, -(LOOP_D / 2 + WALL) + 0.5, down=True)  # opening faces away from the table
    return u.union(loop)


if __name__ == "__main__":
    for name, part in {"table_edge_clip_v03": table_edge_clip()}.items():
        cq.exporters.export(part, str(OUT / f"{name}.step"))
        cq.exporters.export(part, str(OUT / f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
        bb = part.val().BoundingBox()
        print(f"{name}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
