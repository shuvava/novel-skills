---
name: refine-harness
description: >
  Use when ONLY when the author wants the plugin to learn from their corrections: "learn from my edits", "why do I
  keep fixing the same thing", "refine the harness", "remember this for the next chapters", «учись на моих правках»,
  «почему я всё время исправляю одно и то же», «запомни на будущее», «разбери мои правки». Do NOT use to check the
  bible — that's bible-lint. Do NOT use to train a scene card from an example — that's train-pattern. Do NOT use
  to change a chapter — that's write-chapter.
---

# Refine Harness

## Mode
Mixed. A fresh subagent reads the edits; the author decides, inline, what becomes a rule.

## Inputs required
- `python3 "<scripts>/edits.py"` — every change between the frozen draft and the text the author kept.
- `books/<NN>/plan/HARNESS.md`, `<library>/lessons/*.md`, `bible/style.md`, the `Voice` sections of the pages.

## Skip-if-loaded
Lessons and `HARNESS.md`, unless changed since.

## Persistent state
Only what the author said yes to, in one of the places in step 3.

`<scripts>` is `${CLAUDE_PLUGIN_ROOT}/scripts`; quote it, and resolve it as in CONVENTIONS §8 if it has no
`edits.py`. CONVENTIONS is [CONVENTIONS.md](../../CONVENTIONS.md), §7 above all. Run from the series root.

---

What the author changed is the only honest judgement of the prose there is. **They are the judge, not you**: a
plugin that learned from its own opinion would only become more like itself.

**"Remember this" said directly** needs no evidence: word it as a rule, ask which place, write it. The steps below
are for finding what the author never said aloud.

## 1. Gather
Run `edits.py`. No snapshot, or one chapter → say there is nothing to learn from yet, and stop. Otherwise save its
output (`--full`) to a file and give it to a fresh subagent: «find kinds of change that repeat; quote each instance
with its chapter; do not explain one-offs».

Not every change is the author's hand. The voice pass, accepted `naturalize` fixes and rewrites they asked for come
after the snapshot too: `git log -p` of the draft shows which. What they asked for counts. What you proposed and they
waved through counts for little. No git history → ask whose edits they are.

Also look at what they rejected: facts in `reconcile` (`git log` of `bible/drafted/`), beats sent back,
`naturalize` answers. In a series take every book; an edit they stopped needing is a rule that already works.

## 2. Sort

| The edit changed | Then |
|---|---|
| a fact | not a rule, even once: say it, the bible may be thin or wrong |
| how one person talks | that page's `Voice` |
| how the narrator sounds | `bible/style.md` |
| the same thing, in several places and chapters | a rule |
| anything once | taste of that day. Leave it |

**A rule needs three instances in at least two chapters.** Say the count and the chapters. At most five proposals a
run: the sixth is always the weakest.

## 3. Propose
One at a time, with your recommendation:

> Вы 5 раз заменили название чувства на то, что человек делает (гл. 2 — 3, гл. 6 — 2). «Он испугался» → «Он сел».
> Правило: «Страх и злость не называть, а показать одним движением».
> Это только для этой книги или для любой? Я бы сказал, для любой.

| The rule is about | Place |
|---|---|
| one person's speech | `Voice` on their page |
| the narrator's voice in this series | `bible/style.md` |
| a setting (chapter length, critics) | `SERIES.md` |
| this book's drafting, checks, languages | `HARNESS.md`, the section below |
| any book of this author | `<library>/lessons/<topic>.md`, the rule with its reason, no book's names. No library here → `HARNESS.md`, and say so |
| one card's scenes | not here: `train-pattern` changes the card |

If an old rule already half says it and did not help, sharpen that one with the examples instead of adding a second.

Create `HARNESS.md` when the first rule needs it. Its sections that other skills read by name: `Drafting` · `Overused patterns` (words and turns to flag) ·
`Naturalness examples` (at most twenty rows) · `Logic examples` · `Reconcile bias` · `Localization`. Put
«often removed» words that are a habit, not a subject, in `Overused patterns`.

A good rule tells a writer what to do and can be seen broken on the page. «Диалоги живее» is not a rule.
**Silence is not a yes.**

## 4. Prune
Every run, go over the old rules too. Propose removing one that later edits contradict, that says what another says,
or that nobody has needed for several chapters. Ten rules are read; forty are not.

## 5. Report
What was added, where, and what was removed. The changed share per chapter from `edits.py` may be shown as a trend;
one number says nothing, since a loved chapter may be polished most. If the share does not fall after several runs,
say that the rules are not helping and ask what the author is really correcting.

## Rules
- Never write into the plugin's own files (CONVENTIONS §7).
- A learned rule never switches off a check, a language setting or the bible's wall.
- Never invent an instance. No quote, no evidence.
