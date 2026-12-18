"""Stack carrier v02 (9 Dec: switch stops run down to the bed, no floating start over the windows; v01 3 Dec review): network switch + Jetson over the NUC, carried by the deck's towers.

Needs: pip install cadquery
Run:   python make_stack_carrier.py   (writes stack_carrier_v02.step only)

RELEASED 9 Dec 2026. The Jetson hole pattern and hole size come from NVIDIA's carrier board design
files (P3768 A04, Allegro layout, symbol MECH_RECT_01000X00790_HOLES_C, "MOUNTING_HOLE"): board
100 x 79 mm (outline x -4..96, y -17..62), four non-plated Ø2.75 mm corner holes (M2.5) at
x 0 / 92, y 0 / 58, i.e. 4 mm in from the two short edges and the edge opposite the I/O edge, and
17 mm in from the I/O edge (the RJ45 and USB edge). (Two more Ø2.75 holes at x 86 give the old
Jetson Nano 86 x 58 pattern; not used.)
Underside: the carrier board's bottom side carries the two M.2 Key-M slots (TE 1-2199230-5,
4.2 mm high) and the Key-E Wi-Fi slot, so with a card fitted the lowest part is ≈6-7 mm below the
PCB; JETSON_UNDERSIDE = 7.0 is taken as the design value. The standoff length is still chosen at the
bench (board must clear strap + switch by >= 2 mm); the carrier's geometry does not depend on it.

What it is: an open frame plate (3.5 mm) lying on the four towers of rear_deck_v06, 2 mm above
the NUC's lid, so no load goes through the NUC, the Jetson's connectors, fan or heatsink.
- Location: a 7 x 3 key on each tower top drops through a slot in the carrier (x and y located).
- Retention: strap S2 (20 mm hook-and-loop) runs under the deck, up the NUC's sides, through the
  carrier's two side slots and over the switch; two releasable cable ties (T3) lash the carrier's
  front cross bar to the front towers' tie slots.
- Switch (TP-Link LS1005G, 90 x 72 x 23, TP-Link): flat on the carrier, 72 along x, inside four
  low L corner stops; the middle of every face stays open, so its ports face whichever way they do.
- Jetson Orin Nano developer kit above the switch on four M2.5 brass standoffs screwed into heat-set
  inserts in Ø7 bosses; standoff length chosen at the bench from the measured underside (the
  strap and the switch must clear the board's lowest part by >= 2 mm). Its I/O edge faces the
  robot's right, towards the cable run.
Robot frame as every Aero part: origin on the rover plate's front edge, x forwards, y left,
z up, z = 0 on the rover plate's top.

Print: flat, underside on the bed (stops and bosses up), no supports, 3 walls,
25 % infill, PETG (it sits over the NUC and under the Jetson: PLA softens near 60 °C).
"""
from pathlib import Path

import cadquery as cq

import make_rear_deck as rd

OUT = Path(__file__).parent
RELEASED = True

PLATE_T = 3.5
Z0 = rd.TOWER_TOP  # 45: underside on the towers, 2 mm over the NUC
KEY_GAP = 0.2  # per side round the towers' keys
X_FRONT = rd.TOWER_XS[0] + rd.TOWER_L / 2 + 2.0  # front edge 2 mm past the front towers (-235)
X_BACK = -341.0  # rear cantilever over the NUC (its back -346.8): room for the rear standoffs
Y_RIGHT = rd.TOWER_Y[0][0] - 1.0  # -100
Y_LEFT = rd.TOWER_Y[1][1] + 1.0  # 24 (battery bay measured from ≈31; margin line 25)
FRAME = 9.0  # frame and rib width

# switch: TP-Link figures, not measured
SW = (72.0, 90.0, 23.0)  # x, y, z
SW_C = ((rd.NUC_FRONT + rd.NUC_BACK) / 2 + 2.0, (rd.NUC_Y[0] + rd.NUC_Y[1]) / 2)  # (-286.3, -38)
SW_GAP, STOP_T, STOP_H, STOP_ARM = 0.6, 2.0, 6.0, 12.0

