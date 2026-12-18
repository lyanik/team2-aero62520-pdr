"""Cable routes and fastening points in the robot frame (3 Dec, review): one source for the 3D scene,
the cable-routing sheets and the route lengths.

Frame as every Aero CAD script: origin on the rover plate's front edge, on the centre line;
x forwards, y left, z up; z = 0 on the rover plate's top (196 mm above the floor). Units: mm.

The polylines follow the assembled CAD (camera bracket v05, table, pillars, bank saddle v01, rear
deck v06, stack carrier v02). Points marked "port" are where a connector sits; where the port's
position on a device is NOT known (NUC rear panel, switch port face, Jetson I/O edge, bank end),
the point is the middle of that face and the cable's entry in `UNKNOWN` says so. Route lengths
are the CAD path only: they exclude connector bodies, service loops and slack, and are a
minimum, not a cable length to buy.
"""
from functools import lru_cache
from math import dist

import numpy as np
import trimesh

SCAN_Z = 50.0

# ---------------------------------------------------------------- fastening points (not cables)
# kind: clip (printed table-edge clip), tie (cable tie), strap (hook-and-loop strap), sr (strain relief tie)
FIX = {
    "C1": ("clip", (75.5, -88.0, 63.5), "Table-edge clip v03 on the FRONT edge, loop under the acrylic, holds D1 + D2"),
    "C2": ("clip", (45.0, -109.0, 63.5), "Right edge, loop under, holds D1 + D2"),
    "C3": ("clip", (0.0, -109.0, 63.5), "Right edge, holds D1 + D2"),
    "C4": ("clip", (-40.0, -109.0, 63.5), "Right edge, holds D1 + D2"),
    "C5": ("clip", (-86.0, -109.0, 63.5), "Right edge, last clip, just in front of strap S1's band (x -93 to -113)"),
    "SR1": ("sr", (78.0, -84.0, 70.0), "Tie at C1 on the D1 cable only, camera-end strain relief, after a loose service loop"),
    "T1a": ("tie", (-128.0, -92.0, 66.0), "Rear-right pillar above the scan, holds D1, D2, P1, P2a, P3"),
    "T1b": ("tie", (-128.0, -92.0, 28.0), "Rear-right pillar below the scan, same bundle"),
    "T1c": ("tie", (-128.0, -92.0, 17.0), "Rear-right pillar foot, same bundle + D3, D4"),
    "T2a": ("tie", (-175.0, -91.0, 7.0), "Deck v06 right-edge slot pair (x -175)"),
    "T2b": ("tie", (-215.0, -91.0, 7.0), "Deck v06 right-edge slot pair (x -215)"),
    "T4": ("tie", (-243.0, -101.5, 33.0), "Through the front-right tower's slot, riser to the switch and Jetson"),
    "T5": ("tie", (-292.0, -101.5, 33.0), "Through the rear-right tower's slot, P1 and D3 to the NUC's rear"),
    "SR2": ("sr", (-84.0, -6.0, 16.0), "Lidar USB at its adapter board, on the base plate"),
    "S1": ("strap", (-103.0, 0.0, 126.0), "20 mm strap round bank + saddle (rear band slots) and the table's side edges; "
                                          "P1, P2a, P3 cross it ON TOP (never pinched under it)"),
    "S2": ("strap", (-268.0, -38.0, 73.0), "20 mm strap under deck v06's groove, up the NUC's sides, carrier slots, over the switch"),
    "K1": ("tie", (-243.0, -96.8, 47.0), "Releasable tie from the carrier front bar to the front-right tower"),
    "K2": ("tie", (-243.0, 20.8, 47.0), "Releasable tie from the carrier front bar to the front-left tower"),
}

