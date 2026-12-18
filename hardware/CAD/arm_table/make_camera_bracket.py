"""Under-table camera bracket v05 + camera cradle v01 for the RealSense D435i (3 Dec).

Needs: pip install cadquery
Run:   python make_camera_bracket.py   (writes camera_bracket_v05 and camera_cradle_v01 as STEP + STL)

The bracket is a plate UNDER the 10 mm acrylic table, held by the arm's two front M4 screws
(M4 x 20 + washer instead of M4 x 16, through the plate into the arm's inserts): nothing on top
of the acrylic, no new holes. Its front web bears against the acrylic's front edge, which is the
datum; the camera hangs in a 15 deg pocket in front of the edge.

The camera is screwed to a small L-shaped cradle on the bench (2 x M3 x 5 into its rear threads;
Intel: 3 mm deep), the cradle drops into the pocket (back face + seat + 2 cheeks), and one
1/4"-20 x 3/8" LOW-HEAD bolt goes up through the bracket seat (counterbored head) and the cradle
seat into the camera. Push the cradle back against the pocket's back face before tightening.

v05 (3 Dec, review): renamed from "front camera clamp v04" (it does not clamp the edge; it is an
under-table bracket). Geometry changes from v04:
- the two M4 holes are SLOTS along x (+-SLOT_X): the acrylic's arm holes were drilled out to
  6 mm on 25 Nov to meet the arm's inserts, so the real screw-to-edge distance is not the CAD's
  58.0 mm. The slots take 56-60 mm; the web is pushed against the edge before tightening, so the
  camera position is set by the edge, not by the screws;
- the bolt is specified as a low head (button or camera screw, head <= 3.5 mm tall): a 1/4"
  socket head (6.35 tall) would stand 2.9 mm out of the 3.5 mm counterbore, 3.5 mm above the
  lidar scan plane. With a low head the lowest point of the assembly is the bracket itself.
Clearances printed by this script (not by hand): lowest point of the bracket, bolt head and
camera above the scan plane; overlap with the acrylic, camera and cradle.

Robot frame (as every Aero part): x forwards, y left, z up; origin on the rover plate's top at its
front edge. The part is built in place (so the STEP drops straight into the assembly).

Print: lying on a side face (either y = +-35 face on the bed): the plate and web are one profile in
every layer (strong in bending), and nothing overhangs more than 45 deg except the small
hole ceilings. No supports. 4 walls, 40 % infill, PETG preferred (PLA works). Change TILT and
reprint for another angle.
"""
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent

TILT = 15.0  # camera pitch, deg down (team, Lab 10 test, 2 Dec: "a bit tilted down")

# acrylic table (make_arm_table.py): 10 mm thick, underside 73, top 83, front edge x = 80.5
T_FRONT, T_BOT, T_TOP = 80.5, 73.0, 83.0
W = 70.0  # width along y (centred on the arm), room for the cheeks either side of the cradle
GAP = 0.2  # web to the acrylic's edge
WEB_T = 4.0
WEB_TOP = T_TOP + 4.0  # web top, in front of the edge
ARM_FRONT_X, ARM_HOLE_Y = 22.5, 22.5  # the arm's front M4 screws (make_arm_table_lasercut.py)
PLATE_X0, PLATE_T, PLATE_T_FRONT = 10.5, 4.0, 10.0  # plate under the acrylic: thin at the screws, deep at the edge
RAMP_X = (40.0, 46.0)  # where it steps from 4 to 10 mm (45 deg)
M4_HOLE = 4.5
SLOT_X = 2.0  # +-2 mm along x: takes a screw-to-edge distance of 56-60 mm (CAD 58.0, holes re-drilled 25 Nov)

