"""Rear deck v06 (3 Dec, review): one piece, NUC + carrier towers + basket rail, battery and its screws clear.

Needs: pip install cadquery
Run:   python make_rear_deck.py   (writes rear_deck_v06.step and .stl next to this script)

v06 changes from v05 (v05 was never printed; everything else is unchanged):
- the switch and Jetson no longer sit on the NUC's lid: four TOWERS beside the NUC (two each side,
  over the rover plate) carry the stack carrier (make_stack_carrier.py) 2 mm above the NUC, so no
  mounting load goes through the NUC, the Jetson's connectors, fan or heatsink;
- v05's two strap grooves (one 3 mm deep in the 5 mm plate where it overhangs the rover plate's
  back edge, leaving a 2 mm web) are replaced by ONE groove over the supported plate, between
  the towers, for strap S2 (deck + NUC sides + carrier + switch);
- the riser's gusset cut back to 1.7 mm: v05's 8 mm gusset overlapped the basket tray's front by 5 mm;
- a tie slot through each tower (ties K1/K2 lash the carrier's front to the front towers; cable
  ties T4/T5 hold the cable bundle to the right-hand towers), and the
  right edge widened 3 mm (to -100) so the right-hand towers stand on the deck.

The battery is swapped often. It is a whole box in the rover's rear-LEFT bay, its lid flush
with the top plate (photos 2 Dec). Its lid has three open slots, each round a screw that is
only LOOSENED for a swap: two at the FRONT end, the inner one at ≈(-153, +38) just behind the red
plate, and one at the BACK on a tab of the perforated MEB cover, ≈(-282, +37) (±5 mm). The bay
runs 152–305 mm behind the plate's front edge, from ≈31 mm left of the centre line to the left
edge. The deck keeps every part off the bay and leaves a screwdriver's path to its screws.

v05 replaced rear_deck_v04 + deck_bar_v01 (both printed badly on 2 Dec and were cut about) with
ONE part; v06 keeps that:
- a 5 mm plate right of the battery bay (y < 21.6), lying on the rover plate;
- a riser along its front edge up to the red base plate's top, and one 6 mm FLANGE across the
  red plate's back strip: an M5 x 16 thumb screw into the right-hand captive nut, and a Ø5 peg
  into the left-hand nut's hole so the deck can't turn (no screw head over the battery's
  front-inner screw). Printed flat; supports only under the flange and the peg;
- the NUC on the plate (top 43 mm above the plate = 239 mm above the floor, 7 mm under the
  lidar scan), four corner lips; towers for the stack carrier; one strap groove;
- the short basket rail (2 x M4 into nut pockets under the deck), rover Ethernet notch, groove
  and slot, and cable-tie slots along the right edge for the cables from the power bank.

Axes as in make_arm_table.py: origin on the FRONT EDGE of the rover's top plate, on the centre
line; X forwards, Y left, Z up, z = 0 on the top of the rover plate (196 mm above the floor).
"""
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent

# --- interfaces from make_arm_table.py (lidar base plate v03, table v03) ---
BASE_BACK_X = -152.0  # back edge of the lidar base plate
BASE_TOP = 13.0
DECK_NUTS = [(-145.0, 40.0), (-145.0, -40.0)]  # its captive M5 nuts
TABLE_TOP, TABLE_T, TABLE_BACK, TABLE_RIGHT = 83.0, 10.0, -140.0, -114.0
PILLAR_RR = (-128.0, -85.0)  # rear-right pillar (M6 screw through the table)
SCAN_Z = 50.0  # lidar scan plane above the rover plate (246 mm above the floor)

# --- battery bay (tape photos 30 Nov, re-measured 2 Dec; about +-3 mm): keep every part off it ---
HATCH_X = (-310.0, -152.0)  # back edge measured at -305; kept at -310 as a margin
HATCH_Y0 = 25.0  # its right-hand edge: measured ≈31 left of the centre line (2 Dec); 25 kept as a margin
HATCH_TAB = ((-158.0, -144.0), (25.0, 47.0))  # lid's front-inner slot
# screws loosened for every swap: keep a vertical screwdriver path clear of the deck AND the NUC.
# Front-inner: r 4.5 (tight: just behind the bar and the peg's pad). Rear-inner: r 8.
HATCH_SCREWS = [((-153.0, 38.0), 4.5), ((-282.0, 37.0), 8.0)]

