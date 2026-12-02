#!/usr/bin/env python3
"""Build game files for Aubrey's homebrew Scrabble engine (SCRABBLE-FINAL-MAC / PC).

Writes exactly what Scrabble-Builder.swf's "Compile Code" produces (read from the builder's own
ActionScript and checked against builder-made packs): one "&key=value&" field per line, lines joined
by LF, no trailing newline.

Crossword word file (Games/Game<pack>A|B/word1..word5.txt):
    &word=WORD&
    &tiles=<word minus the building letter><3 stoppers, always last>&   (empty for the Speedword)
    &start_row=<A-O>&
    &start_column=<1-15>&
    &buildon=<1-15>&          H word: column of the crossing letter; V word: row number of it
    &letter_STAR=<letter>&    word 1 only: the letter on the center star (H8)
    &direct=<H|V>&
    &startpoint=<1-15>&       H word: start column; V word: start row number
    &speedword=S&             word 5 only (the Speedword, no tiles)

Sprint word file (Games/Sprint<pack>/word1..4.txt, Bonus Sprint word6.txt and word7.txt):
    &horz1=L& ... &horz9=L&   letters left to right, "?" for unused boxes
    &reveal1=L& ... &reveal9=L&
    &letcount=N&
    &soundcount=N&

Engine limits: 15x15 board, 12 tile slots (so a crossword word is at most 10 letters), Sprint words
at most 9 letters. Stoppers are 3 different letters, none of them in the word (builder rule).

Layout: word 1 runs across row H through the star (H8). Each later word crosses the word before it
at a shared letter, perpendicular, touching nothing else (like the engine's sample packs). The
crossing letter is the "building letter" the host announces. Override with "star_index" (word 1)
or "cross_at" ([index in previous word, index in this word], 0-based) in the spec.

Usage:
    python3 build_scrabble_pack.py spec.json OUTPUT_DIR            # write files
    python3 build_scrabble_pack.py spec.json --check               # validate + preview only
spec.json:
    {"pack": 10,
     "matches": {
       "A": {"words": [{"word": "LANTERN", "clue": "...", "stoppers": "QBO"}, ... 4 words],
             "speedword": {"word": "ORBIT", "clue": "..."}},
       "B": {...}},
     "sprint": {"words": [{"word": "...", "clue": "..."}, ... 4], "bonus": [{...}, {...}]}}
"stoppers" is optional (picked automatically if missing). Writes OUTPUT_DIR/Game<pack>A,
Game<pack>B, Sprint<pack>, refuses to overwrite, and prints a board preview with bonus squares.
"""
import json
import os
import random
import sys

ROWS = "ABCDEFGHIJKLMNO"
SIZE = 15
STAR = (8, 8)
MAX_TILES = 12
MAX_SPRINT = 9

# Premium squares (standard 15x15 layout; the engine colors them pink or blue).
_TW = [(1, 1), (1, 8), (1, 15), (8, 1), (8, 15), (15, 1), (15, 8), (15, 15)]
_DW = [(i, i) for i in (2, 3, 4, 5, 11, 12, 13, 14)] + [(i, 16 - i) for i in (2, 3, 4, 5, 11, 12, 13, 14)]
_TL = [(2, 6), (2, 10), (6, 2), (6, 6), (6, 10), (6, 14), (10, 2), (10, 6), (10, 10), (10, 14), (14, 6), (14, 10)]
_DL = [(1, 4), (1, 12), (3, 7), (3, 9), (4, 1), (4, 8), (4, 15), (7, 3), (7, 7), (7, 9), (7, 13), (8, 4),
       (8, 12), (9, 3), (9, 7), (9, 9), (9, 13), (12, 1), (12, 8), (12, 15), (13, 7), (13, 9), (15, 4), (15, 12)]
PINK = set(_TW) | set(_DW)   # $1,000 bonus in the engine
BLUE = set(_TL) | set(_DL)   # $500 bonus in the engine

# Tempting stopper letters, most common first.
STOPPER_POOL = "EAIOTNSRLHDUCMPGBFYWKV"


def cells(word, row, col, direct):
    return [(row + (i if direct == "V" else 0), col + (i if direct == "H" else 0)) for i in range(len(word))]


def bonus_of(cell):
    if cell == STAR:
        return None
    return "pink" if cell in PINK else "blue" if cell in BLUE else None


def fits(grid, word, row, col, direct, cross_cell):
    cs = cells(word, row, col, direct)
    if not all(1 <= r <= SIZE and 1 <= c <= SIZE for r, c in cs):
        return False
    dr, dc = (1, 0) if direct == "V" else (0, 1)
    # nothing touching either end
    if (cs[0][0] - dr, cs[0][1] - dc) in grid or (cs[-1][0] + dr, cs[-1][1] + dc) in grid:
        return False
    for (r, c), ch in zip(cs, word):
        if (r, c) == cross_cell:
            if grid.get((r, c)) != ch:
                return False
            continue
        if (r, c) in grid:
            return False
        # side neighbours must be empty, so no stray two-letter words form
        for sr, sc in ((dc, dr), (-dc, -dr)):
            if (r + sr, c + sc) in grid:
                return False
    return True


