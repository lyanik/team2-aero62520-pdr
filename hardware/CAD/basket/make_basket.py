"""Generate the onboard basket: rail and tray (v03), pin (v02), tall pocket inserts (v03).

v02 rail/tray were printed and assembled in Lab 7 (11 Nov). v03 (27 Nov) fits the rear deck
v02, which keeps clear of the battery bay: the rail is only 58 mm long (under the tray's
right-hand part) and the pin moves to Y -37. The printed v02 tray can be reused by drilling a
Ø5 hole at Y -37 (mirror of its old pin hole); the short rail is a new 20-minute print.

Needs: pip install cadquery
Run:   python make_basket.py   (writes .step and .stl files next to this script)

All sizes in millimetres. Axes as mounted on the rover: X = front-back, Y = across the
robot (along the rail), Z = up. The rail is screwed to the top plate; the tray slides on
from the +Y side until the rail's end hits the closed end of the tray's channel, and the
pin locks it. Each pocket insert drops into its own cell.

Fit gaps come from the PLA tolerance coupon (hardware/CAD/tolerance_coupon/README.md).
"""
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent

# --- fits (gap per side), from the PLA tolerance coupon on the P2S, 4 Nov ---
GAP_SLIDE = 0.15  # tray channel over the rail (coupon, 4 Nov: best dovetail fit)
GAP_LOCATE = 0.10  # insert in its cell (coupon: slight scrape, no wobble)
GAP_PIN = 0.10  # locking pin in its holes (coupon: goes in by hand, holds)

# --- dovetail, same profile as the coupon key: narrow 10 at the plate, wide 14 on top ---
DOVE_NARROW, DOVE_WIDE, DOVE_H = 10.0, 14.0, 6.0

# --- rail ---
RAIL_Y = (-75.0, -17.0)  # v03 (27 Nov): only under the tray's right part, on the rear deck; the -Y end is the end stop
RAIL_SCREWS_Y = (-68.0, -24.0)  # 44 mm apart
M4_HOLE, M4_CSK = 4.5, 8.6  # countersunk M4 (90 degree head); the rail screws to the basket deck

# --- locking pin ---
PIN_D, PIN_Y, PIN_INTO_RAIL = 5.0, -37.0, 4.0  # v03: pin between the green and blue cells, over the rail

# --- pockets: name, centre y, floor, top opening, depth (robot_layout.md, Basket and pockets) ---
POCKETS = [
    ("green", -68.0, 22.0, 40.0, 8.0),
    ("blue", 0.0, 32.0, 52.0, 12.0),
    ("orange", 68.0, 22.0, 40.0, 8.0),
]
INSERT_WALL, INSERT_FLOOR = 3.0, 2.0

# --- tall pocket inserts (v03, 4 Nov): high walls so cubes can't bounce out while driving ---
# The jaws open front to back (X). Each jaw is about 20 mm wide (Y) and 25 mm thick (X),
# measured 4 Nov. Left and right walls (Y) are high; the front and back walls (X) are a low lip
# with a slot above it, so the jaws can reach down around the cube.
# name: (cube edge, wall height, lip height) above the pocket floor
TALL = {"small": (20.0, 20.0, 8.0), "blue": (30.0, 25.0, 12.0)}
JAW_W, JAW_CLEAR = 20.0, 2.0  # jaw width, clearance per side in the slot
LIP_CHAMFER = 4.0  # 45 degree lead-in on the lip, so a cube released a few mm off still drops in

# --- tray ---
TRAY_X = 66.0
TRAY_Y = (-95.0, 95.0)
TRAY_ROOF = 3.0  # material between the channel and the cell floors
CELL_DEPTH = 6.0
NOTCH_W, NOTCH_LIP = 16.0, 3.0  # finger notch on the +X side of each cell

CHANNEL_H = DOVE_H + GAP_SLIDE
CELL_FLOOR_Z = CHANNEL_H + TRAY_ROOF
TRAY_H = CELL_FLOOR_Z + CELL_DEPTH


def insert_outer(opening):
    return opening + 2 * INSERT_WALL


def dovetail(narrow, wide, h, y0, y1):
    """Prism along Y with a trapezoid section: `narrow` at z=0, `wide` at z=h."""
    pts = [(-narrow / 2, 0), (narrow / 2, 0), (wide / 2, h), (-wide / 2, h)]
    return (cq.Workplane("XZ").polyline(pts).close().extrude(-(y1 - y0))
            .translate((0, y0, 0)))


def rail():
    body = dovetail(DOVE_NARROW, DOVE_WIDE, DOVE_H, *RAIL_Y)
    body = (body.faces(">Z").workplane(centerOption="ProjectedOrigin")
            .pushPoints([(0, y) for y in RAIL_SCREWS_Y]).cskHole(M4_HOLE, M4_CSK, 90))
    pin_hole = (cq.Workplane("XY").workplane(offset=DOVE_H - PIN_INTO_RAIL)
                .center(0, PIN_Y).circle(PIN_D / 2 + GAP_PIN).extrude(PIN_INTO_RAIL + 1))
    return body.cut(pin_hole)