# --- deck ---
DECK_T = 5.0
GAP = 0.3
DECK_FRONT = BASE_BACK_X - GAP  # -152.3
RIGHT_Y = (-100.0, 21.6)  # the whole deck at rover level: 3.4 mm clear of the hatch edge; right edge 6 mm past the plate (≈-94) for the NUC and towers
RISER_T, FL_T, FL_FRONT = 5.0, 6.0, -138.0  # riser behind the red plate; flange on its back strip
TRAY_FRONT = -160.0  # basket tray v03's front edge (rail at x -193, tray 66 long), lying on the deck
GUSSET = (DECK_FRONT - RISER_T) - TRAY_FRONT - 1.0  # 1.7 mm
FL_Y = (-52.0, 46.0)  # flange across the strip; its left end only reaches x -147 (hatch screw)
FL_LEFT_BACK = -147.0  # 5.5 mm clear of the front-inner hatch screw at x -153 (path r 4.5)
TAB_NUT = DECK_NUTS[1]  # right-hand nut (y -40): the one thumb screw (M5 x 16: 6 flange + 10 in the plate)
PEG_NUT = DECK_NUTS[0]  # left-hand nut (y +40): locating peg only
PEG_D, PEG_L, PAD_R = 5.0, 5.0, 3.5  # peg into the 5.5 mm hole, stops above the captive nut
M5_CLEAR = 5.5

# --- NUC (Intel NUC 12 Pro NUC12WSKi7, "K" chassis 117 x 112 x 37 per Intel; 2 Dec: v03 was drawn for
# 116 x 111 and the NUC sat on its lips), 117 mm along the robot, on the deck ---
NUC_L, NUC_W, NUC_H, NUC_GAP = 117.0, 112.0, 38.0, 0.5  # H includes its rubber feet (38 on its feet, 2 Dec); 0.5 gap: PLA prints inner sizes small
NUC_FRONT = -227.0 - 2.5 - 0.3  # front lips 1 mm behind the basket tray (x -226)
NUC_BACK = NUC_FRONT - NUC_L  # -345.8: ≈41 mm past the plate's back edge (measured at -305, 2 Dec)
NUC_Y = (-94.0, 18.0)  # as v05 (its deck edge was at -97): unchanged by widening the deck
LIP_T, LIP_H, LIP_ARM = 2.5, 9.0, 15.0  # 9 tall: the NUC stands ~3-4 mm up on rubber feet, so 4 mm lips barely reached its case
DECK_BACK = NUC_BACK - NUC_GAP - LIP_T  # -347.3
# towers for the stack carrier: beside the NUC, over the rover plate (back edge measured at -305), clear of
# the battery's rear hand screw (-282, +37); tops 2 mm above the NUC (38 on its feet, measured 2 Dec)
TOWER_XS, TOWER_L, TOWER_W = (-243.0, -292.0), 12.0, 4.5  # centres along x, length along x, thickness along y
TOWER_TOP = DECK_T + NUC_H + 2.0  # 45: carrier underside
TOWER_Y = ((NUC_Y[0] - NUC_GAP - TOWER_W, NUC_Y[0] - NUC_GAP), (NUC_Y[1] + NUC_GAP, NUC_Y[1] + NUC_GAP + TOWER_W))
KEY = (7.0, 3.0, 5.0)  # key on each tower top (x, y, height): locates the carrier through its slots
TIE_SLOT = (2.5, 5.0, 33.0)  # through each tower along y: 2.5 (x) x 5 (z) at z 33 (cable / carrier ties)
# ONE 20 mm strap S2 (deck + carrier + switch), in a groove over the supported plate, between the towers
STRAP_XS, STRAP_W, STRAP_DEPTH = [-268.0], 22.0, 3.0
PLATE_BACK = -305.0  # rover plate's back edge (measured 2 Dec)

