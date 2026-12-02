#!/usr/bin/env python3
"""Make the PDF host sheet for a Wheel game pack (same spec JSON as build_wof_pack.py).

Usage (needs reportlab; see SKILL.md for the scratchpad venv):
    <venv>/bin/python make_host_sheet.py spec.json OUT.pdf

Optional spec fields:
    "title": "Wheel Puzzle Pack 1"          (default: "Wheel Game Pack <pack>")
    "made": "Nov 9, 2026"                   (default: today)
    "final_spin": true                      (last front-game puzzle is the Final Spin round; default true)
    each puzzle / bonus may have "note": "..." (fact-check or host notes, shown under the board)

Page 1: run of show (every round, category, answer, who starts), quick rules from the engine's
Rules PDF, and loading steps. Then one block per puzzle: category, answer, the board with every
letter showing (the host's view), and a letter count (consonants by frequency, vowels). The bonus
block also shows the board after R S T L N E. Refuses to overwrite OUT.pdf.
"""
import json
import os
import sys
from collections import Counter
from datetime import date
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_wof_pack import ROW_COLS, place  # noqa: E402

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (Flowable, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

NAVY = colors.HexColor("#1F2A44")
ACCENT = colors.HexColor("#2F5D8A")
MUTED = colors.HexColor("#5B6475")
GRID = colors.HexColor("#C9CED6")
ZEBRA = colors.HexColor("#F4F6F9")
BOARD = colors.HexColor("#24364D")
OFF = colors.HexColor("#8FA3BB")
TILE = colors.HexColor("#FFFFFF")

ss = getSampleStyleSheet()
TITLE = ParagraphStyle("t", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=22, leading=26,
                       textColor=NAVY, alignment=0, spaceAfter=2)
SUB = ParagraphStyle("s", parent=ss["Normal"], fontSize=9.5, leading=13, textColor=MUTED)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=13, leading=16,
                    textColor=NAVY, spaceBefore=10, spaceAfter=5)
BODY = ParagraphStyle("b", parent=ss["Normal"], fontSize=9.5, leading=13)
CELL = ParagraphStyle("c", parent=BODY, fontSize=9, leading=11.5)
CELLB = ParagraphStyle("cb", parent=CELL, fontName="Helvetica-Bold")
BULLET = ParagraphStyle("bl", parent=BODY, leftIndent=12, bulletIndent=2, spaceAfter=2)
EYEBROW = ParagraphStyle("e", parent=BODY, fontName="Helvetica-Bold", fontSize=8.5, leading=11,
                         textColor=ACCENT)
ANSWER = ParagraphStyle("a", parent=BODY, fontName="Helvetica-Bold", fontSize=17, leading=21,
                        textColor=NAVY, spaceAfter=2)
SMALL = ParagraphStyle("sm", parent=BODY, fontSize=8.5, leading=11, textColor=MUTED)

VOWELS = set("AEIOU")
W = 7.5 * inch


def lines_of(answer):
    answer = " ".join(answer.upper().split())
    if "/" in answer:
        return [l.strip() for l in answer.split("/")]
    from build_wof_pack import auto_lines
    return auto_lines(answer.split(" "))


class Board(Flowable):
    """The 52-tile board, drawn as it loads (letters hidden) or with some letters showing."""

    def __init__(self, lines, show=None, cell=0.3 * inch):
        super().__init__()
        self.lines, self.show, self.cell = lines, show, cell
        self.gap = 2.2
        self.pad = 6
        self.width = 14 * cell + 13 * self.gap + 2 * self.pad
        self.height = 4 * cell * 1.2 + 3 * self.gap + 2 * self.pad

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c = self.canv
        rows, start = place(self.lines)
        grid = {}
        for r, line in zip(rows, self.lines):
            for i, ch in enumerate(line):
                if ch != " ":
                    grid[(r, start + i)] = ch
        c.setFillColor(BOARD)
        c.roundRect(0, 0, self.width, self.height, 5, stroke=0, fill=1)
        th = self.cell * 1.2
        for r in range(1, 5):
            y = self.height - self.pad - r * th - (r - 1) * self.gap
            for col in range(1, 15):
                if col not in ROW_COLS[r]:
                    continue
                x = self.pad + (col - 1) * (self.cell + self.gap)
                ch = grid.get((r, col))
                c.setFillColor(TILE if ch else OFF)
                c.rect(x, y, self.cell, th, stroke=0, fill=1)
                visible = ch and (not ch.isalpha() or self.show is None or ch in self.show)
                if visible:
                    c.setFillColor(NAVY)
                    c.setFont("Helvetica-Bold", self.cell * 0.62)
                    c.drawCentredString(x + self.cell / 2, y + th * 0.3, ch)