def tray():
    y0, y1 = TRAY_Y
    body = cq.Workplane("XY").box(TRAY_X, y1 - y0, TRAY_H, centered=(True, False, False)).translate((0, y0, 0))
    # blind channel: closed where the rail's -Y end stops it, open at +Y
    body = body.cut(dovetail(DOVE_NARROW + 2 * GAP_SLIDE, DOVE_WIDE + 2 * GAP_SLIDE, CHANNEL_H,
                             RAIL_Y[0], y1 + 1))
    for _, y, _, opening, _ in POCKETS:
        cell = insert_outer(opening) + 2 * GAP_LOCATE
        body = body.cut(cq.Workplane("XY").workplane(offset=CELL_FLOOR_Z).center(0, y)
                        .rect(cell, cell).extrude(CELL_DEPTH + 1))
        notch_z = CELL_FLOOR_Z + NOTCH_LIP
        body = body.cut(cq.Workplane("XY").workplane(offset=notch_z)
                        .center(cell / 2 + (TRAY_X / 2 - cell / 2 + 1) / 2, y)
                        .rect(TRAY_X / 2 - cell / 2 + 1, NOTCH_W).extrude(TRAY_H))
    return body.cut(cq.Workplane("XY").center(0, PIN_Y)
                    .circle(PIN_D / 2 + GAP_PIN).extrude(TRAY_H + 1))


def insert_tall(floor, opening, cube, wall_h, lip_h):
    """Pocket insert with high side walls; drops into its cell in the v02 tray."""
    outer, h = insert_outer(opening), wall_h + INSERT_FLOOR
    body = cq.Workplane("XY").box(outer, outer, h, centered=(True, True, False))
    body = body.edges("<Z").chamfer(0.4)
    z0, z_mid = INSERT_FLOOR, INSERT_FLOOR + cube / 2
    straight = cq.Workplane("XY").workplane(offset=z0).rect(floor, floor).extrude(cube / 2 + 0.01)
    funnel = (cq.Workplane("XY").workplane(offset=z_mid).rect(floor, floor)
              .workplane(offset=h - z_mid + 0.01).rect(opening, opening).loft())
    body = body.cut(straight).cut(funnel)
    slot_w = JAW_W + 2 * JAW_CLEAR
    z_lip = z0 + lip_h
    body = body.cut(cq.Workplane("XY").workplane(offset=z_lip).rect(outer + 2, slot_w).extrude(h))
    lead_in = (cq.Workplane("XY").workplane(offset=z_lip - LIP_CHAMFER).rect(floor, slot_w)
               .workplane(offset=LIP_CHAMFER + 0.01).rect(floor + 2 * LIP_CHAMFER, slot_w).loft())
    return body.cut(lead_in)


def pin():
    shank = TRAY_H - (DOVE_H - PIN_INTO_RAIL) - 0.25
    head = cq.Workplane("XY").circle(4.0).extrude(2.0)
    return head.union(cq.Workplane("XY").workplane(offset=2.0).circle(PIN_D / 2).extrude(shank)
                      .faces(">Z").edges().chamfer(0.5))


def save(shape, name):
    cq.exporters.export(shape, str(OUT / f"{name}.step"))
    cq.exporters.export(shape, str(OUT / f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
    bb = shape.val().BoundingBox()
    print(f"{name}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, {shape.val().Volume() / 1000:.1f} cm3")


if __name__ == "__main__":
    parts = {"basket_rail_v03": rail(), "basket_tray_v03": tray(), "basket_pin_v02": pin()}
    for name, y, floor, opening, depth in POCKETS[:2]:  # green and orange are identical
        key = "small" if name == "green" else "blue"
        parts[f"basket_insert_{key}_tall_v03"] = insert_tall(floor, opening, *TALL[key])
    for name, shape in parts.items():
        save(shape, name)

    # assembly as mounted, for checking in Fusion (not for printing)
    asm = cq.Assembly()
    asm.add(parts["basket_rail_v03"], name="rail", color=cq.Color("gray"))
    asm.add(parts["basket_tray_v03"], name="tray", color=cq.Color("yellow"))
    asm.add(parts["basket_pin_v02"], name="pin", loc=cq.Location((0, PIN_Y, TRAY_H + 2.0), (1, 0, 0), 180), color=cq.Color("red"))
    colours = {"green": "green", "blue": "blue", "orange": "orange"}
    for name, y, floor, opening, depth in POCKETS:
        part = parts["basket_insert_blue_tall_v03"] if name == "blue" else parts["basket_insert_small_tall_v03"]
        asm.add(part, name=f"insert_{name}", loc=cq.Location((0, y, CELL_FLOOR_Z)), color=cq.Color(colours[name]))
    asm.save(str(OUT / "basket_assembly_v04.step"))
    print("basket_assembly_v04.step written")
