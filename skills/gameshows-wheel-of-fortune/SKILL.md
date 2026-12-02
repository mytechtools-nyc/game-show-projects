---
name: gameshows-wheel-of-fortune
description: Aubrey's Wheel of Fortune game show project. By default, makes game packs (puzzle files) for Aubrey's homebrew Wheel engine in its WoF-Builder format. Can also build an original spin-and-solve web game that plays by Wheel of Fortune's researched rules, or its pieces (playable host-mode wheel and puzzle board, puzzle sets by category, toss-up / Fortune Frenzy sets, Bonus Round puzzles, host script, rules handout, tournament bracket). Use when Aubrey types /gameshows-wheel-of-fortune or asks to make, play, program, or write puzzles for a Wheel of Fortune game, even if they just say "Wheel", "spin the wheel", or "buy a vowel".
argument-hint: "[what to build, e.g. full game, puzzles, host script] [topic or audience]"
---

# gameshows-wheel-of-fortune

Aubrey's game show project for **Wheel of Fortune**. Everything about how the show works is in
`references/show-bible.md`. Read it first, every time.

## Originality rule (read before building)
Build games and content in this genre with these mechanics, never a copy of the show itself:
- **Use** the mechanics: spin a wheel, call consonants for cash, buy vowels, solve, Bankrupt and
  Lose a Turn, toss-ups, a Speed-Up, a Bonus Round with given letters.
- **Don't use** the show's name, logo, wheel artwork, puzzle-board look, theme music, sound effects,
  host or co-host names, or trademarked segment names (for example, "Fortune Frenzy") on anything
  built. Give the game its own name (ask Aubrey, or offer a few, e.g. "Spin & Solve") and its own
  look: its own colors, wheel design, and board style. Use generic segment names ("Speed Round,"
  "Bonus Round," "Lightning Toss-Ups").
- Puzzles are always original writing.
This rule is stricter than the general "<Show>-style" title in the gameshows build guide. Follow
this one for this show.

## Default: game files for Aubrey's homebrew engine
Aubrey owns a homebrew Wheel engine made by game show hobbyists, with a puzzle builder app. When Aubrey asks
for a Wheel game, the default is **puzzle files in that builder's format**, not a new web game.
Read `references/engine-builder.md` (paths, the exact file format, the board, and the build script)
before writing any files. The originality rule below applies to anything Clyde builds from scratch;
the puzzle files hold only original puzzles and categories.

## Intake (ask before building)
Ask what Aubrey wants this time. Use AskUserQuestion when the choices are clear:
1. **What to build:** a game pack for the homebrew engine (default), a playable host-mode web game
   (wheel + board + scoreboard), a puzzle set, a toss-up / speed-round set, Bonus Round puzzles, a
   host script, a rules handout or scoring sheet, or a tournament bracket. For a game pack, ask the
   length with these options: **4 puzzles + bonus** (Aubrey asked for this option on 2026-11-09),
   5 + bonus, 8 + bonus, or several packs. Also ask where to save (new Desktop folder, or straight
   into the engine's `Games` folder).
2. **Audience and topic:** e.g., students in a class, YouTube viewers, family game night; any
   subject or theme (debate terms, a book, NYC, sports)
3. **Players and length:** how many players (3 is standard), which rounds, and house rules:
   - opener: 30-second lightning toss-ups (Season 44 style) or two classic toss-ups
   - number of main rounds (4 standard) and whether to include the Triple Toss-Up
   - special wedges on or off: Wild Card, Mystery (flip for big cash or Bankrupt), Express, Prize
   - Speed-Up on or off; Bonus Round on or off
   - money or points; real show values or classroom-sized values
   - single game or a tournament (Aubrey has run a Wheel Tournament of Champions on the channel)

## Build
- Follow the show's sequence of play and scoring exactly as written in the show bible, plus any
  house rules Aubrey gives. When they differ, Aubrey's house rules win.
- Content is challenging yet accessible. Puzzles follow the bible's content style: real phrases,
  names, and things that fit the category; layouts that fit the 12/14/14/12 board without splitting
  a word; Bonus Round puzzles short enough that R S T L N E plus four letters still leave work to do.
  Fact-check any proper name, title, place, or quote in a puzzle and keep a source for each.
- For a playable game, follow `~/.claude/skills/gameshows/references/build-guide.md` (host mode,
  data block, localStorage, report) together with the originality rule above. Show-specific needs:
  - a wheel that spins with an animation and lands on a random wedge, using that round's values
    (top value $2,500 / $3,500 / $3,500 / $5,000), 2 Bankrupt, 1 Lose a Turn, plus any special
    wedges Aubrey turned on, and a manual "set wedge" override for live hosting
  - the puzzle board (4 rows, 12/14/14/12), a category line, and a used-letters panel
  - letter controls: call a consonant (value × count), buy a vowel ($250, blocked when none remain
    or the player can't afford it), solve (correct banks the round, wrong passes control)
  - round banks vs. game totals, control passing clockwise, the $1,000 round minimum
  - Speed-Up mode (spin value + $1,000 per consonant, free vowels, a 3-second solve timer)
  - Bonus Round (R S T L N E auto-revealed, 3 consonants + 1 vowel, +1 consonant with a Wild Card,
    10-second timer, a hidden prize revealed at the end)
- Save any new house rules Aubrey states to the "Aubrey's house rules" section of the show bible.

## Deliver
1. The game or content: for a game pack, the `Game<pack>` folder plus "Answer Key and How to Load.txt"
   in a Desktop folder (e.g. `~/Desktop/Wheel Puzzle Pack 2/`); otherwise a published private
   artifact, or the file format Aubrey asks for.
2. **The PDF host sheet, always** (Aubrey said yes to this on 2026-11-09; their other show commands
   have one too). Make it from the same spec with `scripts/make_host_sheet.py`. It needs reportlab:
   if `python3 -c "import reportlab"` fails, set up a scratchpad venv
   (`python3 -m venv <scratchpad>/venv && <scratchpad>/venv/bin/pip install -q reportlab pypdfium2`), then
   `<venv>/bin/python scripts/make_host_sheet.py spec.json "<pack folder>/Wheel Pack <N> Host Sheet.pdf"`.
   It holds the run of show, the engine's quick rules, loading steps, and each puzzle's board, letter
   counts, and notes (the bonus also shows the board after R S T L N E). Render the pages once to check
   them, then save it next to the `Game<pack>` folder and add its path to `~/.claude/clyde-kit/reports.txt`.
3. Save the spec as `packs/pack<N>.json` in this skill so the pack can be rebuilt later.
4. The project report (Aubrey's rule: every project gets one). See the build guide.
5. A short chat recap in Clyde's voice with the folder, the host sheet, and the report link.
