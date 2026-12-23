---
name: bible-lint
description: >
  Use when ONLY when the author wants a health check of the whole bible: "lint the bible", "audit the bible", "is the
  bible consistent", "what is missing in the bible", «проверь библию», «аудит библии», «что в библии не сходится»,
  «где дыры в мире». Changes nothing. Do NOT use to check one chapter — that's reconcile. Do NOT use to check the
  chapter plan — that's plan-book. Do NOT use to learn from edits — that's refine-harness.
---

# Bible Lint

## Mode
Subagent, read-only. The output is a report in the conversation; the author decides what to fix.

## Inputs required
- `SERIES.md`, `bible/`, `series/`, the current book's `plan/`, `drafts/`.
- `<library>` path (CONVENTIONS §2), for `plan.py check`.

## Persistent state
None. No page, plan or draft is touched, and no report file is left behind.

`<scripts>` is `${CLAUDE_PLUGIN_ROOT}/scripts`; quote it, and resolve it as in CONVENTIONS §8 if it has no
`bible.py`. CONVENTIONS is [CONVENTIONS.md](../../CONVENTIONS.md). Run from the series root.

---

Worth running before a new arc, before localizing, and before a sequel.

## 1. Count
Run all of them; give their last lines in the report.
- `python3 "<scripts>/bible.py" --book <N>`: every finding goes into the report, not only the count
- `python3 "<scripts>/plan.py" check --book <N>`
- with editions: `edition.py status`. With a `publish/LEDGER.md`: `release.py status --book <N>`

## 2. Read
What no script sees. Every finding quotes **both** places.

| Look for | How |
|---|---|
| Two pages that cannot both be true | distances, ages, dates, who knows what, what the magic costs |
| A page that says more than its source | open the chapters named in `[draft: …]` citations, newest first; does the text really say it? Joining two facts into one that nobody stated is the usual slip |
| A guess filed as fact | a fact nothing else mentions and nobody remembers deciding. What the author wrote needs no citation: ask only about the odd one |
| A rule the hero could cheat with | the price is named but never hurts; a limit no scene has met |
| `localization` that will fail | a `variable` page the plot leans on, or a `fixed` one that is only decoration |
| Cardboard | the main three against the five questions in [develop-character](../develop-character/SKILL.md), with the **current** scenes |
| Named and pageless | places and people in two or more chapters with no page |
| The ladder | does book N+1 start where book N really ended, wounds and debts included? |

Past about thirty pages give each row its own fresh subagent. Clashes of a written chapter with a page count; the plan
matters here only where it leans on the bible. Do not check what the author did not ask for in earlier
books unless a later page leans on it.

## 3. Report

| severity | where | what is wrong | what I would do |
|---|---|---|---|

- `critical`: a chapter would come out wrong. Two facts that exclude each other, a fact its source does not hold
- `warning`: it will hurt later. A rule without a price, facts waiting for the author, a missing page
- `notice`: tidiness

Name the levels in the author's language. A place or a rule page is fixed in `plan-book` step 2, a person in
`develop-character`, a chapter in `write-chapter`.

Worst first, at most fifteen; count the rest. Then the three things to do next, and with which skill. If the bible
is healthy, say so in one line. A check that was not run is «not checked», never clean (CONVENTIONS §10).

## Rules
- Repair nothing, not even a typo. The author chooses which of two facts wins.
- Never add a citation to silence a finding.
- «Не решено» is a legal answer. Report it only where the next arc needs it decided.
