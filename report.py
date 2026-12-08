"""PDF report builder."""
from io import BytesIO
from math import cos, pi, sin

from reportlab.graphics.shapes import Drawing, Polygon, PolyLine
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from logic import ACTIVITIES, BADGE_INFO, SECTIONS, stars_for

PURPLE, ORANGE = colors.HexColor("#6c5ce7"), colors.HexColor("#ff7a59")
GREEN, GOLD = colors.HexColor("#2fbf71"), colors.HexColor("#ffb703")
CREAM, LINE = colors.HexColor("#fff8e7"), colors.HexColor("#e5d9b8")


def check_mark():
    d = Drawing(16, 12)
    d.add(PolyLine([1, 6, 6, 1.5, 15, 11], strokeColor=GREEN, strokeWidth=2.4, strokeLineCap=1, strokeLineJoin=1))
    return d


def star_row(filled, total=5, size=8):
    d = Drawing(total * size * 2.3, size * 2.1)
    for i in range(total):
        cx, cy = size * 1.15 + i * size * 2.3, size * 1.05
        pts = []
        for k in range(10):
            r = size if k % 2 == 0 else size * 0.42
            a = pi / 2 + k * pi / 5
            pts += [cx + r * cos(a), cy + r * sin(a)]
        on = i < filled
        d.add(Polygon(pts, fillColor=GOLD if on else colors.HexColor("#dddddd"),
                      strokeColor=colors.HexColor("#e59f00") if on else colors.HexColor("#bbbbbb"),
                      strokeWidth=0.6))
    return d


def esc(s):
    return (s or "").strip().replace("&", "&amp;").replace("<", "&lt;").replace("\n", "<br/>") or "-"


def build_pdf(name, date_str, age_class, mood, counts, extras, stats):
    """stats: dict(xp, pct, n_done, total, level, streak, badges[list of ids], total_xp)"""
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=14 * mm, rightMargin=14 * mm,
                            topMargin=10 * mm, bottomMargin=10 * mm,
                            title=f"Daily Routine Report - {name} - {date_str}")
    ss = getSampleStyleSheet()
    title = ParagraphStyle("t", parent=ss["Title"], textColor=ORANGE, fontSize=20, spaceAfter=0)
    sm = ParagraphStyle("s", parent=ss["Normal"], fontSize=9.5, leading=12)
    cell = ParagraphStyle("c", parent=ss["Normal"], fontSize=9.5, leading=11.5)

    story = [Paragraph("My Daily Routine Report", title), Spacer(1, 2 * mm)]
    info = Table([[Paragraph(f"<b>Name:</b> {esc(name)}", sm), Paragraph(f"<b>Date:</b> {date_str}", sm),
                   Paragraph(f"<b>Age / Class:</b> {esc(age_class)}", sm), Paragraph(f"<b>Mood:</b> {mood}", sm)]],
                 colWidths=[55 * mm, 40 * mm, 45 * mm, 42 * mm])
    info.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), CREAM), ("BOX", (0, 0), (-1, -1), .8, ORANGE),
                              ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    story += [info, Spacer(1, 3 * mm)]

    rows = [[Paragraph('<font color="white"><b>Activity</b></font>', cell),
             Paragraph('<font color="white"><b>Times</b></font>', cell),
             Paragraph('<font color="white"><b>Done?</b></font>', cell)]]
    style = [("BACKGROUND", (0, 0), (-1, 0), PURPLE), ("GRID", (0, 0), (-1, -1), .4, LINE),
             ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
             ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]
    for sid, _, plain, colr in SECTIONS:
        r = len(rows)
        rows.append([Paragraph(f'<font color="white"><b>{plain.replace("&", "&amp;")}</b></font>', cell), "", ""])
        style += [("SPAN", (0, r), (-1, r)), ("BACKGROUND", (0, r), (-1, r), colors.HexColor(colr))]
        for aid, sec, _, label, n in ACTIVITIES:
            if sec != sid:
                continue
            c = min(counts.get(aid, 0), n)
            mark = (check_mark() if c >= n else
                    Paragraph('<font color="#c0392b">Not yet</font>' if c == 0 else
                              '<font color="#e67e22">Partly</font>', cell))
            rows.append([Paragraph(label.replace("&", "&amp;"), cell),
                         Paragraph(f"{c}/{n}" if n > 1 else "", cell), mark])
    t = Table(rows, colWidths=[112 * mm, 25 * mm, 45 * mm], repeatRows=1)
    t.setStyle(TableStyle(style))
    story += [t, Spacer(1, 3 * mm)]

    lvl_idx, (_, lvl_name, _), _ = stats["level"]
    score = Table([[Paragraph(f"<b>Score: {stats['n_done']} / {stats['total']}</b><br/>"
                              f"XP today: <b>{stats['xp']}</b> &nbsp; Total XP: {stats['total_xp']}", sm),
                    Paragraph(f"Level {lvl_idx + 1}: <b>{lvl_name}</b><br/>Streak: <b>{stats['streak']}</b> day(s)", sm),
                    star_row(stars_for(stats["pct"]))]],
                  colWidths=[65 * mm, 55 * mm, 62 * mm])
    score.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), .8, PURPLE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                               ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    story += [score, Spacer(1, 2 * mm)]
    names = ", ".join(BADGE_INFO[b][1] for b in stats["badges"]) or "None today - try again tomorrow!"
    story += [Paragraph(f"<b>Badges earned today:</b> {names}", sm), Spacer(1, 2 * mm)]

    ex = Table([[Paragraph("<b>One new thing I learned</b>", sm), Paragraph(esc(extras.get("learned")), sm)],
                [Paragraph("<b>One kind thing I did</b>", sm), Paragraph(esc(extras.get("kind")), sm)],
                [Paragraph("<b>I am thankful for</b>", sm), Paragraph(esc(extras.get("thanks")), sm)],
                [Paragraph("<b>Screen time / Sleep</b>", sm),
                 Paragraph(f"{extras.get('screen', 0)} hour(s) screen time &nbsp;|&nbsp; "
                           f"{extras.get('sleep', 0)} hour(s) sleep last night", sm)],
                [Paragraph("<b>Parent&#8217;s note</b>", sm), Paragraph(esc(extras.get("note")), sm)]],
               colWidths=[48 * mm, 134 * mm])
    ex.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .4, LINE), ("BACKGROUND", (0, 0), (0, -1), CREAM),
                            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    story += [ex, Spacer(1, 8 * mm), Paragraph("Parent&#8217;s signature: ______________________", sm)]
    doc.build(story)
    return buf.getvalue()
