#!/usr/bin/env python3
"""Make the PDF host sheet for a Scrabble-engine game pack (same spec JSON as build_scrabble_pack.py).

Usage (needs reportlab; see SKILL.md for the scratchpad venv):
    <venv>/bin/python make_host_sheet.py spec.json OUT.pdf

Optional spec fields:
    "title": "Scrabble Pack 10"     (default: "Scrabble Game Pack <pack>")
    "made": "Nov 16, 2026"          (default: today)
    each word may have "note": "..." (fact-check or host notes)

The engine's word files hold no clues, so this sheet is where the host reads them from.
Page 1: run of show, quick rules (from the engine's Rules PDF), loading steps.
Then one page per Crossword match: the board with every word filled in and the bonus squares
colored, and a table of each word (clue, answer, building letter, stoppers, bonus squares).
Last: the Sprint and Bonus Sprint words with clues. Refuses to overwrite OUT.pdf.
"""
import json
import os
import sys
from datetime import date
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_scrabble_pack import BLUE, PINK, ROWS, SIZE, STAR, build  # noqa: E402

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
SQUARE = colors.HexColor("#E6E9EE")
PINKC = colors.HexColor("#F2B8C6")
BLUEC = colors.HexColor("#A9CBEA")
STARC = colors.HexColor("#B7BCC5")
TILE = colors.HexColor("#FFF6DC")
TILE_EDGE = colors.HexColor("#C9A75A")
BUILD = colors.HexColor("#1F2A44")

ss = getSampleStyleSheet()
TITLE = ParagraphStyle("t", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=22, leading=26,
                       textColor=NAVY, alignment=0, spaceAfter=2)
SUB = ParagraphStyle("s", parent=ss["Normal"], fontSize=9.5, leading=13, textColor=MUTED)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=13, leading=16,
                    textColor=NAVY, spaceBefore=10, spaceAfter=5)
BODY = ParagraphStyle("b", parent=ss["Normal"], fontSize=9.5, leading=13)
CELL = ParagraphStyle("c", parent=BODY, fontSize=8.8, leading=11)
CELLB = ParagraphStyle("cb", parent=CELL, fontName="Helvetica-Bold")
BULLET = ParagraphStyle("bl", parent=BODY, leftIndent=12, bulletIndent=2, spaceAfter=2)
SMALL = ParagraphStyle("sm", parent=BODY, fontSize=8.5, leading=11, textColor=MUTED)
W = 7.5 * inch


def table(rows, widths, head=True):
    t = Table(rows, colWidths=widths, repeatRows=1 if head else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.5, GRID), ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5)]
    if head:
        style.append(("BACKGROUND", (0, 0), (-1, 0), ZEBRA))
    t.setStyle(TableStyle(style))
    return t


class Board(Flowable):
    """15x15 board: pink $1,000 and blue $500 squares, gray star, every word filled in.
    Building letters are drawn as dark tiles (they show from the start)."""

    def __init__(self, grid, builds, cell=0.235 * inch):
        super().__init__()
        self.grid, self.builds, self.cell = grid, builds, cell
        self.lab = 0.18 * inch
        self.width = self.lab + SIZE * cell
        self.height = self.lab + SIZE * cell

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c, s = self.canv, self.cell
        c.setFont("Helvetica", 6.5)
        c.setFillColor(MUTED)
        for i in range(SIZE):
            c.drawCentredString(self.lab + i * s + s / 2, self.height - self.lab + 3, str(i + 1))
            c.drawCentredString(self.lab / 2, self.height - self.lab - (i + 1) * s + s * 0.32, ROWS[i])
        for r in range(1, SIZE + 1):
            for col in range(1, SIZE + 1):
                x = self.lab + (col - 1) * s
                y = self.height - self.lab - r * s
                ch = self.grid.get((r, col))
                fill = STARC if (r, col) == STAR else PINKC if (r, col) in PINK else BLUEC if (r, col) in BLUE else SQUARE
                c.setFillColor(fill)
                c.setStrokeColor(colors.white)
                c.rect(x, y, s, s, stroke=1, fill=1)
                if ch:
                    built = (r, col) in self.builds
                    c.setFillColor(BUILD if built else TILE)
                    c.setStrokeColor(TILE_EDGE)
                    c.roundRect(x + 1.2, y + 1.2, s - 2.4, s - 2.4, 1.5, stroke=0 if built else 1, fill=1)
                    if fill in (PINKC, BLUEC):
                        c.setFillColor(fill)
                        c.rect(x + s - 5, y + s - 5, 3.6, 3.6, stroke=0, fill=1)
                    c.setFillColor(colors.white if built else NAVY)
                    c.setFont("Helvetica-Bold", s * 0.58)
                    c.drawCentredString(x + s / 2, y + s * 0.27, ch)