# Jetson Orin Nano developer kit. Board 100 x 79 (NVIDIA: "100 x 79 x 21 mm"); kit envelope with the
# fan 103 x 90.5 x 35 (JetsonHacks). Holes and size from NVIDIA's P3768 A04 layout (9 Dec).
J_C = SW_C  # board centre over the switch
J_BOARD = (100.0, 79.0)
# NVIDIA P3768 A04 layout: holes at board x 0/92, y 0/58; board centre at (46, 22.5); the I/O edge (board y = -17)
# faces the robot's right (-y), board x along robot x. Offsets from the board centre, robot frame:
JETSON_HOLES = [(dx, dy) for dx in (-46.0, 46.0) for dy in (-22.5, 35.5)]
JETSON_HOLE_D = 2.75  # non-plated, M2.5
JETSON_UNDERSIDE = 7.0  # M.2 slots on the underside (4.2 mm connectors) with cards fitted: ≈6-7 mm; check at the bench
BOSS_D, BOSS_H, INSERT_D = 7.0, 5.0, 3.6  # M2.5 heat-set insert (M2.5 x 4, Ø3.5-3.6 hole) in a Ø7 boss
STRAP_X, STRAP_W, STRAP_T = rd.STRAP_XS[0], 22.0, 2.5  # S2 band over the switch
SLOT_T = 4.0  # side slots for S2


def box(x0, x1, y0, y1, z0, h):
    return cq.Workplane("XY").box(abs(x1 - x0), abs(y1 - y0), h).translate(((x0 + x1) / 2, (y0 + y1) / 2, z0 + h / 2))


def carrier():
    c = box(X_BACK, X_FRONT, Y_RIGHT, Y_LEFT, Z0, PLATE_T)
    # open frame: two windows either side of the strap band / standoff ribs (airflow, mass)
    xs = [STRAP_X - STRAP_W / 2 - 2, STRAP_X + STRAP_W / 2 + 2]
    hx = [J_C[0] + dx for dx, _ in JETSON_HOLES[::2]]  # standoff columns
    win_x = [(min(hx) + BOSS_D / 2 + 2, xs[0]), (xs[1], X_FRONT - FRAME)]
    win_x = [(a, b) for a, b in win_x if b - a > 8]
    for x0, x1 in win_x:
        c = c.cut(box(x0, x1, Y_RIGHT + FRAME + SLOT_T + 3, Y_LEFT - FRAME - SLOT_T - 3, Z0 - 1, PLATE_T + 2))
    # S2 strap slots near both side edges
    for y0, y1 in ((Y_RIGHT + 2, Y_RIGHT + 2 + SLOT_T), (Y_LEFT - 2 - SLOT_T, Y_LEFT - 2)):
        c = c.cut(box(STRAP_X - STRAP_W / 2, STRAP_X + STRAP_W / 2, y0, y1, Z0 - 1, PLATE_T + 2))
    # slots for the towers' keys
    kx, ky, _ = rd.KEY
    for tx in rd.TOWER_XS:
        for ty0, ty1 in rd.TOWER_Y:
            yc = (ty0 + ty1) / 2
            c = c.cut(box(tx - kx / 2 - KEY_GAP, tx + kx / 2 + KEY_GAP, yc - ky / 2 - KEY_GAP, yc + ky / 2 + KEY_GAP, Z0 - 1, PLATE_T + 2))
    # tie slots in the front cross bar, over the front towers (releasable ties K1, K2)
    for ty0, ty1 in rd.TOWER_Y:
        yc = (ty0 + ty1) / 2
        for dx in (-5.0, 5.0):
            c = c.cut(box(rd.TOWER_XS[0] + dx - 1.5, rd.TOWER_XS[0] + dx + 1.5, yc - 2.5, yc + 2.5, Z0 - 1, PLATE_T + 2))
    # switch corner stops
    zt = Z0 + PLATE_T
    sx0, sx1 = SW_C[0] - SW[0] / 2 - SW_GAP, SW_C[0] + SW[0] / 2 + SW_GAP
    sy0, sy1 = SW_C[1] - SW[1] / 2 - SW_GAP, SW_C[1] + SW[1] / 2 + SW_GAP
    for xe, sx in ((sx0, -1), (sx1, 1)):
        for ye, sy in ((sy0, -1), (sy1, 1)):
            # v02: stops run down to the plate's underside, so the parts over the windows start on the bed
            c = c.union(box(xe, xe + sx * STOP_T, ye + sy * STOP_T, ye - sy * STOP_ARM, Z0, PLATE_T + STOP_H))
            c = c.union(box(xe + sx * STOP_T, xe - sx * STOP_ARM, ye, ye + sy * STOP_T, Z0, PLATE_T + STOP_H))
    # standoff bosses with heat-set insert holes (NVIDIA P3768 hole pattern)
    for dx, dy in JETSON_HOLES:
        c = c.union(cq.Workplane("XY").circle(BOSS_D / 2).extrude(BOSS_H).translate((J_C[0] + dx, J_C[1] + dy, zt)))
        c = c.cut(cq.Workplane("XY").circle(INSERT_D / 2).extrude(BOSS_H + 1).translate((J_C[0] + dx, J_C[1] + dy, zt + 0.5)))
    return c.clean()