# ---------------------------------------------------------------- cables
# kind: usb / data / power. pts: polyline from source to destination (the first and last points are the plugs).
CABLES = [
    dict(id="D1", kind="usb", frm="RealSense USB-C (camera's right end)", to="Jetson USB-A (USB 3 port), I/O edge",
         via=["SR1", "C1", "C2", "C3", "C4", "C5", "T1a", "T1b", "T1c", "T2a", "T2b", "T4"],
         pts=[(103.0, -72.0, 78.0), (96.0, -86.0, 76.0), (78.0, -88.0, 68.0), (75.5, -88.0, 63.5), (65.0, -109.0, 63.5),
              (45.0, -109.0, 63.5), (0.0, -109.0, 63.5), (-40.0, -109.0, 63.5), (-86.0, -109.0, 63.5),
              (-120.0, -95.0, 66.0), (-128.0, -92.0, 66.0), (-128.0, -92.0, 17.0), (-150.0, -95.0, 14.0),
              (-158.0, -95.0, 7.0), (-175.0, -91.0, 7.0), (-215.0, -91.0, 7.0), (-232.0, -102.0, 7.0),
              (-243.0, -102.0, 15.0), (-243.0, -102.0, 85.0), (-262.0, -79.0, 88.0)]),
    dict(id="D2", kind="data", frm="Arm Ethernet (front of the arm's base)", to="Switch RJ45 (port face TBC)",
         via=["C1", "C2", "C3", "C4", "C5", "T1a", "T1b", "T1c", "T2a", "T2b", "T4"],
         pts=[(50.0, -20.0, 100.0), (62.0, -45.0, 92.0), (80.0, -78.0, 86.0), (82.0, -88.0, 78.0), (75.5, -88.0, 63.5),
              (65.0, -109.0, 63.5), (45.0, -109.0, 63.5), (0.0, -109.0, 63.5), (-40.0, -109.0, 63.5), (-86.0, -109.0, 63.5),
              (-120.0, -95.0, 66.0), (-128.0, -92.0, 66.0), (-128.0, -92.0, 17.0), (-150.0, -95.0, 14.0),
              (-158.0, -95.0, 7.0), (-175.0, -91.0, 7.0), (-215.0, -91.0, 7.0), (-232.0, -102.0, 7.0),
              (-243.0, -102.0, 15.0), (-243.0, -102.0, 60.0), (-286.0, -85.0, 60.0)]),
    dict(id="D3", kind="usb", frm="Lidar USB adapter board (behind the lidar)", to="NUC rear USB-A",
         via=["SR2", "T1c", "T2a", "T2b", "T5"],
         pts=[(-80.0, 0.0, 18.0), (-84.0, -6.0, 16.0), (-105.0, -30.0, 15.0), (-125.0, -80.0, 15.0), (-128.0, -92.0, 17.0),
              (-150.0, -95.0, 14.0), (-158.0, -95.0, 7.0), (-175.0, -91.0, 7.0), (-215.0, -91.0, 7.0), (-232.0, -102.0, 7.0),
              (-292.0, -102.0, 10.0), (-350.0, -102.0, 15.0), (-350.0, -70.0, 20.0)]),
    dict(id="D4", kind="data", frm="Rover Pi eth0, out of the electronics box through its Wi-Fi antenna hole",
         to="Switch RJ45",
         via=["T1c", "T2a", "T2b", "T4"],
         pts=[(-122.0, -65.0, -6.0), (-122.0, -65.0, 15.0), (-126.0, -82.0, 15.0), (-128.0, -92.0, 17.0),
              (-150.0, -95.0, 14.0), (-158.0, -95.0, 7.0), (-175.0, -91.0, 7.0), (-215.0, -91.0, 7.0), (-232.0, -102.0, 7.0),
              (-243.0, -102.0, 15.0), (-243.0, -102.0, 58.0), (-286.0, -85.0, 58.0)]),
    dict(id="D5", kind="data", frm="NUC rear LAN", to="Switch RJ45", via=[],
         pts=[(-350.0, -50.0, 22.0), (-356.0, -50.0, 40.0), (-330.0, -40.0, 60.0)]),
    dict(id="D6", kind="data", frm="Jetson RJ45, I/O edge", to="Switch RJ45", via=[],
         pts=[(-300.0, -79.0, 88.0), (-305.0, -95.0, 80.0), (-300.0, -86.0, 62.0)]),
    dict(id="P1", kind="power", frm="Bank USB-C 1 (20 V trigger lead)", to="NUC DC-in, rear panel",
         via=["T1a", "T1b", "T1c", "T2a", "T2b", "T5"],
         pts=[(-70.0, -81.0, 105.0), (-74.0, -88.0, 90.0), (-96.0, -108.0, 86.5), (-125.0, -100.0, 85.0), (-142.0, -92.0, 80.0), (-128.0, -92.0, 66.0), (-128.0, -92.0, 17.0), (-150.0, -95.0, 14.0), (-158.0, -95.0, 7.0), (-175.0, -91.0, 7.0), (-215.0, -91.0, 7.0), (-232.0, -102.0, 7.0), (-292.0, -102.0, 10.0), (-350.0, -102.0, 15.0), (-350.0, -80.0, 22.0)]),
    dict(id="P2", kind="power", frm="Bank USB-C 2 (20 V trigger lead)", to="20 V split input (2.5 mm socket adaptor + 2 WAGO 221-413), on the table x -78…-50, y -106…-92", via=[],
         pts=[(-62.0, -81.0, 105.0), (-68.0, -90.0, 90.0), (-77.0, -99.0, 89.0)]),
    dict(id="P2a", kind="power", frm="20 V split, output A (WAGO)", to="Jetson DC jack, I/O edge",
         via=["T1a", "T1b", "T1c", "T2a", "T2b", "T4"],
         pts=[(-51.0, -101.0, 89.0), (-60.0, -108.0, 86.5), (-96.0, -110.0, 86.5), (-125.0, -100.0, 85.0), (-142.0, -92.0, 80.0), (-128.0, -92.0, 66.0), (-128.0, -92.0, 17.0), (-150.0, -95.0, 14.0), (-158.0, -95.0, 7.0), (-175.0, -91.0, 7.0), (-215.0, -91.0, 7.0), (-232.0, -102.0, 7.0), (-243.0, -102.0, 15.0), (-243.0, -102.0, 85.0), (-320.0, -79.0, 86.0)]),
    dict(id="P2b", kind="power", frm="20 V split, output B (WAGO)", to="DDR-60G-12 input terminals (front face, table's front-right corner)", via=[],
         pts=[(-51.0, -95.0, 89.0), (-40.0, -75.0, 88.0), (-20.0, -60.0, 88.0), (5.0, -50.0, 88.0), (40.0, -50.0, 88.0),
              (76.0, -52.0, 92.0), (76.0, -64.0, 100.0)]),
    dict(id="P3", kind="power", frm="Bank USB-A (5 V lead)", to="Switch DC jack", via=["T1a", "T1b", "T1c", "T2a", "T2b", "T4"],
         pts=[(-82.0, -81.0, 100.0), (-86.0, -90.0, 89.0), (-100.0, -109.0, 86.5), (-125.0, -100.0, 85.0), (-142.0, -92.0, 80.0), (-128.0, -92.0, 66.0), (-128.0, -92.0, 17.0), (-150.0, -95.0, 14.0), (-158.0, -95.0, 7.0), (-175.0, -91.0, 7.0), (-215.0, -91.0, 7.0), (-232.0, -102.0, 7.0), (-243.0, -102.0, 15.0), (-243.0, -102.0, 55.0), (-300.0, -85.0, 55.0)]),
    dict(id="P4", kind="power", frm="DDR-60G-12 output terminals, 12 V (front face)", to="Arm DC socket (front of its base)", via=[],
         pts=[(76.0, -64.0, 165.0), (78.0, -50.0, 150.0), (70.0, -20.0, 110.0), (50.0, 15.0, 98.0)]),
]

