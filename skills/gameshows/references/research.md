# Researching a game show

Goal: know the show well enough to program it. That means the exact sequence of play, how points or
money move, what the board looks like, and the small rituals that make it feel like the real thing.

## Where to look
1. **Official sources:** the show's website, its rules or contestant pages, and network press material.
2. **Reference pages:** the show's Wikipedia article (format, rounds, scoring, rule changes by era) and
   fan wikis (J! Archive for Jeopardy clue style, the Price Is Right wiki for pricing games, and so on).
   Treat fan wikis as good but unofficial, and cross-check numbers.
3. **Aubrey's own take:** the Brownsville Gamer channel has game show playlists (Game Show Marathon,
   Jeopardy (Switch), Wheel of Fortune (Switch), History of the Price Is Right). Check
   `https://www.youtube.com/channel/UCqqP3H61IyE8yFi-y4PenOw/playlists` for the show. Episode titles
   and descriptions show how Aubrey runs it: number of players, house rules, era.
4. **Which era:** formats change over time (dollar values, round structure, tiebreakers). Note which
   era each fact comes from. Default to the current format unless Aubrey asks for a classic era.

Use WebSearch in extended mode for rules, scoring, and era details, and WebFetch to read the pages.
Keep a list of every URL you rely on.

## Show bible: write it to `gameshows-<slug>/references/show-bible.md`

```
# <Show> show bible
Researched <date>. Era modeled: <current / classic years>.

## The show in one paragraph
## Players and roles          (contestants, host, announcer, judges; how many)
## Sequence of play           (numbered: every round in order, with timing if it matters)
## Scoring and money          (exact values per round, doubling rules, wagers, penalties, bonuses)
## The board / set pieces     (grid sizes, wheel wedges, puzzle board, pricing games: what must be drawn)
## Content style              (how clues, puzzles, or questions are written; categories; difficulty curve)
## Rituals and feel           (catchphrases, phrasing rules like "answer in the form of a question", sound cues)
## Tiebreakers and edge cases
## Aubrey's house rules       (from their channel episodes or what they tell you; else "none yet")
## Buildable components       (playable game, question bank, puzzle set, host script, slides, scoring sheet)
## Sources                    (URLs)
```

Keep it factual and specific. Someone with only this file should be able to build the game.
