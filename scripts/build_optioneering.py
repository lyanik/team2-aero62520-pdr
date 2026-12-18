"""Build the mechanical design optioneering PDF from its Markdown source (PDR, 26 Nov).

Run from the repo root: python3 scripts/build_optioneering.py
Source: docs/design/mechanical/mechanical_optioneering.md
-> coursework/CWK4_preliminary_design_review/2026_12_18_Team2_CWKDesign_MechanicalDesignOptioneering_v03.pdf

Format from the brief: A4, 11 pt sans-serif (Liberation Sans, metrically identical to Arial),
single line spacing, 2.54 cm margins on every side, at most 10 pages.
Markdown subset: # title, ## / ### headings, paragraphs, "- " and "1. " lists, | tables |,
![caption](image){width=cm}, **bold**.
"""
import re
import sys
from pathlib import Path

from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, ListFlowable, ListItem, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

SRC = Path("docs/design/mechanical/mechanical_optioneering.md")
OUT = "coursework/CWK4_preliminary_design_review/2026_12_18_Team2_CWKDesign_MechanicalDesignOptioneering_v03.pdf"
font_paths = [
    [Path('/usr/share/fonts/truetype/liberation') / ('LiberationSans-' + x + '.ttf') for x in ('Regular','Bold','Italic','BoldItalic')],
    [Path('/usr/share/fonts/truetype/liberation2') / ('LiberationSans-' + x + '.ttf') for x in ('Regular','Bold','Italic','BoldItalic')],
    [Path('/System/Library/Fonts/Supplemental') / x for x in ('Arial.ttf','Arial Bold.ttf','Arial Italic.ttf','Arial Bold Italic.ttf')],
]
fonts = next((paths for paths in font_paths if all(p.exists() for p in paths)), None)
if fonts is None:
    raise RuntimeError('Install Arial or Liberation Sans to build the optioneering PDF.')
for name, path in zip(('Sans','Sans-Bold','Sans-Italic','Sans-BoldItalic'), fonts):
    pdfmetrics.registerFont(TTFont(name, str(path)))
pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans-Italic", boldItalic="Sans-BoldItalic")

rl_config.canvas_basefontname = "Sans"
SIZE, LEAD = 11, 12.65  # single spacing (1.15 x font size, as Word's "single")
MARGIN = 2.54 * cm
W = A4[0] - 2 * MARGIN
body = ParagraphStyle("body", fontName="Sans", bulletFontName="Sans", fontSize=SIZE, leading=LEAD, spaceAfter=4, alignment=TA_LEFT)
TEAL, PALE, GRID = colors.HexColor("#3F5E66"), colors.HexColor("#E2EBEB"), colors.HexColor("#A6A6A6")
cell = ParagraphStyle("cell", parent=body, spaceAfter=0)
head_cell = ParagraphStyle("hc", parent=cell, fontName="Sans-Bold", textColor=TEAL)
bar = ParagraphStyle("bar", parent=cell, fontName="Sans-Bold", textColor=colors.white)
capt = ParagraphStyle("capt", parent=body, alignment=1, spaceBefore=3, spaceAfter=4)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Sans-Bold")
h0 = ParagraphStyle("h0", parent=body, fontName="Sans-Bold", fontSize=SIZE, leading=LEAD, spaceAfter=2)
h1 = ParagraphStyle("h1", parent=body, fontName="Sans-Bold", spaceBefore=6, spaceAfter=3, textColor=colors.HexColor("#1b3a63"))
cap = ParagraphStyle("cap", parent=body, fontName="Sans-Italic", spaceBefore=2, spaceAfter=6)


def inline(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(https?://\S+)", r'<link href="\1" color="#1b3a63">\1</link>', t)
    return t


def table(rows, caption=None):
    rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, data = rows[0], [r for r in rows[2:]]
    n = len(head)
    allr = [head] + data
    cw = SIZE * 0.56  # average character width at 11 pt
    word = [max(max((len(w) for w in re.sub(r"\*\*", "", r[i]).split()), default=1) for r in allr if i < len(r))
            for i in range(n)]
    minw = [w * cw + 8 for w in word]
    text = [sum(len(r[i]) for r in allr if i < len(r)) for i in range(n)]
    spare = W - sum(minw)
    widths = [m + spare * t / sum(text) for m, t in zip(minw, text)]
    out = [[Paragraph(inline(c), head_cell) for c in head]]
    for r in data:
        bold = r[0].startswith("**")
        out.append([Paragraph(inline(c), cellb if bold else cell) for c in r])
    if caption is not None:  # caption as a borderless last row, so it never parts from the table
        out.append([caption] + [""] * (n - 1))
    t = Table(out, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "Sans"), ("FONTSIZE", (0, 0), (-1, -1), SIZE), ("GRID", (0, 0), (-1, -1 if caption is None else -2), 0.5, GRID),
                           ("BACKGROUND", (0, 0), (-1, 0), PALE),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                           ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]
                          + ([("SPAN", (0, -1), (-1, -1)), ("TOPPADDING", (0, -1), (-1, -1), 4), ("NOSPLIT", (0, -3), (-1, -1))] if caption is not None else [])))
    return t


