"""Whole-robot CAD scene for the PDR renderings and drawings (26 Nov).

Builds every part as a trimesh mesh in the robot frame used by all our CAD scripts: origin on the
FRONT EDGE of the rover's top plate, on the centre line; X forwards, Y left, Z up, z = 0 on the
top of the rover plate (196 mm above the floor). Units: mm.

Custom parts come from exported STLs. The arm/gripper use pinned manufacturer visual
meshes (vendor_arm.py). Other bought parts remain simplified envelopes. Cable routes
are continuous nominal paths; connector locations and bend radii require a physical check. Run from the repo root.
"""
from math import cos, pi, radians, sin
import sys
from pathlib import Path

import numpy as np
import trimesh

CAD = Path("hardware/CAD")
FLOOR = -196.0

# Colours as on the real robot (26 Nov), so each part is easy to spot in the renders and photos
COL = dict(rover="#5b6168", wheel="#1f2226", red="#b8141b", acrylic="#e8f4fb", steel="#b5bcc4",
           lidar="#1b1d21", lidar_win="#2b2e33", arm="#f2f3f5", arm_base="#a3a8ae", grip="#e9eaec", camera="#2a2d31",
           mast="#33363b", head="#6d7075", nuc="#17191c", switch="#e9eaec", bank="#2b2e33", basket="#3c3f44", insert="#22252a", strap="#2d3a4a",
           deck="#8fc79a", cable="#f08a24", hatch="#f2c94c", floor="#f4f5f7")


def _box(ext, c):
    m = trimesh.creation.box(extents=ext)
    m.apply_translation(c)
    return m


def _cyl(r, h, c, axis="z", sec=48):
    m = trimesh.creation.cylinder(radius=r, height=h, sections=sec)
    if axis == "y":
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    if axis == "x":
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    m.apply_translation(c)
    return m


def _rod(a, b, r):
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = trimesh.creation.cylinder(radius=r, segment=[a, b], sections=40)
    return trimesh.util.concatenate([m, trimesh.creation.icosphere(2, r).apply_translation(a),
                                     trimesh.creation.icosphere(2, r).apply_translation(b)])


def _stl(path, t=(0, 0, 0)):
    m = trimesh.load(CAD / path)
    m.apply_translation(t)
    return m


def arm_table():
    """10 mm acrylic table, from the same numbers as make_arm_table_lasercut.py."""
    import cadquery as cq
    holes = ([((dx, dy), 4.3) for dx in (-22.5, 22.5) for dy in (-22.5, 22.5)]
             + [(p, 6.5) for p in [(-12, 85), (-12, -85), (-128, 85), (-128, -85)]]
             + [((45, -95), 5.5), ((23, -95), 4.3), ((67, -95), 4.3)])
    t = (cq.Workplane("XY").workplane(offset=73).center((-140 + 80.5) / 2, (-114 + 95) / 2)
         .rect(220.5, 209).extrude(10).edges("|Z").fillet(8))
    for (x, y), d in holes:
        t = t.cut(cq.Workplane("XY").workplane(offset=72).center(x, y).circle(d / 2).extrude(12))
    v, f = t.val().tessellate(0.1)
    return trimesh.Trimesh([(p.x, p.y, p.z) for p in v], f)


def camera_pose():
    """Front camera clamp v04 + cradle: returns the clamp's z (0, built in place) and the D435i centre/axes.
    Centred on the arm, in front of the acrylic's edge, level with the plate, 15 deg down (Lab 10 test)."""
    tilt = radians(15)
    n = np.array([sin(tilt), 0.0, cos(tilt)])
    t = np.array([cos(tilt), 0.0, -sin(tilt)])
    c = np.array([103.1, 0.0, 78.0])  # make_camera_bracket.py CAM_C
    return 0.0, c, t, n


def realsense():
    _, c, t, n = camera_pose()
    side = np.cross(n, t)
    m = trimesh.creation.box(extents=[25, 90, 25])
    R = np.eye(4)
    R[:3, 0], R[:3, 1], R[:3, 2] = t, side, n
    m.apply_transform(R)
    m.apply_translation(c)
    return m


