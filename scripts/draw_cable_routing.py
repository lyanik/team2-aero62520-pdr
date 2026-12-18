"""Cable-routing sheets CR-01 Rev C (8 Dec 2026; Rev B 3 Dec review), drawn from the assembled CAD.

Rev C: the arm's 20 -> 12 V converter is a Mean Well DDR-60G-12 on converter bracket v01 in the
table's front-right corner; the 20 V split is 2 WAGO 221-413 on the right strip; P2b/P4 re-routed.

Run from the repo root:   python3 scripts/draw_cable_routing.py
-> docs/design/mechanical/cable_routing/cable_routing_v02.pdf (A3, 5 sheets) and one SVG per sheet.

Rev B replaces PR #26's schematic sheets (Rev A, reportlab, not to scale) with views projected
from the same scene as the renderings (scripts/cad_scene.py) and the same cable polylines as the
assembly checks (scripts/cable_routes.py). Plan and side views are true scale (1:2 on A3).
Cable LENGTHS are not specified: the schedule gives the CAD path as a minimum only. Port
positions that are not known are marked TBC; mounting parts that are not released are marked.
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle
from shapely.geometry import Polygon as SPoly
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
for d in ("arm_table", "rear_deck", "cable_clips"):
    sys.path.insert(0, str(ROOT / "hardware/CAD" / d))
import cable_routes as cr  # noqa: E402

OUT = ROOT / "docs/design/mechanical/cable_routing"
A3 = (420.0, 297.0)
MM = 1 / 25.4
PT = 2.83  # points per mm of text height
plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none"})
REV = "CR-01 Rev C, 8 Dec 2026"
COLK = dict(usb="#7b4fb0", data="#1767a6", power="#c2570c")
INK, GREY, PALE = "#1c2b36", "#6b7784", "#eef2f5"
N_SHEETS = 5


# ------------------------------------------------------------------ page furniture
def sheet(n, title, sub):
    fig = plt.figure(figsize=(A3[0] * MM, A3[1] * MM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, A3[0])
    ax.set_ylim(0, A3[1])
    ax.axis("off")
    ax.add_patch(Rectangle((8, 8), 404, 281, fill=False, lw=0.8, ec=INK))
    ax.text(14, 281, title, fontsize=4.6 * PT, weight="bold", va="top", color=INK)
    ax.text(14, 272.5, sub, fontsize=2.5 * PT, va="top", color="#38444f")
    # title block
    x0, y0, w, h = 300, 8, 112, 22
    ax.add_patch(Rectangle((x0, y0), w, h, fill=False, lw=0.8, ec=INK))
    rows = ["Team 2, AERO62520, Aero robot", "Cable routing and restraint, " + REV,
            "Robot frame x forwards, y left, z up; origin at the rover plate front edge", f"Sheet {n} of {N_SHEETS}"]
    for i, r in enumerate(rows):
        ax.text(x0 + 2, y0 + h - 4.5 - i * 5, r, fontsize=2.2 * PT, color=INK, weight="bold" if i == 0 else None)
    return fig, ax


def legend(ax, x, y):
    items = [("usb", "USB (also powers the sensor)"), ("data", "Ethernet"), ("power", "Power lead (dashed)")]
    for i, (k, t) in enumerate(items):
        ax.plot([x, x + 9], [y - i * 5, y - i * 5], color=COLK[k], lw=1.6, ls="--" if k == "power" else "-")
        ax.text(x + 11, y - i * 5, t, fontsize=2.2 * PT, va="center")
    y2 = y - 17
    sym = [("clip", "Printed table-edge clip (C1–C5)"), ("tie", "Cable tie (T…) / carrier tie (K…)"),
           ("sr", "Strain-relief tie at a sensor (SR…)"), ("strap", "Hook-and-loop strap (S1, S2)")]
    for i, (k, t) in enumerate(sym):
        fix_symbol(ax, (x + 4.5, y2 - i * 5), k, 1.0)
        ax.text(x + 11, y2 - i * 5, t, fontsize=2.2 * PT, va="center")


def fix_symbol(ax, p, kind, s=1.0, label=None, off=(2.5, 2.0)):
    x, y = p
    if kind == "clip":
        ax.add_patch(Rectangle((x - 1.6 * s, y - 1.6 * s), 3.2 * s, 3.2 * s, fc="#2f9e6b", ec=INK, lw=0.4, zorder=6))
    elif kind == "tie":
        ax.add_patch(Polygon([(x - 1.8 * s, y - 1.2 * s), (x + 1.8 * s, y - 1.2 * s), (x, y + 1.8 * s)], fc="#222", ec="#222",
                             lw=0.3, zorder=6))
    elif kind == "sr":
        ax.add_patch(Circle((x, y), 1.7 * s, fc="#d0312d", ec=INK, lw=0.4, zorder=6))
    elif kind == "strap":
        ax.add_patch(Rectangle((x - 3.5 * s, y - 1.2 * s), 7 * s, 2.4 * s, fc="#3d5a80", ec=INK, lw=0.3, alpha=0.9, zorder=6))
    if label:
        ax.text(x + off[0], y + off[1], label, fontsize=2.1 * PT, weight="bold", color=INK, zorder=7,
                bbox=dict(fc="white", ec="none", pad=0.2, alpha=0.85))


def notes(ax, x, y, head, lines, w=None, fs=2.25):
    ax.text(x, y, head, fontsize=2.6 * PT, weight="bold", va="top", color=INK)
    yy = y - 5.2
    for ln in lines:
        ax.text(x, yy, ln, fontsize=fs * PT, va="top", color="#26323c")
        yy -= fs * 1.75
    return yy


# ------------------------------------------------------------------ projection of the scene
_SCENE = None


def scene():
    global _SCENE
    if _SCENE is None:
        import cad_scene as cs
        _SCENE = cs.parts()
    return _SCENE


def outline(mesh, plane):
    """Union of the mesh's projected triangles: plane 'xy' (top) or 'xz' (side from the right)."""
    v = mesh.vertices[:, [0, 1]] if plane == "xy" else mesh.vertices[:, [0, 2]]
    tris = [SPoly(v[f]) for f in mesh.faces]
    tris = [t for t in tris if t.area > 1e-3]
    return unary_union(tris).buffer(0)


