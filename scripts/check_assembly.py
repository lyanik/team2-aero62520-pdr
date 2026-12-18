"""Nominal assembly checks for the whole robot (3 Dec review; converter bracket added 8 Dec).

Run from the repo root:   python3 scripts/check_assembly.py
Writes docs/design/mechanical/assembly_checks.md and prints a summary.

What it does (all in the robot frame of every Aero CAD script, mm):
1. Rebuilds every printed part from its generator and compares it with the exported STEP/STL.
2. Interference between printed parts, the acrylic table, fasteners and bought-part stand-ins.
3. Fastener lengths, washers and thread engagement.
4. Heights against the lidar scan plane (z = 50, 246 mm above the floor).
5. Battery: hand-screw access and the slide-back / lift-out sweep against everything fixed.
6. Rear deck: strap grooves and remaining thickness, overhang past the rover plate.
7. Arm sweep: numerical IK to the basket pockets and a platform block in front, clearance of the
   arm's links and gripper to the bank, stack, camera and cables (a nominal geometric check with
   capsule stand-ins; not a proof of collision-free motion).
8. Mass and centre of mass with mounts, hardware, cables and cargo; static tip-over margins for
   several arm poses, and the slope / deceleration at which the robot would tip for an ASSUMED
   rover centre-of-mass height (the rover's own CoM is not published or measured).

Bought parts are stand-ins from manufacturer or measured sizes (robot_layout.md §1). Every
result is nominal geometry: it does not replace the physical fit tests in the checklist.
"""
import importlib
import math
import sys
from pathlib import Path

import cadquery as cq
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CAD = ROOT / "hardware/CAD"
for d in ("arm_table", "rear_deck", "basket", "cable_clips"):
    sys.path.insert(0, str(CAD / d))
sys.path.insert(0, str(ROOT / "scripts"))
import cable_routes as cr  # noqa: E402

OUTMD = ROOT / "docs/design/mechanical/assembly_checks.md"
SCAN = 50.0
REPORT = []


def out(s=""):
    print(s)
    REPORT.append(s)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def cyl(r, z0, z1, x, y):
    return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((x, y, z0))


def step(path, t=(0, 0, 0)):
    return cq.Workplane("XY").add(cq.importers.importStep(str(CAD / path)).val().translate(cq.Vector(*t)))


def vol(a, b):
    try:
        return a.intersect(b).val().Volume()
    except Exception:
        return 0.0


def gap(a, b):
    """Minimum distance between two solids (0 if touching or overlapping)."""
    return a.val().distance(b.val())


# ------------------------------------------------------------------ 1. exports vs generators
def check_exports():
    out("## 1. Exports match their generators\n")
    out("| File | Volume in file (cm³) | Rebuilt (cm³) | Bounding box match |")
    out("|---|---|---|---|")
    mb, rd, sc, bs, cc, cb = (importlib.import_module(m) for m in
                              ("make_camera_bracket", "make_rear_deck", "make_stack_carrier", "make_bank_saddle", "make_cable_clips",
                               "make_converter_bracket"))
    rebuilt = {"arm_table/camera_bracket_v05.step": mb.clamp(), "arm_table/camera_cradle_v01.step": mb.cradle(),
               "rear_deck/rear_deck_v06.step": rd.rear_deck(), "rear_deck/stack_carrier_v02.step": sc.carrier(),
               "arm_table/bank_saddle_v01.step": bs.saddle(), "cable_clips/table_edge_clip_v03.step": cc.table_edge_clip(),
               "arm_table/converter_bracket_v01.step": cb.bracket()}
    ok = True
    for f, w in rebuilt.items():
        a, b = cq.importers.importStep(str(CAD / f)).val(), w.val()
        ba, bb_ = a.BoundingBox(), b.BoundingBox()
        same_bb = all(abs(p - q) < 0.01 for p, q in zip((ba.xmin, ba.xmax, ba.ymin, ba.ymax, ba.zmin, ba.zmax),
                                                         (bb_.xmin, bb_.xmax, bb_.ymin, bb_.ymax, bb_.zmin, bb_.zmax)))
        match = abs(a.Volume() - b.Volume()) < 0.5 and same_bb
        ok &= match
        out(f"| `{f}` | {a.Volume() / 1000:.2f} | {b.Volume() / 1000:.2f} | {'yes' if match else '**NO**'} |")
    import trimesh
    out("\n| STL | Volume (cm³) | vs STEP | Watertight |")
    out("|---|---|---|---|")
    for f in ("arm_table/camera_bracket_v05", "arm_table/camera_cradle_v01", "rear_deck/rear_deck_v06",
              "arm_table/bank_saddle_v01", "cable_clips/table_edge_clip_v03", "arm_table/converter_bracket_v01",
              "rear_deck/stack_carrier_v02"):
        m = trimesh.load(CAD / f"{f}.stl")
        sv = cq.importers.importStep(str(CAD / f"{f}.step")).val().Volume()
        out(f"| `{f}.stl` | {m.volume / 1000:.2f} | {100 * (m.volume - sv) / sv:+.2f} % | {m.is_watertight} |")
    out("")
    return ok