def place_chain(words, overrides):
    """Return placements: dicts with row, col, direct, cross (index in this word), cross_cell."""
    w0 = words[0]
    si = overrides[0].get("star_index")
    options = [si] if si is not None else sorted(range(len(w0)), key=lambda i: (abs(i - (len(w0) - 1) / 2), -i))
    options = [i for i in options if 1 <= 8 - i and 8 - i + len(w0) - 1 <= SIZE]
    if not options:
        raise ValueError(f"{w0}: can't run through the star")
    failed = []
    for i in options:
        result = _place_from(words, overrides, i, failed)
        if result:
            return result
    n = max(failed) if failed else 1
    raise ValueError(f"word {n + 1} {words[n]}: no clean way to cross {words[n - 1]} "
                     f"(after trying every layout). Swap the order or pick another word.")


def _place_from(words, overrides, i, failed):
    grid, out = {}, []
    w0 = words[0]
    col = 8 - i
    p = dict(row=8, col=col, direct="H", cross=i, cross_cell=STAR)
    for cell, ch in zip(cells(w0, 8, col, "H"), w0):
        grid[cell] = ch
    out.append(p)

    def candidates(n):
        prev_w, prev = words[n - 1], out[-1]
        w = words[n]
        direct = "V" if prev["direct"] == "H" else "H"
        prev_cells = cells(prev_w, prev["row"], prev["col"], prev["direct"])
        forced = overrides[n].get("cross_at")
        cands = []
        for j, pc in enumerate(prev_cells):
            if pc == prev["cross_cell"]:
                continue
            for k, ch in enumerate(w):
                if ch != prev_w[j] or (forced and [j, k] != list(forced)):
                    continue
                row = pc[0] - (k if direct == "V" else 0)
                col = pc[1] - (k if direct == "H" else 0)
                if not fits(grid, w, row, col, direct, pc):
                    continue
                cs = cells(w, row, col, direct)
                centre = sum(abs(r - 8) + abs(c - 8) for r, c in cs) / len(cs)
                # prefer crossing away from the previous crossing, near the middle of this word,
                # and staying near the centre of the board
                score = (-abs(j - prev["cross"]) * 0.6 + abs(k - (len(w) - 1) / 2) + centre * 0.5)
                cands.append((score, k, row, col, direct, pc))
        return sorted(cands)

    def solve(n):
        if n == len(words):
            return True
        cands = candidates(n)
        if not cands:
            failed.append(n)
        for _, k, row, col, direct, pc in cands:
            new = [c for c in cells(words[n], row, col, direct) if c != pc]
            for cell, ch in zip(cells(words[n], row, col, direct), words[n]):
                grid[cell] = ch
            out.append(dict(row=row, col=col, direct=direct, cross=k, cross_cell=pc))
            if solve(n + 1):
                return True
            out.pop()
            for c in new:
                del grid[c]
        return False

    return (out, grid) if solve(1) else None


def pick_stoppers(word, given, seed):
    if given:
        s = given.upper()
        if len(s) != 3 or len(set(s)) != 3 or not s.isalpha():
            raise ValueError(f"{word}: stoppers must be 3 different letters, got {given!r}")
        if set(s) & set(word):
            raise ValueError(f"{word}: stopper(s) {sorted(set(s) & set(word))} are in the word (builder rule)")
        return s
    pool = [ch for ch in STOPPER_POOL if ch not in word]
    rng = random.Random(seed)
    vowels = [ch for ch in pool[:12] if ch in "AEIOU"]
    pick = [rng.choice(vowels)] if vowels else []
    rest = [ch for ch in pool[:14] if ch not in pick]
    pick += rng.sample(rest, 3 - len(pick))
    return "".join(pick)


def check_word(w, maxlen, what):
    w = w.upper().strip()
    if not w.isalpha() or not w.isascii():
        raise ValueError(f"{what} {w!r}: letters A-Z only, no spaces or punctuation")
    if not 3 <= len(w) <= maxlen:
        raise ValueError(f"{what} {w}: must be 3-{maxlen} letters")
    return w