def letter_table(answer_lines):
    counts = Counter(ch for ch in "".join(answer_lines) if ch.isalpha())
    cons = sorted(((k, v) for k, v in counts.items() if k not in VOWELS), key=lambda kv: (-kv[1], kv[0]))
    vows = sorted(((k, v) for k, v in counts.items() if k in VOWELS), key=lambda kv: kv[0])
    fmt = lambda items: " · ".join(f"{k}&nbsp;×{v}" if v > 1 else k for k, v in items) or "none"
    rows = [
        [Paragraph("Consonants", CELLB), Paragraph(fmt(cons), CELL)],
        [Paragraph("Vowels", CELLB), Paragraph(fmt(vows), CELL)],
        [Paragraph("Totals", CELLB), Paragraph(
            f"{sum(counts.values())} letters · {len(cons)} different consonants · {len(vows)} different vowels",
            CELL)],
    ]
    t = Table(rows, colWidths=[1.0 * inch, W - 1.0 * inch])
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, GRID),
        ("BACKGROUND", (0, 0), (0, -1), ZEBRA),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def starter(i, n, final_spin):
    if final_spin and i == n:
        return "Final Spin: host spins, Red starts"
    return {1: "Red", 2: "Yellow", 3: "Blue"}.get(i, "Next player clockwise")