def main():
    spec_path, out = sys.argv[1], sys.argv[2]
    if os.path.exists(out):
        sys.exit(f"{out} already exists; not overwriting")
    spec = json.load(open(spec_path))
    pack = spec["pack"]
    title = spec.get("title", f"Scrabble Game Pack {pack}")
    made = spec.get("made", date.today().strftime("%b %-d, %Y"))
    built = build(spec)
    _, sprint, _ = built[f"Sprint{pack}"]
    main_sprint = [w for w in sprint if not w["bonus"]]
    bonus_sprint = [w for w in sprint if w["bonus"]]

    story = [
        Paragraph(f"{escape(title)}: Host Sheet", TITLE),
        Paragraph(f"Game Pack {pack} · 2 Crossword matches + Sprints + Bonus Sprint · homebrew Scrabble engine "
                  f"(SCRABBLE-FINAL-MAC) · Made {escape(made)}", SUB),
        Spacer(1, 10),
        Paragraph("Run of show", H2),
    ]
    a = built[f"Game{pack}A"][1]
    b = built[f"Game{pack}B"][1]
    rows = [[Paragraph(h, CELLB) for h in ("Segment", "Files", "Words", "How it plays")]]
    rows += [
        [Paragraph("Match 1 · Crossword", CELL), Paragraph(f"Game{pack}A", CELL),
         Paragraph(", ".join(w["word"] for w in a[:4]) + f"; Speedword {a[4]['word']}", CELL),
         Paragraph("Coin toss for control. First to 3 words.", CELL)],
        [Paragraph("Match 1 · Sprint", CELL), Paragraph(f"Sprint{pack} word1–4", CELL),
         Paragraph(", ".join(w["word"] for w in main_sprint), CELL),
         Paragraph("Match 1 winner. Clock counts up: sets the time.", CELL)],
        [Paragraph("Match 2 · Crossword", CELL), Paragraph(f"Game{pack}B", CELL),
         Paragraph(", ".join(w["word"] for w in b[:4]) + f"; Speedword {b[4]['word']}", CELL),
         Paragraph("Two new players (kept out of earshot of Match 1's Sprint).", CELL)],
        [Paragraph("Match 2 · Sprint", CELL), Paragraph(f"Sprint{pack} word1–4", CELL),
         Paragraph("Same four words", CELL),
         Paragraph("Match 2 winner. Clock counts down from the time to beat.", CELL)],
        [Paragraph("Bonus Sprint", CELL), Paragraph(f"Sprint{pack} word6–7", CELL),
         Paragraph(", ".join(w["word"] for w in bonus_sprint), CELL),
         Paragraph("Sprint winner. Both words in under 10 seconds.", CELL)],
    ]
    story.append(table(rows, [1.45 * inch, 1.25 * inch, 2.6 * inch, 2.2 * inch]))

    story.append(Paragraph("Quick rules (from the engine's Rules PDF)", H2))
    for line in [
        "Crossword: for each word, say the building letter, the number of letters, then the clue. A player "
        "with an empty rack may guess (buzz in, answer right away) or take two tiles and play at least one.",
        "Every missing letter is among the tiles, plus 3 Stoppers. A Stopper or a wrong guess passes control, "
        "and unused tiles pass to the other player's rack. After two good placements a player may draw again "
        "or guess. With one letter left unrevealed, no more tiles are played.",
        "A solved word scores a point; first to 3 wins the match. Solving right after a letter lands on a "
        "bonus square (the building letter counts) pays $500 on blue, $1,000 on pink. The star pays nothing.",
        "Speedword: if all 3 Stoppers come out, or the match reaches word 5, letters fill in one at a time in "
        "random order until one is left. Buzz to guess; a wrong guess locks that player out of that word. "
        "Nobody solves: count 5 after the next-to-last letter, no point, play on.",
        "After each word, the trailing player starts; if tied, the player who didn't score the last word.",
        "Sprint: say the length, then the clue. Two letters appear; the player picks one and it drops into "
        "place (no Stoppers). Buzz to stop the clock and guess. Wrong: 10-second penalty (added in Sprint 1, "
        "taken off in Sprint 2) and play continues. Once all but one letter shows, 5 seconds to buzz or the "
        "penalty applies. Fastest total time wins; 0:00.0 in Sprint 2 means the Sprint 1 player wins.",
        "Bonus Sprint: the same, with two words and 10 seconds total.",
    ]:
        story.append(Paragraph(escape(line), BULLET, bulletText="•"))

    story.append(Paragraph("Loading the pack", H2))
    for i, line in enumerate([
        f"Copy the Game{pack}A, Game{pack}B, and Sprint{pack} folders into SCRABBLE-FINAL-MAC › Games.",
        "Open Scrabble-Game-1920.swf and Scrabble-CPanel.swf in Flash Player (File › Open). Put the game "
        "window on the second screen and press Ctrl-F (Cmd-F on Mac) for full screen.",
        f"Game Info: type the four names, type {pack} in Game, click Set Info, then Show Open (or Front Game).",
        "Crossword: Start Round › Load Word › Outline Word (Stoppers turn red on the panel) › In Control. "
        "Click a tile number when a player draws it; type the letter (Caps Lock on) to place it.",
        "Word 5 is the Speedword: no tiles. Click SPEEDWORD and type its letters out of order, stopping with one left.",
        "Sprint: green + loads each word › Start Clock › click the letter chosen › Stop Clock › reveal or :10 "
        "Penalty › Reset Board before the next word. Match 2 Sprint: Show Clock shows the time to beat.",
        "Bonus Sprint: the counter starts at 5, so the + loads words 6 and 7; the clock is set to 10.0.",
    ], 1):
        story.append(Paragraph(escape(line), BULLET, bulletText=f"{i}."))

    for label, key in (("Match 1", "A"), ("Match 2", "B")):
        files, info, grid = built[f"Game{pack}{key}"]
        builds = {i["cells"][i["build_pos"] - 1] for i in info}
        story += [PageBreak(), Paragraph(f"{label} Crossword · Game{pack}{key}", H2),
                  Paragraph("Host view: every word filled in. Dark tiles are building letters (showing when "
                            "each word starts). Pink squares pay $1,000, blue $500, the gray star nothing.",
                            SMALL), Spacer(1, 6), Board(grid, builds), Spacer(1, 10)]
        rows = [[Paragraph(h, CELLB) for h in ("#", "Read this", "Answer", "Stoppers", "Bonus squares")]]
        for i in info:
            read = (f"{'<b>Speedword.</b> ' if i['speed'] else ''}{i['length']} letters, building on "
                    f"<b>{i['build_letter']}</b>. {escape(i['clue'])}")
            if i["note"]:
                read += f"<br/><font color='#5B6475' size='7.5'>{escape(i['note'])}</font>"
            bon = "<br/>".join(f"{l} · {b} {'$1,000' if b == 'pink' else '$500'} ({cell})" for l, b, cell in i["bonuses"]) or "none"
            rows.append([Paragraph(str(i["n"]), CELL), Paragraph(read, CELL),
                         Paragraph(f"<b>{i['word']}</b><br/><font size='7.5' color='#5B6475'>{i['direct']} "
                                   f"from {i['start']}</font>", CELL),
                         Paragraph(" ".join(i["stoppers"]) or "none (no tiles)", CELL),
                         Paragraph(bon, CELL)])
        story.append(table(rows, [0.3 * inch, 3.35 * inch, 1.35 * inch, 0.85 * inch, 1.65 * inch]))

    story += [PageBreak(), Paragraph(f"Sprint · Sprint{pack}", H2),
              Paragraph("Both Sprint players get these same four words, in this order. Say the length, then "
                        "the clue; the player may repeat the clue back before the clock starts.", SMALL),
              Spacer(1, 6)]
    def sprint_rows(words):
        rows = [[Paragraph(h, CELLB) for h in ("File", "Read this", "Answer")]]
        for w in words:
            read = f"{w['length']} letters. {escape(w['clue'])}"
            if w["note"]:
                read += f"<br/><font color='#5B6475' size='7.5'>{escape(w['note'])}</font>"
            rows.append([Paragraph(f"word{w['n']}", CELL), Paragraph(read, CELL),
                         Paragraph(f"<b>{w['word']}</b>", CELL)])
        return table(rows, [0.75 * inch, 5.15 * inch, 1.6 * inch])
    story += [sprint_rows(main_sprint), Paragraph("Bonus Sprint (10 seconds, both words)", H2),
              sprint_rows(bonus_sprint)]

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