def stack_boxes():
    """Envelopes for the checks: switch, strap over it, Jetson board + kit envelope."""
    zt = Z0 + PLATE_T
    sw = box(SW_C[0] - SW[0] / 2, SW_C[0] + SW[0] / 2, SW_C[1] - SW[1] / 2, SW_C[1] + SW[1] / 2, zt, SW[2])
    strap = box(STRAP_X - 10, STRAP_X + 10, SW_C[1] - SW[1] / 2, SW_C[1] + SW[1] / 2, zt + SW[2], STRAP_T)
    jb = zt + SW[2] + STRAP_T + 2.0 + JETSON_UNDERSIDE  # board underside
    board = box(J_C[0] - J_BOARD[0] / 2, J_C[0] + J_BOARD[0] / 2, J_C[1] - J_BOARD[1] / 2, J_C[1] + J_BOARD[1] / 2, jb, 1.6)
    kit = box(J_C[0] - 103 / 2, J_C[0] + 103 / 2, J_C[1] - 90.5 / 2, J_C[1] + 90.5 / 2, jb, 35.0 - 5.0)
    standoff_len = jb - (zt + BOSS_H)
    return dict(switch=sw, strap=strap, board=board, kit=kit, board_z=jb, standoff_len=standoff_len)


if __name__ == "__main__":
    c = carrier()
    cq.exporters.export(c, str(OUT / "stack_carrier_v02.step"))
    if RELEASED:
        cq.exporters.export(c, str(OUT / "stack_carrier_v02.stl"), tolerance=0.02, angularTolerance=0.1)
    bb, v = c.val().BoundingBox(), c.val().Volume()
    st = stack_boxes()
    print(f"stack_carrier_v02 ({'RELEASED' if RELEASED else 'NOT released, STEP only'}): "
          f"x {bb.xmin:.1f}..{bb.xmax:.1f}, y {bb.ymin:.1f}..{bb.ymax:.1f}, z {bb.zmin:.1f}..{bb.zmax:.1f}; "
          f"{v / 1000:.1f} cm3 (≈{v / 1000 * 1.27 * 0.6:.0f} g PETG at ~60 % effective density)")
    deck = cq.importers.importStep(str(OUT / "rear_deck_v06.step"))
    nuc = box(rd.NUC_BACK, rd.NUC_FRONT, rd.NUC_Y[0], rd.NUC_Y[1], rd.DECK_T, rd.NUC_H)
    print(f"overlap with the deck {c.intersect(deck).val().Volume():.2f} mm3, with the NUC {c.intersect(nuc).val().Volume():.2f} mm3, "
          f"with the switch {c.intersect(st['switch']).val().Volume():.2f} mm3 (all must be 0)")
    print(f"gap carrier-NUC lid {Z0 - rd.DECK_T - rd.NUC_H:.1f} mm; switch top z {Z0 + PLATE_T + SW[2]:.1f}; "
          f"board underside z {st['board_z']:.1f} (underside allowance {JETSON_UNDERSIDE} mm); "
          f"standoff length ≈{st['standoff_len']:.1f} mm; kit top z {st['kit'].val().BoundingBox().zmax:.1f} "
          f"({196 + st['kit'].val().BoundingBox().zmax:.0f} mm above the floor)")
    print(f"carrier y {bb.ymin:.1f}..{bb.ymax:.1f}: left edge vs the battery bay's margin line (25) and measured edge (≈31)")
