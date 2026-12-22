---
name: train-pattern
description: >
  Use when ONLY when the author pastes an example passage and wants it learned as a scene pattern,
  or asks whether a pattern card works: "train a pattern", "learn this scene", "here is an example
  of a romantic / battle / funny scene", "make a card from this", "test this card", «вот пример
  романтической сцены», «запомни, как писать такие сцены», «извлеки паттерн», «сделай карточку»,
  «проверь карточку». Do NOT use when the author wants a chapter or scene written for the book —
  that's write-chapter. Do NOT use for planning the book — that's plan-book.
---

# Train Pattern

## Mode
Inline. The author reads the card and corrects it; the card is only as good as that conversation.

## Inputs required
- The passage (pasted) and its scene type (ask if not given: one question).
- The library, found by `patterns.py` (CONVENTIONS §2): `--library` → `$NOVEL_PATTERNS` →
  `SERIES.md` `patterns_library:` → the cwd.
- `<library>/INDEX.md` and `<library>/lessons/*.md` (CONVENTIONS §7).
- [card-format.md](references/card-format.md) — the card's fields, layers, hard rules, a template.
- [extraction-guide.md](references/extraction-guide.md) — how to read each layer out of a passage.

## Skip-if-loaded
`INDEX.md` and both references, once per session. A new card or `patterns.py index` makes the in-context
`INDEX.md` stale.

## Persistent state
- `<library>/samples/<id>.md` — the passage, with frontmatter `id, type, author, title, added`.
- `<library>/drafts/<type>-<slug>.md` — a card until it validates; then
  `<library>/cards/<type>/<slug>.md` — the card (`draft` → `approved`).
- `<library>/INDEX.md` — written only by `patterns.py index`.
- `<library>/evals/runs/<run-id>/`, `<library>/evals/log.jsonl` — card tests (Part B).
- One commit in the library repo per finished step, explicit paths.

`<scripts>` is `${CLAUDE_PLUGIN_ROOT}/scripts`; quote it in commands. If that folder has no
`patterns.py`, resolve it as in CONVENTIONS §8. CONVENTIONS is
[CONVENTIONS.md](../../CONVENTIONS.md). Run every command from the library root, or pass `--library`.

---

## Part A — build a card

Do these in order. Each step's output is the next step's input.

1. **Save the sample** to `samples/<id>.md` exactly as pasted (`id` = `sample-<type>-<NN>`, next free
   number). Frontmatter: `id`, `type`, `author` (the author of the passage, or `own`), `title`,
   `added` (today). Samples are private; they never leave the library.
2. **Write the card** at `drafts/<type>-<slug>.md` in the library (outside `cards/`, so nothing
   approved can be overwritten) with `id: <type>/<slug>` and `status: draft`, following
   `extraction-guide.md` layer by layer. The slug names the turn.
   - The characters' voice (swearing, slang, dialect, speech quirks) stays out of the card: it
     belongs to their character cards. `HARD:` lines hold the scene's own rhythm, stated as rules,
     never as allowances like "допустим".
   - 2–4 anchors, each at most 25 words.
3. **Validate** — `python3 <scripts>/patterns.py validate drafts/<type>-<slug>.md`. Fix and re-run
   until it prints `OK <id>`, then move it to `cards/<type>/<slug>.md` and validate again.
   Quotes in Moves and Anchors are capped at 25 words each by the validator.
   - If it prints `EXISTS <status> <id>`: a card (approved or draft) already has that id. Leave the
     draft in `drafts/`, touch nothing in `cards/`, and ask the author one question — overwrite it, save under
     a new slug, or merge the new sample into the existing card (add it to `source:`) — and follow
     the answer.
4. **Show the card** to the author in their language: the full card, then one question — what is
   wrong or missing? Apply their corrections, re-validate, and ask again until they approve.
   Questions go one per message; if you have several, ask the most important first.
5. **On approval:** set `status: approved`, re-validate, run `python3 <scripts>/patterns.py index`,
   then `index --check` (must print `INDEX.md is current`).
6. **Commit** in the library: `git add samples/<id>.md cards/<type>/<slug>.md INDEX.md` and commit
   with a message naming the card.

## Part B — test the card (when the author asks, or offer it after approval)

Quality is the author's blind call; judges only pre-filter (HANDOFF §3).

1. **Eval set.** `evals/sets/<type>.md` holds 3–5 scene requests (`## r1` + 1–3 lines: who, where,
   what is at stake). If it does not exist, propose requests to the author and write the file only
   after they approve it. Requests are invented; none reuses the sample's people or situation.
2. `python3 <scripts>/evals.py prepare --card <id> --set <type> --baseline none --words <N-M>` →
   prints the run dir. Pick `--words` near the sample's length: a card squeezed into a third of its
   sample's length loses what builds slowly.
3. **Write the scenes.** For each request, one fresh subagent per prompt: it reads
   `<req>/A.prompt.md` and writes `<req>/A.md`; another reads `B.prompt.md` and writes `B.md`.
4. **Copy check** every A scene: `python3 <scripts>/patterns.py overlap <run>/<req>/A.md --sample <id>`.
   Any output → that scene is rewritten by a fresh subagent and checked again.
5. **Judges.** `evals.py judge-prompt <run>`; for each request and order, a fresh Claude subagent reads
   `<req>/judge.<order>.md` and replies JSON, stored with
   `evals.py add <run> --judge claude --req <req> --order <order> --reply <file>`; then
   `evals.py judge <run>` for the OpenRouter judges (it skips with a message if no key is set).
6. `evals.py tally <run>` → show the author **`blind.md` only**. Never show `tally.md` or `key.json`,
   and never hint which scene is which, until every verdict is logged.
7. For each pair: `evals.py verdict <run> --req <req> --pick 1|2|tie [--note "<their words>"]`.
8. `evals.py report --card <id>` → show it. Write the author's result into the card's `spike:` (e.g.
   `"A 2–1 (2026-12-13)"`). If the author did not prefer A, set the card back to `draft` and return to
   Part A step 4 with what they said.
9. **Commit** in the library: the run dir, `evals/log.jsonl`, the card, `INDEX.md` if it changed.

## Completion report

Paste the evidence (CONVENTIONS §10): the last `validate` and `index --check` output, and for Part B
the `overlap` results and the `report` output. A claim with no output behind it is reported as
unchecked.

## Common mistakes

| Mistake | Instead |
|---|---|
| Card looks right, validator never run | Step 3 every time; `OK <id>` or it is not saved |
| Editing `INDEX.md` by hand | `patterns.py index` only |
| Sample's swearing / slang made a `HARD:` rule of the card | Voice → character card; card keeps the scene's rhythm |
| Five questions in one message | One question; the most important first |
| Writing an eval set without the author | Propose, then write after approval |
| Checking a scene for copied lines by eye | `patterns.py overlap` |
| Telling the author which scene used the card | `blind.md` only, until all verdicts are in |