UNKNOWN = {
    "D1": "Jetson USB port position along the I/O edge; supplied cable is ≈1 m (Intel) - check it reaches with slack",
    "D2": "Arm Ethernet socket height on the base; switch port face (which side) - check on the switch",
    "D3": "Lidar adapter board position; NUC rear USB position. The NUC's FRONT ports face the basket tray 3.8 mm away, so "
          "use one only if it lies right of y -58 (outside the tray)",
    "D4": "Leaves the electronics box through its Wi-Fi antenna hole and up through the hole drilled in the red base plate (9 Dec, by the rear-right pillar; drawn at x -122, y -65, position from photos, not measured); RJ45 crimped on after threading. Switch port face",
    "D5": "NUC LAN position on the rear panel; switch port face",
    "D6": "Jetson RJ45 position on the I/O edge; switch port face",
    "P1": "Bank port positions (bank not bought), drawn forward of strap S1's rear band; NUC DC jack position on the rear panel; plug size (5.5 x 2.5 expected)",
    "P2": "WAGO pair, where it is stuck down on the right strip (adhesive pad); lead lengths",
    "P2a": "Jetson DC jack position on the I/O edge; plug size",
    "P2b": "Which DDR-60 terminals are input and output (check the Mean Well drawing against the unit); tie it along the foot's inboard edge",
    "P3": "Switch DC jack position; 5 V lead plug size",
    "P4": "Arm DC socket position and plug (2.1 mm adaptor, CPC CN21422); meter the converter's output (12 V) before connecting",
}


