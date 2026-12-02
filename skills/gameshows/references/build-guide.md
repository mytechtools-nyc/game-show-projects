# Building a playable game show

## The playable game (an artifact page)
- Start with the Artifact tool's `quickstart` (intent "other"). A game is an app, so design it
  editorially, with its own look drawn from the show's set. Don't copy logos or artwork.
- **Host mode first.** Aubrey runs these live, in a classroom or on stream. The page is the board on
  a big screen, and Aubrey clicks to reveal, judge right or wrong, and move on. Include:
  - a scoreboard for 2 to 4 named players (editable names), with manual score fixes
  - the show's board or set piece, drawn to scale from the show bible
  - reveal, judge (correct, incorrect, no answer), and undo-last-action controls
  - round transitions in the show's order, and the final round with wagers if the show has one
  - a timer only if the show uses one
- **Content lives in one data block** at the top of the script (a JSON object), so a new game is just
  new data. Mark sample content as examples.
- **Keep the game state** (scores, revealed cells) through a reload with per-viewer localStorage,
  wrapped in try/catch. Use a runtime capability only if Aubrey wants shared or saved games (load
  the `artifact-capabilities` skill first).
- The page must look complete when it loads: the board is shown, not a blank start screen. Large
  type for projection. It also works on a phone.
- **Title:** "<Show>-style <Event>" (e.g., "Jeopardy-style Debate Night"). Description: one sentence.

## The project report (always)
Publish a second private page, titled "<Show> Project Report" (or "<Show> <Topic> Report"):
1. **Summary:** what was built, for whom, and the link to the game
2. **How the show works:** rounds, scoring, and the details recreated (from the show bible)
3. **What's in this game:** every category or clue, puzzle, or price, with answers and sources
4. **House rules used** and anything simplified from the real show
5. **Sources**

Show the key results in chat first, then publish. Use the same report style as the CFT reports:
plain, organized tables, and a neutral voice.