# ------------------------------------------------------------------ scene solids
def scene():
    import make_arm_table as mt
    import make_arm_table_lasercut as ml
    import make_bank_saddle as bs
    import make_camera_bracket as mb
    import make_rear_deck as rd
    import make_stack_carrier as sc
    import make_converter_bracket as cb
    S = {}
    t = cq.Workplane("XY").workplane(offset=73).center((ml.X0 + ml.X1) / 2, (ml.Y0 + ml.Y1) / 2) \
        .rect(ml.X1 - ml.X0, ml.Y1 - ml.Y0).extrude(10).edges("|Z").fillet(ml.R)
    for (x, y), d in ml.HOLES:
        t = t.cut(cq.Workplane("XY").workplane(offset=72).center(x, y).circle(d / 2).extrude(12))
    S["acrylic table"] = t
    S["lidar base plate"] = step("arm_table/lidar_base_v03.step")
    S["lidar"] = cyl(38, 13, 54, -40, 0)
    for i, (x, y) in enumerate(mt.PILLARS):
        S[f"pillar {i + 1}"] = cq.Workplane("XY").polygon(6, 11.55).extrude(60).translate((x, y, 13))
        zw = 83 + (cb.TAB_T if (x, y) == cb.PILLAR2 else 0.0)  # pillar 2's washer sits on the converter bracket's tab
        S[f"pillar {i + 1} washer + M6 head"] = cyl(6, zw, zw + 1.6, x, y).union(cyl(5, zw + 1.6, zw + 7.6, x, y))
    S["arm housing"] = cyl(46.3, 83, 163.9, 0, 0).union(box(0, 50.5, -46.3, 46.3, 83, 163.9))
    for x in (22.5, -22.5):
        for y in (22.5, -22.5):
            zb = 69.0 if x > 0 else 73.0  # under the bracket plate (front) or the acrylic (rear)
            S[f"M4 head ({x:+.1f},{y:+.1f})"] = cyl(4.5, zb - 0.8, zb, x, y).union(cyl(3.5, zb - 0.8 - 4.0, zb - 0.8, x, y))
    S["camera bracket v05"] = mb.clamp()
    S["camera cradle v01"] = mb.cradle()
    S["RealSense"] = mb.camera_box()
    S["1/4in low-head bolt"] = mb.bolt()
    S["bank saddle v01"] = bs.saddle()
    S["power bank"] = bs.bank()
    S["converter bracket v01"] = step("arm_table/converter_bracket_v01.step")
    S["DIN rail (52 mm)"] = cb.rail()
    S["DDR-60G-12 converter"] = cb.converter()
    S["20 V split, 2 × WAGO 221-413 (stand-in)"] = box(-78, -50, -106, -92, 83, 95)
    S["rear deck v06"] = step("rear_deck/rear_deck_v06.step")
    S["NUC"] = box(rd.NUC_BACK, rd.NUC_FRONT, rd.NUC_Y[0], rd.NUC_Y[1], rd.DECK_T, rd.DECK_T + rd.NUC_H)
    S["Stack carrier v02"] = step("rear_deck/stack_carrier_v02.step")
    st = sc.stack_boxes()
    S["switch"] = st["switch"]
    S["Jetson kit envelope"] = st["kit"]
    zt = sc.Z0 + sc.PLATE_T + sc.BOSS_H
    for i, (dx, dy) in enumerate(sc.JETSON_HOLES):
        S[f"standoff {i + 1}"] = cq.Workplane("XY").polygon(6, 6.35).extrude(st["board_z"] - zt).translate(
            (sc.J_C[0] + dx, sc.J_C[1] + dy, zt))
    S["basket rail"] = step("basket/basket_rail_v03.step", (-193, 37, 5))
    S["basket tray"] = step("basket/basket_tray_v03.step", (-193, 37, 5))
    for y, f in [(-68, "basket_insert_small_tall_v03"), (0, "basket_insert_blue_tall_v03"), (68, "basket_insert_small_tall_v03")]:
        S[f"insert {y:+d}"] = step(f"basket/{f}.step", (-193, 37 + y, 5 + 9.15))
    # table-edge clips at C1..C5 (printed flat: clip x = depth into the table, clip y = thickness, clip z = along the edge)
    clip = cq.importers.importStep(str(CAD / "cable_clips/table_edge_clip_v03.step")).val()
    for k in ("C1", "C2", "C3", "C4", "C5"):
        x, y, _ = cr.FIX[k][1]
        if k == "C1":  # front edge: depth runs backwards (-x), along the edge = y
            m = cq.Matrix([[-1, 0, 0, 80.5 + 12], [0, 0, 1, y - 4], [0, 1, 0, 73 - 2]])
        else:  # right edge: depth runs inwards (+y), along the edge = x
            m = cq.Matrix([[0, 0, 1, x - 4], [1, 0, 0, -114 - 12 + 12 - 12], [0, 1, 0, 73 - 2]])
            m = cq.Matrix([[0, 0, 1, x - 4], [-1, 0, 0, -114 + 12], [0, 1, 0, 73 - 2]])
        S[f"clip {k}"] = cq.Workplane("XY").add(clip.transformGeometry(m))
    return S


