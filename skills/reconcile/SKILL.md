---
name: reconcile
description: >
  Use when ONLY when a written chapter must be checked against the plan and the bible and its new facts
  recorded: "reconcile chapter 3", "the chapter is done", "check chapter 3 against the bible", «сверь
  главу 3», «глава готова», «проверь главу по библии», «запиши новые факты». Do NOT use to write or
  change prose — that's write-chapter. Do NOT use for phrasing — that's naturalize.
---

# Reconcile

## Mode
Mixed. A fresh subagent extracts; the author decides what becomes true.

## Inputs required
- The chapter, its scene rows and sheet, `bible/`, `series/continuity.md`.
- `HARNESS.md` → `Reconcile bias`, if it exists: kinds of facts the author keeps rejecting.

## Skip-if-loaded
Everything but the chapter.

## Persistent state
- `series/continuity.md` — one section per chapter
- `bible/drafted/b<NN>-ch<NN>.md` — facts waiting for the author; `bible/` — accepted ones
- the plan — only what the chapter really changed; the draft's `status: final`

`<scripts>` is `${CLAUDE_PLUGIN_ROOT}/scripts`; quote it, and resolve it as in CONVENTIONS §8 if it has no
`draft.py`. CONVENTIONS is [CONVENTIONS.md](../../CONVENTIONS.md): §3 is the wall this skill guards. Run from the
series root.

---

If a chapter's inventions flow straight into what the next chapter reads as truth, every slip becomes a fact.

## 1. Check the final text
Revisions changed it since the draft was checked.
1. `python3 "<scripts>/draft.py" check --chapter <N>`: nothing `copied`, and a verdict for each hard rule.
2. Did the voice pass run after the last change to dialogue? If not, run it (`write-chapter` step 6).
3. `readers.py prompt <draft> --check facts --dir $D`, one fresh subagent, `add`.
4. For each scene row: did `Value` change, is `Point` on the page, did `Partner acts` happen, was `Stake` won or
   lost? A miss is reported with the scene, not repaired here.

A contradiction with the bible or an earlier chapter is `blocking`: show both sides, ask one question. The
chapter changes, or the bible does, by the author's word.

## 2. New facts
From the reader's "new" notes and your own reading, list only what a later chapter could lean on: a rule, a
price, who knows what, a promise made, a wound, a name. Not every curtain.

| # | fact | about | where | recommend |
|---|---|---|---|---|
| 1 | паром не ходит в туман | places/ferry.md | «в туман не ходим» | принять: гл. 7 на этом стоит |

Recommend `принять`, `изменить` or `отклонить`, with a reason. A narrator's guess is a guess: record it as
something he thinks. The list may be answered in one message («все, кроме 3»).

- Accepted → the right `bible/` page, cited `[draft: b01/ch03]`. A new page gets its `localization`.
- Rejected → nowhere; if it contradicts what readers will see, say that the line should change.
- No answer → `bible/drafted/b<NN>-ch<NN>.md`. Silence is not consent.

## 3. Continuity
Add or replace the chapter's section in `series/continuity.md`. The next brief is built from it, so the format
matters:

```markdown
## b01/ch03 — Паром
Three to six sentences: what happened and how it ended.
**Now:** where everyone is, who is hurt, who is angry with whom, what the reader is waiting for.
- fact: паромщик знает настоящее имя Леи
- fight/every-blow-answered: магия воды против цепи; победа — обрубила канат, на котором стояла сама
- lesson/funny-scenes: торг о цене молчания; смешно тем, что оба врут одинаково
```

`- fact:` lines are carried into every later brief: write only what must not be forgotten. A line per card or
lesson says **which moves it spent**: how the fight was won, what the romantic beat turned on, what the joke was
built from. Later scenes are told not to repeat them.

## 4. The plan
- Does the next chapter still start where this one ends? Are the promises and lines its row names really moved?
  Correct the row, run `plan.py check`, and show the author any new finding.
- A chapter that changed the story's direction → `plan-book` before the next one.
- Set `status: final`. Commit. The row has a `picture` → `illustrate` before `localize`.

## Completion report
Contradictions found and settled; facts accepted, rejected, waiting; scene rows not delivered; plan rows
changed; the last `draft.py check` and `plan.py check` lines. Say that the next chapter goes in a fresh session.

## Rules
- Nothing enters `bible/` without the author's explicit word.
- Every fact names its place in the chapter. No quote, no fact.
- Reject freely: a bible full of trifles hides what matters.
