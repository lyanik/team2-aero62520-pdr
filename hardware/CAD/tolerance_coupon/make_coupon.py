"""Generate the tolerance test coupon (STL files) for the lab's Bambu printers.

Needs: pip install manifold3d trimesh
Run:   python make_coupon.py   (writes the .stl files next to this script)
All sizes in millimetres.
"""
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

OUT = Path(__file__).parent
SEG = 96  # segments per circle

PEG_D = 8.0
PEG_GAPS = [0.05, 0.10, 0.15, 0.20, 0.30]  # gap per side, holes 1-5
M4_HOLES = [4.2, 4.3, 4.4, 4.5]  # diameters, holes 1-4
DOVE_GAPS = [0.15, 0.25, 0.35]  # gap per side, channels 1-3
DOVE_TOP, DOVE_BOTTOM, DOVE_DEPTH = 10.0, 14.0, 6.0


def cylinder(d, h, x=0.0, y=0.0, z=0.0):
    return Manifold.cylinder(h, d / 2, d / 2, SEG).translate([x, y, z])


def dots(n, x, y, z, along="x"):
    """n small raised dots centred on (x, y): the index mark for a hole or channel."""
    out = Manifold()
    for i in range(n):
        off = (i - (n - 1) / 2) * 2.4
        dx, dy = (off, 0) if along == "x" else (0, off)
        out += cylinder(1.4, 0.6, x + dx, y + dy, z)
    return out


def along_y(profile_xz, length):
    """Extrude a polygon drawn in (x, z) along +y."""
    return (CrossSection([profile_xz]).extrude(length)
            .rotate([90, 0, 0]).translate([0, length, 0]))


def hole_plate():
    w, d, t = 90.0, 40.0, 4.0
    part = Manifold.cube([w, d, t])
    for i, gap in enumerate(PEG_GAPS):
        x = 13 + 16 * i
        part -= cylinder(PEG_D + 2 * gap, t + 2, x, 26, -1)
        part += dots(i + 1, x, 35.5, t)
    for i, dia in enumerate(M4_HOLES):
        x = 21 + 16 * i
        part -= cylinder(dia, t + 2, x, 10, -1)
        part += dots(i + 1, x, 3.5, t)
    return part


def peg():
    h, ch = 14.0, 0.6
    body = cylinder(PEG_D, h - ch)
    tip = Manifold.cylinder(ch, PEG_D / 2, PEG_D / 2 - ch, SEG).translate([0, 0, h - ch])
    # small chamfer at the bed as well, against elephant's foot
    return body + tip - (cylinder(PEG_D + 2, 0.4) - Manifold.cylinder(0.4, PEG_D / 2 - 0.4, PEG_D / 2, SEG))


def dovetail_block():
    w, d, t = 70.0, 20.0, 12.0
    part = Manifold.cube([w, d, t])
    for i, gap in enumerate(DOVE_GAPS):
        x = 13 + 22 * i
        bot, top, depth = DOVE_BOTTOM / 2 + gap, DOVE_TOP / 2 + gap, DOVE_DEPTH + gap
        z0 = t - depth
        # cut 1 mm past each end and above the top so the channel is clean
        channel = along_y([[x - bot, z0], [x + bot, z0], [x + top, t], [x + top, t + 1],
                           [x - top, t + 1], [x - top, t]], d + 2)
        part -= channel.translate([0, -1, 0])
        # index dots on the top surface, just to the right of each channel
        part += dots(i + 1, x + 11, d / 2, t, along="y")
    return part


def dovetail_key():
    length = 30.0
    b, tp, dep = DOVE_BOTTOM / 2, DOVE_TOP / 2, DOVE_DEPTH
    # dovetail plus a 3 mm handle above the block's top surface
    profile = [[-b, 0], [b, 0], [tp, dep], [tp, dep + 3], [-tp, dep + 3], [-tp, dep]]
    return along_y(profile, length)


def save(m, name):
    mesh = m.to_mesh()
    tm = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3],
                         faces=np.asarray(mesh.tri_verts), process=True)
    assert tm.is_watertight, name
    tm.export(OUT / f"{name}.stl")
    ext = tm.bounds[1] - tm.bounds[0]
    print(f"{name}: {ext[0]:.1f} x {ext[1]:.1f} x {ext[2]:.1f} mm, {tm.volume / 1000:.1f} cm3")


if __name__ == "__main__":
    save(hole_plate(), "coupon_hole_plate_v01")
    save(peg(), "coupon_peg_v01")
    save(dovetail_block(), "coupon_dovetail_block_v01")
    save(dovetail_key(), "coupon_dovetail_key_v01")
