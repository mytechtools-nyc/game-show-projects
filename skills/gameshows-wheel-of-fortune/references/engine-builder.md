# Aubrey's homebrew Wheel engine and its puzzle builder

Aubrey uses a homebrew Wheel engine made by game show hobbyists. On 2026-11-09 Aubrey asked for game
files made in that engine's builder format: "make the game files based on the builder tool on my
desktop … use the Mac version and learn the builder application to make the files from the builder
app." **When Aubrey wants a Wheel game, this is the default output:** puzzle files for this engine.

## Where things are
- Engine (Mac): `~/Desktop/Game Show Engines/Wheel of Fortune/Wheel of Fortune Game/WHEEL-FINAL-MAC/`
  - `WOF-Game-Infinite.swf` (game screen), `WOF-CPanel-Infinite.swf` (control panel),
    `WoF-Builder.swf` (puzzle builder), `slate.txt` (episode / VTR / airdate slate)
  - `WHEEL OF FORTUNE - CPanel Operation Guide.pdf`, `WHEEL OF FORTUNE Rules.pdf`
  - `Games/Game0` (sample pack: 5 puzzles + bonus), `Games/GameX` (Aubrey's test pack)
- PC version: `…/WHEEL-FINAL/`. Flash Player installers: `…/Game Engines/000 Flash Engines/`.
- The SWFs run in the standalone Flash Player (`flashplayer_32_sa.dmg`).

## How the engine finds puzzles
- Path: `Games/Game<pack>/puzzle<N>.txt` for the front game and `Games/Game<pack>/puzzleBonus.txt`.
- The pack number is typed into "Game Pack" on the Control Panel's Game Info screen.
- The "Infinite" version loads puzzles one at a time with the PLUS button, so a pack can hold any
  number of puzzles (puzzle1 … puzzleN). One bonus puzzle per pack.

## File format (exactly what the builder's "Compile Code" writes)
Read from the builder's own ActionScript and checked byte-for-byte against a builder-made file:
```
&category=<CATEGORY>&
<blank>
&lit1=<code>&
… one line per tile …
&lit52=<code>&
<blank>
&l1=<char>&
…
&l52=<char>&
```
- Lines end in CRLF (like the sample packs). No trailing newline after `&l52=…&`.
- **Category** is URL-encoded for `%`, `&`, `+`, `=` (e.g. `BEFORE %26 AFTER`). Other characters,
  including `?` and `'`, stay as typed.
- **lit codes** (the builder's click cycle): `x` empty/green, `1` letter, `2` &, `3` -, `4` ',
  `5` ., `6` ?. **No commas, colons, exclamation points, or numbers**: rewrite puzzles around them.
- **l values:** the letter for a `1` tile, otherwise `0` (punctuation shows from its lit code).
- Older sample files (2010) put everything on one line and add the category and "ANSWER" at the
  bottom; the engine reads both. New files use the builder layout above.

## Board
52 tiles: rows of 12 / 14 / 14 / 12. On a 14-column grid, rows 1 and 4 use columns 2–13.
`row1: l1–l12 · row2: l13–l26 · row3: l27–l40 · row4: l41–l52`.
Layout used by the sample packs: lines left-aligned as a block, block centered
(start column = floor((14 − widest line) / 2) + 1). 1 line → row 2; 2 lines → rows 2–3;
3 lines → rows 1–3; 4 lines → all rows. Never split a word across rows.

## Make a pack
`python3 ~/.claude/skills/gameshows-wheel-of-fortune/scripts/build_wof_pack.py spec.json OUT_DIR`
- spec: `{"pack": 1, "puzzles": [{"category": "PHRASE", "answer": "THE BALL IS / IN YOUR COURT"}],
  "bonus": {"category": "THING", "answer": "JIGSAW / PUZZLE"}}` (" / " sets line breaks)
- It validates characters and fit, writes `OUT_DIR/Game<pack>/`, refuses to overwrite, and prints an
  ASCII preview of each board. Tested: identical output to the builder for the sample puzzles.
- Ask where to save. On 2026-11-09 Aubrey chose a **new Desktop folder** (review first, then copy
  `Game<pack>` into `WHEEL-FINAL-MAC/Games` themselves). Pick a pack number not already in `Games/`.
- Put an "Answer Key and How to Load.txt" next to the `Game<pack>` folder.

## The engine's own rules (Rules PDF)
- 3 players. Red starts Round 1, Yellow Round 2, Blue Round 3.
- Consonants include Y. Vowels cost $250 whether or not they're in the puzzle.
- Players are told when only vowels or only consonants remain.
- 5 seconds to choose spin / vowel / solve, and 5 seconds to call a consonant after spinning.
- Final Spin: the host spins; consonants = spin + $1,000; vowels free; players take turns calling
  letters (Red first); 3 seconds to solve after a hit.
- Bonus: RSTLNE, 3 consonants + 1 vowel (+1 consonant with the Wild Card), 10 seconds.
- Wedges in this engine: Bankrupt, Lose a Turn, Free Play, Wild Card, Mystery (one hides Bankrupt,
  one $10,000), $1,000 Express, Million Dollar. The Infinite version has one wheel layout.
