---
name: gameshows-scrabble
description: Aubrey's Scrabble game show project (the 1984–1990 NBC crossword-and-Sprint format). By default, makes game packs for Aubrey's homebrew Scrabble engine in its builder format (two Crossword matches with Stoppers and a Speedword, the Sprint, and the Bonus Sprint), with a PDF host sheet holding every clue. Can also write Crossword or Sprint word sets with clues, a host script, a rules handout, a tournament bracket, or build an original word-crossing web game from the researched rules. Use when Aubrey types /gameshows-scrabble or asks to make, play, program, or write words or clues for a Scrabble game show, even if they just say "Scrabble", "Stoppers", "Speedword", or "the Sprint".
argument-hint: "[what to build, e.g. game pack, word set, host script] [topic or audience]"
---

# gameshows-scrabble

Aubrey's game show project for **Scrabble**, the TV game show (NBC 1984–1990 and 1993, hosted by
Chuck Woolery). Everything about how the show works is in `references/show-bible.md`. Read it first,
every time. The engine's file format is in `references/engine.md`.

## Originality rule (read before building)
Build games and content in this genre with these mechanics, never a copy of the show or the board game:
- **Use** the mechanics: clued words built crossword-style on a 15×15 board, a building letter,
  drawing two tiles and playing one, three Stoppers, pink and blue bonus squares, a Speedword
  tiebreaker, a timed Sprint with a two-letter choice, a 10-second Bonus Sprint.
- **Don't use** the SCRABBLE name or logo, the board game's tile artwork or letter-value tiles,
  the show's theme music, sound effects, host names, or other versions' branded round names
  (for example "Scrabble Flash" or "Scrabble Lightning") on anything Clyde builds from scratch. Give an
  original game its own name (ask Aubrey, or offer a few, e.g. "Crossfire Words") and its own look.
- Clues are always original writing.
Packs for Aubrey's own homebrew engine hold only words and original clues, so they're fine as they are.

## Default: a game pack for Aubrey's homebrew engine
Aubrey owns a homebrew Scrabble engine made by game show hobbyists. When Aubrey asks for a Scrabble game,
the default is **a game pack in that engine's builder format**, not a new web game. Read
`references/engine.md` (paths, the exact file format, pack numbers already used, the build
script) before writing any files.