def draw_poly(ax, geom, T, **kw):
    gs = [geom] if geom.geom_type == "Polygon" else list(getattr(geom, "geoms", []))
    for g in gs:
        if g.is_empty:
            continue
        ax.add_patch(Polygon(np.array([T(p) for p in np.asarray(g.exterior.coords)]), closed=True, **kw))


def view(ax, plane, origin, scale, include, styles, cut=None):
    """Draw scene parts. plane 'xy': page up = +x, page right = -y. plane 'xz': page right = +x, up = +z."""
    ox, oy = origin
    if plane == "xy":
        T = lambda p: (ox - scale * p[1], oy + scale * p[0])  # noqa: E731
    else:
        T = lambda p: (ox + scale * p[0], oy + scale * p[1])  # noqa: E731
    groups = {}
    for name, mesh, col, _ in scene():
        key = next((k for k in include if name.startswith(k)), None)
        if key is None or name.startswith("cable"):
            continue
        groups.setdefault(key, []).append(mesh)
    order = list(include)
    for k in order:
        if k not in groups:
            continue
        geom = unary_union([outline(m, plane) for m in groups[k]])
        if cut is not None:
            geom = geom.intersection(cut)
        st = dict(fc="none", ec=GREY, lw=0.5)
        st.update(styles.get(k, {}))
        draw_poly(ax, geom, T, **st)
    return T


def T3(T, plane):
    return (lambda p: T((p[0], p[1]))) if plane == "xy" else (lambda p: T((p[0], p[2])))


