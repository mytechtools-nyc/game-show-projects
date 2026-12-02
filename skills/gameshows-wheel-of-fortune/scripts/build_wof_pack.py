#!/usr/bin/env python3
"""Build puzzle files for Aubrey's homebrew Wheel engine ("Infinite" Mac/PC version).

Writes exactly what WoF-Builder.swf's "Compile Code" produces, one file per puzzle:
    &category=<CATEGORY, with % & + = URL-encoded>&
    <blank line>
    &lit1=<code>&  ... &lit52=<code>&
    <blank line>
    &l1=<char or 0>& ... &l52=<char or 0>&
Lines end in CRLF, like the sample packs.

Tile codes (the builder's click cycle): x = green/empty, 1 = letter, 2 = &, 3 = -, 4 = ', 5 = ., 6 = ?
For a letter tile, lN is the letter. For empty and punctuation tiles, lN is 0
(punctuation is shown by its lit code, matching the sample files).

Board: 52 tiles in rows of 12/14/14/12. On a 14-column grid, rows 1 and 4 use columns 2-13.
    row 1: l1-l12  (col c -> l = c - 1)
    row 2: l13-l26 (col c -> l = 12 + c)
    row 3: l27-l40 (col c -> l = 26 + c)
    row 4: l41-l52 (col c -> l = 40 + c - 1)
Layout rules (from the sample packs): lines are left-aligned as a block, and the block is centered:
start column = floor((14 - widest line) / 2) + 1, nudged so rows 1 and 4 stay inside columns 2-13.
1 line -> row 2; 2 lines -> rows 2-3; 3 lines -> rows 1-3; 4 lines -> rows 1-4.

Usage:
    python3 build_wof_pack.py spec.json OUTPUT_DIR
spec.json:
    {"pack": 1,
     "puzzles": [{"category": "PHRASE", "answer": "THE BALL IS / IN YOUR COURT"}, ...],
     "bonus": {"category": "THING", "answer": "JIGSAW / PUZZLE"}}
Use " / " to choose the line breaks. Without it, the script picks balanced breaks itself.
Creates OUTPUT_DIR/Game<pack>/puzzle1.txt ... puzzleN.txt and puzzleBonus.txt, and prints a preview.
It refuses to overwrite an existing Game<pack> folder.
"""
import json
import os
import sys
from itertools import combinations

PUNCT = {"&": "2", "-": "3", "'": "4", ".": "5", "?": "6"}
ALLOWED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ ") | set(PUNCT)
ROW_COLS = {1: range(2, 14), 2: range(1, 15), 3: range(1, 15), 4: range(2, 14)}
ROWS_FOR = {1: [2], 2: [2, 3], 3: [1, 2, 3], 4: [1, 2, 3, 4]}


def tile_index(row, col):
    return {1: col - 1, 2: 12 + col, 3: 26 + col, 4: 40 + col - 1}[row]


def encode_category(cat):
    # Same order as the builder: % first, then & + =
    return cat.replace("%", "%25").replace("&", "%26").replace("+", "%2B").replace("=", "%3D")


def auto_lines(words):
    best = None
    for k in range(1, 5):
        for cuts in combinations(range(1, len(words)), k - 1):
            bounds = [0, *cuts, len(words)]
            lines = [" ".join(words[a:b]) for a, b in zip(bounds, bounds[1:])]
            try:
                place(lines)
            except ValueError:
                continue
            score = (k if max(map(len, lines)) <= 12 else k + 2, max(map(len, lines)) - min(map(len, lines)))
            if best is None or score < best[0]:
                best = (score, lines)
    if best is None:
        raise ValueError("puzzle does not fit the board")
    return best[1]


def place(lines):
    if not 1 <= len(lines) <= 4:
        raise ValueError("a puzzle needs 1 to 4 lines")
    rows = ROWS_FOR[len(lines)]
    width = max(len(l) for l in lines)
    start = (14 - width) // 2 + 1
    # nudge so every line fits its row
    for s in sorted(range(1, 15), key=lambda c: (abs(c - start), c)):
        if all(s in ROW_COLS[r] and s + len(l) - 1 in ROW_COLS[r] for r, l in zip(rows, lines)):
            return rows, s
    raise ValueError(f"lines {lines} don't fit rows {rows}")


def build(category, answer):
    answer = " ".join(answer.upper().split())
    category = category.upper().strip()
    bad = set(answer.replace("/", "")) - ALLOWED
    if bad:
        raise ValueError(f"{answer!r}: unsupported characters {sorted(bad)} (the builder only has & - ' . ?)")
    if "/" in answer:
        lines = [l.strip() for l in answer.split("/")]
    else:
        lines = auto_lines(answer.split(" "))
    for l in lines:
        if "  " in l or not l:
            raise ValueError(f"bad line {l!r}")
    rows, start = place(lines)
    lit = ["x"] * 53
    let = ["0"] * 53
    for r, line in zip(rows, lines):
        for i, ch in enumerate(line):
            idx = tile_index(r, start + i)
            if ch == " ":
                continue
            if ch in PUNCT:
                lit[idx] = PUNCT[ch]
            else:
                lit[idx] = "1"
                let[idx] = ch
    text = f"&category={encode_category(category)}&\n\n"
    text += "\n".join(f"&lit{i}={lit[i]}&" for i in range(1, 53)) + "\n\n"
    text += "\n".join(f"&l{i}={let[i]}&" for i in range(1, 53))
    preview = render(lit, let)
    return text.replace("\n", "\r\n"), lines, preview


def render(lit, let):
    rev = {v: k for k, v in PUNCT.items()}
    out = []
    for r in (1, 2, 3, 4):
        cells = []
        for c in range(1, 15):
            if c not in ROW_COLS[r]:
                cells.append(" ")
                continue
            i = tile_index(r, c)
            cells.append("." if lit[i] == "x" else (let[i] if lit[i] == "1" else rev[lit[i]]))
        out.append("".join(cells))
    return "\n".join(out)


def main():
    spec = json.load(open(sys.argv[1]))
    outdir = os.path.join(sys.argv[2], f"Game{spec['pack']}")
    if os.path.exists(outdir):
        sys.exit(f"{outdir} already exists; not overwriting")
    items = [(f"puzzle{i}.txt", p) for i, p in enumerate(spec["puzzles"], 1)]
    items.append(("puzzleBonus.txt", spec["bonus"]))
    built = []
    for name, p in items:
        built.append((name, p["category"], *build(p["category"], p["answer"])))
    os.makedirs(outdir)
    for name, cat, text, lines, preview in built:
        with open(os.path.join(outdir, name), "w", newline="") as f:
            f.write(text)
        print(f"== {name}  [{cat}]  {' / '.join(lines)}")
        print(preview)
        print()
    print(f"Wrote {len(built)} files to {outdir}")


if __name__ == "__main__":
    main()