def section_bar(text):
    t = Table([[Paragraph(inline(text.upper()), bar)]], colWidths=[W])
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "Sans"), ("BACKGROUND", (0, 0), (-1, -1), TEAL), ("BOX", (0, 0), (-1, -1), 0.5, GRID),
                           ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                           ("LEFTPADDING", (0, 0), (-1, -1), 5)]))
    return t


def header_block():
    w = [70, 160, 70, W - 300]
    P = lambda t, st=cell: Paragraph(t, st)
    rows = [[P("TEAM 2 MECHANICAL DESIGN OPTIONEERING", bar), "", "", P("AERO62520 CWKDesign", bar)],
            [P("PROJECT", head_cell), P("Autonomous Search and Retrieval"), P("VERSION", head_cell), P("v03, 08/12/2026")],
            [P("COURSE", head_cell), P("AERO62520 Robotic Systems Design Project"), P("STATUS", head_cell), P("Issued for PDR")]]
    t = Table(rows, colWidths=w)
    t.setStyle(TableStyle([("SPAN", (0, 0), (2, 0)), ("BACKGROUND", (0, 0), (-1, 0), TEAL),
                           ("BACKGROUND", (0, 1), (0, -1), PALE), ("BACKGROUND", (2, 1), (2, -1), PALE),
                           ("GRID", (0, 0), (-1, -1), 0.5, GRID), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("FONTNAME", (0, 0), (-1, -1), "Sans"), ("FONTSIZE", (0, 0), (-1, -1), SIZE),
                           ("LEFTPADDING", (0, 0), (-1, -1), 5), ("TOPPADDING", (0, 0), (-1, -1), 2),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t


def build():
    lines = SRC.read_text().splitlines()
    story, para, i = [header_block(), Spacer(1, 10)], [], 0
    caption_next = None

    def flush():
        if para:
            story.append(Paragraph(inline(" ".join(para)), body))
            para.clear()

    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            flush()
        elif ln.startswith("# "):
            flush()
            story.append(Paragraph(inline(ln[2:]), ParagraphStyle("t", parent=h0, fontSize=SIZE)))
        elif ln.startswith("## ") or ln.startswith("### "):
            flush()
            b = section_bar(ln.lstrip("#").strip())
            sp1, sp2 = Spacer(1, 4), Spacer(1, 5)
            for f in (sp1, b, sp2):
                f.keepWithNext = True
            story += [sp1, b, sp2]
        elif ln.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            story.append(table(rows, caption_next))  # may split across pages; header row repeats
            story.append(Spacer(1, 6))
            caption_next = None
            continue
        elif ln.startswith("!["):
            flush()
            m = re.match(r"!\[(.*?)\]\((.*?)\)(\{width=([\d.]+)\})?", ln)
            capt_txt, path, wcm = m.group(1), SRC.parent / m.group(2), float(m.group(4) or 14)
            img = Image(str(path))
            r = img.imageHeight / img.imageWidth
            img.drawWidth, img.drawHeight = wcm * cm, wcm * cm * r
            fm = re.match(r"^(Figure \d+:)\s*(.*)$", capt_txt)
            text = f"<b>{fm.group(1)}</b> {inline(fm.group(2))}" if fm else inline(capt_txt)
            story.append(KeepTogether([Spacer(1, 4), img, Paragraph(text, capt)]))
        elif re.match(r"^(- |\d+\. )", ln):
            flush()
            items, numbered = [], ln[0].isdigit()
            while i < len(lines) and re.match(r"^(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                i += 1
            story.append(ListFlowable([ListItem(Paragraph(inline(t), cell), leftIndent=14, bulletFontName="Sans")
                                       for t in items],
                                      bulletType="1" if numbered else "bullet", start="1" if numbered else None,
                                      bulletFontName="Sans", bulletFontSize=SIZE, leftIndent=14, spaceAfter=4))
            story.append(Spacer(1, 3))
            continue
        elif re.match(r"^TABLE \d+: ", ln):
            flush()
            m = re.match(r"^TABLE (\d+): (.*)$", ln)
            caption_next = Paragraph(f"<b>Table {m.group(1)}:</b> " + inline(m.group(2)), capt)
        else:
            para.append(ln.strip())
        i += 1
    flush()

    def footer(c, d):
        c.saveState()
        c.setFont("Sans", 9)
        c.setFillColor(colors.HexColor("#7F7F7F"))
        c.drawRightString(A4[0] - MARGIN, MARGIN - 1.25 * cm, f"Team 2 Mechanical Optioneering v03   Page {d.page}")
        c.restoreState()

    doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN, topMargin=MARGIN,
                            bottomMargin=MARGIN, title="Team 2 PDR: Mechanical Design Optioneering v03", author="Team 2")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return doc


if __name__ == "__main__":
    build()
    from pypdf import PdfReader
    n = len(PdfReader(OUT).pages)
    print(f"wrote {OUT}: {n} pages")
    sys.exit(0 if n <= 10 else 1)