def draw_cables(ax, T, plane, ids=None, lw=1.3, label=True, lab_at=None):
    P = T3(T, plane)
    for c in cr.CABLES:
        if ids and c["id"] not in ids:
            continue
        pts = np.array([P(p) for p in c["pts"]])
        ls = (0, (4, 2)) if c["kind"] == "power" else "-"
        ax.plot(pts[:, 0], pts[:, 1], color=COLK[c["kind"]], lw=lw, ls=ls, solid_capstyle="round", zorder=5)
        # plug envelopes at both ends (≈ connector body, not to exact size)
        for p in (pts[0], pts[-1]):
            ax.add_patch(Rectangle((p[0] - 1.3, p[1] - 1.3), 2.6, 2.6, fc="white", ec=COLK[c["kind"]], lw=0.7, zorder=6))
        if label:
            i = (lab_at or {}).get(c["id"], len(pts) // 2)
            q = pts[min(i, len(pts) - 1)]
            ax.text(q[0], q[1], c["id"], fontsize=2.1 * PT, color="white", weight="bold", ha="center", va="center", zorder=8,
                    bbox=dict(boxstyle="round,pad=0.18", fc=COLK[c["kind"]], ec="none"))


def draw_fix(ax, T, plane, keys, offs=None):
    P = T3(T, plane)
    for k in keys:
        kind, p, _ = cr.FIX[k]
        fix_symbol(ax, P(p), kind, 1.0, k, (offs or {}).get(k, (2.4, 1.8)))


# ------------------------------------------------------------------ sheet 1: plan
def sheet_top(pdf):
    import make_rear_deck as rd
    fig, ax = sheet(1, "Cable routes, plan view",
                    "Top view, scale 1:2 on A3. FRONT is at the top of the page; the robot's RIGHT is on the right of the page. "
                    "Projected from the assembled CAD; cables from scripts/cable_routes.py.")
    s = 0.5
    T = view(ax, "xy", (150, 195), s,
             ["rover body", "wheel", "battery bay", "lidar base plate", "RPLidar", "pillar", "rear deck", "Intel NUC", "basket",
              "arm table", "under-table camera bracket", "camera cradle", "RealSense", "joint1", "bank saddle", "power bank", "converter bracket", "DIN rail", "DDR-60G-12",
              "20 V split", "stack carrier", "network switch", "Jetson Orin"],
             {"rover body": dict(fc="#f4f5f6", ec="#9aa3ab", lw=0.5), "wheel": dict(fc="#d9dcdf", ec="#9aa3ab"),
              "battery bay": dict(fc="#f7d774", ec="#b38b00", lw=0.6, hatch="////", alpha=0.6),
              "lidar base plate": dict(fc="#f3c6c8", ec="#a33"), "RPLidar": dict(fc="#c8ccd0", ec="#333"),
              "pillar": dict(fc="#9aa3ab", ec="#333"), "rear deck": dict(fc="#d8eedc", ec="#4b8b57"),
              "Intel NUC": dict(fc="#c7cbd0", ec="#333", lw=0.6), "basket": dict(fc="none", ec="#777", lw=0.6, ls=(0, (2, 1.5))),
              "arm table": dict(fc="#e8f4fb", ec="#5a8fb0", lw=0.7, alpha=0.55), "under-table camera bracket": dict(fc="#b9bec4", ec="#333"),
              "camera cradle": dict(fc="#b9bec4", ec="#333"), "RealSense": dict(fc="#555", ec="#222"),
              "joint1": dict(fc="#d3d6da", ec="#333", lw=0.6), "bank saddle": dict(fc="#bfe3c8", ec="#2e7d46"),
              "power bank": dict(fc="none", ec="#222", lw=0.9), "DDR-60G-12": dict(fc="#fff", ec="#333"),
              "converter bracket": dict(fc="#bfe3c8", ec="#2e7d46"), "DIN rail": dict(fc="#9aa3ab", ec="#333"),
              "20 V split": dict(fc="#fff", ec="#c2570c", lw=0.8), "stack carrier": dict(fc="#bfe3c8", ec="#2e7d46", alpha=0.6),
              "network switch": dict(fc="none", ec="#333", ls="--"), "Jetson Orin": dict(fc="none", ec="#222", lw=0.9, ls=(0, (3, 1.5)))})
    # strap S1 and S2 bands
    for (x0, x1), (y0, y1) in (((-113, -93), (-114.5, 95.5)), ((-279, -257), (-100, 24))):
        a, b = T((x0, y0)), T((x1, y1))
        ax.add_patch(Rectangle((min(a[0], b[0]), min(a[1], b[1])), abs(b[0] - a[0]), abs(b[1] - a[1]), fc="#3d5a80", alpha=0.28,
                               ec="#3d5a80", lw=0.5, zorder=4))
    draw_cables(ax, T, "xy", lab_at={"D1": 1, "D2": 2, "P1": 12, "P2a": 1, "P3": 1, "D3": 2, "D4": 2, "P4": 2, "P2": 1, "P2b": 1,
                                     "D5": 1, "D6": 1})
    draw_fix(ax, T, "xy", ["C1", "C2", "C3", "C4", "C5", "SR1", "T1a", "T2a", "T2b", "T4", "T5", "SR2", "K1", "K2"],
             offs={"T1a": (2.4, -3.5), "T4": (2.6, -1.0), "T5": (2.6, -1.0), "K1": (-7.5, 2.2), "K2": (-7, 1.5), "SR1": (2.2, 2.2),
                   "C1": (-6.5, -3), "SR2": (2.4, 2.0)})
    ax.text(*T((-103, 60)), "S1", fontsize=2.3 * PT, weight="bold", color="#1d3557", ha="center", va="center")
    ax.text(*T((-268, -20)), "S2", fontsize=2.3 * PT, weight="bold", color="#1d3557", ha="center", va="center")
    # labels for zones
    lab = [((-230, 70), "BATTERY BAY, keep clear\nslides back, lifts out", "#7a5c00"),
           ((-60, 125), "ARM TABLE (acrylic)", "#336"), ((-318, -150), "REAR STACK\nNUC, carrier,\nswitch, Jetson", INK),
           ((-86, -40), "bank on saddle", INK), ((-193, 105), "basket tray (dashed)\nslides off left first", "#555")]
    for p, t, c in lab:
        ax.text(*T(p), t, fontsize=2.1 * PT, color=c, ha="center", va="center", weight="bold")
    # battery removal arrow
    a, b = T((-200, 62)), T((-330, 62))
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", lw=1.0, color="#7a5c00"))
    # front / right markers
    ax.annotate("", xy=T((150, 0)), xytext=T((115, 0)), arrowprops=dict(arrowstyle="-|>", lw=1.4, color=INK))
    ax.text(*T((158, 0)), "FRONT", ha="center", va="bottom", fontsize=2.6 * PT, weight="bold")
    ax.text(*T((128, -150)), "ROBOT RIGHT →", ha="center", va="center", fontsize=2.4 * PT, weight="bold")
    ax.text(*T((128, 150)), "← ROBOT LEFT", ha="center", va="center", fontsize=2.4 * PT, weight="bold")
    legend(ax, 270, 262)
    notes(ax, 270, 215, "Read with sheets 2–5", [
        "Front bundle D1 + D2 shares C1 (front edge) and C2–C5",
        "(right edge, loops under the acrylic). Power leads do NOT",
        "go through the clips. P1, P2a, P3 leave the table over its",
        "back edge and join D1/D2 at the rear-right pillar (T1).",
        "P2 → 20 V split (WAGO, table) → P2a (down to the Jetson) and",
        "P2b → DDR-60G-12 (front-right corner) → P4 (arm, 12 V). P2b and P4 stay on the table.",
        "C5 sits in front of strap S1's band; P1, P2a, P3 cross S1",
        "ON TOP of it, never under it. The bundle rises to the stack outside the front-right",
        "tower (T4); P1 and D3 run on to the NUC's rear (T5).",
        "No cable crosses the battery bay or its slide-back path.",
        "Jetson (dash-dot) and carrier are drawn as fitted, but the",
        "carrier released 9 Dec (NVIDIA hole pattern).",
        "Plug squares mark connector ends, not their exact size.",
        "Port positions marked TBC on sheet 4 are not known yet."])
    ax.text(14, 14, "Scale bar:", fontsize=2.2 * PT, va="center")
    for i in range(5):
        ax.add_patch(Rectangle((32 + i * 10, 12.5), 10, 3, fc=INK if i % 2 == 0 else "white", ec=INK, lw=0.4))
    ax.text(82, 14, "100 mm on the robot (1:2)", fontsize=2.2 * PT, va="center")
    pdf.savefig(fig)
    fig.savefig(OUT / "01_plan_route.svg")
    plt.close(fig)


# ------------------------------------------------------------------ sheet 2: side
def sheet_side(pdf):
    fig, ax = sheet(2, "Cable routes, side view from the right",
                    "Scale 1:2 on A3, FRONT on the right. Table-top route, the rear-right pillar (T1) and the low lidar route (D3) "
                    "against the lidar scan plane. Arm drawn as its base only; hidden parts are not dashed.")
    s = 0.5
    T = view(ax, "xz", (205, 176), s,
             ["wheel", "rover body", "lidar base plate", "RPLidar", "lidar window", "pillar", "arm table", "under-table camera bracket", "camera cradle",
              "RealSense", "joint1", "bank saddle", "power bank", "converter bracket", "DIN rail", "DDR-60G-12", "20 V split", "rear deck", "Intel NUC", "basket",
              "stack carrier", "network switch", "Jetson board", "Jetson Orin"],
             {"wheel": dict(fc="#e3e5e7", ec="#9aa3ab"), "rover body": dict(fc="#f1f2f3", ec="#9aa3ab"),
              "lidar base plate": dict(fc="#f3c6c8", ec="#a33"), "RPLidar": dict(fc="#c8ccd0", ec="#333"),
              "lidar window": dict(fc="#8d939a", ec="#333"), "pillar": dict(fc="#9aa3ab", ec="#333"),
              "arm table": dict(fc="#e8f4fb", ec="#5a8fb0"), "under-table camera bracket": dict(fc="#b9bec4", ec="#333"),
              "camera cradle": dict(fc="#b9bec4", ec="#333"), "RealSense": dict(fc="#555", ec="#222"),
              "joint": dict(fc="#d3d6da", ec="#333"), "gripper": dict(fc="#d3d6da", ec="#333"), "joint1": dict(fc="#d3d6da", ec="#333"),
              "bank saddle": dict(fc="#bfe3c8", ec="#2e7d46"), "power bank": dict(fc="#f7f7f7", ec="#222"),
              "DDR-60G-12": dict(fc="#fff", ec="#333"), "converter bracket": dict(fc="#bfe3c8", ec="#2e7d46"),
              "DIN rail": dict(fc="#9aa3ab", ec="#333"), "20 V split": dict(fc="#fff", ec="#c2570c"), "rear deck": dict(fc="#d8eedc", ec="#4b8b57"),
              "Intel NUC": dict(fc="#c7cbd0", ec="#333"), "basket": dict(fc="#e2e4e6", ec="#777"),
              "stack carrier": dict(fc="#bfe3c8", ec="#2e7d46"), "network switch": dict(fc="#f4f4f4", ec="#333"),
              "Jetson board": dict(fc="#2a6", ec="#163"), "Jetson Orin": dict(fc="none", ec="#222", ls=(0, (3, 1.5)))})
    # scan plane
    a, b = T((-380, cr.SCAN_Z)), T((150, cr.SCAN_Z))
    ax.plot([a[0], b[0]], [a[1], b[1]], color="#2e7d46", lw=0.9, ls=(0, (6, 3)), zorder=3)
    ax.text(b[0] + 1, b[1], "Lidar scan plane\nz 50 = 246 mm\nabove the floor", fontsize=2.1 * PT, color="#2e7d46", va="center")
    for z, t in ((0, "Rover plate z 0 (196 mm)"), (73, "Table underside z 73"), (83, "Table top z 83 (279 mm)")):
        p = T((150, z))
        ax.plot([p[0] - 2, p[0]], [p[1], p[1]], color=GREY, lw=0.5)
        ax.text(p[0] + 1, p[1], t, fontsize=2.0 * PT, color=GREY, va="center")
    draw_cables(ax, T, "xz", ids=["D1", "D2", "D3", "P1", "P2a", "P3", "P4", "D4"],
                lab_at={"D1": 3, "D2": 6, "D3": 6, "P1": 2, "P2a": 9, "P3": 11, "P4": 1, "D4": 2})
    draw_fix(ax, T, "xz", ["C1", "C3", "C5", "SR1", "T1a", "T1b", "T1c", "T2a", "T2b", "T4", "T5", "SR2", "S2"],
             offs={"T1a": (-8, 2), "T1b": (-8, 0), "T1c": (-8, -3), "T4": (2.5, -5), "T5": (-9, 2.5), "S2": (3, 2.5),
                   "SR1": (2.5, 3), "C1": (2.5, -4.5), "T2a": (-3, -5), "T2b": (-3, -5), "SR2": (2, 2.5)})
    ax.text(*T((-136, 40)), "rear-right\npillar", fontsize=2.0 * PT, ha="right", va="center", color=GREY)
    ax.text(14, 30, "Scale bar:", fontsize=2.2 * PT, va="center")
    for i in range(5):
        ax.add_patch(Rectangle((32 + i * 10, 28.5), 10, 3, fc=INK if i % 2 == 0 else "white", ec=INK, lw=0.4))
    ax.text(82, 30, "100 mm on the robot (1:2)", fontsize=2.2 * PT, va="center")
    notes(ax, 14, 70, "At the rear-right pillar (T1)", [
        "T1a above the scan, T1b below it, T1c at the foot. Keep the",
        "bundle tight to the pillar's outer face (y ≈ −92), as it already",
        "blocks ≈5° of the scan; a loose bundle widens that slice.",
        "Measure the blocked angles with all cables fitted and enter",
        "them in laser_filters."], fs=2.15)
    notes(ax, 145, 70, "Low and rear routes", [
        "D3 leaves the lidar's back on the red base plate (SR2),",
        "below the scan, joins the bundle at T1c, runs along the deck's",
        "right edge (T2a, T2b) to T5 and the NUC's rear USB.",
        "The riser at T4 (outside the front-right tower) is behind",
        "the table and the basket, inside the stack's blind slice."], fs=2.15)
    pdf.savefig(fig)
    fig.savefig(OUT / "02_side_route.svg")
    plt.close(fig)


# ------------------------------------------------------------------ sheet 3: details
def sheet_details(pdf):
    import make_cable_clips as mc
    import make_rear_deck as rd
    import make_stack_carrier as sc
    fig, ax = sheet(3, "Details of the loaded clip, power split and rear stack",
                    "Detail A shows table-edge clip v03 on the right edge, section along the edge (3:1). Detail B shows the power distribution "
                    "(not to scale). Detail C shows the rear stack, section at strap S2 (x −268) seen from behind (1:1).")
    # --- detail A: clip section at 4:1, looking along the right edge (robot right on the page's right)
    s, o = 3.0, (95.0, 140.0)
    t, W, depth = 10.0, mc.WALL, 12.0
    P = lambda u, v: (o[0] + s * u, o[1] + s * v)  # noqa: E731  u: clip depth (0 = jaw tips, inboard), v: up
    U = [(0, 0), (depth + W, 0), (depth + W, t + 2 * W), (0, t + 2 * W), (0, t + W), (depth, t + W), (depth, W), (0, W)]
    a0, a1 = P(-20, W), P(depth, W + t)
    ax.add_patch(Rectangle(a0, a1[0] - a0[0], a1[1] - a0[1], fc="#e8f4fb", ec="#5a8fb0", lw=0.8))
    ax.text(*P(-9, W + t / 2), "10 mm acrylic\n(arm table)", fontsize=2.2 * PT, ha="center", va="center")
    ax.add_patch(Polygon([P(u, v) for u, v in U], closed=True, fc="#9ed4b6", ec=INK, lw=0.8))
    lc = (7.0, -(mc.LOOP_D / 2 + W) + 0.5)
    th = np.linspace(0, 2 * np.pi, 90)
    ax.add_patch(Polygon([P(lc[0] + (mc.LOOP_D / 2 + W) * np.cos(a_), lc[1] + (mc.LOOP_D / 2 + W) * np.sin(a_)) for a_ in th],
                         closed=True, fc="#9ed4b6", ec=INK, lw=0.8))
    ax.add_patch(Polygon([P(lc[0] + (mc.LOOP_D / 2) * np.cos(a_), lc[1] + (mc.LOOP_D / 2) * np.sin(a_)) for a_ in th],
                         closed=True, fc="white", ec=INK, lw=0.6))
    g0 = P(lc[0] - mc.LOOP_OPEN / 2, lc[1] - mc.LOOP_D / 2 - W - 0.3)
    ax.add_patch(Rectangle(g0, s * mc.LOOP_OPEN, s * (W + 0.6), fc="white", ec="none"))
    for (dx, dy), r, k in (((-2.7, 0.3), 2.5, "usb"), ((2.6, 0.3), 3.0, "data")):
        ax.add_patch(Circle(P(lc[0] + dx, lc[1] + dy), s * r, fc=COLK[k], ec=INK, lw=0.5, alpha=0.9))
    ax.text(*P(lc[0] - 2.7, lc[1] + 0.3), "D1", color="white", fontsize=2.2 * PT, ha="center", va="center", weight="bold")
    ax.text(*P(lc[0] + 2.6, lc[1] + 0.3), "D2", color="white", fontsize=2.2 * PT, ha="center", va="center", weight="bold")
    ax.annotate("D1 RealSense USB + D2 arm Ethernet:\n≈11 mm together (cable_clips v03 note);\ndiameters drawn are placeholders,\n"
                "measure both before printing 5 clips", xy=P(lc[0] + 5, lc[1] - 2), xytext=(16, 72), fontsize=2.2 * PT,
                arrowprops=dict(arrowstyle="-|>", lw=0.5))
    ax.annotate("Snap-in opening 5.5, facing down\n(away from the table)", xy=(g0[0] + s * mc.LOOP_OPEN / 2, g0[1]),
                xytext=(16, 50), fontsize=2.2 * PT, arrowprops=dict(arrowstyle="-|>", lw=0.5))
    ax.annotate("Jaw gap 10.0, 0.4 bumps at the tips", xy=P(0.5, W + t), xytext=(105, 190), fontsize=2.2 * PT,
                arrowprops=dict(arrowstyle="-|>", lw=0.5))
    ax.annotate("Table edge (robot right →)", xy=P(depth + W, W + t / 2), xytext=(140, 176), fontsize=2.2 * PT,
                arrowprops=dict(arrowstyle="-|>", lw=0.5))
    ax.text(14, 226, "DETAIL A, loaded table-edge clip v03 (3:1)", fontsize=2.8 * PT, weight="bold")
    ax.text(14, 220, "Section along the edge. Loop Ø12 inside, lowest point z 56 = 6 mm above the scan plane.", fontsize=2.1 * PT)
    ax.text(14, 215, "Only D1 + D2 go in the loop; power leads are never added. Fit-test ONE clip with the real cables first.",
            fontsize=2.1 * PT)

    # --- detail B: power split
    bx, by = 210, 240
    ax.text(bx, by + 18, "DETAIL B, power split (labels on both ends of every lead)", fontsize=2.8 * PT, weight="bold")

    def blk(x, y, w, h, t, fc="#fff"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6", fc=fc, ec=INK, lw=0.7))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=2.15 * PT)
    blk(bx, by - 42, 34, 50, "POWER BANK\nAnker Prime 26K\n300 W (not bought)\n\non the arm table,\nports to the right", "#f2f2f2")
    rows = [("USB-C 1", "P1  20 V trigger lead", "NUC DC-in (rear)", "rear deck", by + 2),
            ("USB-C 2", "P2  20 V trigger lead", "20 V split (WAGO)", "table", by - 12),
            ("USB-A", "P3  5 V lead", "Switch DC jack", "rear deck", by - 38)]
    for port, lead, dst, where, y in rows:
        ax.text(bx + 35, y + 1.5, port, fontsize=2.0 * PT, color=GREY)
        ax.plot([bx + 34.6, bx + 88], [y, y], color=COLK["power"], lw=1.4, ls=(0, (4, 2)))
        ax.text(bx + 50, y + 1.5, lead, fontsize=2.1 * PT, color=COLK["power"], weight="bold")
        blk(bx + 89, y - 4.5, 44, 9, f"{dst}")
        ax.text(bx + 136, y, where, fontsize=2.0 * PT, color=GREY, va="center")
    yA, yB = by - 18, by - 28
    ax.plot([bx + 111, bx + 111, bx + 120], [by - 16.5, yA - 6, yA - 6], color=COLK["power"], lw=1.2, ls=(0, (4, 2)))
    ax.plot([bx + 111, bx + 111, bx + 150], [yA - 6, yB, yB], color=COLK["power"], lw=1.2, ls=(0, (4, 2)))
    ax.text(bx + 121, yA - 5, "P2a 20 V → Jetson DC jack (rear deck, descends at T1)", fontsize=2.05 * PT, color=COLK["power"], va="center")
    ax.text(bx + 151, yB, "P2b 20 V → DDR-60G-12 (front-right corner)", fontsize=2.05 * PT, color=COLK["power"], va="center")
    ax.text(bx + 151, yB - 5, "→ P4 12 V → arm DC socket (stays on the table)", fontsize=2.05 * PT, color=COLK["power"], va="center")
    ax.text(bx, by - 54, "Before connecting, check every trigger lead's voltage and polarity at its plug with a meter; meter the "
            "converter's 12 V before P4 goes on;", fontsize=2.0 * PT)
    ax.text(bx, by - 58.5, "only the converter's 12 V reaches the arm (20 V would damage it). Plugs are 5.5 × 2.5 for the NUC and Jetson, "
            "5.5 × 2.1 for the arm; WAGO 221-413 rated 24 A.", fontsize=2.0 * PT)

    # --- detail C: rear stack section at x = -268, seen from behind (page right = robot LEFT? no: from behind, robot right on the right)
    cx, cz, sc_ = 300, 42, 1.0
    C = lambda y, z: (cx - sc_ * (y + 38), cz + sc_ * z * 1.0)  # noqa: E731  (from behind: robot right (-y) on the page's right)
    C = lambda y, z: (cx + sc_ * (-(y) - 38) * -1.0 * -1.0, cz + sc_ * z)  # noqa: E731
    C = lambda y, z: (cx + sc_ * (-y - 38), cz + sc_ * z)  # noqa: E731

    def rect(y0, y1, z0, z1, **kw):
        a, b = C(y0, z0), C(y1, z1)
        ax.add_patch(Rectangle((min(a[0], b[0]), min(a[1], b[1])), abs(b[0] - a[0]), abs(b[1] - a[1]), **kw))
    ax.text(cx - 75, cz + 128, "DETAIL C, rear stack at strap S2 (x −268), seen from behind (1:1)", fontsize=2.8 * PT, weight="bold")
    rect(-130, 95, -8, 0, fc="#f1f2f3", ec="#9aa3ab", lw=0.5)
    ax.text(*C(60, -4), "rover plate", fontsize=2.0 * PT, va="center", ha="center", color=GREY)
    rect(31, 94, -2, 0, fc="#f7d774", ec="#b38b00", lw=0.5, hatch="////")
    ax.text(*C(62, 8), "battery bay\n(y ≥ 31)", fontsize=2.0 * PT, va="center", ha="center", color="#7a5c00")
    rect(rd.RIGHT_Y[0], rd.RIGHT_Y[1], 0, 5, fc="#d8eedc", ec="#4b8b57", lw=0.6)
    rect(rd.NUC_Y[0], rd.NUC_Y[1], 5, 43, fc="#c7cbd0", ec="#333", lw=0.6)
    ax.text(*C(-38, 24), "NUC (38 on its feet)", fontsize=2.1 * PT, ha="center", va="center")
    for ty0, ty1 in rd.TOWER_Y:
        rect(ty0, ty1, 5, 45, fc="#9ed4b6", ec="#2e7d46", lw=0.5, ls="--")
    ax.text(*C(-108, 30), "towers\n(beyond)", fontsize=1.9 * PT, ha="right", va="center", color="#2e7d46")
    rect(sc.Y_RIGHT, sc.Y_LEFT, 45, 48.5, fc="#bfe3c8", ec="#2e7d46", lw=0.6)
    ax.text(*C(30, 47), "carrier v02 (2.0 above the NUC)", fontsize=2.0 * PT, va="center", ha="right", color="#2e7d46")
    sw = sc.stack_boxes()
    rect(sc.SW_C[1] - 45, sc.SW_C[1] + 45, 48.5, 71.5, fc="#f4f4f4", ec="#333", lw=0.6)
    ax.text(*C(-38, 60), "switch LS1005G", fontsize=2.1 * PT, ha="center", va="center")
    bz = sw["board_z"]
    rect(sc.J_C[1] - 39.5, sc.J_C[1] + 39.5, bz, bz + 1.6, fc="#2a6", ec="#163", lw=0.6)
    rect(sc.J_C[1] - 45.25, sc.J_C[1] + 45.25, bz + 1.6, bz + 30, fc="none", ec="#222", lw=0.6, ls=(0, (3, 1.5)))
    ax.text(*C(-38, bz + 16), "Jetson kit envelope (heatsink, fan open on top)", fontsize=2.0 * PT, ha="center", va="center")
    for dy in (-29, 29):
        rect(sc.J_C[1] + dy - 2.8, sc.J_C[1] + dy + 2.8, 54.5, bz, fc="#d9c27a", ec="#7a6a2b", lw=0.4, alpha=0.5)
    ax.text(*C(-12, 78), "standoffs, length\nfrom measurement", fontsize=1.9 * PT, ha="center", va="center", color="#7a6a2b")
    s2 = [(21.6, -1.5), (-96.5, -1.5), (-96.5, 48.5), (-83, 72.8), (7, 72.8), (20, 48.5), (20, 5.5), (22.6, 4.0), (22.6, -1.5)]
    pts = np.array([C(y, z) for y, z in s2])
    ax.plot(pts[:, 0], pts[:, 1], color="#3d5a80", lw=2.4, alpha=0.85, zorder=6)
    ax.text(*C(-112, 70), "S2: under the deck (groove),\nup the NUC's sides, through\nthe carrier's slots, over\nthe switch, under the board",
            fontsize=2.0 * PT, color="#1d3557", ha="left", va="center")
    for c, z in (("data", 60), ("power", 55), ("usb", 85), ("power", 86)):
        a = C(-102, 15)
        b = C(-102, z)
        ax.plot([a[0], b[0]], [a[1], b[1]], color=COLK[c], lw=1.2, ls=(0, (4, 2)) if c == "power" else "-")
    ax.text(*C(-104, 12), "riser at T4\n(x −243)", fontsize=1.9 * PT, ha="left", va="top", color=INK)
    p = C(-125, -8)
    ax.text(p[0], p[1] - 3, "robot RIGHT →", fontsize=2.1 * PT, ha="right", weight="bold")
    p = C(92, -8)
    ax.text(p[0], p[1] - 3, "← robot LEFT", fontsize=2.1 * PT, ha="left", weight="bold")
    pdf.savefig(fig)
    fig.savefig(OUT / "03_details.svg")
    plt.close(fig)


# ------------------------------------------------------------------ sheet 4: schedule
def sheet_schedule(pdf):
    fig, ax = sheet(4, "Cable schedule",
                    "Label both ends of every lead with its ID. Route zones and fastening points in order from the source. "
                    "CAD path = length of the drawn route only. Buy-to length is NOT specified (add connector bodies, loops, slack).")
    cols = [("ID", 10), ("From (port)", 50), ("To (port)", 52), ("Route", 78), ("Fastening points, in order", 66),
            ("CAD path", 15), ("Not known yet / check", 120)]
    route_txt = {
        "D1": "camera loop → front edge → right edge → rear-right pillar → deck right edge → riser",
        "D2": "front of arm base → front edge → right edge (with D1) → pillar → deck → riser",
        "D3": "base plate top, below the scan → pillar foot → deck right edge → NUC rear",
        "D4": "antenna hole → drilled hole in the red plate → flat on the plate, below the scan → pillar foot → deck right edge → riser",
        "D5": "short patch at the stack's rear", "D6": "short patch at the stack's right side",
        "P1": "bank right end → over the table's back edge → pillar → deck → NUC rear",
        "P2": "bank right end → WAGO split, on the table", "P2a": "split → over the back edge → pillar → deck → riser",
        "P2b": "split → inboard of pillar 2 → between arm base and converter → its front terminals", "P3": "bank → over the back edge → pillar → deck → riser",
        "P4": "converter's front terminals → across the table's front → arm's front socket"}
    x0, y = 12, 255
    xs = [x0]
    for _, w in cols:
        xs.append(xs[-1] + w)
    for (h, w), x in zip(cols, xs):
        ax.text(x + 1, y, h, fontsize=2.3 * PT, weight="bold", color="#2e7d46", va="center")
    y -= 4
    ax.plot([x0, xs[-1]], [y, y], color=INK, lw=0.6)
    rowh = 15.2
    import textwrap
    for i, c in enumerate(cr.CABLES):
        yy = y - i * rowh
        if i % 2 == 0:
            ax.add_patch(Rectangle((x0, yy - rowh), xs[-1] - x0, rowh, fc="#f3f6f8", ec="none"))
        vals = [c["id"], c["frm"], c["to"], route_txt[c["id"]], ", ".join(c["via"]) or "—", f"≥{cr.length(c):.0f} mm",
                cr.UNKNOWN[c["id"]]]
        for j, (v, x) in enumerate(zip(vals, xs)):
            width = int(cols[j][1] / 1.55)
            t = "\n".join(textwrap.wrap(v, width)[:5])
            ax.text(x + 1, yy - 1.2, t, fontsize=2.3 * PT, va="top", color=COLK[c["kind"]] if j == 0 else "#1f2a33",
                    weight="bold" if j == 0 else None, linespacing=1.15)
    yb = y - len(cr.CABLES) * rowh - 3
    ax.text(x0, yb, "Fastening points are C1 front edge (x 80.5, y −88), C2–C5 right edge at x 45, 0, −40, −86, SR1 camera-end tie at C1, "
            "T1a/T1b/T1c rear-right pillar (z 66 / 28 / 17), T2a/T2b deck slots x −175 / −215, T4 front-right tower slot, "
            "T5 rear-right tower slot and SR2 lidar adapter.", fontsize=2.0 * PT, va="top")
    ax.text(x0, yb - 4.5, "Straps (not cable restraints) are S1, bank + saddle round the table (rear band slots, x −113…−93); "
            "and S2, deck + carrier + switch (x −279…−257). K1/K2 are releasable ties from the carrier front bar to the front towers.",
            fontsize=2.0 * PT, va="top")
    pdf.savefig(fig)
    fig.savefig(OUT / "04_cable_schedule.svg")
    plt.close(fig)


# ------------------------------------------------------------------ sheet 5: service and checks
def sheet_service(pdf):
    fig, ax = sheet(5, "Service access, removal and acceptance checks",
                    "What must come apart without pulling a cable, and how to check the routing once fitted. "
                    "For service loops, leave slack by eye at each connector and follow each cable's own bend limits (not specified here).")
    y = notes(ax, 14, 262, "Battery swap (often), nothing to unplug", [
        "1. If the basket is fitted, pull its pin and slide the tray off to the left.",
        "2. Loosen the battery's three hand screws (front-inner just behind the red plate; rear one at x −282,",
        "   where the nearest fixed part, the stack carrier, is 5 mm beyond an 8 mm screwdriver circle).",
        "3. Slide the battery back, lift it out, unplug it. No cable, strap or tie crosses the bay or the slide/lift path",
        "   (checked in CAD with scripts/check_assembly.py §5). S2 runs down the NUC's left side 10 mm short of the bay."], fs=2.6)
    y = notes(ax, 14, y - 4, "Arm table off (to reach the lidar)", [
        "Switch off. Support the table. Unplug D1 at the Jetson, D2 at the switch, P1 at the NUC, P2a at the Jetson and P3",
        "at the switch. Cut or release T4, T2b, T2a and T1c–T1a as needed so these leads lift with the table.",
        "The bank (on its saddle, S1 stays on), WAGO split, converter + bracket, P2b and P4 stay on the table with the arm.",
        "Undo the 4 × M6 table screws and lift straight up. Never lift against a connected lead."], fs=2.6)
    y = notes(ax, 14, y - 4, "Rear stack (NUC, switch, Jetson)", [
        "Release S2; cut K1/K2 (releasable ties). Unplug D1, D2, D4, P2a, P3 at the stack and D5/D6 inside it.",
        "Lift the carrier with the switch and Jetson off the tower keys. The NUC then lifts out of its lips (P1, D3 at its rear).",
        "The rear deck comes off with 1 thumb screw (unchanged)."], fs=2.6)
    y = notes(ax, 14, y - 4, "Connector ends", [
        "At the camera, leave a loose service loop between the USB-C plug and SR1 so the plug never carries the bundle's weight;",
        "the plug's own strain relief must not be bent at the socket. At the arm, lead its plugs up and to the side, not over",
        "the camera's lens. At the lidar, SR2 sits on the base plate close to the adapter board. Leave finger room to unplug every",
        "plug at the switch, Jetson and NUC; check the switch's RJ45 latches can be pressed under the Jetson."], fs=2.6)
    notes(ax, 238, 262, "Acceptance checks with everything fitted", [
        "☐ One clip fits the acrylic and D1 + D2 without crushing either.",
        "☐ Labels at both ends match sheet 4; every power output",
        "   checked with a meter before it is connected.",
        "☐ Battery out and back with the stack, straps and cables in place.",
        "☐ Table off and back without pulling a lead.",
        "☐ Drive, turn and stop hard 5 times; bank, carrier, switch,",
        "   Jetson, NUC not moved; no strap on a port, fan or vent.",
        "☐ Lidar scan with all cables fitted, blocked angles measured",
        "   and entered in laser_filters; nothing new in the scan.",
        "☐ Arm moved through the camera view, platform reach and all",
        "   three pockets (MoveIt scene with bank, stack, camera),",
        "   no contact with cables, bank, saddle or stack.",
        "☐ After 25 min working, NUC, Jetson and bank temperatures",
        "   acceptable, nothing softened (PLA near the bank/stack).",
        "☐ No cable tighter than its natural bend at any connector."], fs=2.6)
    notes(ax, 238, 150, "Changes from Rev A (PR #26)", [
        "Views projected from the CAD at 1:2 (Rev A was not to scale).",
        "Switch + Jetson on the stack carrier (towers on deck v06),",
        "  not on the NUC's lid; S2 replaces the two stack straps.",
        "S1 goes through the bank saddle's rear-band slots;",
        "  C5 at x −86, in front of S1's band.",
        "D3 to a NUC REAR USB port, as the front ports face the",
        "  basket tray 3.8 mm away.",
        "Splitter placed on the table's right strip (x −78…−50).",
        "Rev C (8 Dec) puts the DDR-60G-12 on converter bracket v01 in the",
        "  front-right corner (tab under pillar 2's M6); WAGO split.",
        "Ties at the towers are T4 (riser) and T5 (NUC rear)."], fs=2.6)
    pdf.savefig(fig)
    fig.savefig(OUT / "05_service_and_checks.svg")
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with PdfPages(OUT / "cable_routing_v02.pdf") as pdf:
        pdf.infodict().update(Title="Aero cable routing and restraint, CR-01 Rev C", Author="Team 2")
        sheet_top(pdf)
        sheet_side(pdf)
        sheet_details(pdf)
        sheet_schedule(pdf)
        sheet_service(pdf)
    print("wrote", (OUT / "cable_routing_v02.pdf").relative_to(ROOT))


if __name__ == "__main__":
    main()
