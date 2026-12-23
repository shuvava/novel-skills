---
name: write-chapter
description: >
  Use when ONLY when the author wants chapter prose written or revised: "write chapter 3", "draft the
  next chapter", "write the scene where…", "revise chapter 3", «напиши главу», «напиши следующую
  главу», «напиши сцену, где…», «правки главы 3», «перепиши этот кусок». Do NOT use to plan chapters or
  scenes — that's plan-book. Do NOT use to check a finished chapter and record its facts — that's
  reconcile. Do NOT use to clean up clumsy phrasing only — that's naturalize.
---

# Write Chapter

## Mode
Mixed. The conversation with the author is inline; card scenes and readers are fresh subagents that see
only their own file. One chapter per session (CONVENTIONS §14).

## Inputs required
- `python3 "<scripts>/draft.py" brief --chapter <N> [--book <B>]`: the chapter's rows, scenes, cards and
  lessons in full, people, earlier facts and spent moves. **This is the context. Do not load the bible,
  the outline or earlier chapters besides it**; look up a missing fact with a subagent.
- `<library>/lessons/*.md` that no scene names, if they hold general drafting rules (CONVENTIONS §7).
- [sheet.md](references/sheet.md) — before step 2. [craft.md](references/craft.md) — before step 3.

## Skip-if-loaded
Both references, once per session. The brief is stale after any change to the plan or the bible.

## Persistent state
- `books/<B>/plan/beats/ch<NN>.md` — the chapter sheet
- `books/<B>/drafts/ch<NN>-<slug>.md` — the draft; `drafts/snapshots/ch<NN>-v0.md` — Claude's version, once
- `bible/style.md` — only through the voice trial

`<scripts>` is `${CLAUDE_PLUGIN_ROOT}/scripts`; quote it in commands. If that folder has no `draft.py`,
resolve it as in CONVENTIONS §8. CONVENTIONS is [CONVENTIONS.md](../../CONVENTIONS.md). Run every command
from the series root. Reader files go to a temporary folder `$D`, deleted once their answers are used.

---

## 0. Voice trial — once per series

When `bible/style.md` does not exist, the book has no voice yet. Agree on it before chapter 1:

1. Read the narrator's page and `intent.md`. Propose **two** voices that differ in kind, not degree (who
   he is laughing at, what he notices, how long he breathes), one line each.
2. Two fresh subagents write the same 300–400 words, the opening of chapter 1, one voice each.
3. Show both, unlabelled. Ask which is closer and what is wrong in it. Rewrite until the author says yes.
4. Write `bible/style.md` in the format in `craft.md`, with the approved page as its sample. Show it.

## 1. Brief
Run it. **`BLOCKED` lines stop the chapter**: a missing page → `develop-character`; missing scenes, a bad
card → `plan-book`. Then read it as a critic, before any prose:
- Does the last chapter really end where this one starts? Written text outranks the plan.
- A cut in the previous row is settled in the first lines of this chapter.
- Is there anything you would have to invent? Name it now.
- Does each card's turn fit its scene?

A problem with the chapter's shape goes back to `plan-book`; a detail is settled here.

## 2. Sheet → `plan/beats/ch<NN>.md`
Write it as in `sheet.md`. Then the **breaks reader**, before the author sees it:

`python3 "<scripts>/readers.py" prompt <sheet> --check breaks --dir $D`, two fresh subagents given only
«Working directory: <series root>. Read `$D/breaks.prompt.md`; it is your whole task. Write your JSON to
`$D/r1.json`» (and `r2.json`), then `readers.py add <sheet> --check breaks --dir $D --reply $D/r1.json
--reply $D/r2.json`. Read the report: write a cause you knew and did not write into the sheet; drop what the
sheet already answers; move the rest to `To decide`, each with your recommendation.

**Gate.** Show `In short` and ask the first question of `To decide`, one per message, in story order. An
answer goes into the beats. **No prose before the author says yes to the sheet.** It costs a line to change
here and a scene later.

## 3. Draft
Follow `craft.md`. Two ways of writing, by scene:

