# Aubrey's homebrew Scrabble engine and its builder

Aubrey owns a homebrew Scrabble engine made by game show hobbyists (the same makers as their Wheel engine).
It recreates the 1984–1990 NBC format: two Crossword matches, a Sprint after each, then the Bonus
Sprint. **When Aubrey wants a Scrabble game, the default output is a game pack for this engine.**
Learned 2026-11-16 by reading the engine's two PDFs and the builder's own ActionScript, and checked by
rebuilding the vendor's sample pack (Game 0) field for field with `scripts/build_scrabble_pack.py`.

## Where things are
- Engine (Mac): `~/Desktop/Game Show Engines/Scrabble/SCRABBLE-FINAL-MAC/`
  - `Scrabble-Game-1920.swf` (game screen), `Scrabble-CPanel.swf` (control panel),
    `Scrabble-Builder.swf` (word builder), `slate.txt` (episode / VTR / airdate slate)
  - `SCRABBLE Rules.pdf`, `SCRABBLE - CPanel Operation Guide.pdf`
  - `Games/` (packs live here)
- PC version: `…/Scrabble/SCRABBLE-FINAL/` (.exe files). Flash Player: `…/Scrabble/MAC-ENGINE/flashplayer_32_sa.dmg`.
  Open each SWF from Flash Player's File › Open (game screen and control panel both).

## How the engine finds a pack
The number typed in "Game" on the Control Panel's Game Info screen is the pack number N.
- `Games/Game<N>A/word1.txt … word5.txt`: Match 1 Crossword (word 5 is the Speedword)
- `Games/Game<N>B/word1.txt … word5.txt`: Match 2 Crossword
- `Games/Sprint<N>/word1.txt … word4.txt`: the Sprint (both matches' winners play the same 4 words)
- `Games/Sprint<N>/word6.txt`, `word7.txt`: the Bonus Sprint (the panel's counter starts at 5, so
  its + loads 6 and 7; there is no word5 in a Sprint folder)

Packs already in `Games/` (Nov 2026): 0 (vendor sample), 5, 6, 7 (A only, no Sprint7), 8, 9 (A only,
no Sprint9). Pick a new number that isn't taken (1–4 or 10+).

## File format (what the builder's "Compile Code" writes)
One `&key=value&` field per line, lines joined by **LF**, **no trailing newline**. (The 2017 vendor
samples are on one line with no line breaks; the engine reads both. Write the builder layout.)

Crossword word:
```
&word=PICTURE&
&tiles=<word minus the building letter, in order><3 stoppers>&
&start_row=<A–O>&
&start_column=<1–15>&
&buildon=<1–15>&
&letter_STAR=<letter>&        ← word 1 only
&direct=<H|V>&
&startpoint=<1–15>&
&speedword=S&                 ← word 5 only (and its tiles field is empty)
```
- **buildon:** for an across (H) word, the column of the letter it builds on; for a down (V) word,
  the row number of that letter. Word 1 always builds on the star, H8, so its buildon is 8.
- **startpoint:** H word: its start column. V word: its start row as a number (A=1 … O=15).
- **tiles:** every letter of the word except one copy of the building letter (the one at the
  crossing), in word order, then the 3 Stoppers **last**. The game shuffles them. 12 tile slots, so
  a word can be at most 10 letters. Stoppers are 3 different letters, **none of them in the word**
  (the builder's rule; the panel shows the last 3 tiles in red).
- Word 2 must cross word 1 (so its buildon is 8, row H). In the vendor samples, every word crosses
  the word before it; the build script does the same and checks that no word touches another
  except at its crossing.

Sprint word:
```
&horz1=S& … &horz9=?&          letters left to right, "?" for unused boxes (max 9 letters)
&reveal1=S& … &reveal9=?&      same as horz
&letcount=<length>&
&soundcount=<length>&
```

## Board and money (engine)
15×15 board, rows A–O top to bottom, columns 1–15 left to right; the star is H8 (gray, no bonus).
Premium squares follow the standard 15×15 pattern: the engine colors the word-premium spots
**pink ($1,000)** and the letter-premium spots **blue ($500)**. A word solved right after a letter is
revealed on a bonus square earns that bonus, including when the building letter sits on one.
The panel has a "BONUS $100" button for the show's $100-bill count-off and "BONUS SQUARE" for the last bill.

## Make a pack
`python3 ~/.claude/skills/gameshows-scrabble/scripts/build_scrabble_pack.py spec.json OUT_DIR`
(`--check` in place of OUT_DIR validates and previews without writing.)
- spec: `{"pack": 10, "matches": {"A": {"words": [4 × {"word", "clue", "note"?, "stoppers"?}],
  "speedword": {"word", "clue"}}, "B": {…}}, "sprint": {"words": [4 × {"word", "clue"}],
  "bonus": [2 × {"word", "clue"}]}}`
- Layout overrides: `"star_index"` (word 1: which letter sits on the star, 0-based) and
  `"cross_at": [index in previous word, index in this word]`. Without them, the script searches for a
  clean layout and prints the board with bonus squares marked.
- Writes `Game<N>A`, `Game<N>B`, `Sprint<N>` into OUT_DIR and refuses to overwrite.
- Then the host sheet: `<venv>/bin/python scripts/make_host_sheet.py spec.json "<folder>/Scrabble Pack <N> Host Sheet.pdf"`.
  The engine's files hold **no clues**, so the host sheet is where the clues live.

## Aubrey's older packs (5–9), for reference
They load in the engine but don't follow every builder rule: the tile sets include the building
letter, some stoppers repeat a letter in the word (e.g. Game5A OAKLAND with stopper L), and some
words don't cross the word they build on. Game7A word 5 has tiles and no Speedword flag. New packs
follow the builder rules above. Don't edit the old packs unless Aubrey asks.