# ------------------------------------------------------------------ 2. interference
PAIRS_SKIP = {("acrylic table", "pillar"), ("lidar base plate", "pillar"), ("lidar base plate", "lidar"),
              ("acrylic table", "M4 head"), ("camera bracket", "M4 head"), ("acrylic table", "pillar 1 washer"),
              ("basket rail", "basket tray"), ("basket tray", "insert"), ("rear deck", "basket rail"),
              ("camera cradle", "1/4in"), ("RealSense", "1/4in"), ("camera bracket", "1/4in"),
              ("rear deck", "stack carrier"), ("stack carrier", "standoff"), ("Jetson kit", "standoff"),
              ("converter bracket", "DIN rail"), ("DIN rail", "DDR-60G-12"), ("converter bracket", "pillar 2"),
              ("acrylic table", "converter bracket"),
              ("acrylic table", "clip"), ("pillar", "washer")}


def skip(a, b):
    for p, q in PAIRS_SKIP:
        if (a.startswith(p) and b.startswith(q)) or (b.startswith(p) and a.startswith(q)):
            return True
    return False


def check_interference(S):
    out("## 2. Interference (nominal CAD)\n")
    names = list(S)
    bbs = {n: S[n].val().BoundingBox() for n in names}
    hits = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if skip(a, b):
                continue
            A, B = bbs[a], bbs[b]
            if A.xmax < B.xmin or B.xmax < A.xmin or A.ymax < B.ymin or B.ymax < A.ymin or A.zmax < B.zmin or B.zmax < A.zmin:
                continue
            v = vol(S[a], S[b])
            if v > 0.01:
                hits.append((a, b, v))
    out(f"{len(names)} solids, every pair whose boxes meet tested (expected contacts such as screws in their holes, "
        "parts sitting on each other, skipped).\n")
    if hits:
        out("| Part A | Part B | Overlap (mm³) |")
        out("|---|---|---|")
        for a, b, v in hits:
            out(f"| {a} | {b} | {v:.1f} |")
    else:
        out("No overlaps found.")
    out("\n**Smallest gaps that matter** (mm):\n")
    out("| Between | Gap |")
    out("|---|---|")
    for a, b in [("bank saddle v01", "arm housing"), ("power bank", "arm housing"), ("bank saddle v01", "pillar 3 washer + M6 head"),
                 ("converter bracket v01", "arm housing"), ("DDR-60G-12 converter", "arm housing"),
                 ("DDR-60G-12 converter", "clip C2"), ("converter bracket v01", "clip C3"), ("DDR-60G-12 converter", "RealSense"), ("camera bracket v05", "lidar"), ("1/4in low-head bolt", "lidar"),
                 ("M4 head (+22.5,+22.5)", "lidar"), ("Stack carrier v02", "NUC"), ("Jetson kit envelope", "basket tray"),
                 ("Stack carrier v02", "basket tray"), ("switch", "standoff 1"), ("clip C5", "pillar 4"), ("clip C1", "camera bracket v05"),
                 ("RealSense", "clip C1")]:
        out(f"| {a} – {b} | {gap(S[a], S[b]):.1f} |")
    out("")
    return hits