## Intake (ask before building)
If Aubrey asks for games without more detail, build a **full pack** right away (two Crossword boards, the
Sprint, the Bonus Sprint) with general show-style words, load it into the engine's `Games` folder under a
new pack number, and make the host sheet. That's what Aubrey asked for on 2026-11-16 (pack 10). Otherwise,
ask what Aubrey wants this time. Use AskUserQuestion when the choices are clear:
1. **What to build:** a game pack for the homebrew engine (default: 2 Crossword matches of 4 words + a
   Speedword each, 4 Sprint words, 2 Bonus Sprint words), several packs, a Crossword word set, a
   Sprint word set, a host script, a rules handout or scoring sheet, a tournament bracket, or an
   original host-mode web game. For a pack, also ask where to save (a new Desktop folder to review
   first, or straight into the engine's `Games` folder) and which pack number, if Aubrey has one in mind.
2. **Audience and topic:** e.g., students in a class, YouTube viewers, family game night; any
   subject or theme (debate terms, NYC, sports, a book), or general words like the show's
3. **Players and length:** 4 players (two Crossword matches) is standard; house rules such as
   - classic show money (bonus squares $500 / $1,000) or classroom points
   - Speedword on (standard) or off
   - one match or two; a single game or a tournament

## Build
- Follow the show's sequence of play and scoring exactly as written in the show bible, plus any
  house rules Aubrey gives. When they differ, Aubrey's house rules win. For an engine pack, the
  engine's own rules (in `references/engine.md` and the bible) are what will actually run.
- **Words:** real, common words a contestant could get (challenging yet accessible): no
  abbreviations, hyphens, or two-word answers. Crossword words 5–10 letters (the engine holds 12
  tiles); Sprint: four words, each longer than the last, 5–9 letters (the show usually opened with 5; the
  engine's sample uses 6-7-8-9). Bonus Sprint: one 6-letter and one 7-letter word, as on the show.
  Proper names were allowed on the show; fact-check any you use. Every letter A–Z only.
- **Clues:** follow "Clues: make them clever" below. Every clue has to clear that bar before the pack is built.
- **Stoppers:** 3 different letters, none in the word. Tempting ones (common letters) make the
  game; the build script picks them if the spec leaves them out.
- Make the pack: write `packs/pack<N>.json` (the spec), give every clue the clue check below, run
  `python3 scripts/build_scrabble_pack.py packs/pack<N>.json --check`, look at the boards (bonus
  squares, crossings), adjust word order or `cross_at` if a layout looks off, then build to the
  chosen folder. Pick a pack number not already in the engine's `Games` folder.
- For a playable web game, follow `~/.claude/skills/gameshows/references/build-guide.md` (host
  mode, data block, localStorage, report) together with the originality rule above. Show-specific
  needs: the 15×15 board with bonus squares, a tile draw of two with Stoppers flagged for the host,
  control and racks passing on a Stopper or wrong guess, first-to-3 scoring with bonus money, a
  Speedword mode, a Sprint clock (counting up, then down from the time to beat) with a two-letter
  choice and 10-second penalties, and a 10-second Bonus Sprint.
- Save any new house rules Aubrey states to the "Aubrey's house rules" section of the show bible.

## Clues: make them clever
Aubrey, 2026-11-16, on Pack 10: "some of them are way too obvious and simple that a child could have
figured it out. do better." The show's clues made adults scratch their heads (the bible's clue families and
36 real pairs show how). Match that level, every time.
- **The child test.** If a 10-year-old would say the answer from the clue alone, before any tile is drawn,
  rewrite it. Aim for a clue most adults can't get cold, that clicks once 2–4 letters are up, and that gets a
  groan or a laugh when the answer lands.
- **Point the surface somewhere else.** Read literally, the clue describes something from a different world
  (a person, a date, a crime, a party, an argument). A double meaning, a homophone, or an idiom taken
  literally turns it into the mundane answer. "A man who needs glasses" (BARTENDER), never "He serves drinks."
- **Never define the word or name its category** ("a desert plant", "a giant reptile", "a sailor", "the
  tallest animal"). That's a dictionary entry, not a clue.
- **No stock jokes.** If the clue is a famous riddle or punchline ("outstanding in his field", "its days are
  numbered", "has its ups and downs", "blows its top"), the room already knows it. Find a fresh angle.
- **Let ambiguity work.** A rival word of the same length is a red herring, and that's good: the building
  letter and the drawn tiles settle it. Never add a giveaway phrase to rule a rival out ("…then hands you a
  mirror", "Kept in a box…"). Change the misdirect only if a rival would still fit with most letters showing.
- **Sprint and Bonus Sprint:** shorter (2–7 words) and quicker to click, but still sideways, never a
  definition ("They're grand." → TETONS). The letters and the clock do the rest. The Bonus Sprint (two words
  in 10 seconds) can be a notch more direct than the Sprint.
- **Choose words that can take a misdirect.** Words with a second meaning or an idiom attached (ANCHOR,
  BARBER, MATCHES, CALENDAR) clue better than one-meaning picture-book words (GIRAFFE, CACTUS, DINOSAUR).
- **Write three, keep the best.** Draft three clues per word and rate each: 1 = a child gets it cold,
  3 = needs a few letters, 5 = unfair even with half the letters. Keep a 3–4 for Crossword words and
  Speedwords, a 3 for the Sprint, and a 2–3 for the Bonus Sprint. Start each word's "note" with its level and
  the trick ("Level 3. 'Cuts you off' reads as a rude driver.").
- **Read the full list back cold** before building, as a contestant would hear it. Rewrite anything that
  gives itself away.
- Still true: one present-tense sentence opening with "It…", "They…", "This person…"; classroom-clean unless
  Aubrey asks otherwise (keep the misdirection when the innuendo comes down); never the show's real clues;
  never a clue from an earlier pack (check `packs/*.json`); fact-check any name, place, title, or fact and keep
  a source in the note.

Pack 10's clues set the floor. Don't write at this level again:

| Word | Too easy (Pack 10) | The level to hit |
|---|---|---|
| BARBER | This person takes a little off the top, then hands you a mirror. | This person cuts you off, and you still leave a tip. |
| SCARECROW | This guy is outstanding in his field. | This guy is stuffed, but he never ate a thing. |
| ELEVATOR | It has its ups and downs. | People push its buttons all day, and it never loses its cool. |
| ANCHOR | It keeps a boat from getting carried away. | It does its best work after it's been dropped. |
| DEBATERS | These people argue for fun and try to win over the judges. | They get points for talking back. |
| VOLCANO (Sprint) | A mountain that blows its top. | It lets off steam. |

## Deliver
1. The game or content: for a pack, the `Game<N>A`, `Game<N>B`, and `Sprint<N>` folders plus
   "Answer Key and How to Load.txt" in a Desktop folder (e.g. `~/Desktop/Scrabble Pack 10/`), unless
   Aubrey chose the engine's `Games` folder; otherwise a published private artifact, or the file
   format Aubrey asks for.
2. **The PDF host sheet, always** (the engine's files hold no clues; Aubrey's other show commands
   have one too). Make it from the same spec with `scripts/make_host_sheet.py`. It needs reportlab:
   if `python3 -c "import reportlab"` fails, set up a scratchpad venv
   (`python3 -m venv <scratchpad>/venv && <scratchpad>/venv/bin/pip install -q reportlab pypdfium2`), then
   `<venv>/bin/python scripts/make_host_sheet.py packs/pack<N>.json "<pack folder>/Scrabble Pack <N> Host Sheet.pdf"`.
   Render the pages once to check them, then add its path to `~/.claude/clyde-kit/reports.txt`.
3. Keep the spec as `packs/pack<N>.json` in this skill so the pack can be rebuilt later.
4. The project report (Aubrey's rule: every project gets one). See the build guide.
5. A short chat recap in Clyde's voice with the folder, the host sheet, and the report link.