# --- basket rail (basket/make_basket.py v03): tray centre at Y +37, rail 58 mm long ---
RAIL_X, TRAY_Y0 = -193.0, 37.0
RAIL_SCREWS = [(RAIL_X, TRAY_Y0 - 68.0), (RAIL_X, TRAY_Y0 - 24.0)]  # Y -31 and +13
M4_CLEAR, M4_NUT_AF, M4_NUT_T = 4.5, 7.2, 3.4

# --- rover Ethernet: flat cable from the Main Electronics Box hole (under the red base plate's
# back strip, ≈47 mm right of the centre line) runs in the base plate's 3 mm underside relief,
# then in this groove under the deck, and comes up through a slot just in front of the NUC ---
ETH_W, ETH_DEPTH = 12.0, 3.0
ETH_Y_IN, ETH_Y_RUN = -47.0, -69.0  # where it leaves the base plate; the band it runs back in
ETH_X_TURN, ETH_SLOT_X = -168.0, (-226.0, -221.0)
# ...or a normal round cable (≈6 mm) from wherever it ends up leaving the rover (the MEB's rear
# opening, a cable gland, or a USB-Ethernet adapter on the platform): it drops through an open
# notch in the deck's front edge and runs on the deck top in the same band to the same slot.
ETH_NOTCH = (DECK_FRONT, -166.0)  # x range, open at the front edge


def rect_box(x0, x1, y0, y1, z0, t):
    return (cq.Workplane("XY").workplane(offset=z0).center((x0 + x1) / 2, (y0 + y1) / 2)
            .rect(abs(x1 - x0), abs(y1 - y0)).extrude(t))


def through(body, pts, d, z0=-1.0, h=40.0):
    return body.cut(cq.Workplane("XY").workplane(offset=z0).pushPoints(pts).circle(d / 2).extrude(h))