def crossword_files(match, label, pack):
    items = list(match["words"]) + [match["speedword"]]
    if len(items) != 5:
        raise ValueError(f"match {label}: needs 4 words plus a speedword")
    words = [check_word(it["word"], MAX_TILES - 2, f"match {label} word") for it in items]
    if len(set(words)) != 5:
        raise ValueError(f"match {label}: a word repeats")
    places, grid = place_chain(words, items)
    files, info = [], []
    for n, (w, it, p) in enumerate(zip(words, items, places), 1):
        speed = n == 5
        build_letter = w[p["cross"]]
        stoppers = "" if speed else pick_stoppers(w, it.get("stoppers"), f"{pack}{label}{n}{w}")
        rest = w[:p["cross"]] + w[p["cross"] + 1:]
        tiles = "" if speed else rest + stoppers
        if len(tiles) > MAX_TILES:
            raise ValueError(f"{w}: {len(tiles)} tiles, the engine holds {MAX_TILES}")
        r, c = p["cross_cell"]
        buildon = c if p["direct"] == "H" else r
        startpoint = p["col"] if p["direct"] == "H" else p["row"]
        fields = [("word", w), ("tiles", tiles), ("start_row", ROWS[p["row"] - 1]),
                  ("start_column", p["col"]), ("buildon", buildon)]
        if n == 1:
            fields.append(("letter_STAR", build_letter))
        fields += [("direct", p["direct"]), ("startpoint", startpoint)]
        if speed:
            fields.append(("speedword", "S"))
        text = "\n".join(f"&{k}={v}&" for k, v in fields)
        files.append((f"word{n}.txt", text))
        cs = cells(w, p["row"], p["col"], p["direct"])
        bonuses = [(w[i], bonus_of(cs[i]), f"{ROWS[cs[i][0] - 1]}{cs[i][1]}" + (", building letter" if i == p["cross"] else ""))
                   for i in range(len(w)) if bonus_of(cs[i])]
        info.append(dict(n=n, word=w, clue=it.get("clue", ""), note=it.get("note", ""), speed=speed,
                         build_letter=build_letter, build_pos=p["cross"] + 1, length=len(w),
                         direct="Across" if p["direct"] == "H" else "Down",
                         start=f"{ROWS[p['row'] - 1]}{p['col']}", stoppers=stoppers, tiles=tiles,
                         bonuses=bonuses, cells=cs))
    return files, info, grid


def sprint_files(sprint):
    items = list(sprint["words"])
    bonus = list(sprint.get("bonus", []))
    if len(items) != 4 or len(bonus) != 2:
        raise ValueError("sprint: needs 4 words plus 2 Bonus Sprint words")
    files, info = [], []
    for n, it in zip((1, 2, 3, 4, 6, 7), items + bonus):
        w = check_word(it["word"], MAX_SPRINT, "sprint word")
        boxes = list(w) + ["?"] * (MAX_SPRINT - len(w))
        fields = [(f"horz{i}", b) for i, b in enumerate(boxes, 1)]
        fields += [(f"reveal{i}", b) for i, b in enumerate(boxes, 1)]
        fields += [("letcount", len(w)), ("soundcount", len(w))]
        files.append((f"word{n}.txt", "\n".join(f"&{k}={v}&" for k, v in fields)))
        info.append(dict(n=n, word=w, clue=it.get("clue", ""), note=it.get("note", ""), length=len(w),
                         bonus=n >= 6))
    return files, info


def board_text(grid, info):
    lines = ["    " + "".join(f"{c:>3}" for c in range(1, SIZE + 1))]
    for r in range(1, SIZE + 1):
        row = []
        for c in range(1, SIZE + 1):
            ch = grid.get((r, c))
            if ch:
                b = bonus_of((r, c))
                row.append(f" {ch}{'*' if b == 'pink' else '+' if b == 'blue' else ' '}")
            else:
                row.append("  ." if (r, c) != STAR else "  *")
        lines.append(f"  {ROWS[r - 1]} " + "".join(row))
    lines.append("  (letter* = on a pink $1,000 square, letter+ = on a blue $500 square)")
    return "\n".join(lines)


def build(spec):
    pack = spec["pack"]
    out = {}
    for label in ("A", "B"):
        files, info, grid = crossword_files(spec["matches"][label], label, pack)
        out[f"Game{pack}{label}"] = (files, info, grid)
    files, info = sprint_files(spec["sprint"])
    out[f"Sprint{pack}"] = (files, info, None)
    return out


def preview(built):
    for folder, (files, info, grid) in built.items():
        print(f"===== {folder}")
        if grid is not None:
            for i in info:
                tag = "SPEEDWORD" if i["speed"] else f"stoppers {i['stoppers']}"
                bon = ", ".join(f"{l} {b} ({cell})" for l, b, cell in i["bonuses"]) or "none"
                print(f"  {i['n']}. {i['word']:<10} {i['direct']:<6} from {i['start']:<4} builds on "
                      f"{i['build_letter']} (letter {i['build_pos']} of {i['length']})  {tag}  bonus: {bon}")
            print(board_text(grid, info))
        else:
            for i in info:
                print(f"  word{i['n']}: {i['word']} ({i['length']}){'  BONUS SPRINT' if i['bonus'] else ''}")
        print()


def main():
    spec = json.load(open(sys.argv[1]))
    built = build(spec)
    preview(built)
    if len(sys.argv) > 2 and sys.argv[2] == "--check":
        return
    outdir = sys.argv[2]
    for folder in built:
        if os.path.exists(os.path.join(outdir, folder)):
            sys.exit(f"{os.path.join(outdir, folder)} already exists; not overwriting")
    for folder, (files, _, _) in built.items():
        os.makedirs(os.path.join(outdir, folder))
        for name, text in files:
            with open(os.path.join(outdir, folder, name), "w", newline="") as f:
                f.write(text)
    print(f"Wrote {', '.join(built)} to {outdir}")


if __name__ == "__main__":
    main()
