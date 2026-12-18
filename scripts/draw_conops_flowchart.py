"""Draw the CWK3 CONOPS mission flowchart (Figure 3) as SVG.

Usage: python3 scripts/draw_conops_flowchart.py out.svg
Render: rsvg-convert -z 2 out.svg -o out.png   (983 x 830 units, same as the figure in the .docx)
"""
import sys

W, H = 983, 830
FONT = "Liberation Sans, Arial, Helvetica, sans-serif"
out = []


def add(s):
    out.append(s)


def text(x, y, lines, size=18, anchor="middle", italic=False):
    style = ' font-style="italic"' if italic else ''
    n = len(lines)
    lh = size * 1.2
    y0 = y - (n - 1) * lh / 2 + size * 0.35
    for i, t in enumerate(lines):
        add(f'<text x="{x}" y="{y0 + i * lh:.1f}" font-size="{size}" text-anchor="{anchor}"{style}>{t}</text>')


def box(cx, cy, w, h, lines, kind="plain"):
    x, y = cx - w / 2, cy - h / 2
    if kind == "end":
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="#fff" stroke="#000" stroke-width="3"/>')
    elif kind == "dashed":
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="1.6" stroke-dasharray="6 4"/>')
    else:
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#000" stroke-width="1.6"/>')
    text(cx, cy, lines)
    return dict(l=x, r=x + w, t=y, b=y + h, cx=cx, cy=cy)


def diamond(cx, cy, w, h, lines):
    add(f'<polygon points="{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}" '
        'fill="#fff" stroke="#000" stroke-width="1.6"/>')
    text(cx, cy, lines)
    return dict(l=cx - w / 2, r=cx + w / 2, t=cy - h / 2, b=cy + h / 2, cx=cx, cy=cy)


def path(points, arrow=True):
    d = " ".join(f"{'M' if i == 0 else 'L'}{x},{y}" for i, (x, y) in enumerate(points))
    marker = ' marker-end="url(#a)"' if arrow else ''
    add(f'<path d="{d}" fill="none" stroke="#000" stroke-width="1.6"{marker}/>')


def dot(x, y):
    add(f'<circle cx="{x}" cy="{y}" r="4" fill="#000"/>')


def label(x, y, t, anchor="middle", italic=False, size=16):
    text(x, y, t if isinstance(t, list) else [t], size=size, anchor=anchor, italic=italic)


# columns and rows
C1, C2, C3, C4 = 132, 340, 550, 770
LOOP_X, RETRY_X, LOOP_Y, TOP_Y = 948, 885, 792, 202
BW, BH, DW, DH = 166, 58, 190, 100
Y_START, Y_FIND, Y2, Y3, Y_RUNEND, Y4, Y5, Y_DONE, Y_SKIP = 50, 146, 280, 390, 484, 488, 612, 718, 720

add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">')
add('<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
    '<path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker></defs>')
add(f'<rect width="{W}" height="{H}" fill="#fff"/>')
hb, hd = BH / 2, DH / 2