# D435i: 90 x 25 x 25.05; tripod thread 10.15 mm in front of the back face, rear M3 at mid-height (realsense2_description)
CAM_W, CAM_D, CAM_H, CAM_BACK = 90.0, 25.05, 25.0, 10.15
CAM_C = (103.1, 78.0)  # camera centre (x, z) in the robot frame
SEAT_T = 6.0  # clamp seat under the cradle
SEAT_FRONT = CAM_D / 2 - 2.0  # seats stop short of the front glass
TRIPOD_D, SLOT = 6.8, 1.5  # 1/4"-20 clearance, slot +-1.5 along the camera
CB_D, CB_DEPTH = 13.5, 3.5  # counterbore under the seat for the 1/4" bolt head
BOLT_HEAD_H, BOLT_HEAD_D, BOLT_L = 3.5, 11.2, 9.525  # low head (button / camera screw), max; 3/8" long
LOWEST_Z_MIN = 50.0 + 4.0  # lidar scan plane z = 50 (246 mm above the floor) + margin
# camera cradle v01 (2 Dec): screwed to the camera's back on the bench with its 2 rear M3 (45 apart,
# at mid-height; Intel: 3 mm thread depth, so M3 x 6 through the 3 mm plate), then dropped into the
# clamp's pocket; the tripod bolt goes up through both seats into the camera
# M3 x 5 socket or button head: 2 mm into the camera (M3 x 6 + a washer: 2.5 mm)
M3_HEAD_R, M3_HEAD_H = 3.6, 3.6  # clears a socket head (5.5 x 3) with a washer (7 OD x 0.5)
CR_T, CR_W, CR_TOP, CR_GAP = 3.0, 60.0, 7.0, 0.3  # plate thickness, width, back plate top above centre, fit gap
REAR_M3_Y, M3_CLEAR = 22.5, 3.4
CHEEK_H = 3.0  # cheeks either side of the cradle, above the clamp seat (inner face at 45 deg)


def cam_box(u0, u1, v0, v1, y=W):
    """Box in the camera frame (u along the camera's view, v its up), placed in the robot frame."""
    b = cq.Workplane("XY").box(u1 - u0, y, v1 - v0).translate(((u0 + u1) / 2, 0, (v0 + v1) / 2))
    return b.rotate((0, 0, 0), (0, 1, 0), TILT).translate((CAM_C[0], 0, CAM_C[1]))