def rear_deck():
    d = rect_box(DECK_FRONT, DECK_BACK, *RIGHT_Y, 0, DECK_T).edges("|Z").fillet(3.0)
    # riser behind the red plate's back edge (on the deck's width) and one flange on its back strip
    ry0, ry1 = FL_Y[0], RIGHT_Y[1]
    riser = rect_box(DECK_FRONT, DECK_FRONT - RISER_T, ry0, ry1, DECK_T - 1, BASE_TOP - DECK_T + 1)
    fl = rect_box(FL_FRONT, DECK_FRONT - RISER_T, ry0, ry1, BASE_TOP, FL_T)
    fl = fl.union(rect_box(FL_FRONT, FL_LEFT_BACK, ry0, FL_Y[1], BASE_TOP, FL_T))
    fl = fl.union(cq.Workplane("XY").workplane(offset=BASE_TOP).center(*PEG_NUT).circle(PAD_R).extrude(FL_T))
    peg = (cq.Workplane("XY").workplane(offset=BASE_TOP - PEG_L).center(*PEG_NUT).circle(PEG_D / 2)
           .extrude(PEG_L + 0.5).faces("<Z").chamfer(0.8))
    # gusset behind the riser. v05's was 8 mm long and reached 5 mm into the basket tray (tray front edge at
    # x -160, sitting on the deck): v06 keeps it 1 mm clear of the tray (GUSSET mm long, 45 deg)
    gus = (cq.Workplane("XZ").polyline([(DECK_FRONT - RISER_T, DECK_T), (DECK_FRONT - RISER_T - GUSSET, DECK_T),
                                        (DECK_FRONT - RISER_T, DECK_T + GUSSET)]).close()
           .extrude(-(ry1 - ry0)).translate((0, ry0, 0)))
    d = d.union(riser).union(fl).union(peg).union(gus)
    d = through(d, [TAB_NUT], M5_CLEAR, BASE_TOP - 1, FL_T + 2)
    # NUC corner lips (L-shaped, on the deck top)
    nx0, nx1 = NUC_BACK - NUC_GAP, NUC_FRONT + NUC_GAP
    ny0, ny1 = NUC_Y[0] - NUC_GAP, NUC_Y[1] + NUC_GAP
    for cx, sx in ((nx0, -1), (nx1, 1)):
        for cy, sy in ((ny0, -1), (ny1, 1)):
            a = rect_box(cx, cx + sx * LIP_T, cy + sy * LIP_T, cy - sy * LIP_ARM, DECK_T, LIP_H)
            b = rect_box(cx + sx * LIP_T, cx - sx * LIP_ARM, cy, cy + sy * LIP_T, DECK_T, LIP_H)
            d = d.union(a).union(b)
    # towers for the stack carrier (with a 1.5 mm fillet foot) and a tie slot through the front pair
    for tx in TOWER_XS:
        for ty0, ty1 in TOWER_Y:
            t = rect_box(tx - TOWER_L / 2, tx + TOWER_L / 2, ty0, ty1, DECK_T - 0.5, TOWER_TOP - DECK_T + 0.5)
            kx, ky, kh = KEY
            t = t.union(rect_box(tx - kx / 2, tx + kx / 2, (ty0 + ty1) / 2 - ky / 2, (ty0 + ty1) / 2 + ky / 2, TOWER_TOP - 0.5, kh + 0.5)
                        .edges("|Y and >Z").chamfer(0.8))
            if True:  # tie slot through every tower (K1/K2 carrier ties at the front, cable ties T4/T5)
                sw, sh, sz = TIE_SLOT
                t = t.cut(rect_box(tx - sw / 2, tx + sw / 2, ty0 - 1, ty1 + 1, sz - sh / 2, sh))
            d = d.union(t)
            if ty1 > RIGHT_Y[1]:  # left towers stand 1.4 mm past the deck's left edge: a pad under them (still 1.5 off the bay margin)
                d = d.union(rect_box(tx - TOWER_L / 2 - 2, tx + TOWER_L / 2 + 2, RIGHT_Y[1] - 1, ty1, 0, DECK_T))
    # strap groove across the underside, under the NUC
    for sx in STRAP_XS:
        d = d.cut(rect_box(sx - STRAP_W / 2, sx + STRAP_W / 2, RIGHT_Y[0] - 1, RIGHT_Y[1] + 1, -1, 1 + STRAP_DEPTH))
    # rover Ethernet: groove under the deck (flat cable) and a slot up to the NUC
    g = (rect_box(DECK_FRONT + 1, ETH_X_TURN - ETH_W / 2, ETH_Y_IN - ETH_W / 2, ETH_Y_IN + ETH_W / 2, -1, 1 + ETH_DEPTH)
         .union(rect_box(ETH_X_TURN + ETH_W / 2, ETH_X_TURN - ETH_W / 2, ETH_Y_RUN - ETH_W / 2, ETH_Y_IN + ETH_W / 2, -1, 1 + ETH_DEPTH))
         .union(rect_box(ETH_X_TURN + ETH_W / 2, ETH_SLOT_X[0], ETH_Y_RUN - ETH_W / 2, ETH_Y_RUN + ETH_W / 2, -1, 1 + ETH_DEPTH)))
    d = d.cut(g).cut(rect_box(ETH_SLOT_X[1], ETH_SLOT_X[0], ETH_Y_RUN - ETH_W / 2, ETH_Y_RUN + ETH_W / 2, -1, DECK_T + 2))
    notch = rect_box(ETH_NOTCH[0] + 1, ETH_NOTCH[1], ETH_Y_RUN - 7, ETH_Y_RUN + 7, -1, DECK_T + 2)
    d = d.cut(notch.edges("|Z and <X").fillet(3.0))
    # rail screws: M4 clearance + nut pockets underneath
    d = through(d, RAIL_SCREWS, M4_CLEAR)
    d = d.cut(cq.Workplane("XY").pushPoints(RAIL_SCREWS).polygon(6, M4_NUT_AF / 0.866).extrude(M4_NUT_T))
    # cable-tie slots (pairs) along the right edge and beside the NUC, for the cable run
    for x in (-175.0, -215.0):
        for y in (-91.0, -82.0):
            d = d.cut(rect_box(x - 2.5, x + 2.5, y - 1.5, y + 1.5, -1, DECK_T + 2))
    # engraved arrow pointing forwards
    arrow = (cq.Workplane("XY").workplane(offset=DECK_T - 0.6)
             .polyline([(-196, -55), (-196, -43), (-184, -49)]).close().extrude(0.6))
    return d.cut(arrow)