# --- edges ---
path([(C1, Y_START + hb), (C1, Y_FIND - hb)])
label(C1 + 12, (Y_START + Y_FIND) / 2, "From here the robot works on its own", anchor="start", italic=True)
path([(C1, Y_FIND + hb), (C1, Y2 - hd)])
dot(C1, TOP_Y)
path([(LOOP_X, LOOP_Y), (LOOP_X, TOP_Y), (C1, TOP_Y)], arrow=False)
path([(380, TOP_Y), (368, TOP_Y)])
path([(LOOP_X, 500), (LOOP_X, 488)])
# time low? No -> search ; Yes -> return and place -> run ends
path([(C1 + DW / 2, Y2), (C2 - BW / 2, Y2)])
label((C1 + DW / 2 + C2 - BW / 2) / 2, Y2 - 12, "No")
path([(C1, Y2 + hd), (C1, Y3 - hb)])
label(C1 + 10, (Y2 + hd + Y3 - hb) / 2, "Yes", anchor="start")
path([(C1, Y3 + hb), (C1, Y_RUNEND - hb)])
# search -> found ; found Yes -> drive ; No -> top line
path([(C2 + BW / 2, Y2), (C3 - DW / 2, Y2)])
path([(C3 + DW / 2, Y2), (C4 - BW / 2, Y2)])
label((C3 + DW / 2 + C4 - BW / 2) / 2, Y2 - 12, "Yes")
path([(C3, Y2 - hd), (C3, TOP_Y)], arrow=False)
dot(C3, TOP_Y)
label(C3 + 10, (TOP_Y + Y2 - hd) / 2, "No: keep searching", anchor="start")
# drive -> pick -> grasp
path([(C4, Y2 + hb), (C4, Y3 - hb)])
path([(C4, Y3 + hb), (C4, Y4 - hd)])
# grasp Yes -> return now ; No -> can try
path([(C4 - DW / 2, Y4), (C3 + DW / 2, Y4)])
label((C4 - DW / 2 + C3 + DW / 2) / 2, Y4 - 12, "Yes")
path([(C4, Y4 + hd), (C4, Y5 - hd)])
label(C4 + 10, (Y4 + hd + Y5 - hd) / 2, "No", anchor="start")
# can try Yes -> pick up again ; No -> skip -> loop
path([(C4 + DW / 2, Y5), (RETRY_X, Y5), (RETRY_X, Y3), (C4 + BW / 2, Y3)])
label(RETRY_X + 8, (Y3 + Y5) / 2, ["Yes:", "retry"], anchor="start")
path([(C4, Y5 + hd), (C4, Y_SKIP - hb)])
label(C4 + 10, (Y5 + hd + Y_SKIP - hb) / 2, "No", anchor="start")
path([(C4 + BW / 2, Y_SKIP), (LOOP_X, Y_SKIP)], arrow=False)
dot(LOOP_X, Y_SKIP)
# return now Yes -> return to bins ; No -> loop
path([(C3 - DW / 2, Y4), (C2 + BW / 2, Y4)])
label((C3 - DW / 2 + C2 + BW / 2) / 2, Y4 - 12, "Yes")
path([(C3, Y4 + hd), (C3, LOOP_Y)], arrow=False)
dot(C3, LOOP_Y)
label(C3 + 10, Y4 + hd + 26, ["Our plan: yes,", "after every block"], anchor="start", italic=True)
label(C3 - 10, Y_SKIP - 10, ["No (option if", "carrying several):", "keep searching"], anchor="end")
# return to bins -> place -> all three
path([(C2, Y4 + hb), (C2, Y5 - hb)])
path([(C2 - BW / 2, Y5), (C1 + DW / 2, Y5)])
# all three Yes -> complete ; No -> loop
path([(C1, Y5 + hd), (C1, Y_DONE - hb)])
label(C1 + 10, (Y5 + hd + Y_DONE - hb) / 2, "Yes", anchor="start")
path([(C1 - DW / 2, Y5), (18, Y5), (18, LOOP_Y), (LOOP_X, LOOP_Y)], arrow=False)
label((18 + C1 - DW / 2) / 2, Y5 - 12, "No")
for x in (300, 660):
    path([(x - 12, LOOP_Y), (x, LOOP_Y)])
label(LOOP_X - 12, LOOP_Y - 14, "back to the time / battery check", anchor="end", italic=True)
# emergency stop
path([(C3 + 112, Y_START), (C4 + 20 - 82.5, Y_START)])

# --- nodes ---
box(C1, Y_START, BW, BH, ["Self-check, then", "start command"], "end")
box(C3, Y_START, 224, BH, ["Emergency stop pressed", "(at any time)"], "dashed")
box(C4 + 20, Y_START, 165, BH, ["All motion stops"], "end")
box(C1, Y_FIND, BW, BH, ["Find the three", "bins at start"])
diamond(C1, Y2, DW, DH, ["Time or", "battery low?"])
box(C2, Y2, BW, BH, ["Search arena", "for blocks"])
diamond(C3, Y2, DW, DH, ["Block", "found?"])
box(C4, Y2, BW, BH, ["Drive to block,", "check colour"])
box(C1, Y3, BW, BH, ["Return and place", "any block carried"])
box(C4, Y3, BW, BH, ["Pick up block", "from platform"])
box(C1, Y_RUNEND, BW + 24, BH, ["Run ends early:", "report blocks placed"], "end")
box(C2, Y4, BW, BH, ["Return to bins", "at start point"])
diamond(C3, Y4, DW, DH, ["Return to", "bins now?"])
diamond(C4, Y4, DW, DH, ["Grasp", "OK?"])
diamond(C1, Y5, DW, DH, ["All three", "placed?"])
box(C2, Y5, BW, BH, ["Place block in", "matching bin"])
diamond(C4, Y5, DW, DH, ["Can try", "again?"])
box(C1, Y_DONE, BW + 14, BH, ["Mission complete:", "all three placed"], "end")
box(C4, Y_SKIP, BW, BH, ["Skip this block"])

add('</svg>')
open(sys.argv[1] if len(sys.argv) > 1 else 'conops_flowchart.svg', 'w').write("\n".join(out))