def clamp():
    """The under-table camera bracket (named clamp() since v02)."""
    hb = CAM_D / 2  # camera half depth
    # plate under the acrylic + web in front of its edge: one x-z profile extruded across y
    xw0, xw1 = T_FRONT + GAP, T_FRONT + GAP + WEB_T
    zb = T_BOT - PLATE_T_FRONT
    prof = [(PLATE_X0, T_BOT), (xw0, T_BOT), (xw0, WEB_TOP), (xw1, WEB_TOP), (xw1, zb),
            (RAMP_X[1], zb), (RAMP_X[0], T_BOT - PLATE_T), (PLATE_X0, T_BOT - PLATE_T)]
    c = cq.Workplane("XZ").polyline(prof).close().extrude(W / 2, both=True)
    # the arm's two front M4 screws come up through it
    for y in (-ARM_HOLE_Y, ARM_HOLE_Y):
        c = c.cut(cq.Workplane("XY").slot2D(M4_HOLE + 2 * SLOT_X, M4_HOLE).extrude(PLATE_T + 2).translate(
            (ARM_FRONT_X, y, T_BOT - PLATE_T - 1)))
    po = -hb - CR_T - CR_GAP  # pocket's back face (u) and floor (v): the cradle's outside + gap
    # block filling back to the web (cut off at the acrylic's edge and the jaw top), seat, cheeks
    block = cam_box(-hb - 40, po, po - SEAT_T, CR_TOP + 2.0)
    keep = cq.Workplane("XY").box(200, W, WEB_TOP - LOWEST_Z_MIN).translate(
        (T_FRONT + GAP + 100, 0, (LOWEST_Z_MIN + WEB_TOP) / 2))
    c = c.union(block.intersect(keep))
    c = c.union(cam_box(po - 1.0, SEAT_FRONT, po - SEAT_T, po))
    cw = (W - CR_W - 2 * CR_GAP) / 2  # cheek width
    for sy in (1, -1):
        ch = cam_box(po, SEAT_FRONT, po - 0.5, po + CHEEK_H, cw).translate((0, sy * (W / 2 - cw / 2), 0))
        c = c.union(ch)
    # keep the cradle's envelope clear (its back-bottom corner reaches 0.6 into the web's face)
    c = c.cut(cam_box(po, SEAT_FRONT + 1, po, CR_TOP + CR_GAP, CR_W + 2 * CR_GAP))
    # cheeks: inner faces at 45 deg (y outwards as they rise), so the clamp prints either side down
    yi = CR_W / 2 + CR_GAP
    for sy in (1, -1):
        wedge = (cq.Workplane("YZ").polyline([(sy * yi, po), (sy * (yi + CHEEK_H + 1), po + CHEEK_H + 1),
                                              (sy * yi, po + CHEEK_H + 1)]).close()
                 .extrude(SEAT_FRONT + 1 - po).translate((po, 0, 0))
                 .rotate((0, 0, 0), (0, 1, 0), TILT).translate((CAM_C[0], 0, CAM_C[1])))
        c = c.cut(wedge)
    # channels in the back face for the 2 M3 heads (the cradle slides down with them): floor
    # M3_HEAD_H behind the cradle, side walls at 45 deg so the channel's ceiling prints unsupported
    rear = po + CR_GAP  # cradle's rear face
    for y in (-REAR_M3_Y, REAR_M3_Y):
        u0, u1 = rear - M3_HEAD_H, po + 0.5
        w0, w1 = M3_HEAD_R, M3_HEAD_R + (u1 - u0)
        ch = (cq.Workplane("XY").polyline([(u0, y - w0), (u0, y + w0), (u1, y + w1), (u1, y - w1)]).close()
              .extrude(CR_TOP + 5 + M3_HEAD_R + 1).translate((0, 0, -M3_HEAD_R - 1))
              .rotate((0, 0, 0), (0, 1, 0), TILT).translate((CAM_C[0], 0, CAM_C[1])))
        c = c.cut(ch)
    # tripod bolt: slot through the seat, counterbore underneath for the head
    tu = -hb + CAM_BACK
    c = c.cut(_slot(tu, po - SEAT_T - 1, SEAT_T + 2))
    cb = (cq.Workplane("XY").circle(CB_D / 2).extrude(CB_DEPTH + 1).translate((tu, 0, po - SEAT_T - 1))
          .rotate((0, 0, 0), (0, 1, 0), TILT).translate((CAM_C[0], 0, CAM_C[1])))
    c = c.cut(cb)
    return c


def _slot(tu, v0, h):
    """1/4" bolt slot along the camera axis, square to the seats, from v0 up by h."""
    sl = cam_box(tu - SLOT, tu + SLOT, v0, v0 + h, TRIPOD_D)
    for s in (-SLOT, SLOT):  # round ends
        sl = sl.union(cq.Workplane("XY").circle(TRIPOD_D / 2).extrude(h).translate((tu + s, 0, v0))
                      .rotate((0, 0, 0), (0, 1, 0), TILT).translate((CAM_C[0], 0, CAM_C[1])))
    return sl


def cradle():
    """L-shaped cradle: seat under the camera + back plate behind it with the 2 rear M3 holes."""
    hb = CAM_D / 2
    r = cam_box(-hb - CR_T, SEAT_FRONT, -hb - CR_T, -hb, CR_W)  # seat
    r = r.union(cam_box(-hb - CR_T, -hb, -hb - CR_T, CR_TOP, CR_W))  # back plate
    r = r.cut(_slot(-hb + CAM_BACK, -hb - CR_T - 1, CR_T + 2))
    for y in (-REAR_M3_Y, REAR_M3_Y):
        h = (cq.Workplane("YZ").circle(M3_CLEAR / 2).extrude(CR_T + 2).translate((-hb - CR_T - 1, y, 0))
             .rotate((0, 0, 0), (0, 1, 0), TILT).translate((CAM_C[0], 0, CAM_C[1])))
        r = r.cut(h)
    return r