# ------------------------------------------------------------------ 3. fasteners
def check_fasteners():
    import make_arm_table as mt
    import make_camera_bracket as mb
    import make_rear_deck as rd
    out("## 3. Fasteners\n")
    out("| Joint | Fastener | Stack under the head (mm) | Thread engaged (mm) | Available (mm) | Check |")
    out("|---|---|---|---|---|---|")
    rows = [
        ("Arm, front 2 (through the camera bracket)", "M4 × 20 + DIN 125 washer", 0.8 + mb.PLATE_T + 10, None, 10.0),
        ("Arm, rear 2", "M4 × 16 + washer", 0.8 + 10, None, 10.0),
        ("Table to pillars (1, 3, 4)", "M6 × 20 + washer", 1.6 + 10, None, 10.0),
        ("Table to pillar 2, through the converter bracket's 2 mm tab", "M6 × 20 + washer", 1.6 + 2 + 10, None, 10.0),
        ("DIN rail to the converter bracket", "M4 × 12 + nut", 1.0 + 4.0, None, None),
        ("Camera to cradle", "M3 × 5 socket/button head", 3.0, None, 3.0),
        ("Cradle + bracket to camera", "1/4\"-20 × 3/8\" low head", (mb.SEAT_T - mb.CB_DEPTH) + mb.CR_T, None, None),
        ("Lidar to base plate", "M3 × 10", 6.0, None, 4.0),
        ("Base plate to rover", "M5 × 16", 13 - mt.ROVER_CB, None, 10.0),
        ("Deck flange to base plate", "M5 × 16 thumb screw", rd.FL_T, None, 10.0),
        ("Basket rail to deck", "M4 × 10 csk + nut", 5.0 + 0, None, None),
    ]
    lengths = {"M4 × 20": 20, "M4 × 16": 16, "M6 × 20": 20, "M3 × 5": 5, "1/4\"-20 × 3/8\"": 9.525, "M3 × 10": 10, "M5 × 16": 16,
               "M4 × 10": 10, "M4 × 12": 12}
    for joint, f, stack, _, avail in rows:
        L = next(v for k, v in lengths.items() if f.startswith(k))
        eng = L - stack
        if "camera" in joint.lower() and "Cradle" in joint:
            chk = "camera thread depth unpublished: see note"
        elif avail is None:
            chk = "through a nut: ok"
        elif joint == "Camera to cradle":
            chk = f"{eng:.1f} of {avail:.0f} (locating only; the 1/4\" bolt carries the camera)"
        elif eng > avail:
            chk = f"**bottoms out** ({eng:.1f} > {avail:.0f})"
        elif eng < 3.0:
            chk = "**short engagement**"
        else:
            chk = "ok"
        out(f"| {joint} | {f} | {stack:.1f} | {eng:.1f} | {'' if avail is None else f'{avail:.0f}'} | {chk} |")
    out("\nNotes: the arm's inserts are 10 deep (measured Lab 7); the lidar's datasheet allows 4 mm; the camera's rear M3 threads are "
        "3 deep (Intel); Intel does not publish the 1/4\"-20 thread depth: the 3/8\" bolt reaches "
        f"{9.525 - ((mb.SEAT_T - mb.CB_DEPTH) + mb.CR_T):.1f} mm in; check by hand that it seats before it bottoms. "
        "The base plate's M5 × 16 goes 8.5 mm into the rover's grid nuts (10 available). The deck's M5 × 16 thumb screw: "
        "6 mm flange + 10 mm into the red plate's captive nut, tip 3 mm above the rover plate (no M5 × 18 or longer). "
        "PLA/PETG under a screw head creeps: use the washers listed and re-check tightness after the first week.\n")


# ------------------------------------------------------------------ 4. scan plane
def check_scan(S):
    out("## 4. Lidar scan plane (z = 50 above the rover plate, 246 mm above the floor)\n")
    out("| Item | Lowest / highest point z | Clearance to the scan |")
    out("|---|---|---|")
    for n in ("camera bracket v05", "1/4in low-head bolt", "RealSense", "M4 head (+22.5,+22.5)", "clip C1", "clip C3",
              "bank saddle v01"):
        z = S[n].val().BoundingBox().zmin
        out(f"| {n} (lowest) | {z:.1f} | {z - SCAN:+.1f} |")
    for n in ("basket tray", "insert +0", "NUC"):
        z = S[n].val().BoundingBox().zmax
        out(f"| {n} (highest) | {z:.1f} | {SCAN - z:+.1f} below |")
    out("| rear deck v06 (flange, highest outside the stack) | 19.0 | +31.0 below; its towers (to z 50) stand inside the stack's blind slice |")
    for n in ("Stack carrier v02", "switch", "Jetson kit envelope"):
        bb = S[n].val().BoundingBox()
        out(f"| {n} | {bb.zmin:.1f}–{bb.zmax:.1f} | spans the scan behind the table: rear blind slice (accepted 3 Dec) |")
    out("")
    out("Cables crossing the scan plane away from the rear-right pillar and the rear stack:")
    any_ = False
    for c in cr.CABLES:
        for a, b in cr.crosses_scan(c):
            any_ = True
            out(f"- {c['id']}: {a} → {b}")
    if not any_:
        out("- none (D1, D2, P1, P2a, P3 and D3 cross it only on the rear-right pillar, which already blocks ≈5°; "
            "the bundle widens that slice: measure it with the cables fitted).")
    out("")