**A scene with a card or a lesson** (fight, romance, humour) is written by a fresh subagent. Cards were
tested that way, and a writer who has read the whole plan retells the plan.
1. `draft.py brief --chapter <N> --scene <id> > $D/<id>.md`; append the scene's beats from the sheet, a
   line on **whose and what the thing at stake is** if the row does not say, and the last paragraph before the scene, if it is written.
2. «Read `$D/<id>.md`. Write only this scene, in <book_language>, <length>. The card says how such a
   moment works; the events are the scene's own. Its `Never` and `HARD` lines are orders. Do not reuse a move
   from "already spent". If you need a fact the file does not give (whose, who, when), write around it; do not
   invent it. Prose only, to `$D/<id>.out.md`.»
3. A **lesson** may ask for versions (the funny one asks for two or three). Get them from separate
   subagents and **let the author pick**; do not pick the funniest for them.
4. Set the scene into the chapter: fix names, facts, wounds, who stands where, what is in whose
   hands. Do not smooth its voice away
   or add a joke that undoes a romantic beat.

**Every other scene** you write yourself from the brief and the beats, in order.

Write the whole chapter to `drafts/ch<NN>-<slug>.md` with frontmatter `book`, `chapter`, `title`, `pov`,
`status: draft`.

## 4. Check, in this order
1. `draft.py check --chapter <N>`. `copied` → rewrite the passage. `repeated` → rewrite it, unless it is a
   deliberate callback. Then go through the printed **hard rules one by one** against the scene, with a
   verdict each; a broken one is rewritten, never excused.
2. **Two readers, in parallel**, fresh subagents as in step 2:
   - `--check facts`: fix what the bible or an earlier chapter settles. Keep its "new" notes for `reconcile`.
   - `--check cold`: a reader who knows only the page. Give this one the text alone, no working directory.
     Compare its notes with the scenes' `Value`, `Point`, `Stake` and `Partner acts`. **If it did not see the
     attraction, could not follow the fight, or did not smile where the chapter must be funny, the scene has
     failed**, whatever the checks say. Rewrite that scene once from the note; if it fails again, take the
     note to the author. "I do not know who this is" is no failure when an earlier chapter said it.
3. `naturalize` on the draft (unless `naturalness: off`).
4. `draft.py check` again, then `draft.py freeze --chapter <N>`. The frozen copy never changes: it is what
   `refine-harness` compares with the author's edits.

If one check fails three times, stop. The cause is upstream: the beat, the card or a thin page. Say which.

## 5. Hand off
Give the draft's path, not its text. Then, in a few lines: what the cold reader said (the boring places
too), hard rules that needed a rewrite, open questions, one at a time. Commit. Suggest that revisions run
in a fresh session: «правки главы <N>».

## 6. Revisions
A chapter on `publish/LEDGER.md` follows CONVENTIONS §15: readers of a live one get typos only.

In a fresh session load only `bible/style.md`, the draft, the sheet's `In short`, `HARNESS.md`, and the
`Voice` section of whoever speaks in the changed lines.
- Rewrite what was asked and nothing around it. Offer one version, two when the note is about humour.
- An edit that adds a fact (who knows what, what happened before, where a thing is) is checked by a lookup
  subagent before it is saved.
- A change to the plot also goes into the sheet.

When the author is done: the **voice pass**, `readers.py prompt <draft> --check voice --dir $D`, one fresh
subagent, `add`, then `apply --take <numbers>`. Leave out a fix that changes what the line says, and ask
before touching a line the author dictated. Then `reconcile`.

## Rules
- Prose is in `book_language`. The bible is the authority, not your memory of the plan.
- Never write into `bible/`, except `style.md` in step 0.
- Romance and sexual tension only between adults (18 or older). If a page does not say, stop and ask.
- "Checked" means the command or the reader ran this session (CONVENTIONS §10).

## Common mistakes

| Mistake | Instead |
|---|---|
| Drafting before the sheet is approved | The gate in step 2 |
| Writing the fight yourself "to save time" | A fresh writer with the scene brief |
| Picking the best joke for the author | Show the versions |
| A quip that closes a romantic beat | The beat ends on the beat |
| Explaining the cold reader away | Rewrite the scene |
| Reporting "hard rules respected" | A verdict per rule |