def camera_box():
    hb = CAM_D / 2
    return cam_box(-hb, hb, -CAM_H / 2, CAM_H / 2, CAM_W)


def bolt():
    """1/4"-20 x 3/8" low-head bolt (envelope), for the clearance check."""
    hb = CAM_D / 2
    tu, v0 = -hb + CAM_BACK, -hb - CR_T - CR_GAP - SEAT_T + CB_DEPTH
    head = cq.Workplane("XY").circle(BOLT_HEAD_D / 2).extrude(BOLT_HEAD_H).translate((tu, 0, v0 - BOLT_HEAD_H))
    shank = cq.Workplane("XY").circle(6.35 / 2).extrude(BOLT_L).translate((tu, 0, v0))
    return head.union(shank).rotate((0, 0, 0), (0, 1, 0), TILT).translate((CAM_C[0], 0, CAM_C[1]))


def check(c, r):
    """Overlaps and heights; returns a dict (also used by scripts/check_assembly.py)."""
    acrylic = cq.Workplane("XY").box(200, 300, T_TOP - T_BOT).translate((T_FRONT - 100, 0, (T_BOT + T_TOP) / 2))
    cam, b = camera_box(), bolt()
    hb = CAM_D / 2
    grip = (SEAT_T - CB_DEPTH) + CR_T
    return dict(
        bracket_zmin=c.val().BoundingBox().zmin, bolt_head_zmin=b.val().BoundingBox().zmin,
        camera_zmin=cam.val().BoundingBox().zmin,
        ov_acrylic=c.intersect(acrylic).val().Volume(), ov_camera=c.intersect(cam).val().Volume(),
        ov_cradle=c.intersect(r).val().Volume(), cradle_camera=r.intersect(cam).val().Volume(),
        bolt_into_camera=BOLT_L - grip, front_screw_engagement=20.0 - 0.8 - PLATE_T - (T_TOP - T_BOT),
        edge_range=(ARM_FRONT_X + SLOT_X, ARM_FRONT_X - SLOT_X))


if __name__ == "__main__":
    c, r = clamp(), cradle()
    for name, part in (("camera_bracket_v05", c), ("camera_cradle_v01", r)):
        cq.exporters.export(part, str(OUT / f"{name}.step"))
        cq.exporters.export(part, str(OUT / f"{name}.stl"), tolerance=0.05, angularTolerance=0.1)
    bb, rb, k = c.val().BoundingBox(), r.val().BoundingBox(), check(c, r)
    print(f"camera_bracket_v05: x {bb.xmin:.1f}..{bb.xmax:.1f}, y {bb.ymin:.0f}..{bb.ymax:.0f}, "
          f"z {bb.zmin:.1f}..{bb.zmax:.1f}, volume {c.val().Volume() / 1000:.1f} cm3")
    print(f"camera_cradle_v01: {rb.xlen:.1f} x {rb.ylen:.1f} x {rb.zlen:.1f}, volume {r.val().Volume() / 1000:.1f} cm3")
    print(f"above the lidar scan (z 50): bracket {k['bracket_zmin'] - 50:.1f}, low-head bolt {k['bolt_head_zmin'] - 50:.1f}, "
          f"camera {k['camera_zmin'] - 50:.1f} mm")
    print(f"overlaps (all must be 0): acrylic {k['ov_acrylic']:.2f}, camera {k['ov_camera']:.2f}, cradle {k['ov_cradle']:.2f}, "
          f"cradle-camera {k['cradle_camera']:.2f} mm3")
    print(f"1/4\" bolt into the camera {k['bolt_into_camera']:.1f} mm; front M4 x 20 (0.8 washer) into the insert "
          f"{k['front_screw_engagement']:.1f} of 10 mm; slots take a screw-to-edge distance of "
          f"{T_FRONT - k['edge_range'][0]:.0f}-{T_FRONT - k['edge_range'][1]:.0f} mm")