# ------------------------------------------------------------------ 5. battery
def check_battery(S):
    import make_rear_deck as rd
    out("## 5. Battery access and removal path\n")
    fixed = ["rear deck v06", "NUC", "Stack carrier v02", "switch", "Jetson kit envelope", "acrylic table", "lidar base plate",
             "bank saddle v01", "power bank"]
    # bay: x -305..-152, y from the measured edge 31 to the left side 94; battery box height assumed to the plate top
    bay = box(-305, -152, 31, 94, -60, 0.5)
    slide = box(-305 - 160, -152, 31, 94, -60, 0.5)  # slid back by its full length
    lift = box(-305 - 160, -305 + 10, 31, 94, -60, 150)  # lifted clear behind the plate
    for name, env in (("slide-back sweep", slide), ("lift-out column", lift)):
        hits = [f for f in fixed if vol(S[f], env) > 0.01]
        cab = [c["id"] for c in cr.CABLES if any(31 <= p[1] <= 94 and p[0] < -150 for p in c["pts"])]
        out(f"- {name}: {'clear of every fixed part' if not hits else 'HITS ' + ', '.join(hits)}; "
            f"cables over it: {', '.join(cab) or 'none'}.")
    out(f"- Straps: S2 descends the NUC's left side at y 18.5–21, 10 mm right of the bay's measured edge (y ≈31); "
        f"S1 is on the arm table.")
    for (x, y), r in rd.HATCH_SCREWS:
        col = cq.Workplane("XY").circle(r).extrude(150).translate((x, y, -1))
        near = []
        for f in fixed:
            d = gap(S[f], col)
            near.append((d, f))
        d, f = min(near)
        fing = cq.Workplane("XY").circle(12).extrude(60).translate((x, y, 0))
        fh = [g for g in fixed if vol(S[g], fing) > 0.01]
        out(f"- Hand screw ({x:.0f}, {y:.0f}): nearest fixed part {f} at {d:.1f} mm beyond the r {r:.1f} screwdriver path; "
            f"r 12 finger zone up to 60 mm: {'clear' if not fh else 'touches ' + ', '.join(fh)}.")
    out("- Basket tray overhangs the bay: pull its pin and slide it off to the left first (unchanged).\n")
    _ = bay


# ------------------------------------------------------------------ 6. deck
def check_deck():
    import make_rear_deck as rd
    out("## 6. Rear deck v06: grooves, overhang, towers\n")
    for sx in rd.STRAP_XS:
        x0, x1 = sx - rd.STRAP_W / 2, sx + rd.STRAP_W / 2
        sup = "over the rover plate (supported)" if x0 > rd.PLATE_BACK else "**over the overhang**"
        out(f"- Strap groove S2 at x {x0:.0f} to {x1:.0f}: {rd.DECK_T - rd.STRAP_DEPTH:.1f} mm web left, {sup}.")
    out(f"- Overhang behind the plate's back edge (x {rd.PLATE_BACK:.0f}, measured): {rd.PLATE_BACK - rd.DECK_BACK:.1f} mm, "
        f"full {rd.DECK_T:.0f} mm thick, no groove or hole (v05 had a strap groove there leaving 2 mm). It carries only "
        "the NUC's rear ≈45 mm (lips); the carrier's towers stand over the supported plate.")
    out(f"- Right edge at y {rd.RIGHT_Y[0]:.0f}: Fictionlab's spec gives the upper mounting platform as 299 × 183 mm (edge at y -91.5; "
        "the team's estimate was ≈188, edge -94; the measured length, 305, is longer than the spec's 299). The right towers "
        f"(y {rd.TOWER_Y[0][0]:.1f} to {rd.TOWER_Y[0][1]:.1f}) stand 3–8 mm past the spec edge on the deck's full 5 mm: a short "
        "compressive cantilever, not load-critical. The NUC's right side (y -94) was already 2.5 mm past it in v05.")
    out(f"- Towers {rd.TOWER_W} × {rd.TOWER_L} mm, {rd.TOWER_TOP - rd.DECK_T:.0f} mm tall, with a {rd.KEY[0]:.0f} × {rd.KEY[1]:.0f} × "
        f"{rd.KEY[2]:.0f} key; carrier underside 2.0 mm above the NUC's lid (NUC 38 on its feet, measured 2 Dec).\n")


# ------------------------------------------------------------------ 7. arm sweep
sys.path.insert(0, str(ROOT / "scripts"))