def main():
    spec_path, out = sys.argv[1], sys.argv[2]
    if os.path.exists(out):
        sys.exit(f"{out} already exists; not overwriting")
    spec = json.load(open(spec_path))
    pack = spec["pack"]
    title = spec.get("title", f"Wheel Game Pack {pack}")
    made = spec.get("made", date.today().strftime("%b %-d, %Y"))
    final_spin = spec.get("final_spin", True)
    puzzles = spec["puzzles"]
    n = len(puzzles)

    story = [
        Paragraph(f"{escape(title)}: Host Sheet", TITLE),
        Paragraph(f"Game Pack {pack} · {n} puzzles + bonus · homebrew Wheel engine (WHEEL-FINAL-MAC) · "
                  f"Made {escape(made)}", SUB),
        Spacer(1, 10),
        Paragraph("Run of show", H2),
    ]
    head = [Paragraph(h, CELLB) for h in ("Round", "File", "Category", "Answer", "Starts")]
    rows = [head]
    for i, p in enumerate(puzzles, 1):
        label = f"Round {i}" + (" (Final Spin)" if final_spin and i == n else "")
        rows.append([Paragraph(label, CELL), Paragraph(f"puzzle{i}.txt", CELL),
                     Paragraph(escape(p["category"].upper()), CELL),
                     Paragraph(f"<b>{escape(' '.join(lines_of(p['answer'])))}</b>", CELL),
                     Paragraph(starter(i, n, final_spin), CELL)])
    b = spec["bonus"]
    rows.append([Paragraph("Bonus", CELL), Paragraph("puzzleBonus.txt", CELL),
                 Paragraph(escape(b["category"].upper()), CELL),
                 Paragraph(f"<b>{escape(' '.join(lines_of(b['answer'])))}</b>", CELL),
                 Paragraph("Game winner", CELL)])
    t = Table(rows, colWidths=[1.05 * inch, 1.05 * inch, 1.45 * inch, 2.75 * inch, 1.2 * inch],
              repeatRows=1)
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, GRID),
        ("BACKGROUND", (0, 0), (-1, 0), ZEBRA),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story += [t, Paragraph("Quick rules (from the engine's Rules PDF)", H2)]
    for line in [
        "Spin, then call a consonant (Y counts as one): bank the spin value for each copy. A letter that's "
        "missing or already called loses the turn.",
        "Vowels cost $250 whether or not they're in the puzzle; a missing vowel loses the turn.",
        "Solve to bank the round. A wrong solve loses the turn. Players are told when only vowels or only "
        "consonants remain.",
        "5 seconds to choose spin, vowel, or solve, and 5 seconds to call a consonant after spinning.",
        "Final Spin: the host spins once. Every consonant is worth the spin plus $1,000, vowels are free, "
        "players take turns calling one letter (Red first), and a hit gives 3 seconds to solve.",
        "Bonus: R S T L N E are revealed; the player calls 3 more consonants and 1 vowel (a 4th consonant "
        "with the Wild Card), then has 10 seconds to solve.",
    ]:
        story.append(Paragraph(escape(line), BULLET, bulletText="•"))
    story.append(Paragraph("Loading the pack", H2))
    for i, line in enumerate([
        f"Copy the Game{pack} folder into WHEEL-FINAL-MAC › Games (inside Game Show Engines › Wheel of Fortune).",
        f"Open the game screen and the control panel. Type {pack} in Game Pack, enter player names, click Set Info.",
        "Title Screen › Front Game. Click the plus sign to load the next puzzle, then Load Board.",
        "For the Final Spin, click Final Spin, spin, add $1,000 to the value, and enter that as the spin value.",
        "Bonus Round › Load Board › RSTLNE › select 3 + 1 (+ Wild Card) › 3 + 1 + W › 10 Seconds Talk It Out.",
    ], 1):
        story.append(Paragraph(escape(line), BULLET, bulletText=f"{i}."))

    def block(label, p, show_rstlne=False):
        lines = lines_of(p["answer"])
        parts = [
            Paragraph(escape(label.upper()), EYEBROW),
            Paragraph(f"Category: {escape(p['category'].upper())}", BODY),
            Paragraph(escape(" ".join(lines)), ANSWER),
            Board(lines),
            Spacer(1, 6),
            letter_table(lines),
        ]
        if show_rstlne:
            letters = set(ch for ch in "".join(lines) if ch.isalpha())
            shown = sorted(letters & set("RSTLNE"))
            hidden = sorted(letters - set("RSTLNE"))
            parts += [Spacer(1, 8), Paragraph("After R S T L N E", EYEBROW), Board(lines, show=set("RSTLNE")),
                      Spacer(1, 4),
                      Paragraph(f"Showing: {' '.join(shown) or 'nothing'}. Still hidden: {' '.join(hidden)}.", SMALL)]
        if p.get("note"):
            parts += [Spacer(1, 4), Paragraph(escape(p["note"]), SMALL)]
        parts.append(Spacer(1, 16))
        return KeepTogether(parts)

    story += [PageBreak(), Paragraph("Puzzles", H2)]
    for i, p in enumerate(puzzles, 1):
        label = f"Round {i} · puzzle{i}.txt" + (" · Final Spin" if final_spin and i == n else "")
        story.append(block(label, p))
    story.append(block("Bonus Round · puzzleBonus.txt", b, show_rstlne=True))

    def footer(c, doc):
        c.saveState()
        c.setFont("Helvetica", 8)
        c.setFillColor(MUTED)
        c.drawString(0.5 * inch, 0.4 * inch, f"{title} · Host sheet · answers inside, keep off camera")
        c.drawRightString(8.0 * inch, 0.4 * inch, f"Page {doc.page}")
        c.restoreState()

    doc = SimpleDocTemplate(out, pagesize=letter, leftMargin=0.5 * inch, rightMargin=0.5 * inch,
                            topMargin=0.55 * inch, bottomMargin=0.65 * inch, title=f"{title} Host Sheet",
                            author="Clyde for Aubrey Semple")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
