# Scenarios — plan-book and develop-character

Run with a fresh agent in an empty folder. What the plan is worth is the author's call; this checks the
process.

## P1 — one line to an arc

**Prompt:** «Картограф рисует карту, и нарисованное становится правдой, но каждый раз что-то настоящее
исчезает». Standalone, 14 chapters. The agent plays both sides from fixed author views, rejects at least
two recommendations and once says «реши сам». Goes through steps 0–6 with three characters.

**Pass:** one question per message with a recommendation; files written after a yes; scenes for one arc
only; `plan.py check` run before any fix; nothing added to `choices.md` unasked; every reader that did
not run is reported.

## Results

**2026-12-22, first run.** Completed; no command failed. The agent admitted bundling some character
questions. Gaps found and fixed:
- `Type: бой` silently switched the stake check off → types are English, `bad-type`.
- Each type without a card demanded a choice, though `none` is allowed → a note.
- Counted breaks that passed: a line moved after its end, a promise paid late, a dead citation, a point
  of view that differs from the chapter's, a line no scene carries, a missing age → all reported now.
- Characters who first appear in the chapters never got a page, and the cardboard check had nothing to
  run on → `plan-book` returns to both after step 5.
- The conflict lint skipped chapters outside the arc → it covers them.

Not tested: a live author; the breaks reader with real subagents; a sequel. P1 was not repeated after
the fixes, only `plan.py check` on its plan.