def arm_check(S):
    import cad_scene as cs
    from scipy.optimize import least_squares
    out("## 7. Arm sweep (nominal, capsule model)\n")
    out("Links as capsules of radius 24 mm between joint origins (official myCobot 280 Pi URDF chain), gripper as a "
        "capsule of radius 30 mm from its flange to the jaw tips (adaptive gripper 110 × 90 × 60), gripper pointing straight "
        "down. Joint limits ±165° (±175° for joint 6) about joint 1's zero, which faces the robot's side (robot_layout §3; "
        "which side is still [VERIFY]): both are tried. IK by least squares from several seeds, with a soft penalty that "
        "pushes the arm away from the bank, stack, camera and table, so the table reports the BEST clearance found for "
        "each target, not just any solution.\n")
    lim = np.radians([165, 165, 165, 165, 165, 175])
    names = ("power bank", "bank saddle v01", "DDR-60G-12 converter", "converter bracket v01", "Jetson kit envelope", "switch", "Stack carrier v02", "RealSense",
             "camera bracket v05", "acrylic table", "NUC")
    obb = {k: S[k].val().BoundingBox() for k in names}

    def fk(q):
        pts, g, tip = cs.arm_points(q)
        return np.array(pts), np.array(g), np.array(tip)

    def seg_box(a, b, bb, n=24):
        t = np.linspace(0, 1, n)[:, None]
        p = a + (b - a) * t
        lo = np.array([bb.xmin, bb.ymin, bb.zmin]); hi = np.array([bb.xmax, bb.ymax, bb.zmax])
        d = np.maximum(np.maximum(lo - p, 0), p - hi)
        return float(np.sqrt((d * d).sum(1)).min())

    LO = {k: np.array([bb.xmin, bb.ymin, bb.zmin]) for k, bb in obb.items()}
    HI = {k: np.array([bb.xmax, bb.ymax, bb.zmax]) for k, bb in obb.items()}
    T = np.linspace(0, 1, 16)[:, None]

    def clear(q, ignore=()):
        pts, g, tip = fk(q)
        segs = [(pts[i], pts[i + 1]) for i in range(2, len(pts) - 1)] + [(g, tip)]
        P = np.concatenate([a + (b - a) * T for a, b in segs])
        R = np.concatenate([np.full(len(T), 24.0)] * (len(segs) - 1) + [np.full(len(T), 30.0)])
        res_ = {}
        for k in LO:
            if k in ignore:
                continue
            d = np.maximum(np.maximum(LO[k] - P, 0), P - HI[k])
            res_[k] = float((np.sqrt((d * d).sum(1)) - R).min())
        return res_

    def solve(target, yaw0, ignore):
        lo, hi = -lim.copy(), lim.copy()
        lo[0] += yaw0; hi[0] += yaw0
        def res(q, w):
            pts, g, tip = fk(q)
            d = (tip - g) / np.linalg.norm(tip - g)
            pen = [w * min(0.0, c - 10.0) for c in clear(q, ignore).values()]
            return np.concatenate([tip - target, 60 * (d - np.array([0, 0, -1])), pen])
        best = None
        th = math.atan2(target[1], target[0])
        sols = []
        t1s = [t for t in (th, th + 2 * math.pi, th - 2 * math.pi) if lo[0] <= t <= hi[0]]
        for q2 in np.linspace(-2.0, 2.0, 5):  # stage 1: plain IK from a grid of elbow seeds (finds every branch)
            for q3 in np.linspace(-2.2, 2.2, 5):
                for t1 in t1s:
                    seed = np.clip(np.array([t1, q2, q3, -1.5, 0, 0]), lo + 1e-3, hi - 1e-3)
                    r = least_squares(lambda q: res(q, 0.0), seed, bounds=(lo, hi))
                    if np.linalg.norm(fk(r.x)[2] - target) < 1.0 and not any(np.allclose(r.x, q, atol=0.05) for q in sols):
                        sols.append(r.x)
        sols.sort(key=lambda q: -min(clear(q, ignore).values()))
        for q in sols[:4]:  # stage 2: push each branch away from obstacles, keep the best clearance that still reaches
            for x in (q, least_squares(lambda q_: res(q_, 1.0), q, bounds=(lo, hi)).x):
                err = float(np.linalg.norm(fk(x)[2] - target))
                if err > 3:
                    continue
                c = min(clear(x, ignore).values())
                if best is None or c > best[2]:
                    best = (x, err, c)
        return best

    targets = []
    for name, y in (("green pocket", -31.0), ("blue pocket", 37.0), ("orange pocket", 105.0)):
        targets.append((f"{name}, above (tip z 85)", np.array([-193.0, y, 85.0])))
        targets.append((f"{name}, down (tip z 25)", np.array([-193.0, y, 25.0])))
    targets.append(("block on a 200 mm platform, 250 mm ahead of joint 1", np.array([250.0, 0.0, 40.0])))
    targets.append(("block on a 200 mm platform, 200 mm ahead, 100 mm right", np.array([200.0, -100.0, 40.0])))
    out("| Target | Joint 1 zero facing left (+y) | Joint 1 zero facing right (−y) |")
    out("|---|---|---|")
    rows = []
    for name, tgt in targets:
        cells = []
        for yaw0 in (math.pi / 2, -math.pi / 2):
            ign = ("NUC",) if "pocket" not in name else ()
            b = solve(tgt, yaw0, ign)
            if b is None:
                cells.append("**not reachable** within the joint limits")
            else:
                cl = clear(b[0], ign)
                worst = sorted((v, k) for k, v in cl.items())[:2]
                txt = "; ".join(f"{k} {v:+.0f} mm" for v, k in worst)
                cells.append(("**" if worst[0][0] < 0 else "") + txt + ("**" if worst[0][0] < 0 else ""))
            rows.append((name, yaw0, b))
        out(f"| {name} | {cells[0]} | {cells[1]} |")
    out("\nValues: best clearance found between the arm's capsule envelope and each obstacle's bounding box (negative = "
        "envelope overlaps the box: the arm or gripper would hit it in that pose). Conservative boxes and capsules; "
        "not a motion plan. Add the bank + saddle (x -121…-51, y ±92, top z 125), the stack (x -341…-235, "
        "y -100…24, top ≈ z 113) and the camera as MoveIt collision objects and let MoveIt plan the moves.\n")
    return rows


