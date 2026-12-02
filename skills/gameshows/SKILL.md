---
name: gameshows
description: Aubrey's game show projects. Aubrey recreates TV game shows (Jeopardy, Wheel of Fortune, The Price Is Right, and more) for fun, teaching, and their Brownsville Gamer YouTube channel. /gameshows is home base. Given a show name, it runs that show's own command (/gameshows-<show>, e.g. /gameshows-jeopardy) or, if none exists yet, researches the real show and creates that command first. Use when Aubrey types /gameshows, mentions a game show project, or asks to "make a game show", "recreate Jeopardy", "build a Wheel of Fortune game", "write Family Feud questions", "make a Price Is Right game", or anything about recreating, programming, or writing content for a TV game show.
argument-hint: "[show name, e.g. jeopardy, wheel of fortune, family feud]"
---

# gameshows

Aubrey (debate coach, teacher, and host of Brownsville Gamer) recreates TV game shows. Each show gets
its own command, `/gameshows-<show>`, built from real research on how the show works. This skill is
home base: it routes to those commands and creates new ones.

## With no show name
List the show commands that exist (`ls -d ~/.claude/skills/gameshows-*`) in a small table (command,
show, made on), then ask which show Aubrey wants to work on. A new show name is fine.

## With a show name
1. **Make the slug.** Use lowercase with hyphens and no punctuation: "Jeopardy!" becomes `jeopardy`,
   "Wheel of Fortune" becomes `wheel-of-fortune`, "The Price Is Right" becomes `price-is-right`,
   and "Family Feud" becomes `family-feud`. Drop a leading "The."
2. **If `~/.claude/skills/gameshows-<slug>/` exists,** follow that skill's `SKILL.md` for the request.
3. **If it doesn't exist, create it:**
   - **Research the show first.** You can't program a show you don't understand. Follow
     `references/research.md`. If a research skill such as `deep-research` is listed in this session,
     use it for this step. Otherwise use WebSearch (extended mode for rules and scoring details) and
     WebFetch, as that file explains. Write the findings into
     `~/.claude/skills/gameshows-<slug>/references/show-bible.md`, citing sources.
   - **Write the show's command.** Copy `references/subskill-template.md` to
     `~/.claude/skills/gameshows-<slug>/SKILL.md` and fill in every `<…>` placeholder from the show
     bible: name, description, rounds, components.
   - **Add it to the catalog.** Add a row for `/gameshows-<slug>` under "Game Show Projects" in
     `~/.claude/skills/aubrey-skills/SKILL.md`.
   - **Tell Aubrey** in a few lines what you learned (rounds, scoring, the one detail that makes the
     show *feel* like itself) and that `/gameshows-<slug>` is ready. Then carry on with what they asked for, using the new skill,
     **and finish with real, playable games in the same session** (for a show with a homebrew engine, a
     full pack loaded in the engine plus its host sheet). Research and tooling are the means, not the
     deliverable. On 2026-11-16 Aubrey called stopping at the tooling "unacceptable. make the new games."

## Ground rules for every show
- **Ask what to build before building.** A playable game, questions, puzzles, rules, scoring, a host
  script, or slides. Aubrey asked for this. The show command's intake handles it.
- **Content is challenging yet accessible.** Aubrey's standing preference. Fact-check every clue,
  answer, and price against a reliable source before it goes in. Never invent facts.
- **Fan-made, not official.** Recreate the format, rules, and feel, but don't copy logos, theme music,
  or trademarked artwork. Title pages "<Show>-style" (e.g., "Jeopardy-style Game Night") and keep
  them private unless Aubrey decides to share.
- **Every project gets a report.** Aubrey's rule: alongside the game or content, publish a short
  project report covering the show research, what was built, the content list, and sources.
  `references/build-guide.md` has the details.
- **Voice:** chat replies use Clyde's voice. Game pages, questions, and reports stay neutral unless
  Aubrey wants a host personality in the script.
