"""2D technical drawings of every part we make, for the PDR (26 Nov; v02 3 Dec review; v03 8 Dec).

Run from the repo root:  python3 scripts/draw_parts.py
-> coursework/CWK4_preliminary_design_review/2026_12_18_Team2_CWKDesign_TechnicalDrawings_v03.pdf

v02: under-table camera bracket v05 (was "front camera clamp v04"), rear deck v06, new bank saddle
v01 and Stack carrier v02 (released 9 Dec from NVIDIA's carrier-board layout), two assembly sheets with item and
hardware lists, scale labels that match the views.
v03 (8 Dec): new converter bracket v01 (sheet 14) for the Mean Well DDR-60G-12 that replaces the
buck-converter stand-in; table assembly updated; 16 sheets.

Views are hidden-line projections (OpenCascade HLR, via CadQuery) of the exported STEP files in
hardware/CAD/, so the drawings always match the files we print and cut. Each sheet is A3
landscape, drawn at a true scale (1:1 or 1:2) with a title block, overall and locating
dimensions and a hole table. All sizes come from the generating scripts' parameters.
"""
from math import atan2, degrees
from pathlib import Path

import cadquery as cq
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from OCP.BRepLib import BRepLib
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape

CAD = Path("hardware/CAD")
OUT = "coursework/CWK4_preliminary_design_review/2026_12_18_Team2_CWKDesign_TechnicalDrawings_v03.pdf"
A3 = (420.0, 297.0)
MM = 1 / 25.4
plt.rcParams.update({"font.family": "DejaVu Sans"})
TXT = 3.2  # text height in mm on paper (≈9 pt)
PT = TXT / 0.3528 * 0.72

VIEWS = {  # name: (projection dir (towards the viewer), x direction on paper)
    "top": ((0, 0, 1), (1, 0, 0)),
    "bottom": ((0, 0, -1), (1, 0, 0)),
    "right": ((0, -1, 0), (1, 0, 0)),     # seen from -Y: u = x, v = z
    "rear": ((-1, 0, 0), (0, -1, 0)),     # seen from -X: u = -y, v = z
    "front": ((1, 0, 0), (0, 1, 0)),      # seen from +X: u = y, v = z
    "iso": ((1, -1, 1), (1, 1, 0)),
}


def hlr(shape, view):
    d, xd = VIEWS[view]
    algo = HLRBRep_Algo()
    algo.Add(shape.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(), gp_Dir(*d), gp_Dir(*xd))))
    algo.Update()
    algo.Hide()
    h = HLRBRep_HLRToShape(algo)
    out = {}
    for key, comps in (("vis", (h.VCompound(), h.Rg1LineVCompound(), h.OutLineVCompound())),
                       ("hid", (h.HCompound(), h.OutLineHCompound()))):
        lines = []
        for c in comps:
            if c is None or c.IsNull():
                continue
            BRepLib.BuildCurves3d_s(c, 1e-6)
            for e in cq.Shape.cast(c).Edges():
                n = 2 if e.geomType() == "LINE" else 40
                pts = np.array([e.positionAt(t).toTuple()[:2] for t in np.linspace(0, 1, n)])
                lines.append(pts)
        out[key] = lines
    return out


def proj(p, view):
    """Model point -> 2D view coordinates (same mapping as the HLR projector)."""
    d, xd = (np.array(v, float) for v in VIEWS[view])
    d /= np.linalg.norm(d)
    xd /= np.linalg.norm(xd)
    yd = np.cross(d, xd)
    p = np.asarray(p, float)
    return np.array([p @ xd, p @ yd])