if __name__ == "__main__":
    parts = {"rear_deck_v06": rear_deck()}
    for name, part in parts.items():
        cq.exporters.export(part, str(OUT / f"{name}.step"))
        cq.exporters.export(part, str(OUT / f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
        bb = part.val().BoundingBox()
        print(f"{name}: x {bb.xmin:.1f}..{bb.xmax:.1f}, y {bb.ymin:.1f}..{bb.ymax:.1f}, z {bb.zmin:.1f}..{bb.zmax:.1f}; "
              f"{part.val().Volume() / 1000:.0f} cm3")
    hb = parts["rear_deck_v06"].val()
    hatch = cq.Solid.makeBox(HATCH_X[1] - HATCH_X[0], 94 - HATCH_Y0, 30, cq.Vector(HATCH_X[0], HATCH_Y0, -1))
    (tx0, tx1), (ty0, ty1) = HATCH_TAB
    tab = cq.Solid.makeBox(tx1 - tx0, ty1 - ty0, 7, cq.Vector(tx0, ty0, -1))  # at rover level, under the red plate's top
    screws = [cq.Solid.makeCylinder(r, 120, cq.Vector(*xy, -1)) for xy, r in HATCH_SCREWS]  # up past the NUC top
    nuc = cq.Solid.makeBox(NUC_FRONT - NUC_BACK, NUC_Y[1] - NUC_Y[0], NUC_H, cq.Vector(NUC_BACK, NUC_Y[0], DECK_T))
    print(f"deck volume over the hatch: {hb.intersect(hatch).Volume():.2f} mm3, over its corner tab "
          f"{hb.intersect(tab).Volume():.2f} mm3, over the screwdriver paths "
          f"{sum(hb.intersect(c).Volume() for c in screws):.2f} mm3, NUC over them "
          f"{sum(nuc.intersect(c).Volume() for c in screws):.2f} mm3 (all must be 0)")
    for (x, y), r in HATCH_SCREWS:
        free = 0.0
        while free < 15 and hb.intersect(cq.Solid.makeCylinder(r + free + 0.5, 120, cq.Vector(x, y, -1))).Volume() == 0:
            free += 0.5
        print(f"screw ({x:.0f}, {y:.0f}): deck clear of a r {r:.1f} path by {free:.1f} mm more")
    print(f"NUC top {DECK_T + NUC_H:.0f} above the plate (scan {SCAN_Z:.0f}); NUC x {NUC_BACK:.1f}..{NUC_FRONT:.1f}, "
          f"y {NUC_Y[0]:.1f}..{NUC_Y[1]:.1f}; overhang past the plate {PLATE_BACK - NUC_BACK:.0f} mm")
    over = cq.Solid.makeBox(PLATE_BACK - DECK_BACK + 1, 200, 30, cq.Vector(DECK_BACK - 1, -150, -1))
    grooves = [g for g in STRAP_XS if g - STRAP_W / 2 < PLATE_BACK]
    print(f"overhang behind the plate: deck {PLATE_BACK - DECK_BACK:.1f} mm long, full {DECK_T:.0f} mm thick "
          f"(strap grooves in it: {len(grooves)}); towers over the plate: "
          f"{all(t - TOWER_L / 2 > PLATE_BACK for t in TOWER_XS)}, tops z {TOWER_TOP:.0f} (NUC top {DECK_T + NUC_H:.0f})")
    rs = (-282.0, 37.0)
    import math
    dmin = min(math.hypot(max(abs(rs[0] - tx) - TOWER_L / 2, 0), max(rs[1] - TOWER_Y[1][1], 0)) for tx in TOWER_XS)
    print(f"rear battery screw (-282, 37) to the nearest tower face: {dmin:.1f} mm")
    print(f"tray x {RAIL_X - 33:.0f}..{RAIL_X + 33:.0f}, y {TRAY_Y0 - 95:.0f}..{TRAY_Y0 + 95:.0f}; "
          f"rail y {TRAY_Y0 - 75:.0f}..{TRAY_Y0 - 17:.0f}; pockets y {TRAY_Y0 - 68:.0f}, {TRAY_Y0:.0f}, {TRAY_Y0 + 68:.0f}")
