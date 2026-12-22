# Plan 2 — plan-book + develop-character Implementation Plan

**Goal:** take a one-line idea through an interview to a checked plan: promises, bible, lines, parts, chapters, and scene rows (with cards) for the next arc.

**Architecture:** two inline skills hold the interview and the judgement; `scripts/plan.py` (stdlib, reuses `patterns.py`) scaffolds a series repo and runs every check that can be counted. Plans are Markdown with fixed English keys and values in `book_language`.

**Spec:** `docs/superpowers/specs/2026-12-07-novel-skills-design.md` §8.1, §8.3, §8.5, §8.7, §9, §9a, §10.

## Constraints

- `fanfic-skills` is read-only; every port has a note in `docs/port-notes/` (kept / rewritten / dropped + reason).
- Book-agnostic: examples are invented; no book, card or sample text in the plugin.
- Standard library only; `unittest`; scripts run from the series root.
- All plan checks are warnings with stable keys. A deliberate break is a row in `choices.md`, never a deleted check.
- Thresholds: `promise_gap: 8`, `line_gap: 6`, `flat_gap: 4`, overridable in `SERIES.md`.
- Steps 0–5 cover the book; step 6 covers one arc of 10–15 chapters.

## Decisions made here

| Question left open by the spec | Decision |
|---|---|
| Script or prompt per check | Script: promise gap/unpaid, line silence, flat stretch, dead scene, missing stake, love interest's own act, cards, repeated card, undefined ids, bible `localization`. Prompt: part checks, conflict lint, breaks reader, synopsis. |
| Scene rows: table or blocks | One block per scene: thirteen columns are unreadable |
| Funny scenes have a lesson, not a card | `Card: lesson/<name>` points at `<library>/lessons/<name>.md` |
| Cards repeat their devices across scenes | A second use of a card in a book must fill `New:` |
| Breaks reader needs `logic_reader.py` | Prompt-only here; the script is ported in plan 3 with `write-chapter` |

## Tasks

- [x] 1. `scripts/plan.py init` + `tests/test_plan.py`: scaffold, refuse to overwrite, second book.
- [x] 2. `plan.py check`: book-level checks, scene-level checks, choices, bible check; fixture-based tests.
- [x] 3. `skills/plan-book/` with references `files.md`, `part-checks.md`, `plan-readers.md`, `synopsis.md`.
- [x] 4. `skills/develop-character/` with reference `profile.md`.
- [x] 5. CONVENTIONS §2, §9, §13; port notes; HANDOFF, README; version 0.2.0.
- [x] 6. Scenarios in `tests/scenarios/plan-book.md`, run by a fresh agent on an invented mini book.

## Review Focus

1. A malformed row (missing column, unknown id, duplicate chapter) → a named finding, never a traceback or a silent pass.
2. An empty or half-filled plan → reported as not checkable, never "clean".
3. `init` over an existing series → nothing overwritten.
4. A card that is a draft, missing, or not enabled for the series → reported.
5. A stale row in `choices.md` that matches nothing → reported.