# ------------------------------------------------------------------ 8. mass, CoM, stability
def mass_and_stability(S):
    import cad_scene as cs
    out("## 8. Mass, centre of mass and tipping\n")
    rho = dict(PETG=1.27, PLA=1.24, PMMA=1.19)
    v = lambda n: S[n].val().Volume() / 1000.0  # noqa: E731
    # printed parts: solid volume x density x effective fill (walls + infill; estimate 0.6-0.8)
    printed = [("lidar base plate (PETG, 5 walls 40 %)", v("lidar base plate") * rho["PETG"] * 0.65, S["lidar base plate"]),
               ("camera bracket v05 + cradle (PETG/PLA, 4 walls 40 %)", (v("camera bracket v05") + v("camera cradle v01")) * rho["PETG"] * 0.7,
                S["camera bracket v05"]),
               ("bank saddle v01 (PETG 3 walls 20 %)", v("bank saddle v01") * rho["PETG"] * 0.75, S["bank saddle v01"]),
               ("converter bracket v01 (PETG 4 walls 40 %)", v("converter bracket v01") * rho["PETG"] * 0.75, S["converter bracket v01"]),
               ("rear deck v06 (PETG 4 walls 25 %)", v("rear deck v06") * rho["PETG"] * 0.65, S["rear deck v06"]),
               ("Stack carrier v02 (PETG 3 walls 25 %)", v("Stack carrier v02") * rho["PETG"] * 0.7, S["Stack carrier v02"]),
               ("basket rail + tray + inserts (PLA)", (v("basket rail") + v("basket tray") + v("insert +0") + 2 * v("insert -68")) * rho["PLA"] * 0.5,
                S["basket tray"]),
               ("acrylic table (PMMA, solid)", v("acrylic table") * rho["PMMA"], S["acrylic table"]),
               ("table-edge clips × 5 (100 %)", 5 * 1.21 * rho["PLA"], S["clip C3"])]
    items = []
    for n, m, w in printed:
        c = w.val().Center()
        items.append((n, m / 1000.0, (c.x, c.y, c.z), "calc from CAD volume"))
    st = S["Jetson kit envelope"].val().Center()
    bought = [
        ("myCobot 280 Pi arm (carry pose; moved below)", 0.86, None, "datasheet"),
        ("adaptive gripper", 0.15, None, "estimate"),
        ("RPLidar A2M12 + cable + adapter", 0.196, (-40, 0, 33), "measured"),
        ("RealSense D435i", 0.10, (103, 0, 78), "datasheet"),
        ("Intel NUC 12 Pro", 0.528, (-288.3, -38, 24), "measured"),
        ("Jetson Orin Nano dev kit", 0.176, (st.x, st.y, st.z), "NVIDIA forum figure"),
        ("TP-Link LS1005G switch", 0.10, (-286.3, -38, 60), "estimate"),
        ("Anker Prime 26K 300W bank", 0.60, (-86.05, 0, 106), "Anker"),
        ("Mean Well DDR-60G-12 converter", 0.216, (44.8, -81.8, 135), "Mean Well datasheet"),
        ("DIN rail 52 mm + 2 × M4 + 20 V split (2 × WAGO 221-413) + terminal adaptors", 0.04, (-30, -95, 95), "estimate"),
        ("4 × M6 × 60 steel pillars", 0.06, (-70, 0, 43), "estimate"),
        ("screws, nuts, washers, 4 standoffs + inserts", 0.06, (-150, 0, 40), "estimate"),
        ("straps S1, S2 + ties + pads", 0.05, (-200, -40, 60), "estimate"),
        ("cables D1–D6, P1–P4, trigger leads", 0.40, (-150, -80, 40), "estimate (not weighed)"),
    ]
    for n, m, p, src in bought:
        items.append((n, m, p, src))
    cargo = ("cargo: 3 blocks in the basket (≈20+30+20 mm cubes, PLA/wood ≈ 60 g)", 0.06, (-193, 37, 30), "estimate")
    items.append(cargo)
    out("| Item | Mass (kg) | Source |")
    out("|---|---|---|")
    for n, m, p, src in items:
        out(f"| {n} | {m:.3f} | {src} |")
    payload = sum(m for _, m, _, _ in items)
    out(f"| **Payload total** | **{payload:.2f}** | rover limit ≈5 kg (Fictionlab) → margin {5 - payload:+.2f} kg |")
    out("")

    rover_m, rover_xy = 6.5, (-128.4, 0.0)  # Fictionlab 6.5 kg; CoM assumed between the axles on the centre line
    WHEEL_X, WHEEL_Y = (24.2, -280.9), 194.5  # axles (official model), wheel centre line y

    def total(q, cargo_in_gripper=0.0):
        pts, g, tip = cs.arm_points(q)
        pts = np.array(pts)
        # arm mass spread: base housing 0.35 kg at its centre, remaining 0.51 kg along the links; gripper at its centre
        arm = [(0.35, np.array([0, 0, 83 + 40]))]
        segs = [(pts[i], pts[i + 1]) for i in range(1, len(pts) - 1)]
        L = sum(np.linalg.norm(b - a) for a, b in segs)
        for a, b in segs:
            arm.append((0.51 * np.linalg.norm(b - a) / L, (a + b) / 2))
        arm.append((0.15 + cargo_in_gripper, (np.array(g) + np.array(tip)) / 2))
        ms = [(m, np.array(p, float)) for n, m, p, _ in items if p is not None] + arm
        M = sum(m for m, _ in ms)
        c = sum(m * p for m, p in ms) / M
        return M, c

    out(f"Tipping uses the rover's 6.5 kg (Fictionlab) with its centre of mass ASSUMED midway between the axles on the centre "
        f"line; its height is unknown, so the slope and deceleration limits are given for an assumed whole-robot CoM height "
        f"range. Support rectangle: axles x {WHEEL_X[1]} and {WHEEL_X[0]}, wheel centre lines y ±{WHEEL_Y} "
        "(the rocker suspension lets the support shift: treat margins as optimistic).\n")
    out("| Arm pose | Payload CoM x, y, z (mm) | Margin to the nearest tipping edge (mm) | Edge | Slope to tip at CoM height 120 / 200 mm above the plate (≈316 / 396 mm above floor) |")
    out("|---|---|---|---|---|")
    poses = {"carry (gripper down near the table)": cs.ARM_CARRY,
             "straight out forwards (horizontal), 50 g block": (0.0, -math.pi / 2 + 0.0, 0.0, 0.0, 0.0, 0.0),
             "straight out to the right, 50 g block": (-math.pi / 2, -math.pi / 2, 0.0, 0.0, 0.0, 0.0),
             "straight out backwards over the rear": (math.pi, -math.pi / 2, 0.0, 0.0, 0.0, 0.0)}
    for name, q in poses.items():
        Mp, cp = total(q, 0.05 if "block" in name else 0.0)
        Mt = Mp + rover_m
        rov = np.array([rover_xy[0], rover_xy[1], -60.0])
        ct = (Mp * cp + rover_m * rov) / Mt
        edges = {"front axle": WHEEL_X[0] - ct[0], "rear axle": ct[0] - WHEEL_X[1],
                 "left wheels": WHEEL_Y - ct[1], "right wheels": WHEEL_Y + ct[1]}
        e, mgn = min(edges.items(), key=lambda kv: kv[1])
        slopes = " / ".join(f"{math.degrees(math.atan2(mgn, 196 + h)):.0f}°" for h in (120, 200))
        out(f"| {name} | {cp[0]:.0f}, {cp[1]:.0f}, {cp[2]:.0f} | {mgn:.0f} | {e} | {slopes} |")
    out("\nThe whole-robot CoM height is not known: the rows show what the margin means for two assumed heights. "
        "Deceleration to tip ≈ g × margin / height (e.g. 150 mm margin at 350 mm → ≈4 m/s², far above a 0.4 m/s rover's braking), "
        "but a fast arm move with the rover stopped adds its own inertial load, and cutting the arm's power drops it. "
        "Test: with the arm straight out to each side and backwards, push gently at the top of the arm and on a 10° ramp; "
        "nothing lifts.\n")
    return payload


def main():
    out("# Assembly checks (generated)\n")
    out("Generated by `scripts/check_assembly.py` (3 Dec 2026 review; DDR-60G-12 converter and its bracket added 8 Dec). Nominal CAD and stand-in geometry: "
        "evidence for the design, **not** a physical verification. The physical checklist is in "
        "[`assembly_fit_tests.md`](assembly_fit_tests.md).\n")
    check_exports()
    S = scene()
    check_interference(S)
    check_fasteners()
    check_scan(S)
    check_battery(S)
    check_deck()
    arm_check(S)
    mass_and_stability(S)
    out("## Cable routes (CAD path lengths, minimum)\n")
    out("| ID | From | To | CAD path (mm) | Fastening points |")
    out("|---|---|---|---|---|")
    for c in cr.CABLES:
        out(f"| {c['id']} | {c['frm']} | {c['to']} | {cr.length(c):.0f} | {', '.join(c['via']) or '—'} |")
    out("\nPath lengths exclude connector bodies, service loops and slack. Unknowns per cable are in the cable-routing sheets.")
    OUTMD.write_text("\n".join(REPORT) + "\n")
    print("wrote", OUTMD.relative_to(ROOT))


if __name__ == "__main__":
    main()