class Sheet:
    def __init__(self, pdf, title, part, file, material, qty, make, scale, notes, n, total, mass=None, scale_note=None,
                 status=None):
        self.pdf, self.s = pdf, scale
        self.labels = []
        self.fig = plt.figure(figsize=(A3[0] * MM, A3[1] * MM))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, A3[0])
        self.ax.set_ylim(0, A3[1])
        self.ax.axis("off")
        ax = self.ax
        ax.add_patch(plt.Rectangle((10, 10), 400, 277, fill=False, lw=0.8))
        # title block (bottom right, 170 x 40)
        x0, y0, w = 240, 10, 170
        ax.add_patch(plt.Rectangle((x0, y0), w, 44, fill=False, lw=0.8))
        rows = [("Part", part), ("File", file), ("Material", material), ("Qty / make", f"{qty}, {make}"),
                ("Scale", scale_note or ((f"1:{int(round(1 / scale))}" if scale <= 1 else f"{scale:g}:1")
                                         + " on A3 (isometric views smaller), units mm")),
                ("Team 2, AERO62520", "Drawn L. Yanik, 26 Nov 2026, rev. 14 Dec 2026, PDR v03")]
        for i, (k, v) in enumerate(rows):
            y = y0 + 44 - 7 * (i + 1) + 1.5
            ax.text(x0 + 2, y + 1.6, k, fontsize=PT * 0.8, color="#555", va="center")
            ax.text(x0 + 30, y + 1.6, v, fontsize=PT, va="center", weight="bold" if i == 0 else None)
            ax.plot([x0, x0 + w], [y - 1.5 + 7 * 0, y - 1.5], lw=0.3, color="#999") if i < 5 else None
        ax.text(x0 + w - 2, y0 + 2, f"Sheet {n} of {total}", fontsize=PT * 0.8, ha="right")
        ax.text(15, 281, title, fontsize=PT * 1.6, weight="bold", va="top")
        gen = ("General: dimensions in mm; tolerance ±0.2 unless stated (fits for printed parts are set by the gaps in "
               "printed_parts.md). Views are projections of the STEP file; hidden edges dashed.")
        ax.text(15, 273, gen, fontsize=PT * 0.8, color="#444", va="top")
        if notes:
            import textwrap
            wrapped = ["\n   ".join(textwrap.wrap(f"{i + 1}. {t}", 140)) for i, t in enumerate(notes)]
            ax.text(15, 15, "Notes:\n" + "\n".join(wrapped),
                    fontsize=PT * 0.85, va="bottom", linespacing=1.35)
        if mass:
            ax.text(x0 + w - 2, y0 + 44 + 2, mass, fontsize=PT * 0.8, ha="right", color="#444")
        if status:
            ax.text(210, 150, status, fontsize=PT * 5, color="#d0312d", alpha=0.18, ha="center", va="center", rotation=22,
                    weight="bold", zorder=0)
            ax.text(15, 266, status, fontsize=PT * 1.1, color="#d0312d", weight="bold", va="top")

    def view(self, shape, view, origin, label, hidden=True, scale=None):
        """Draw a view with its model point (0,0,0) at `origin` on paper. Returns a mapper."""
        lines = hlr(shape, view)
        s, (ox, oy) = scale or self.s, origin
        for pts in lines["vis"]:
            self.ax.plot(ox + s * pts[:, 0], oy + s * pts[:, 1], lw=0.6, color="k", solid_capstyle="round")
        if hidden:
            for pts in lines["hid"]:
                self.ax.plot(ox + s * pts[:, 0], oy + s * pts[:, 1], lw=0.35, color="#666", ls=(0, (2, 1.5)))
        allp = np.vstack([p for p in lines["vis"]]) if lines["vis"] else np.zeros((1, 2))
        lo, hi = allp.min(0), allp.max(0)
        t = self.ax.text(ox + s * (lo[0] + hi[0]) / 2, oy + s * lo[1] - 9, label, ha="center", va="top",
                         fontsize=PT * 0.9, weight="bold")
        self.labels.append((t, (ox + s * lo[0], oy + s * lo[1], ox + s * hi[0], oy + s * hi[1])))
        return lambda p: np.array([ox, oy]) + s * proj(p, view)

    def dim(self, a, b, off, text=None, axis="h", fs=1.0):
        """Linear dimension between paper points a and b; off = offset (mm on paper) of the dim line."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        ax = self.ax
        if axis == "h":
            y = (a[1] if off > 0 and a[1] > b[1] else b[1] if off > 0 else min(a[1], b[1])) + off
            y = max(a[1], b[1]) + off if off > 0 else min(a[1], b[1]) + off
            p1, p2 = np.array([a[0], y]), np.array([b[0], y])
            for q, p in ((a, p1), (b, p2)):
                ax.plot([q[0], p[0]], [q[1] + np.sign(off) * 1, p[1] + np.sign(off) * 1.5], lw=0.3, color="k")
            val = abs(b[0] - a[0]) / self.s
            tp, rot = (p1 + p2) / 2 + [0, 0.8], 0
        else:
            x = max(a[0], b[0]) + off if off > 0 else min(a[0], b[0]) + off
            p1, p2 = np.array([x, a[1]]), np.array([x, b[1]])
            for q, p in ((a, p1), (b, p2)):
                ax.plot([q[0] + np.sign(off) * 1, p[0] + np.sign(off) * 1.5], [q[1], p[1]], lw=0.3, color="k")
            val = abs(b[1] - a[1]) / self.s
            tp, rot = (p1 + p2) / 2 + [-0.8, 0], 90
        ax.annotate("", xy=p1, xytext=p2, arrowprops=dict(arrowstyle="<|-|>", lw=0.4, color="k",
                                                          mutation_scale=5, shrinkA=0, shrinkB=0))
        t = text if text is not None else f"{val:.1f}".rstrip("0").rstrip(".")
        ax.text(*tp, t, fontsize=PT * fs, ha="center", va="bottom" if axis == "h" else "center",
                rotation=rot, rotation_mode="anchor" if axis == "v" else "default",
                bbox=dict(fc="white", ec="none", pad=0.3))

    def note(self, p, text, at, fs=0.9):
        self.ax.annotate(text, xy=p, xytext=at, fontsize=PT * fs, ha="left", va="center",
                         arrowprops=dict(arrowstyle="-|>", lw=0.4, color="k", mutation_scale=5, shrinkA=1, shrinkB=0),
                         bbox=dict(fc="white", ec="none", pad=0.3))

    def table(self, x, y, title, header, rows, widths):
        ax = self.ax
        ax.text(x, y + 2, title, fontsize=PT, weight="bold")
        h = 5.0
        allr = [header] + rows
        for i, r in enumerate(allr):
            cx = x
            for c, wd in zip(r, widths):
                ax.add_patch(plt.Rectangle((cx, y - (i + 1) * h), wd, h, fill=i == 0, fc="#eee", ec="k", lw=0.3))
                ax.text(cx + 1.2, y - (i + 0.5) * h, str(c), fontsize=PT * 0.85, va="center")
                cx += wd

    def _place_labels(self):
        """Move each view label clear of other text, balloons and drawn lines (below, then beside its view)."""
        fig, ax = self.fig, self.ax
        r = fig.canvas.get_renderer()
        to_paper = ax.transData.inverted()

        def box(a):
            e = a.get_window_extent(r)
            (x0, y0), (x1, y1) = to_paper.transform([[e.x0, e.y0], [e.x1, e.y1]])
            return x0, y0, x1, y1

        def hit(b, c, m=0.6):
            return b[0] - m < c[2] and c[0] < b[2] + m and b[1] - m < c[3] and c[1] < b[3] + m

        pts = [l.get_xydata() for l in ax.lines if len(l.get_xydata())]
        segs = []
        for P in pts:
            for a, b in zip(P[:-1], P[1:]):
                n = max(2, int(np.hypot(*(b - a)) / 0.5))
                segs.append(np.linspace(a, b, n))
        cloud = np.vstack(segs) if segs else np.zeros((0, 2))
        patches = [p.get_window_extent(r) for p in ax.patches if isinstance(p, plt.Circle)]
        patches = [tuple(to_paper.transform([[e.x0, e.y0], [e.x1, e.y1]]).ravel()) for e in patches]

        def clear(t):
            b = box(t)
            if b[1] < 12 or b[0] < 12 or b[2] > 408 or b[3] > 270:
                return False
            if b[2] > 238 and b[1] < 56:  # title block
                return False
            for o in ax.texts:
                if o is not t and o.get_text().strip() and hit(b, box(o)):
                    return False
            if any(hit(b, c) for c in patches):
                return False
            inside = (cloud[:, 0] > b[0] - 0.4) & (cloud[:, 0] < b[2] + 0.4) & (cloud[:, 1] > b[1] - 0.4) & (cloud[:, 1] < b[3] + 0.4)
            return not inside.any()

        for t, (x0, y0, x1, y1) in self.labels:
            cx = (x0 + x1) / 2
            cands = [((cx, y0 - 9 - k), "center", "top") for k in range(0, 40, 2)]
            cands += [((x1 + 4, y0 + k), "left", "bottom") for k in range(0, 40, 2)]
            cands += [((x0 - 4, y0 + k), "right", "bottom") for k in range(0, 40, 2)]
            for xy, ha, va in cands:
                t.set_position(xy); t.set_ha(ha); t.set_va(va)
                if clear(t):
                    break
            else:
                print(f"  WARNING: no clear place for view label '{t.get_text()}'")
        # report any text that still overlaps other text
        texts = [o for o in ax.texts if o.get_text().strip()]
        for i, a in enumerate(texts):
            for c in texts[i + 1:]:
                if hit(box(a), box(c), m=-0.3):
                    print(f"  WARNING: overlap '{a.get_text()[:30]}' / '{c.get_text()[:30]}'")

    def save(self):
        self._place_labels()
        self.pdf.savefig(self.fig)
        plt.close(self.fig)


def load(path):
    return cq.importers.importStep(str(CAD / path)).val()


def bb(shape):
    b = shape.BoundingBox()
    return b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax


def fmt(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


# --------------------------------------------------------------------------- sheets
def lidar_base(pdf, n, N):
    sh = load("arm_table/lidar_base_v03.step")
    S = Sheet(pdf, "Lidar base plate v03", "Lidar base plate v03", "hardware/CAD/arm_table/lidar_base_v03.step",
              "PETG", 1, "3D print: top face on the bed, 5 walls, 40 % infill, no supports", 0.5,
              ["Datum A: the plate's front edge (x = −1 in the robot frame, 1 mm behind the rover plate's front edge). "
               "Datum B: the centre line.",
               "Rover bolt holes Ø6.0 (M5 with ±0.5 mm float) counterbored Ø9.6 ↧5.5 from the top, for 10 × M5 × 16 into the grid nuts.",
               "Hex pockets on the underside hold the nuts, 4 × M6 (pillars, AF 10.3 ↧5.3) and 2 × M5 (rear deck, AF 8.3 ↧4.3).",
               "Underside relieved 3 mm except Ø16 pads at the 10 bolts (clears the rover's screw heads).",
               "As fitted 25 Nov, 3 of the 10 rover holes miss the grid nuts by a few mm, so the plate is held by the other 7 (kept as is)."],
              n, N)
    top = S.view(sh, "top", (115, 180), "TOP")
    side = S.view(sh, "right", (115, 105), "SIDE (from the right)")
    rear = S.view(sh, "rear", (215, 105), "REAR")
    x0, x1, y0, y1, z0, z1 = bb(sh)
    S.dim(top((x0, y1, 0)), top((x1, y1, 0)), 8)
    S.dim(top((x1, y0, 0)), top((x1, y1, 0)), 8, axis="v")
    S.dim(side((x0, 0, z0)), side((x0, 0, z1)), -8, axis="v")
    S.dim(side((x1, 0, 0)), side((x1, 0, 3)), 6, axis="v", text="3")
    S.dim(rear((0, y0, z0)), rear((0, y1, z0)), -6)
    import sys
    sys.path.insert(0, str(CAD / "arm_table"))
    import make_arm_table as m
    rows, X0 = [], x1
    rows += [(f"A{i + 1}", fmt(X0 - x), fmt(y), "Ø6.0 thru, c'bore Ø9.6 ↧5.5 (top)", "M5 × 16 to rover") for i, (x, y) in enumerate(m.BOLTS)]
    h = m.LIDAR_HOLE_SQ / 2
    rows += [(f"B{i + 1}", fmt(X0 - (m.LIDAR_X + dx)), fmt(dy), "Ø3.4 thru, c'bore Ø6.2 ↧4 (under)", "M3 × 10 to lidar")
             for i, (dx, dy) in enumerate([(-h, -h), (-h, h), (h, -h), (h, h)])]
    rows += [(f"C{i + 1}", fmt(X0 - x), fmt(y), "Ø6.5 thru, hex AF10.3 ↧5.3 (under)", "M6 pillar stud") for i, (x, y) in enumerate(m.PILLARS)]
    rows += [(f"D{i + 1}", fmt(X0 - x), fmt(y), "Ø5.5 thru, hex AF8.3 ↧4.3 (under)", "Rear deck peg" if y > 0 else "M5 thumb screw, rear deck") for i, (x, y) in enumerate(m.DECK_NUTS)]
    S.table(245, 262, "Hole table (X from datum A, backwards; Y from datum B, + = left)",
            ["Hole", "X", "Y", "Feature", "Use"], rows, [11, 11, 11, 66, 39])
    for x, y in m.BOLTS + m.PILLARS + m.DECK_NUTS:
        pass
    S.note(top((m.LIDAR_X, m.LIDAR_D / 2, 13)), "Lidar outline Ø76 engraved 0.6 deep;\ncentre 39 from datum A",
           top((m.LIDAR_X - 20, 120, 13)))
    S.save()


def arm_table(pdf, n, N):
    import sys
    sys.path.insert(0, str(CAD / "arm_table"))
    import make_arm_table_lasercut as m
    t = (cq.Workplane("XY").center((m.X0 + m.X1) / 2, (m.Y0 + m.Y1) / 2).rect(m.X1 - m.X0, m.Y1 - m.Y0)
         .extrude(m.T).edges("|Z").fillet(m.R))
    for (x, y), d in m.HOLES:
        t = t.cut(cq.Workplane("XY").center(x, y).circle(d / 2).extrude(m.T + 1))
    sh = t.val()
    S = Sheet(pdf, "Arm table v03 (laser cut)", "Arm table v03", "hardware/CAD/arm_table/arm_table_lasercut_v03.dxf",
              "10 mm clear acrylic (PMMA)", 1, "Laser cut, Laserscript LS1690 (layer CUT; ENGRAVE optional)", 0.5,
              ["Datum A: back edge; datum B: right-hand edge (as in the DXF, origin bottom-left).",
               "Corner radius R8. Holes cut at final size (kerf ≈0.2 mm only enlarges clearance holes).",
               "Washers under every screw head; do not overtighten (acrylic cracks).",
               "As fitted 25 Nov, the 4 arm holes were drilled out to Ø6 to line up with the arm's inserts (DXF unchanged).",
               "The engrave layer has a 155 mm square guide (the maker's flat base size) for centring the arm, mast collar outline and an arrow pointing forwards."],
              n, N)
    top = S.view(sh, "top", (130, 165), "TOP (forwards →)")
    side = S.view(sh, "right", (130, 85), "SIDE")
    S.dim(top((m.X0, m.Y1, 0)), top((m.X1, m.Y1, 0)), 8)
    S.dim(top((m.X1, m.Y0, 0)), top((m.X1, m.Y1, 0)), 8, axis="v")
    S.dim(side((m.X1, 0, 0)), side((m.X1, 0, m.T)), 6, axis="v")
    names = ["Arm M4"] * 4 + ["Pillar M6"] * 4 + ["Mast M5"] + ["Collar M4"] * 2
    rows = [(f"H{i + 1}", fmt(x - m.X0), fmt(y - m.Y0), f"Ø{fmt(d)} thru", u)
            for i, (((x, y), d), u) in enumerate(zip(m.HOLES, names))]
    S.table(245, 262, "Hole table (X from datum A, forwards; Y from datum B, + = left)",
            ["Hole", "X", "Y", "Size", "Use"], rows, [11, 14, 14, 30, 30])
    S.note(top((0, 0, 10)), "Arm joint 1 axis on the rover\nplate's front edge (X 140, Y 114)", top((10, 150, 10)))
    S.save()


def small_part(pdf, n, N, path, title, mat, make, notes, views, dims, scale=1.0, tables=None, extra=None, mass=None,
               shift=None, scale_note=None, status=None):
    sh = load(path)
    if shift:
        sh = sh.translate(cq.Vector(*shift))
    S = Sheet(pdf, title, title, f"hardware/CAD/{path}", mat, 1 if "qty" not in (extra or {}) else extra["qty"], make,
              scale, notes, n, N, mass, scale_note, status)
    maps = {}
    for name, spec in views.items():
        v, org, label = spec[:3]
        maps[name] = S.view(sh, v, org, label, scale=spec[3] if len(spec) > 3 else None)
    for d in dims:
        name, a, b, off, axis = d[:5]
        txt = d[5] if len(d) > 5 else None
        S.dim(maps[name](a), maps[name](b), off, text=txt, axis=axis)
    for t in tables or []:
        S.table(*t)
    for name, p, text, at in (extra or {}).get("notes", []):
        S.note(maps[name](p), text, at)
    S.save()
    return sh


# --------------------------------------------------------------------------- v02: saddle, carrier, assemblies
def strap_len(pts):
    return sum(float(np.linalg.norm(np.subtract(a, b))) for a, b in zip(pts, pts[1:]))


def assembly_sheet(pdf, n, N, title, shapes, views, balloons, items, hardware, notes, scale=0.5, status=None):
    comp = cq.Compound.makeCompound([sh.val() if hasattr(sh, "val") else sh for sh in shapes.values()])
    S = Sheet(pdf, title, title, "assembly (from the part STEP files + stand-ins)", "—", 1, "Assembly drawing", scale, notes, n, N,
              scale_note=f"1:{int(round(1 / scale))} on A3, units mm", status=status)
    maps = {}
    b = comp.BoundingBox()
    corners = np.array([(x, y, z) for x in (b.xmin, b.xmax) for y in (b.ymin, b.ymax) for z in (b.zmin, b.zmax)])
    for name, (v, centre, label) in views.items():
        pr = np.array([proj(c, v) for c in corners])
        mid = (pr.min(0) + pr.max(0)) / 2
        org = (centre[0] - scale * mid[0], centre[1] - scale * mid[1])
        maps[name] = S.view(cq.Shape.cast(comp.wrapped), v, org, label, hidden=False)
    for no, vname, pt, off in balloons:
        q = maps[vname](pt)
        at = (q[0] + off[0], q[1] + off[1])
        S.ax.annotate("", xy=q, xytext=at, arrowprops=dict(arrowstyle="-", lw=0.4, color="k", shrinkA=0, shrinkB=0))
        S.ax.add_patch(plt.Circle(at, 3.2, fc="white", ec="k", lw=0.6, zorder=5))
        S.ax.text(*at, str(no), ha="center", va="center", fontsize=PT * 0.9, weight="bold", zorder=6)
        S.ax.plot(*q, "o", ms=1.6, color="k")
    S.table(245, 262, "Items", ["#", "Item", "Source / file", "Qty"], items, [8, 50, 92, 9])
    yh = 262 - 5 * (len(items) + 1) - 10
    S.table(245, yh, "Hardware and straps", ["Qty", "Part", "Where"], hardware, [12, 62, 85])
    S.save()


def table_assembly(pdf, n, N):
    import sys
    sys.path.insert(0, "scripts")
    import check_assembly as ca
    import make_bank_saddle as bs
    S_ = ca.scene()
    keep = ["acrylic table", "lidar base plate", "lidar", "pillar 1", "pillar 2", "pillar 3", "pillar 4", "camera bracket v05",
            "camera cradle v01", "RealSense", "1/4in low-head bolt", "bank saddle v01", "power bank", "arm housing",
            "converter bracket v01", "DIN rail (52 mm)", "DDR-60G-12 converter", "20 V split, 2 × WAGO 221-413 (stand-in)", "clip C1", "clip C2", "clip C3", "clip C4", "clip C5"]
    shapes = {k: S_[k] for k in keep}
    top = bs.TABLE_TOP + bs.FLOOR_T + bs.PAD_T + bs.BANK[2]
    sxb = bs.BANDS[0]
    s1 = [(sxb, 0, top), (sxb, -80.5, top), (sxb, -88, 85), (sxb, -114, 84), (sxb, -114, 72), (sxb, 95, 72), (sxb, 95, 84),
          (sxb, 88, 85), (sxb, 80.5, top), (sxb, 0, top)]
    L1 = strap_len(s1)
    assembly_sheet(
        pdf, n, N, "Assembly of the arm table, camera bracket, bank saddle and converter bracket", shapes,
        {"side": ("right", (125, 92), "SIDE (from the right, front →)"), "top": ("top", (125, 205), "TOP (front →)")},
        [(1, "top", (40, 70, 83), (-12, 14)), (2, "side", (-100, 0, 8), (-20, 6)), (3, "side", (-40, 0, 30), (-6, -16)),
         (4, "side", (-128, 0, 40), (-14, 0)), (5, "side", (85, 0, 62), (14, -14)), (6, "side", (110, 0, 85), (14, 8)),
         (7, "top", (-86, 30, 125), (-40, 10)), (8, "top", (-118, 70, 85), (-16, 12)), (9, "side", (0, 0, 140), (-12, 12)),
         (10, "top", (45, -82, 180), (24, -10)), (11, "top", (0, -112, 85), (20, -10)), (12, "top", (-64, -99, 95), (30, -4))],
        [("1", "Acrylic arm table v03 (10 mm)", "arm_table/arm_table_lasercut_v03.dxf", "1"),
         ("2", "Lidar base plate v03 (PETG)", "arm_table/lidar_base_v03.step", "1"),
         ("3", "RPLidar A2M12 (stand-in)", "bought", "1"), ("4", "Pillar M6 × 60 male-female", "bought", "4"),
         ("5", "Under-table camera bracket v05", "arm_table/camera_bracket_v05.step", "1"),
         ("6", "Camera cradle v01 + RealSense D435i", "arm_table/camera_cradle_v01.step", "1"),
         ("7", "Power bank (stand-in, Anker size)", "not bought", "1"), ("8", "Bank saddle v01 + 2 mm pad", "arm_table/bank_saddle_v01.step", "1"),
         ("9", "myCobot 280 Pi base housing (stand-in)", "Elephant Robotics model", "1"),
         ("10", "Converter bracket v01 + rail + DDR-60G-12", "arm_table/converter_bracket_v01.step", "1"),
         ("11", "Table-edge clip v03 (C1–C5)", "cable_clips/table_edge_clip_v03.step", "5"),
         ("12", "20 V split, 2 × WAGO 221-413 (stand-in)", "not bought", "1")],
        [("2", "M4 × 20 + DIN 125 washer", "arm front, through the bracket (5.2 into the inserts)"),
         ("2", "M4 × 16 + washer", "arm rear (5.2 into the inserts)"),
         ("4", "M6 × 20 + washer", "table onto the pillars (pillar 2 through the converter bracket's 2 mm tab, 6.4 in)"),
         ("2 + 2", "M4 × 12 + M4 nut", "DIN rail to the converter bracket (nuts in the panel's pockets)"), ("2", "M3 × 5 socket/button", "camera to cradle (2 into 3)"),
         ("1", "1/4\"-20 × 3/8\" low head (≤3.5)", "bracket + cradle into the camera (4.0 in)"),
         ("4 + 4", "M3 × 10; M6 nut", "lidar to plate; pillar nuts"), ("10", "M5 × 16", "base plate to rover (7 fitted)"),
         ("1", f"Strap S1, 20 mm, CAD loop ≈{L1:.0f} + overlap", "over the bank, rear-band slots, round the table"),
         ("1", "Non-slip pad 2 mm", "inside the saddle, under the bank")],
        ["Fit order is lidar onto the plate; pillars; plate onto the rover; bracket under the table's front edge, then the arm "
         "(4 × M4 from underneath, front 2 through the bracket's slots), web pushed against the edge before tightening.",
         "Camera on the cradle at the bench; cradle into the pocket; low-head 1/4\" bolt from below. Clips C1–C5 and cables are on the cable-routing sheets.",
         "Saddle on the table behind the arm, rear stops 1 mm in front of the rear pillars' washers; pad, bank (ports right), strap S1 "
         "through the slots in the band away from the ports, round the table's side edges, under the table.",
         "For the converter bracket, undo pillar 2's M6, slide the tab under it, refit the screw and washer; clip the DDR-60G-12 onto the rail, terminals forwards.",
         "Bought parts are stand-ins from published / measured sizes; the bank, converter and WAGOs are not bought yet."], scale=0.5)


def stack_assembly(pdf, n, N):
    import sys
    sys.path.insert(0, "scripts")
    import check_assembly as ca
    import make_stack_carrier as sc
    S_ = ca.scene()
    keep = ["rear deck v06", "NUC", "Stack carrier v02", "switch", "Jetson kit envelope", "standoff 1", "standoff 2", "standoff 3",
            "standoff 4", "basket rail", "basket tray"]
    shapes = {k: S_[k] for k in keep}
    s2 = [(21.6, 1.5), (-96.0, 1.5), (-96.0, 48.5), (-83.0, 72.8), (7.0, 72.8), (20.0, 48.5), (20.0, 5.5), (22.6, 4.0), (22.6, 1.5)]
    L2 = strap_len(s2) + 2 * 0  # loop length in the y-z plane
    assembly_sheet(
        pdf, n, N, "Assembly of the rear deck, NUC, stack carrier, switch and Jetson", shapes,
        {"side": ("right", (110, 72), "SIDE (from the right, front →)"), "rear": ("rear", (185, 140), "REAR (from behind)"),
         "top": ("top", (70, 207), "TOP (front →)")},
        [(1, "side", (-170, 0, 3), (10, -14)), (2, "side", (-320, 0, 24), (-16, -6)), (3, "side", (-238, 0, 47), (16, 4)),
         (4, "side", (-300, 0, 60), (-18, 4)), (5, "side", (-300, 0, 100), (-18, 8)), (6, "rear", (-300, -9, 70), (-16, 14)),
         (7, "side", (-193, 0, 15), (12, 14))],
        [("1", "Rear deck v06 (towers, one groove)", "rear_deck/rear_deck_v06.step", "1"),
         ("2", "Intel NUC 12 Pro (stand-in)", "measured 117 × 112 × 38", "1"),
         ("3", "Stack carrier v02", "rear_deck/stack_carrier_v02.step", "1"),
         ("4", "TP-Link LS1005G (stand-in)", "TP-Link 90 × 72 × 23", "1"),
         ("5", "Jetson Orin Nano kit envelope", "NVIDIA / JetsonHacks sizes", "1"),
         ("6", "M2.5 brass standoff, M–F", f"≈{sc.stack_boxes()['standoff_len']:.0f} long (7 mm underside allowance; pick at the bench)", "4"),
         ("7", "Basket rail v03 + tray v03", "basket/", "1")],
        [("1", "M5 × 16 thumb screw (≤ M5 × 16)", "deck flange to the red plate's right nut"),
         ("2", "M4 × 10 csk + M4 nut", "basket rail"), ("4", "M2.5 heat-set insert (M2.5 × 4)", "carrier bosses"),
         ("4", "M2.5 × 6 + washer", "Jetson to the standoffs (board holes Ø2.75)"),
         ("1", f"Strap S2, 20 mm, CAD loop ≈{L2:.0f} + overlap", "deck groove, NUC sides, carrier slots, over the switch"),
         ("2", "Releasable cable tie (K1, K2)", "carrier front bar to the front towers"),
         ("1", "Non-slip pad 1–2 mm", "between the carrier and the switch")],
        ["NUC drops between the 4 corner lips; the carrier's slots drop over the 4 tower keys, 2.0 above the NUC's lid (no load on the NUC).",
         "Switch inside the 4 corner stops, ports as they come; S2 under the deck, up both sides, through the carrier's slots, over the switch.",
         "Jetson on 4 M2.5 standoffs in the carrier's bosses, I/O edge to the robot's right. Hole pattern 92 × 58, Ø2.75, from NVIDIA's "
         "P3768 A04 board layout; underside allowance 7 (M.2 slots under the board); check the standoff length at the bench.",
         "Battery bay (rear-left) stays clear, as nothing in this assembly reaches y > 24 (bay from y ≈31)."], scale=0.5,
        status=None)


def main():
    import sys
    for d in ("arm_table", "basket", "rear_deck", "cable_clips"):
        sys.path.insert(0, str(CAD / d))
    import make_basket as mb
    import make_rear_deck as rd
    N = 16
    with PdfPages(OUT) as pdf:
        pdf.infodict().update(Title="Team 2 PDR technical drawings v03", Author="Team 2")
        lidar_base(pdf, 1, N)
        arm_table(pdf, 2, N)
        # 3 under-table camera bracket v05 (3 Dec review): plate under the acrylic on the arm's front screws
        small_part(pdf, 3, N, "arm_table/camera_bracket_v05.step", "Under-table camera bracket v05", "PETG (PLA works)",
                   "3D print: lying on either side face (70 wide), 4 walls, 40 % infill, no supports",
                   ["Plate under the 10 mm acrylic, centred on the arm, held by the arm's 2 front M4 screws (M4 × 20 + DIN 125 washer, "
                    "5.2 mm into the 10 mm inserts). Datum A: the acrylic's front top edge (0, 0), with the web pushed back against it.",
                    "M4 holes are SLOTS 4.5 wide, ±2 along x (centres 58 behind the edge, 45 apart), so they take a real screw-to-edge "
                    "distance of 56–60 (the table's arm holes were re-drilled Ø6 on 25 Nov; the cut file gives 58.0).",
                    "Nothing on top of the acrylic; web 0.2 in front of the edge, ≈30 clear of the arm's base housing.",
                    "Plate 4 thick at the screws, stepping at 45° to 10 thick towards the edge. Lowest point 4.2 above the lidar scan plane.",
                    "Pocket 15° down for the cradle (sheet 4) with back face, seat, 2 cheeks (inner faces 45°), 0.3 gap; 2 channels for the cradle's M3 heads.",
                    "Ø6.8 slot (3 long) through the 6 mm seat; Ø13.5 counterbore 3.5 deep for a 1/4\"-20 × 3/8\" LOW-HEAD bolt "
                    "(head ≤ 3.5 tall, ≤ Ø13), lowest point 6.1 above the scan, 4.0 mm into the camera. A socket head (6.35) would stand proud.",
                    "Camera centre 22.6 ahead of the edge, 5 below the acrylic's top (274 mm above the floor). Renamed from 'front camera clamp v04'."],
                   {"side": ("right", (95, 105), "SIDE (camera faces right)"), "top": ("top", (95, 205), "TOP"),
                    "front": ("front", (250, 120), "FRONT"), "iso": ("iso", (345, 225), "ISOMETRIC (3:4)", 0.75)},
                   [("top", (-70, 35, 0), (29.4, 35, 0), 8, "h"),
                    ("top", (-58, 22.5, 0), (-58, -22.5, 0), -8, "v", "45"),
                    ("top", (-58, -35, 0), (0, -35, 0), -8, "h", "58 ±2 (slots)"),
                    ("side", (-70, 0, -14), (-70, 0, -10), -8, "v", "4"),
                    ("side", (29.4, 0, -28.8), (29.4, 0, 4), 10, "v"),
                    ("top", (-70, 35, 0), (-70, -35, 0), -16, "v")], scale=1.0, shift=(-80.5, 0, -83.0),
                   scale_note="1:1 on A3 (isometric 3:4), units mm",
                   extra={"notes": [("side", (20, 0, -16), "Cradle pocket, 15° down", (95, 150)),
                                    ("top", (-58, 22.5, 0), "Slots for the arm's front M4 screws", (30, 258))]})
        # 4 camera cradle (2 Dec): camera screwed to it with its 2 rear M3, then dropped into the clamp
        small_part(pdf, 4, N, "arm_table/camera_cradle_v01.step", "Camera cradle v01 (new)", "PETG or PLA",
                   "3D print: back plate's rear face on the bed, 4 walls, 40 % infill, no supports",
                   ["L-shaped, 3 thick, 60 wide, with a seat under the D435i and a back plate behind it, both square to the camera.",
                    "Back plate: 2 × Ø3.4, 45 apart, at the camera's mid-height, for M3 × 5 socket or button heads into the camera's rear threads, 2 in (Intel gives 3 deep, so no longer). The heads slide down channels in the bracket.",
                    "Seat: Ø6.8 slot (3 long, along the camera) for the 1/4\"-20 low-head bolt that comes up through the bracket (sheet 3).",
                    "Screw the camera on at the bench, then drop the cradle into the bracket's pocket and fit the bolt from below.",
                    "Drawn tilted 15° as fitted; datum is the camera's centre."],
                   {"side": ("right", (110, 150), "SIDE (as fitted, camera faces right)"), "rear": ("rear", (260, 150), "REAR (M3 holes)"),
                    "iso": ("iso", (330, 230), "ISOMETRIC", 1.0)},
                   [], scale=2.0, shift=(-103.1, 0, -78.0), scale_note="2:1 on A3 (isometric 2:1), units mm")
        # 5 rear deck v06 (3 Dec review): one piece, towers for the stack carrier, one strap groove
        sh = load("rear_deck/rear_deck_v06.step")
        S = Sheet(pdf, "Rear deck v06 (one piece, carrier towers)", "Rear deck v06", "hardware/CAD/rear_deck/rear_deck_v06.step",
                  "PETG (PLA works)", 1,
                  "3D print: bottom on the bed, 4 walls, 25 % infill, brim; paint supports ONLY under the flange + peg",
                  0.5,
                  ["Datum A: the deck's front edge (0.3 behind the lidar base plate's back edge). Datum B: the centre line.",
                   "Nothing over the battery bay (rear-left); deck 3.4 right of it; flange's left end 5.5 in front of the battery's front-inner hand screw.",
                   "Riser 5 thick behind the red plate (1.7 gusset, as v05's 8 mm gusset hit the basket tray); flange 6 thick on the red plate, M5 × 16 thumb screw into its right-hand captive nut, Ø5 × 5 peg in the left-hand nut's hole.",
                   "NUC (117 × 112, 38 on its feet) inside 4 corner lips (9 high, 0.5 gap). 4 towers 4.5 × 12, top 45 (2 above the NUC), 7 × 3 × 5 key, carrying the stack carrier (sheet 13).",
                   "ONE strap groove 22 × 3 under the deck at G (strap S2), over the supported plate; the 45 mm overhang behind the plate is full thickness (no groove).",
                   "Tie slots 2.5 × 5 through every tower (z 33). Basket rail held by 2 × M4 × 10 into hex pockets AF7.2 ↧3.4 underneath. Cable-tie slots 5 × 3 along the right edge.",
                   "v06 replaces v05 (never printed) with towers, one groove, right edge to −100 and a smaller gusset."],
                  5, N, mass="≈110 g PETG at 25 % (134 cm³ solid)")
        top = S.view(sh, "top", (215, 168), "TOP (forwards →)")
        side = S.view(sh, "right", (215, 78), "SIDE")
        front = S.view(sh, "front", (305, 78), "FRONT (riser, flange, peg, towers)")
        S.view(sh, "iso", (420, 120), "ISOMETRIC (1:3)", scale=0.33)
        x0, x1, y0, y1, z0, z1 = bb(sh)
        S.dim(top((x0, y1, 0)), top((x1, y1, 0)), 8)
        S.dim(top((rd.DECK_BACK, rd.RIGHT_Y[0], 0)), top((rd.DECK_FRONT, rd.RIGHT_Y[0], 0)), -6,
              text=fmt(rd.DECK_FRONT - rd.DECK_BACK))
        S.dim(top((x1, y0, 0)), top((x1, y1, 0)), 10, axis="v")
        S.dim(top((x0, rd.RIGHT_Y[0], 0)), top((x0, rd.RIGHT_Y[1], 0)), -8, axis="v", text=fmt(rd.RIGHT_Y[1] - rd.RIGHT_Y[0]))
        S.dim(side((x1, 0, 0)), side((x1, 0, z1)), 8, axis="v")
        S.dim(side((x0, 0, 0)), side((x0, 0, 5 + rd.LIP_H)), -6, axis="v", text=f"5 + {fmt(rd.LIP_H)} lip")
        S.dim(front((x1, rd.FL_Y[0], rd.BASE_TOP)), front((x1, rd.FL_Y[1], rd.BASE_TOP)), -16, text=fmt(rd.FL_Y[1] - rd.FL_Y[0]))
        A = rd.DECK_FRONT
        rows = [("D", fmt(A - rd.TAB_NUT[0]), fmt(rd.TAB_NUT[1]), "Ø5.5 thru (flange)", "M5 × 16 thumb screw"),
                ("P", fmt(A - rd.PEG_NUT[0]), fmt(rd.PEG_NUT[1]), "Peg Ø5 × 5 down", "Left-hand nut hole")]
        rows += [(f"R{i + 1}", fmt(A - x), fmt(y), "Ø4.5, hex AF7.2 ↧3.4 under", "Basket rail M4 × 10") for i, (x, y) in enumerate(rd.RAIL_SCREWS)]
        rows += [(f"G", f"{fmt(A - sx - rd.STRAP_W / 2)}–{fmt(A - sx + rd.STRAP_W / 2)}", "full width", "Groove 22 wide, 3 deep, under", "Strap S2")
                 for sx in rd.STRAP_XS]
        for i, tx in enumerate(rd.TOWER_XS):
            for j, (ty0, ty1) in enumerate(rd.TOWER_Y):
                rows.append((f"K{2 * i + j + 1}", fmt(A - tx), fmt((ty0 + ty1) / 2), "Tower 12 × 4.5 to z 45, key 7 × 3 × 5, tie slot",
                             "Stack carrier"))
        rows += [("N", f"{fmt(A - rd.NUC_FRONT)}–{fmt(A - rd.NUC_BACK)}", f"{fmt(rd.NUC_Y[0])}–{fmt(rd.NUC_Y[1])}", "NUC seat, 4 corner lips", "NUC"),
                 ("T1–4", "22.7 / 62.7", "−91 / −82", "Slots 5 × 3 thru", "Cable ties T2a/T2b"),
                 ("E", "0–69 / 69–74", "−47 → −69", "Groove 12 × 3 under / slot thru", "Flat Ethernet"),
                 ("F", "0–13.7", "−76 to −62", "Notch 14 wide, open at front", "Round Ethernet")]
        S.table(250, 262, "Feature table (X from datum A, backwards; Y from B, + = left)",
                ["Ref", "X", "Y", "Feature", "Use"], rows, [10, 22, 18, 52, 26])
        S.save()
        # 6 basket rail
        small_part(pdf, 6, N, "basket/basket_rail_v03.step", "Basket rail v03", "PLA or PETG",
                   "3D print: on its narrow 10 mm face, 3 walls, 25 % infill",
                   [f"Dovetail: {fmt(mb.DOVE_NARROW)} at the deck, {fmt(mb.DOVE_WIDE)} on top, {fmt(mb.DOVE_H)} high (same as the tolerance coupon key).",
                    "v03 is only 58 long, under the tray's right part, so nothing fixed sits over the battery bay; the tray overhangs to the left.",
                    "2 × M4 countersunk holes Ø4.5 / Ø8.6 × 90°, 44 apart, for M4 × 10 into the rear deck's nut pockets.",
                    f"Blind pin hole Ø{fmt(mb.PIN_D + 2 * mb.GAP_PIN)} ↧{fmt(mb.PIN_INTO_RAIL)}, 38 from the end stop.",
                    "The −Y end is the end stop and bears on the closed end of the tray's channel."],
                   {"top": ("rear", (60, 200), "SIDE (end stop on the right) – 2:1", 2.0),
                    "sec": ("right", (300, 200), "SECTION SHAPE (end view) – 4:1", 4.0),
                    "iso": ("iso", (300, 110), "ISOMETRIC – 1:1", 1.0)},
                   [("sec", (-7, 0, 6), (7, 0, 6), 6, "h", "14 (10 at the base)"),
                    ("sec", (7, 0, 0), (7, 0, 6), 10, "v", "6"),
                    ("top", (0, -75, 0), (0, -17, 0), -10, "h", "58")], scale=1.0, scale_note="As noted on each view, units mm",
                   extra={"notes": [("top", (0, -37, 6), "Ø5.2 ↧4 (pin), 38 from the end stop", (40, 245)),
                                    ("top", (0, -68, 6), "2 × csk Ø4.5 / Ø8.6, 44 apart", (150, 245))]})
        # 7 basket tray
        small_part(pdf, 7, N, "basket/basket_tray_v03.step", "Basket tray v03", "PLA",
                   "3D print: bottom on the bed (channel facing down), 3 walls, 25 % infill, no supports",
                   ["Dovetail channel 10.3 / 14.3 × 6.15 (0.15 sliding gap), closed at the −Y end (end stop), open at +Y.",
                    "Three cells, centres at Y −68 (green), 0 (blue), +68 (orange); each 0.1 bigger per side than its insert; floor 9.15 up.",
                    "v03 moves the Ø5.2 thru pin hole to Y −37 (between the green and blue cells), over the short rail. The printed v02 tray can be reused by drilling Ø5 at Y −37.",
                    "Slides off to the left (+Y) after pulling the pin, so the battery underneath can slide out."],
                   {"top": ("top", (90, 152), "TOP", 1.0), "side": ("right", (240, 205), "END – 2:1", 2.0),
                    "iso": ("iso", (330, 125), "ISOMETRIC – 1:2", 0.5)},
                   [("top", (33, -95, 15.15), (33, 95, 15.15), 8, "v", "190"), ("top", (-33, 95, 15.15), (33, 95, 15.15), 6, "h", "66"),
                    ("top", (-33, -68, 15.15), (-33, 0, 15.15), -10, "v", "68"), ("top", (-33, 0, 15.15), (-33, 68, 15.15), -10, "v", "68"),
                    ("top", (-33, -37, 15.15), (-33, 0, 15.15), -22, "v", "37"),
                    ("side", (-33, 0, 0), (33, 0, 0), -10, "h", "66"), ("side", (33, 0, 0), (33, 0, 15.15), 8, "v", "15.15")],
                   scale=1.0, scale_note="1:1 on A3; end view 2:1, isometric 1:2, units mm")
        # 8 pin
        small_part(pdf, 8, N, "basket/basket_pin_v02.step", "Basket locking pin v02", "PETG",
                   "3D print: head on the bed, 3 walls, 100 % infill (print 2)",
                   ["Head Ø8 × 2; shank Ø5 with a 0.5 chamfer at the tip.",
                    "Pushed down through the tray into the rail's blind hole (0.1 gap per side) to lock the tray on the rail."],
                   {"side": ("right", (120, 150), "SIDE – 4:1"), "iso": ("iso", (240, 150), "ISOMETRIC – 4:1")},
                   [("side", (-4, 0, 0), (4, 0, 0), -8, "h"), ("side", (-2.5, 0, 14.9), (2.5, 0, 14.9), 6, "h"),
                    ("side", (4, 0, 0), (4, 0, 14.9), 8, "v"), ("side", (-4, 0, 0), (-4, 0, 2), -8, "v", "2")],
                   scale=4.0, extra={"qty": 2}, scale_note="4:1 on A3, units mm")
        # 9/10 inserts
        for i, (key, title, col) in enumerate([("small", "Pocket insert, small (green and orange) v03", "PLA, green and orange"),
                                               ("blue", "Pocket insert, blue v03", "PLA, blue")]):
            cube, wall_h, lip_h = mb.TALL[key]
            floor = 22.0 if key == "small" else 32.0
            opening = 40.0 if key == "small" else 52.0
            outer = opening + 6
            h = wall_h + 2
            small_part(pdf, 9 + i, N, f"basket/basket_insert_{key}_tall_v03.step", title, col,
                       "3D print: floor on the bed, 3 walls, 15 % infill, no supports",
                       [f"For a {fmt(cube)} mm cube, floor {fmt(floor)} square, straight walls to {fmt(cube / 2)} up, then a funnel to a {fmt(opening)} opening.",
                        f"Side walls (Y) {fmt(wall_h)} high; front and back (X) a {fmt(lip_h)} lip with a 24 wide slot above it for the gripper jaws, 4 mm lead-in.",
                        "Drops into its own tray cell (0.1 gap per side).",
                        "Next version (open issue) turns the slots 90° if the gripper is turned to clear the table edge."],
                       {"top": ("top", (110, 190), "TOP"), "side": ("right", (110, 110), "SIDE (jaw slot)"),
                        "rear": ("rear", (210, 110), "END"), "iso": ("iso", (320, 150), "ISOMETRIC")},
                       [("top", (-outer / 2, outer / 2, h), (outer / 2, outer / 2, h), 8, "h"),
                        ("top", (outer / 2, -outer / 2, h), (outer / 2, outer / 2, h), 8, "v"),
                        ("side", (outer / 2, 0, 0), (outer / 2, 0, h), 8, "v"),
                        ("side", (-outer / 2, 0, 0), (-outer / 2, 0, 2 + lip_h), -8, "v", fmt(2 + lip_h)),
                        ("rear", (0, -12, h), (0, 12, h), 6, "h", "24")], scale=1.0,
                       extra={"qty": 2 if key == "small" else 1})
        # 11 table-edge cable clip (v03, 3 Dec)
        small_part(pdf, 11, N, "cable_clips/table_edge_clip_v03.step", "Table-edge cable clip v03 (new)", "PLA or PETG",
                   "3D print: flat (the U on the bed), 100 % infill, no supports (print 5)",
                   ["Pushes onto the 10 mm acrylic table's edge with a 10.0 gap, 12 deep, Ø0.8 bumps at the jaw tips (each jaw bends ≈0.4–0.6, safe in PLA).",
                    "Printed flat so the jaws bend within the layers, not across them.",
                    "Open loop Ø12 underneath (the arm's Ethernet and the RealSense USB together), opening facing away from the table.",
                    "C1 on the front edge right of the under-table camera bracket; C2–C5 on the right edge, the last in front of strap S1 (cable-routing sheets CR-01 Rev C)."],
                   {"top": ("top", (120, 150), "TOP – 3:1"), "iso": ("iso", (300, 160), "ISOMETRIC – 3:1")},
                   [("top", (14, 2, 8), (14, 12, 8), 8, "v", "10.0"), ("top", (0, 14, 8), (12, 14, 8), 8, "h", "12")],
                   scale=3.0, extra={"qty": 5}, scale_note="3:1 on A3, units mm")
        # 12 bank saddle v01 (3 Dec review)
        import make_bank_saddle as bsd
        small_part(pdf, 12, N, "arm_table/bank_saddle_v01.step", "Power-bank saddle v01 (new)", "PETG (PLA works)",
                   "3D print: floor on the bed, 3 walls, 20 % infill, no supports",
                   [f"Open frame for the Anker Prime 26K 300W ({bsd.BANK[1]:g} × {bsd.BANK[0]:g} × {bsd.BANK[2]:g}, Anker's published size for the model we are buying).",
                    "2 mm floor (perimeter strip + cross rib) under a 2 mm non-slip pad; 0.6 gap per side; 4 L corner stops 6 above the pad, "
                    "middle of every face open (ports at the right end, button/display).",
                    "Front stops only beyond |y| 64.6, so they stay 7.8 clear of the arm's base housing. Rear stops 1.0 in front of the rear "
                    "pillars' M6 washers (Ø12 at x −128, y ±85).",
                    "Ears at both ends, each with two 22 × 3.5 strap slots (rear band x −113…−93, front band −79…−59). Strap S1 over the bank in the "
                    "band AWAY from its ports, through both ears, round the table's side edges and under the table, capturing saddle + bank.",
                    "No screws, no new holes in the acrylic. Bank top z 125 (321 mm above the floor); add bank + saddle to MoveIt's scene."],
                   {"top": ("top", (90, 185), "TOP (front →)"), "side": ("right", (90, 120), "SIDE"),
                    "rear": ("rear", (190, 120), "REAR"), "iso": ("iso", (330, 200), "ISOMETRIC (1:2)", 0.5)},
                   [("top", (bsd.X_BACK_OUT - bsd.XC, 91.6, 2), (bsd.X1 + 3.6 - bsd.XC, 91.6, 2), 8, "h"),
                    ("top", (bsd.X1 + 3.6 - bsd.XC, -91.6, 2), (bsd.X1 + 3.6 - bsd.XC, 91.6, 2), 10, "v"),
                    ("side", (bsd.X1 + 3.6 - bsd.XC, 0, 0), (bsd.X1 + 3.6 - bsd.XC, 0, 10), 8, "v")],
                   scale=0.5, shift=(-bsd.XC, 0, -83.0), scale_note="1:2 on A3, units mm",
                   mass="≈13 g PETG at 20 % (13.7 cm³ solid)")
        # 13 Stack carrier v02: released 9 Dec (NVIDIA P3768 A04 hole pattern)
        import make_stack_carrier as scr
        small_part(pdf, 13, N, "rear_deck/stack_carrier_v02.step", "Stack carrier v02", "PETG",
                   "3D print: flat, underside on the bed, 3 walls, 25 % infill, no supports",
                   ["4 Ø7 standoff bosses on the Jetson's hole pattern, from NVIDIA's carrier-board layout (P3768 A04), 92 × 58, Ø2.75 (M2.5), "
                    "at x ±46 and y −22.5 / +35.5 about the board centre (= the switch centre); the I/O edge (17 from its holes) faces the robot's right.",
                    "Lies on the 4 towers of rear deck v06 (slots 7.4 × 3.4 over the tower keys), 2.0 above the NUC's lid, so no load goes on the NUC.",
                    "Switch (90 × 72 × 23, TP-Link) inside 4 L corner stops (6 high, 0.6 gap), 72 along the robot.",
                    "Two 22 × 4 slots near the side edges for strap S2 (over the switch); 4 slots 3 × 5 in the front bar for ties K1/K2 to the front towers.",
                    "Bosses take M2.5 heat-set inserts (Ø3.6 holes); M2.5 brass standoffs ≈30 long so the board clears strap + switch by ≥ 2 "
                    "with a 7 mm underside allowance (M.2 slots under the board, 4.2 mm connectors); check at the bench."],
                   {"top": ("top", (150, 170), "TOP (front →)"), "side": ("right", (150, 85), "SIDE"),
                    "iso": ("iso", (330, 190), "ISOMETRIC (1:2)", 0.5)},
                   [("top", (scr.X_BACK - scr.SW_C[0], scr.Y_LEFT - scr.SW_C[1], 9), (scr.X_FRONT - scr.SW_C[0], scr.Y_LEFT - scr.SW_C[1], 9), 8, "h"),
                    ("top", (scr.X_FRONT - scr.SW_C[0], scr.Y_RIGHT - scr.SW_C[1], 9), (scr.X_FRONT - scr.SW_C[0], scr.Y_LEFT - scr.SW_C[1], 9), 10, "v"),
                    ("top", (-46.0, -22.5, 9), (46.0, -22.5, 9), -30, "h"), ("top", (-46.0, -22.5, 9), (-46.0, 35.5, 9), -14, "v")],
                   scale=1.0, shift=(-scr.SW_C[0], -scr.SW_C[1], -45.0), scale_note="1:1 on A3 (isometric 1:2), units mm",
                   status=None)
        # 14 converter bracket v01 (8 Dec): Mean Well DDR-60G-12 upright on a DIN rail, front-right corner
        import make_converter_bracket as cbr
        small_part(pdf, 14, N, "arm_table/converter_bracket_v01.step", "Converter bracket v01 (new)", "PETG",
                   "3D print: foot on the bed, 4 walls, 40 % infill, no supports",
                   ["Holds the arm's 20 → 12 V converter, a Mean Well DDR-60G-12 (52.5 W × 90 H × 54.5 D, 216 g), upright on a 52 mm piece of "
                    "TS35 × 7.5 steel DIN rail (cut from RS 225-8317; 2 × Ø4.5 drilled 30 apart), terminals facing forwards.",
                    "Rail held by 2 × M4 × 12 through the panel into M4 nuts pressed into the hex pockets on the panel's back; rail centre 52 above the "
                    "table (converter's mid height) [VERIFY the DDR-60's DIN-clip position on the unit].",
                    "Tab (2 thick) under the front-right pillar's existing M6 × 20 + washer, Ø6.5 hole at the origin; the screw still engages 6.4 mm. "
                    "Clamped by hand it resists ≈0.9 N·m against ≈0.03 N·m from the converter at 2 m/s².",
                    "Converter 9.2 clear of the arm's base housing, 8.5 behind the table's front edge, 5 from clip C2; foot ends 3 before C2 (x 41). "
                    "No new holes in the acrylic. Converter top at z 180 (376 above the floor); add it to MoveIt's scene.",
                    "Origin of these views is pillar 2's screw axis on the table top (robot x −12, y −85, z 83)."],
                   {"top": ("top", (95, 222), "TOP (front →)"), "side": ("right", (95, 82), "SIDE (from the right)"),
                    "front": ("front", (215, 82), "FRONT"), "iso": ("iso", (330, 200), "ISOMETRIC")},
                   [("top", (-6, 32, 3), (52, 32, 3), 8, "h"), ("top", (52, -27, 3), (52, 32, 3), 10, "v"),
                    ("side", (18, -27, 0), (18, -27, cbr.PANEL_TOP - 83), -10, "v"),
                    ("side", (22, -27, 0), (22, -27, cbr.RAIL_ZC - 83), 22, "v")],
                   scale=1.0, shift=(12.0, 85.0, -83.0), scale_note="1:1 on A3, units mm",
                   mass="≈25 g PETG at 40 % (26.5 cm³ solid)")
        # 15, 16 assemblies
        table_assembly(pdf, 15, N)
        stack_assembly(pdf, 16, N)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