def length(c):
    p = c["pts"]
    return sum(dist(a, b) for a, b in zip(p, p[1:]))


def crosses_scan(c):
    """Segments that cross the lidar scan plane and are not at the rear-right pillar (where the pillar already blocks)."""
    out = []
    for a, b in zip(c["pts"], c["pts"][1:]):
        if (a[2] - SCAN_Z) * (b[2] - SCAN_Z) < 0:
            at_pillar = abs(a[0] + 128) < 6 and abs(b[0] + 128) < 6
            behind = min(a[0], b[0]) < -150  # behind the table: rear blind spot (stack), accepted by the team
            if not (at_pillar or behind):
                out.append((a, b))
    return out


# ---------------------------------------------------------------- rendering (from PR #28)
RADIUS = dict(usb=2.2, data=2.8, power=2.1)
COLOUR = dict(usb="#333a43", data="#e3dfd2", power="#373c43")
HIGHLIGHT = dict(usb="#237fbd", data="#237fbd", power="#b55f27")
ROUTES = [(c["id"], c["frm"], c["to"], RADIUS[c["kind"]], COLOUR[c["kind"]], HIGHLIGHT[c["kind"]], c["pts"]) for c in CABLES]

def rounded(points, radius=12):
    p = np.asarray(points,float)
    out = [p[0]]
    for i in range(1,len(p)-1):
        a,b,c=p[i-1:i+2]
        d1,d2=np.linalg.norm(a-b),np.linalg.norm(c-b)
        trim=min(radius,d1*.42,d2*.42)
        start=b+(a-b)*trim/d1; end=b+(c-b)*trim/d2
        out.append(start)
        for t in np.linspace(0,1,10)[1:]:
            out.append((1-t)**2*start+2*(1-t)*t*b+t*t*end)
    out.append(p[-1])
    return np.array(out)

def tube(points, radius, sides=12):
    p=rounded(points)
    tangent=np.gradient(p,axis=0); tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    normal=np.cross(tangent[0],[0,0,1])
    if np.linalg.norm(normal)<.01: normal=np.cross(tangent[0],[0,1,0])
    normal/=np.linalg.norm(normal)
    rings=[]
    for pos,t in zip(p,tangent):
        normal-=np.dot(normal,t)*t; normal/=np.linalg.norm(normal)
        binormal=np.cross(t,normal)
        rings.extend(pos+radius*(np.cos(a)*normal+np.sin(a)*binormal) for a in np.linspace(0,2*np.pi,sides,endpoint=False))
    faces=[]
    for i in range(len(p)-1):
        for j in range(sides):
            a=i*sides+j; b=i*sides+(j+1)%sides; c=b+sides; d=a+sides
            faces.extend([(a,b,c),(a,c,d)])
    rings.extend([p[0],p[-1]])
    for j in range(sides):
        faces.append((len(rings)-2,(j+1)%sides,j))
        base=(len(p)-1)*sides
        faces.append((len(rings)-1,base+j,base+(j+1)%sides))
    return trimesh.Trimesh(rings,faces,process=True)


@lru_cache(maxsize=1)
def parts():
    result = []
    for cid, src, dst, r, col, highlight, points in ROUTES:
        m = tube(points, r)
        result.append((cid + " cable", m, col, "cables"))
        for i in (0, -1):  # simple sleeve at each plug; connector styles and socket positions not measured
            end = np.array(points[i], float)
            near = np.array(points[1 if i == 0 else -2], float)
            d = (near - end) / np.linalg.norm(near - end)
            result.append((cid + " sleeve", trimesh.creation.cylinder(radius=r + 1.0, segment=[end, end + d * 7], sections=16),
                           "#59636b", "cables"))
    return result


if __name__ == "__main__":
    for c in CABLES:
        print(f"{c['id']:4s} {length(c):6.0f} mm  {c['frm']} -> {c['to']}  via {', '.join(c['via']) or '-'}"
              f"{'  CROSSES SCAN: ' + str(crosses_scan(c)) if crosses_scan(c) else ''}")