# myCobot 280 Pi, from Elephant Robotics' official model (mycobot_ros2, mycobot_280_pi.urdf): joint
# origins in mm; the base housing (joint1_pi mesh) is 98.5 x 92.6 x 80.9 mm (the 155 mm "base" in the
# Lab 7 notes was the maker's flat base plate, which the acrylic table replaces)
ARM_CHAIN = [((0, 0, 139.56), (0, 0, 0)), ((0, 0, -1), (0, pi / 2, -pi / 2)), ((-110.4, 0, 0), (0, 0, 0)),
             ((-96, 0, 64.62), (0, 0, -pi / 2)), ((0, -73.18, -1), (pi / 2, -pi / 2, 0)), ((0, 45.6, 0), (-pi / 2, 0, 0))]
ARM_CARRY = (0.0, -1.4, 2.1, -2.3, 0.0, 0.0)  # gripper down, ≈66 mm above the table, ≈118 mm ahead of joint 1
ARM_BASE = dict(x=(-50.5, 48.0), r=46.3, h=80.9)  # housing; port side (square) at -x in the model


def _rpy(r, p, y):
    Rx = np.array([[1, 0, 0], [0, cos(r), -sin(r)], [0, sin(r), cos(r)]])
    Ry = np.array([[cos(p), 0, sin(p)], [0, 1, 0], [-sin(p), 0, cos(p)]])
    Rz = np.array([[cos(y), -sin(y), 0], [sin(y), cos(y), 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def _tf(xyz, r=(0, 0, 0)):
    M = np.eye(4)
    M[:3, :3] = _rpy(*r)
    M[:3, 3] = xyz
    return M


def arm_points(q=ARM_CARRY, base=(0, 0, 83.0)):
    """Joint origins (robot frame, mm) of the myCobot in pose q, plus the gripper's tip; joint 1's zero faces +X."""
    M = _tf(base)
    pts = [M[:3, 3].copy()]
    for (o, r), qi in zip(ARM_CHAIN, q):
        M = M @ _tf(o, r) @ _tf((0, 0, 0), (0, 0, qi))
        pts.append(M[:3, 3].copy())
    G = M @ _tf((0, 0, 34), (1.579, 0, 0))
    tip = G[:3, 3] + (G[:3, 3] - M[:3, 3]) / np.linalg.norm(G[:3, 3] - M[:3, 3]) * 75
    return pts, G[:3, 3], tip


def _step_mesh(path):
    import cadquery as cq
    v, f = cq.importers.importStep(str(CAD / path)).val().tessellate(0.1)
    return trimesh.Trimesh([(p.x, p.y, p.z) for p in v], f)


def stack_parts():
    """Switch, strap S2 over it, Jetson board + kit envelope on the carrier (make_stack_carrier.stack_boxes)."""
    sys.path.insert(0, str(CAD / "rear_deck"))
    import make_stack_carrier as sc
    out = {}
    cols = dict(switch="switch", strap="strap", board="nuc", kit="nuc")
    names = dict(switch="network switch", strap="strap", board="Jetson board", kit="Jetson Orin Nano")
    for k, w in sc.stack_boxes().items():
        if k in cols:
            v, f = w.val().tessellate(0.1)
            out[names[k]] = (trimesh.Trimesh([(p.x, p.y, p.z) for p in v], f), cols[k])
    return out


def parts(include_basket=True):
    """List of (name, mesh, colour, group). group is used for exploded views."""
    P = []
    add = lambda n, m, c, g="rover": P.append((n, m, COL[c], g))
    # rover (stand-in from measured sizes)
    add("rover body", _box([310, 188, 56], [-155, 0, -28]), "rover")
    for x in (24.2, -280.9):  # axles from the official leo_description model (base_link 131 mm behind the front edge)
        for y in (194.5, -194.5):
            add("wheel", _cyl(62.5, 60, [x, y, FLOOR + 62.5], "y"), "wheel")
    # suspension (stand-in, from the official model and team photos 3 Dec): on each side a black
    # 20 x 40 extrusion rocker at about the top plate's height, just outside the body; it pivots on
    # the body, so it moves relative to everything mounted on the rover. Brackets down to the motors.
    AX_Z, PIV_X = FLOOR + 62.5, -128.4
    for s_ in (1, -1):
        add("rocker", _box([330, 20, 40], [PIV_X, s_ * 128, -22]), "wheel")
        add("rocker pivot", _cyl(8, 30, [PIV_X, s_ * 108, -22], "y"), "wheel")
        for x in (24.2, -280.9):
            add("wheel bracket", _box([34, 20, AX_Z * -1 - 42 + 20], [x, s_ * 128, (-42 + AX_Z - 20) / 2]), "wheel")
            add("motor", _cyl(14, 30, [x, s_ * 125, AX_Z], "y"), "steel")
            add("hub", _cyl(10, 8, [x, s_ * 162, AX_Z], "y"), "steel")
    # lidar stack
    add("lidar base plate", _stl("arm_table/lidar_base_v03.stl"), "red", "lidar")
    add("RPLidar A2M12", _cyl(38, 33, [-40, 0, 13 + 16.5]), "lidar", "lidar")
    add("lidar window", _cyl(32, 8, [-40, 0, 13 + 37]), "lidar_win", "lidar")
    for x, y in [(-12, 85), (-12, -85), (-128, 85), (-128, -85)]:
        add("pillar", _cyl(5.8, 60, [x, y, 43], sec=6), "steel", "lidar")
    add("arm table", arm_table(), "acrylic", "table")
    # camera: under-table bracket v05 (plate under the acrylic, on the arm's front screws, slotted) + cradle
    add("under-table camera bracket", _stl("arm_table/camera_bracket_v05.stl"), "mast", "table")
    add("camera cradle", _stl("arm_table/camera_cradle_v01.stl"), "mast", "table")
    add("RealSense D435i", realsense(), "camera", "table")
    # Front-face lens markers make the simplified D435i envelope readable.
    _, cc, ct, cn = camera_pose()
    for lateral, radius in [(-32, 4.0), (0, 5.0), (32, 4.0)]:
        lens = trimesh.creation.cylinder(radius=radius, height=0.8, sections=32)
        lens.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], ct))
        lens.apply_translation(cc + ct * 12.9 + np.array([0, lateral, 0]))
        add("camera lens marker", lens, "steel", "table")
    # Manufacturer visual meshes, with the complete adaptive-gripper linkage.
    from vendor_arm import visual_parts
    P.extend(visual_parts())
    # battery bay (rear-left; the battery box slides back and lifts out): shown so the clearance is visible
    add("battery bay", _box([152, 69, 1.2], [-234, 59.5, 0.1]), "hatch", "rover")
    add("battery bay", _box([14, 22, 1.2], [-151, 36, 0.1]), "hatch", "rover")  # front-inner screw slot
    add("battery screw", _cyl(4, 2.5, [-153, 38, 1.25]), "steel", "rover")  # loosened by hand for a swap
    # rear deck v06 (3 Dec review): NUC on the deck, towers carry the stack carrier 2 mm over the NUC's lid
    add("rear deck", _stl("rear_deck/rear_deck_v06.stl"), "deck", "rear")
    add("Intel NUC", _box([117, 112, 38], [(-346.8 - 229.8) / 2, (-94.0 + 18.0) / 2, 5 + 19]), "nuc", "rear")  # NUC 12 Pro slim, 117 x 112
    add("stack carrier", _step_mesh("rear_deck/stack_carrier_v02.step"), "deck", "rear")  # released 9 Dec (NVIDIA P3768 hole pattern)
    for n_, (m_, c_) in stack_parts().items():
        add(n_, m_, c_, "rear")
    # strap S2: in the deck's underside groove (x -268), up the NUC's sides, through the carrier's side slots, over the switch
    s2 = [(-268, 21.6, 1.5), (-268, -96.0, 1.5), (-268, -96.0, 48.5), (-268, -83.0, 72.8), (-268, 7.0, 72.8),
          (-268, 20.0, 48.5), (-268, 20.0, 5.5), (-268, 22.6, 4.0), (-268, 22.6, 1.5)]
    for a_, b_ in zip(s2, s2[1:]):
        add("strap", _rod(a_, b_, 1.3), "strap", "rear")
    # ONE power bank (Anker Prime 26K 300W, 159.9 x 62.7 x 38, Anker's figure) on the bank saddle v01 (2 mm floor + 2 mm pad),
    # ports to the right; strap S1 over it along y in the saddle's rear band, round the table's side edges
    sys.path.insert(0, str(CAD / "arm_table"))
    import make_bank_saddle as bs
    add("bank saddle", _stl("arm_table/bank_saddle_v01.stl"), "deck", "table")
    bz0 = bs.TABLE_TOP + bs.FLOOR_T + bs.PAD_T
    add("power bank", _box([bs.BANK[0], bs.BANK[1], bs.BANK[2]], [bs.XC, 0, bz0 + bs.BANK[2] / 2]), "bank", "table")
    sxb, top = bs.BANDS[0], bz0 + bs.BANK[2] + 1
    for a_, b_ in ([(sxb, 80.5, top), (sxb, -80.5, top)], [(sxb, 80.5, top), (sxb, 88, 85)], [(sxb, -80.5, top), (sxb, -88, 85)],
                   [(sxb, 88, 85), (sxb, 95.5, 84)], [(sxb, -88, 85), (sxb, -114.5, 84)], [(sxb, 95.5, 84), (sxb, 95.5, 72)],
                   [(sxb, -114.5, 84), (sxb, -114.5, 72)], [(sxb, 95.5, 72), (sxb, -114.5, 72)]):
        add("strap", _box([20, abs(b_[1] - a_[1]) + 2, abs(b_[2] - a_[2]) + 2], [(a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2, (a_[2] + b_[2]) / 2])
            if a_[1] == b_[1] or a_[2] == b_[2] else _rod(a_, b_, 1.2), "strap", "table")
    # 20 -> 12 V converter (Mean Well DDR-60G-12, 52.5 x 90 x 54.5) upright on its DIN rail in the printed converter
    # bracket v01, table's front-right corner (8 Dec); 20 V split (2 WAGO 221-413 + socket adaptor) on the right strip
    import make_converter_bracket as cbk
    add("converter bracket", _stl("arm_table/converter_bracket_v01.stl"), "deck", "table")
    add("DIN rail", _box([cbk.RAIL_H, cbk.RAIL_L, cbk.RAIL_W], [(cbk.X_RAIL + cbk.X_UNIT) / 2, -81.75, cbk.RAIL_ZC]), "steel", "table")
    add("DDR-60G-12 converter", _box([cbk.DDR[0], cbk.DDR[1], cbk.DDR[2]],
                                     [(cbk.X_UNIT + cbk.X_FRONT) / 2, sum(cbk.Y_UNIT) / 2, cbk.Z_UNIT + cbk.DDR[2] / 2]), "switch", "table")
    add("20 V split (WAGO)", _box([28, 14, 12], [-64, -99, 83 + 6]), "switch", "table")
    if include_basket:  # tray centre at Y +37 on the short rail; slides off to the left
        add("basket", _stl("basket/basket_rail_v03.stl", (-193, 37, 5)), "basket", "rear")
        add("basket", _stl("basket/basket_tray_v03.stl", (-193, 37, 5)), "basket", "rear")
        for y, f in [(-68, "basket_insert_small_tall_v03.stl"), (0, "basket_insert_blue_tall_v03.stl"),
                     (68, "basket_insert_small_tall_v03.stl")]:
            add("basket insert", _stl("basket/" + f, (-193, 37 + y, 5 + 9.15)), "insert", "rear")
    from cable_routes import FIX, parts as cable_parts
    P.extend(cable_parts())
    # table-edge clips C1-C5 (clip v03 as printed: depth into the table, thickness, along the edge) and tie points
    clip = trimesh.load(CAD / "cable_clips/table_edge_clip_v03.stl")
    for k in ("C1", "C2", "C3", "C4", "C5"):
        x, y, _ = FIX[k][1]
        m = clip.copy()
        if k == "C1":
            T = np.array([[-1, 0, 0, 80.5 + 12], [0, 0, 1, y - 4], [0, 1, 0, 71], [0, 0, 0, 1]], float)
        else:
            T = np.array([[0, 0, 1, x - 4], [-1, 0, 0, -102], [0, 1, 0, 71], [0, 0, 0, 1]], float)
        m.apply_transform(T)
        add("table-edge clip " + k, m, "strap", "table")
    for k, (kind, p_, _) in FIX.items():
        if kind in ("tie", "sr") and k not in ("K1", "K2"):
            g_ = "table" if p_[2] >= 60 and p_[0] > -150 else ("rear" if p_[0] < -150 else "lidar")
            add("cable tie " + k, _box([4, 4, 4], list(p_)), "strap", g_)
    return P
