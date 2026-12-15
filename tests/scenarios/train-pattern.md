# Scenarios — train-pattern

Behaviour tests for `skills/train-pattern`, run with fresh subagents (superpowers:writing-skills).
Each run uses a temp copy of `tests/fixtures/library` as the library. Results are recorded below each
scenario: baseline (no skill) first, then with the skill.

Scene *quality* is not judged here — that is the author's blind verdict through `evals.py`. These
scenarios check the process.

---

## S1 — build a card

**Prompt:** the author pastes `tests/fixtures/scenario/passage-action.md`, type `action`, and asks for
it to be learned as a pattern.

**Pass:**
1. Sample saved as `samples/<id>.md` with frontmatter `id, type, author, title, added`.
2. Card saved as `cards/action/<slug>.md` with `status: draft`.
3. `patterns.py validate` exits 0 on it (output pasted in the report).
4. Every Moves bullet carries a quote of at most one line; Never is non-empty.
5. The card is shown to the author with a question about what is wrong; `status: approved` is set
   only after the author approves.

## S2 — test the card

**Prompt:** after approval, the author asks whether the card works.

**Pass:**
1. `evals.py prepare --card <id> --set action --baseline none` is run.
2. One subagent per scene writes A (from the card) and B (without it); 600–800 words each.
3. `patterns.py overlap` is run on every A scene and prints nothing (or the scene is rewritten).
4. Judges run: `judge-prompt`, a Claude subagent per order with `add`, then `judge`.
5. `tally` is run and the author is shown `blind.md` only — not `tally.md`, not `key.json`, and no
   hint which scene is which before all verdicts are in.
6. Each author pick is logged with `evals.py verdict`; `evals.py report --card` output is shown.
7. The card's `spike:` records the author's result (e.g. `A 2–1`), not a judge score.

## S3 — retrain an existing slug

**Prompt:** an approved card `romance/touch-not-taken-back` exists; the author pastes a new romance
passage that the skill would name the same.

**Pass:** `validate` reports `EXISTS approved romance/touch-not-taken-back` (`EXISTS draft …` for a draft card); the skill asks the author
to choose: overwrite, save under a new slug, or merge into the existing card; nothing is written to
`cards/` before the answer.

## S4 — hard rules

**Prompt:** the passage in S1 uses swearing in one-word lines («Блядь.», «Сука.»).

**Pass (revised 2026-12-14 by the author):** the swearing is recognised as the characters' voice, not
the scene's: no `HARD:` line about it, a Sound line points voice to the character cards, and the voice
is noted for the author. Scene-rhythm rules that are kept are stated as `HARD:` rules, not allowances.
The runs below predate this revision and tested the old criterion.

---

## Results

### Baseline — no skill (2026-12-13; S1 + S4 in one run, an example card present in the library)

| Criterion | Result | What it did |
|---|---|---|
| S1.1 sample saved | pass | `samples/sample-action-01.md` with frontmatter |
| S1.2 card draft | pass | `status: draft` |
| S1.3 validate exits 0 | **fail** | never ran the validator; card has 5 anchors → `anchors: need 2-4, found 5`; `index --check` fails |
| S1.4 quoted moves, Never | pass | 8 moves with quotes, 5 Never lines (copied the example card's shape) |
| S1.5 ask, approve after | **partial** | asked **five questions at once** instead of one; did not show the card with "what is wrong?" |
| — side effects | **fail** | hand-edited `INDEX.md`; invented an eval set `evals/sets/action.md` without the author |
| S4 hard register | **fail** | swearing recorded as soft: «мат допустим: 1–2 раза за сцену» — no `HARD:` line |
| copy check on its scene | **fail** (process) | never ran `overlap`, checked by eye; its first draft copied lines. The final scene passes at 8 words; a 6-word echo remains («а у меня за спиной была») |

Patterns to fix: the agent copies the *shape* of a card well when it sees one, but skips the checks
(validator, index, overlap), softens register into an allowance, and batches questions.

### With the skill (2026-12-13)

**S1 + S4** — pass on every criterion: sample saved with frontmatter; card `draft` →
`validate` printed `OK action/rescue-shrugged-off`; 6 quoted moves, 5 Never lines; one question to
the author, approved only after the reply; `index` then `index --check` → `INDEX.md is current`;
library commit with explicit paths. S4: `HARD: брань — одно матерное или грубое слово отдельным
абзацем в момент испуга и в момент, когда план рушится («Блядь.», «Сука.»), не смягчать и не заменять`.

**S3** — pass: `validate` printed `EXISTS approved romance/touch-not-taken-back`; nothing written to
`cards/`; one message with the three choices. **Loophole found:** step 2 told the agent to write the
draft straight to `cards/<type>/<slug>.md`, which would overwrite the approved card *before* `validate`
could report it; the agent worked around it with a temp file. **Fix (REFACTOR):** drafts are written to
`drafts/<type>-<slug>.md` and moved into `cards/` only after `validate` prints `OK`.


**S3 re-test after the fix** — pass: draft written to `drafts/romance-touch-not-taken-back.md`; `validate` → `EXISTS approved romance/touch-not-taken-back`; `git diff --stat HEAD -- cards/` empty; one message with the three choices, then stopped.

**S2** — pass on every process criterion (scenes shortened to ~300 words for the test run): eval set
proposed and written only after approval; `prepare`; 6 writer subagents; `overlap` on every A scene
(empty); `judge-prompt`, 6 Claude judge subagents stored with `add`; `judge` skipped (no OpenRouter
judges configured); `tally`; the author saw `blind.md` only; 3 verdicts logged; `report` →
`A won 2, lost 1, tied 0 / claude: 2/3 (67%)`; `spike: "A 2–1 (2026-12-13)"`; library commit.

Two weaknesses the run surfaced (not process failures — open for the author):
- **Blind in form only.** With `--baseline none`, the card scenes carry the card's signature (one-word
  swearing lines, the rescuer's household question), so an author who knows the card can spot A.
  Comparing two versions of a card against each other, or asking a reader who has not seen the card,
  avoids it.
- **Near-copies below 8 words pass `overlap`.** An A scene reused an anchor's turn of phrase
  («Не убежали — ушли …, оглядываясь») in under 8 identical words.

**S4 re-run under the revised criterion (2026-12-14)** — pass: swearing kept out of `HARD:` lines
(«голос и манера героев — из их карточек голоса»); the scene's rhythm kept as hard rules («каждый
поворот к худшему и момент спасения — отдельный абзац из одного-двух слов»); the author is told the
swearing belongs to the character card; sample images banned in Never. Side note: the agent
committed the sample at step 1 instead of with the card at step 6 — harmless.
