# Plan 1 — Foundation + train-pattern Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Tasks that write a SKILL.md also follow superpowers:writing-skills (baseline run without the skill, then with it).

**Goal:** A working `novel` plugin skeleton with its shared conventions, a pattern-library toolkit (`scripts/patterns.py`), a blind pairwise eval harness (`scripts/evals.py`), and the `train-pattern` skill, so the author can build an approved card library before any book exists and judge whether a card actually improves scenes.

**Architecture:** The plugin repo (`/Users/geek/dev/novel-skills`, public) holds skills, one stdlib-only Python module with a CLI, and docs. Of the old `scripts/`, only what this plan needs is written now (a new `patterns.py`); each other script is ported with the plan whose skill uses it (critique/voice tools in plan 3, translation in plan 4, publication in plan 5, images in plan 6) — a refinement of spec §9a.3 to avoid porting unused code. The library repo (`/Users/geek/dev/novel-patterns`, private) holds cards, samples and lessons; the plugin never stores cards or sample text. Quality is judged, not unit-tested: unit tests cover only the deterministic code; whether a card makes scenes better is decided by blind pairwise comparison — LLM judges from two model families pre-filter, the author's blind verdicts decide. `train-pattern` is an inline skill that turns a pasted passage into a 7-layer card, validates it with the script, and saves it only after the author approves.

**Tech Stack:** Markdown skills (Claude Code plugin layout), Python 3 standard library only, tests with `unittest` (`python3 -m unittest`; pytest is not installed on this machine).

**Spec:** `docs/superpowers/specs/2026-12-07-novel-skills-design.md` (§2, §4, §5, §7, §8.2, §8.3, §8.4, §9, §9a.3, §9a.4).

## Global Constraints

- fanfic-skills (`/Users/geek/dev/fanfic-skills`) is read-only: copy from it, never edit it.
- The plugin is book-agnostic: no book titles, character names, sample passages or user verdicts in plugin files; a lesson enters as the rule plus an invented example.
- No cards and no sample text in the plugin repo; test fixtures are passages invented for the tests.
- Python: standard library only; every script runs from the project root (cwd), never via `../../scripts`.
- Plugin name `novel`, version `0.1.0`; marketplace name `novel-skills`; GitHub `shuvava/novel-skills`.
- Card layers, in this order and with these headings: `## 1. Turn`, `## 2. Cover`, `## 3. Beats`, `## 4. Moves`, `## 5. Never`, `## 6. Sound`, `## 7. Anchors`.
- Card frontmatter keys: `id` (`<type>/<slug>`), `type`, `source` (one sample id or a list), `status` (`draft` | `approved`); optional `spike`.
- Hard rules: every line of `## 5. Never`, plus any `## 6. Sound` line starting with `HARD:`.
- Anchors: 2–4 bullets, each at most 25 words. Draft text may not share a run of 8 or more words with a sample (spec §8.2, "never reproduces anchor or sample sentences").
- Library layout: `cards/<type>/<slug>.md`, `samples/<id>.md`, `lessons/`, `INDEX.md`.
- Library resolution order: `--library` argument → env `NOVEL_PATTERNS` → `patterns_library:` in `SERIES.md` frontmatter at the cwd → the cwd itself if it has both `cards/` and `INDEX.md`.
- Author-facing text in book sessions is Russian; skill files are English with Russian trigger phrases.
- Work on branch `plan-1-foundation` in `novel-skills`; commit explicit paths, never `git add -A`; open a PR at the end. Commits in `novel-patterns` go to `main`.
- Quality decisions: an LLM judge never decides alone. A variant counts as better only when the author's blind verdicts prefer it (more wins than losses over the pairs shown). Judges compare two versions (pairwise), never score one version on a scale.
- Judges: listed in the library's `evals/config.md` frontmatter `judges:`; `claude` = a fresh-context Claude subagent fed the judge prompt; any other entry = an OpenRouter model id (key `OPENROUTER_API_KEY`, CONVENTIONS §11). At least one judge from a non-Claude family when a key is present.
- Commit messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review Focus

1. A card whose anchors or moves quote long stretches of the sample (another author's text) → validator rejects anchors over 25 words; the overlap check flags runs of 8+ words. Tests: Task 3 `test_anchor_too_long`, Task 5 `test_long_run_flagged`.
2. Russian text normalisation: `ё`/`е`, «» vs "" quotes, em dashes and case must not hide a copied run. Test: Task 5 `test_normalises_yo_quotes_dashes`.
3. Re-training an existing slug silently overwrites an approved card → script reports the existing status; the skill must ask before overwriting. Tests: Task 6 `test_cli_validate_reports_existing_approved`, Task 7 scenario S3.
4. Two cards with the same `id`, or an `id` that disagrees with the file path → index build fails loudly. Tests: Task 4 `test_duplicate_id`, Task 3 `test_id_path_mismatch`.
5. Judge position bias or a malformed judge reply → every pair is judged in both orders and only a consistent pick counts (otherwise `tie`); an unparseable reply is recorded as `error`, never guessed. Tests: Task 7 `test_order_swap_inconsistent_is_tie`, `test_bad_reply_is_error`.

---

## File Structure

```
novel-skills/
  .claude-plugin/plugin.json          # plugin manifest (name novel)
  .claude-plugin/marketplace.json     # marketplace manifest (name novel-skills)
  CONVENTIONS.md                      # shared rules every skill follows (ported, canon-free)
  HANDOFF.md                          # design decisions + why (new, short)
  docs/port-notes/CONVENTIONS.md      # kept / rewritten / dropped from fanfic-skills, with reasons
  scripts/patterns.py                 # library toolkit: parse, validate, index, resolve, overlap, CLI
  scripts/evals.py                    # blind pairwise eval: prompts, judges, tally, blind sheet, verdicts, report
  scripts/envfile.py                  # .env loader (ported unchanged)
  skills/train-pattern/SKILL.md       # the skill
  skills/train-pattern/references/card-format.md      # card spec + template
  skills/train-pattern/references/extraction-guide.md # how to extract each layer (craft sources)
  tests/__init__.py
  tests/test_manifest.py
  tests/test_patterns.py
  tests/test_evals.py
  tests/test_envfile.py
  tests/fixtures/library/...          # tiny invented library for tests
  tests/scenarios/train-pattern.md    # behaviour scenarios S1–S4 for the skill
novel-patterns/
  INDEX.md, cards/, samples/, lessons/  (exist) + templates/card.md, samples/README.md,
  evals/config.md (judges), evals/sets/<type>.md (scene requests), evals/runs/<run-id>/, evals/log.jsonl
```

---

### Task 1: Plugin skeleton and test harness

**Files:**
- Create: `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `tests/__init__.py`, `tests/test_manifest.py`
- Modify: `README.md` (add Install and Test sections)

**Interfaces:**
- Produces: plugin `novel` v`0.1.0` installable from the marketplace `novel-skills`; test command `python3 -m unittest discover -s tests -v`.

- [ ] **Step 1: Create branch** — `git -C /Users/geek/dev/novel-skills switch -c plan-1-foundation`
- [ ] **Step 2: Write the failing test** `tests/test_manifest.py`:

```python
class ManifestTest(unittest.TestCase):
    def test_plugin_manifest(self):
        m = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        self.assertEqual(m["name"], "novel")
        self.assertEqual(m["version"], "0.1.0")
    def test_marketplace_points_at_repo_root(self):
        m = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(m["name"], "novel-skills")
        self.assertEqual(m["plugins"][0]["name"], "novel")
        self.assertEqual(m["plugins"][0]["source"], "./")
```
(`ROOT = Path(__file__).resolve().parents[1]`.)

- [ ] **Step 3: Run** `python3 -m unittest discover -s tests -v` → FAIL (`FileNotFoundError`).
- [ ] **Step 4: Write both manifests**, modelled on `fanfic-skills/.claude-plugin/*.json`; description: "Plan and write an original novel series from a one-line idea: interview planning, scene pattern cards trained from examples, localized editions, multi-site serial publishing." Owner `shuvava`, license MIT, category `productivity`.
- [ ] **Step 5: Run tests** → PASS (2 tests).
- [ ] **Step 6: README** — add "Install" (`claude plugin marketplace add shuvava/novel-skills`, `claude plugin install novel@novel-skills`) and "Test" (`python3 -m unittest discover -s tests -v`).
- [ ] **Step 7: Commit** `git add .claude-plugin/plugin.json .claude-plugin/marketplace.json tests/__init__.py tests/test_manifest.py README.md` — `chore: plugin skeleton and test harness`.

---

### Task 2: CONVENTIONS.md and HANDOFF.md, ported without canon

**Files:**
- Create: `CONVENTIONS.md`, `HANDOFF.md`, `docs/port-notes/CONVENTIONS.md`
- Read-only source: `/Users/geek/dev/fanfic-skills/CONVENTIONS.md`, `/Users/geek/dev/fanfic-skills/HANDOFF.md`

**Interfaces:**
- Produces: section numbers later plans cite — §1 Language, §2 Repos and config, §3 Provenance tiers, §4 Citation format, §5 Conflict severity, §6 Honest silence, §7 Harness and lessons, §8 Locating plugin files, §9 Series and book scope, §10 Completion claims, §11 Secrets, §12 Skill metadata shape.

- [ ] **Step 1: Write CONVENTIONS.md** with exactly the sections above:
  - §1 from old §1: `book_language` (default `ru`) replaces `source_language`; conversation in the user's language; editions are produced only by `localize` (plan 4) and never read back as fact.
  - §2 new: the three repos table from spec §8.3; `SERIES.md` frontmatter keys owned by this plan: `patterns_library`, `patterns` (enabled ids), `default_patterns` (`<type>: <id>`); later plans add their own keys.
  - §3 from old §2, rewritten per spec §9a.1: tiers `bible` (author-ratified, `bible/`), `planned` (in plan files, not yet written), `drafted` (asserted by a chapter, unreviewed, `bible/drafted/`); promotion `drafted → bible` only by the author through `reconcile`; the "why the wall matters" paragraph kept.
  - §4 citations: `[bible: <page>#<anchor>]`, `[plan: b01/<file>#<anchor>]`, `[draft: b01/ch03]`, `[sample: <sample-id>]` (cards only), `(inferred)`.
  - §5 from old §3: `blocking` = contradicts `bible`; `warning` = contradicts `planned`; `notice` = asserts what the bible is silent on.
  - §6 from old §5 unchanged in spirit.
  - §7 from old §6 + spec §9a.4: book `books/<NN>/plan/HARNESS.md` and library `lessons/`; precedence `SERIES.md` > book HARNESS > library lessons > plugin defaults.
  - §8 from old §7: scripts resolution loop with `patterns.py` as the probe file; book-agnostic paragraph kept verbatim in spirit.
  - §9 new: series layout `SERIES.md`, `bible/`, `series/` (promise ledger, long lines, `SERIES_ARC.md`), `books/<NN>/{plan,drafts,publish}/`; a standalone book is a series of one. Mark "details owned by plan 2".
  - §10 from old §10, evidence table replaced by: card validates (`patterns.py validate` exit 0), index current (`patterns.py index --check` exit 0), no copied runs (`patterns.py overlap` output empty).
  - §11 from old §12 unchanged except the key table (empty until plans 3–5 add keys).
  - §12 from HANDOFF "Skill metadata convention": description `Use when ONLY when …` + EN/RU triggers + `Do NOT use when … — that's <skill>`; body opens with `## Mode`, `## Inputs required`, `## Skip-if-loaded` (inline only), `## Persistent state`; references one level deep.
- [ ] **Step 2: Write docs/port-notes/CONVENTIONS.md** — a table: old section → kept / rewritten / dropped / deferred-to-plan-N, one-line reason each. Dropped: source books in `raw/`, `[src:]`, author statements, divergences. Deferred: Publication (plan 5), Character depth threshold (plan 2), Metrics (spec §9 item 9: none in v1), One chapter per session (plan 3).
- [ ] **Step 3: Write HANDOFF.md** (≤ 150 lines): what this is; decisions with reasons — bible wall, the author is the reward function, cards store moves not counts (the counts-vs-behaviour lesson, invented example), interview one question at a time, book-agnostic plugin, three repos; pointer to `fanfic-skills/HANDOFF.md` for the history before v0.1.0.
- [ ] **Step 4: Verify no fanfic leftovers** — Run: `grep -nE "canon|fanon|fanfic|\bfic\b|src:|raw/|wiki/" CONVENTIONS.md HANDOFF.md`. Expected: only lines that explicitly name the predecessor or explain a dropped rule; zero rule lines.
- [ ] **Step 5: Verify book-agnostic** — Run: `grep -nE "Феликс|Элеонор|Ядро|yadro|author\.today/reader" CONVENTIONS.md HANDOFF.md docs/port-notes/CONVENTIONS.md`. Expected: no output.
- [ ] **Step 6: Commit** `git add CONVENTIONS.md HANDOFF.md docs/port-notes/CONVENTIONS.md` — `docs: conventions and handoff for the novel plugin`.

---

### Task 3: Card parsing and validation

**Files:**
- Create: `scripts/patterns.py`, `tests/test_patterns.py`, `tests/fixtures/library/cards/romance/touch-not-taken-back.md` (valid, invented), `tests/fixtures/library/samples/sample-test-01.md` (invented passage, ~300 words, Russian), `tests/fixtures/library/INDEX.md`

**Interfaces:**
- Produces:
  - `parse_card(path: Path) -> Card` where `@dataclass Card: id: str; type: str; source: list[str]; status: str; spike: str | None; layers: dict[str, list[str]]` (keys `turn, cover, beats, moves, never, sound, anchors`; values = non-empty bullet/line texts)
  - `validate_card(path: Path, library: Path | None = None) -> list[str]` — empty list = valid; each string is one human-readable error.
  - `hard_rules(card: Card) -> list[str]` — Never lines + Sound lines starting `HARD:` (prefix stripped).

- [ ] **Step 1: Write failing tests** (each builds a card in a temp dir from the valid fixture with one change):

```python
def test_valid_fixture(self):            self.assertEqual(validate_card(VALID, LIB), [])
def test_missing_layer(self):             # drop "## 5. Never"
    self.assertIn("missing layer: 5. Never", validate_card(p))
def test_layers_out_of_order(self):       self.assertIn("layers out of order", " ".join(validate_card(p)))
def test_bad_status(self):                # status: final
    self.assertIn("status must be draft or approved", validate_card(p))
def test_id_path_mismatch(self):          # id: romance/other in file romance/touch-not-taken-back.md
    self.assertIn("id romance/other does not match path romance/touch-not-taken-back", validate_card(p))
def test_anchor_count(self):              # 1 anchor, then 5 anchors
    self.assertIn("anchors: need 2-4, found 1", validate_card(p))
def test_anchor_too_long(self):           # one anchor of 26 words
    self.assertIn("anchor 1 has 26 words (max 25)", validate_card(p))
def test_move_without_quote(self):        # a Moves bullet with no «…» or "…"
    self.assertIn("move 2 has no quoted evidence", validate_card(p))
def test_empty_never(self):               self.assertIn("layer 5. Never is empty", validate_card(p))
def test_missing_sample(self):            # source: sample-absent
    self.assertIn("source sample-absent: samples/sample-absent.md not found", validate_card(p, LIB))
def test_hard_rules(self):
    self.assertEqual(hard_rules(parse_card(VALID)), [<the fixture's Never lines>, <its HARD: sound line without prefix>])
```

- [ ] **Step 2: Run** `python3 -m unittest tests.test_patterns -v` → FAIL (`ModuleNotFoundError: patterns`). (`tests/test_patterns.py` inserts `ROOT / "scripts"` into `sys.path`.)
- [ ] **Step 3: Implement** in `scripts/patterns.py`: a minimal frontmatter reader (`key: value`, `key: [a, b]`, quoted strings; no PyYAML), layer split on the seven exact headings, word count = `len(text.split())`, quote detection = text contains a `«…»` or `"…"` pair. Validation messages exactly as in the tests. Sample check runs only when `library` is given.
- [ ] **Step 4: Run** tests → PASS (11 tests).
- [ ] **Step 5: Commit** `git add scripts/patterns.py tests/test_patterns.py tests/fixtures/library` — `feat(patterns): parse and validate pattern cards`.

---

### Task 4: Library resolution and index

**Files:**
- Modify: `scripts/patterns.py`, `tests/test_patterns.py`
- Create: `tests/fixtures/series/SERIES.md` (frontmatter `patterns_library: ../library`)

**Interfaces:**
- Consumes: `parse_card`, `validate_card` (Task 3).
- Produces:
  - `resolve_library(arg: str | None, cwd: Path, env: Mapping[str, str]) -> Path` — order per Global Constraints; expands `~`; relative paths in `SERIES.md` resolve against the cwd; raises `LibraryNotFound` whose message names all four sources checked.
  - `build_index(library: Path) -> str` — Markdown: `# Pattern cards`, then per type `## <type>`, then `- [<id>](cards/<type>/<slug>.md) — <status> — <first Turn line>`; types and ids sorted; raises `IndexBuildError` (subclass of `ValueError`) listing every invalid card and every duplicate id.

- [ ] **Step 1: Write failing tests:**

```python
def test_resolve_arg_wins(self):          self.assertEqual(resolve_library(str(LIB), SERIES_DIR, {"NOVEL_PATTERNS": "/x"}), LIB)
def test_resolve_env(self):                self.assertEqual(resolve_library(None, tmp, {"NOVEL_PATTERNS": str(LIB)}), LIB)
def test_resolve_series_md(self):          self.assertEqual(resolve_library(None, SERIES_DIR, {}), LIB.resolve())
def test_resolve_cwd_is_library(self):     self.assertEqual(resolve_library(None, LIB, {}), LIB)
def test_resolve_expands_tilde(self):      # env HOME=tmp, arg "~/lib with space"
    self.assertEqual(resolve_library("~/lib with space", tmp, {"HOME": str(tmp)}), tmp / "lib with space")
def test_resolve_error_lists_sources(self):
    with self.assertRaises(LibraryNotFound) as e: resolve_library(None, empty, {})
    for s in ("--library", "NOVEL_PATTERNS", "SERIES.md", "cwd"): self.assertIn(s, str(e.exception))
def test_index_lists_cards(self):          self.assertIn("- [romance/touch-not-taken-back](cards/romance/touch-not-taken-back.md) — approved — ", build_index(LIB))
def test_duplicate_id(self):               # copy the fixture card to cards/romance/copy.md keeping its id
    with self.assertRaises(ValueError) as e: build_index(tmp_lib)
    self.assertIn("duplicate id romance/touch-not-taken-back", str(e.exception))
```
(`~` expansion uses the `HOME` from the passed `env`, so tests don't depend on the real home.)

- [ ] **Step 2: Run** → FAIL (names not defined).
- [ ] **Step 3: Implement** `resolve_library`, `LibraryNotFound`, `build_index`.
- [ ] **Step 4: Run** → PASS (19 tests in `test_patterns`).
- [ ] **Step 5: Commit** `git add scripts/patterns.py tests/test_patterns.py tests/fixtures/series` — `feat(patterns): resolve library, build index`.

---

### Task 5: Copy check (shared word runs)

**Files:**
- Modify: `scripts/patterns.py`, `tests/test_patterns.py`

**Interfaces:**
- Produces: `shared_runs(text: str, source: str, min_words: int = 8) -> list[str]` — maximal runs of ≥ `min_words` consecutive normalised words present in both; returned in the order they occur in `text`, each as normalised words joined by spaces; no run that is contained in a longer returned run. Used by `train-pattern` now and by `write-chapter`/`reconcile` in plan 3.

- [ ] **Step 1: Write failing tests:**

```python
def test_no_overlap(self):                self.assertEqual(shared_runs("один два три", "четыре пять шесть"), [])
def test_long_run_flagged(self):          # 9 identical words embedded in different context
    self.assertEqual(shared_runs("А " + NINE + " конец.", "Начало " + NINE + "."), [NINE_NORMALISED])
def test_seven_words_ok(self):            self.assertEqual(shared_runs("x " + SEVEN + " y", "z " + SEVEN + " w"), [])
def test_normalises_yo_quotes_dashes(self):
    a = "«Ещё немного», — сказала она и посмотрела на него долго-долго."
    b = '"Еще немного" - сказала она и посмотрела на него долго-долго'
    self.assertEqual(len(shared_runs(a, b)), 1)
def test_maximal_runs_only(self):         # a 12-word shared run yields one item, not five 8-word windows
    self.assertEqual(len(shared_runs(TWELVE, TWELVE)), 1)
```

- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement**: normalise = lowercase, `ё→е`, strip all punctuation except intra-word hyphens, split on whitespace; find maximal common runs with an index of `min_words`-grams from `source` and extension along `text`.
- [ ] **Step 4: Run** → PASS (24 tests in `test_patterns`).
- [ ] **Step 5: Commit** `git add scripts/patterns.py tests/test_patterns.py` — `feat(patterns): shared word-run copy check`.

---

### Task 6: Command-line interface

**Files:**
- Modify: `scripts/patterns.py` (add `main(argv: list[str]) -> int` and `if __name__ == "__main__": sys.exit(main(sys.argv[1:]))`), `tests/test_patterns.py`

**Interfaces:**
- Produces (all accept `--library PATH`; exit 0 = OK, 1 = findings, 2 = usage/library error):
  - `patterns.py validate CARD.md` — prints `OK <id>` or one error per line. If `cards/<type>/<slug>.md` already exists in the library with `status: approved` and is a different file from CARD.md, prints `EXISTS approved <id>` and exits 1.
  - `patterns.py index [--check]` — writes `INDEX.md` in the library; with `--check` writes nothing, exits 1 if `INDEX.md` differs from `build_index`.
  - `patterns.py overlap TEXT.md --sample SAMPLE_ID [--min-words N]` — prints one shared run per line; exit 1 if any.
  - `patterns.py hard CARD.md` — prints the hard rules, one per line (used by plan 3).

- [ ] **Step 1: Write failing tests** (run via `subprocess.run([sys.executable, SCRIPT, ...], cwd=..., capture_output=True, text=True)`):

```python
def test_cli_validate_ok(self):              r = run("validate", VALID, "--library", LIB); self.assertEqual((r.returncode, r.stdout.strip()), (0, "OK romance/touch-not-taken-back"))
def test_cli_validate_reports_existing_approved(self):
    # a new draft card at tmp/draft.md with the same id as the approved fixture card
    r = run("validate", tmp_draft, "--library", LIB); self.assertEqual(r.returncode, 1); self.assertIn("EXISTS approved romance/touch-not-taken-back", r.stdout)
def test_cli_index_check_stale(self):        # INDEX.md edited by hand
    self.assertEqual(run("index", "--check", "--library", tmp_lib).returncode, 1)
def test_cli_index_writes(self):             run("index", "--library", tmp_lib); self.assertEqual((tmp_lib/"INDEX.md").read_text(), build_index(tmp_lib))
def test_cli_overlap(self):                  r = run("overlap", copied_text_file, "--sample", "sample-test-01", "--library", LIB); self.assertEqual(r.returncode, 1)
def test_cli_no_library(self):               r = run("index", cwd=empty_dir); self.assertEqual(r.returncode, 2); self.assertIn("NOVEL_PATTERNS", r.stderr)
```

- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement** `main` with `argparse`; `resolve_library(args.library, Path.cwd(), os.environ)`.
- [ ] **Step 4: Run all tests** `python3 -m unittest discover -s tests -v` → PASS (32 tests: 30 in `test_patterns`, 2 in `test_manifest`).
- [ ] **Step 5: Commit** `git add scripts/patterns.py tests/test_patterns.py` — `feat(patterns): CLI for validate, index, overlap, hard`.

---

### Task 7: Blind pairwise eval harness

**Files:**
- Create: `scripts/evals.py`, `scripts/envfile.py` (copy of `fanfic-skills/scripts/envfile.py`), `tests/test_evals.py`, `tests/test_envfile.py`, `tests/fixtures/library/evals/config.md` (`judges: [claude]`), `tests/fixtures/library/evals/sets/romance.md` (3 invented requests)
- Modify: `CONVENTIONS.md` §11 key table (`OPENROUTER_API_KEY` → `evals.py`), `.env.example` (create, key name only), `.gitignore` (add `.env`, `.env.*`, `!.env.example`)

**Interfaces:**
- Consumes: `parse_card`, `hard_rules`, `resolve_library` (Tasks 3–4).
- Produces (run dir = `<library>/evals/runs/<run-id>/`, run id `YYYY-MM-DD-<card-slug>-<n>`):
  - Eval set file: `evals/sets/<type>.md`, one `## <request-id>` per request with 1–3 lines of situation (people, place, what is at stake); invented, no sample text.
  - `evals.py prepare --card ID --set TYPE [--baseline none|CARD_ID] [--library P]` → creates the run dir; for each request writes `<req>/A.prompt.md` (write the scene from the card) and `<req>/B.prompt.md` (same request, baseline: no card, or the other card); writes `run.json` `{card, baseline, set, requests:[...]}`. Scene drafts are written by Claude subagents into `<req>/A.md`, `<req>/B.md` (the skill dispatches them).
  - `checklist(card: Card) -> list[str]` — judge questions built from the card: "Is the turn reached: <turn line 1>, and not undone?", one "Is this rule kept: <rule>?" per hard rule, "Does the scene escalate step by step?". Copying is not a judge question: it is checked by `patterns.shared_runs` before judging.
  - `evals.py judge-prompt RUN` → per request writes `<req>/judge.1.md` (X = A, Y = B) and `<req>/judge.2.md` (X = B, Y = A): both scenes + checklist + instruction to reply JSON `{"winner": "X"|"Y"|"tie", "checks": {"<question>": "X"|"Y"|"both"|"neither"}, "reason": "<one sentence>"}`.
  - `evals.py add RUN --judge NAME --req REQ --order 1|2 --reply FILE` — stores a Claude subagent's reply.
  - `evals.py judge RUN [--judge MODEL...]` — calls each non-`claude` judge from `evals/config.md` via OpenRouter for both orders of every request; stores `<req>/<judge>.<order>.json`. No key → skips with a message, exit 0.
  - `resolve_pair(r1: dict | None, r2: dict | None) -> str` — maps both orders back to A/B: returns `"A"`, `"B"`, `"tie"` (inconsistent picks or a tie) or `"error"` (missing or unparseable reply).
  - `evals.py tally RUN` → `tally.md`: per request, per judge the resolved pick; picks for the author up to 3 requests, closest first (judges disagree > all tie > unanimous); writes `blind.md` (for each picked request: scene "1" and scene "2", order randomised, no labels, no judge output) and `key.json` (the mapping; never shown to the author).
  - `evals.py verdict RUN --req REQ --pick 1|2|tie [--note TEXT]` → maps through `key.json` to A/B, appends `{"date", "run", "card", "baseline", "req", "author": "A"|"B"|"tie", "judges": {...}, "note"}` to `evals/log.jsonl`.
  - `evals.py report [--card ID]` → author wins/losses/ties for A per card; per judge: agreement rate with the author over all logged verdicts.

- [ ] **Step 1: Copy `envfile.py`** unchanged; write `tests/test_envfile.py` with `test_parse_export_and_quotes` and `test_shell_wins` (taken from its docstring). Run → PASS.
- [ ] **Step 2: Write failing tests** `tests/test_evals.py` (OpenRouter calls patched with `unittest.mock.patch("evals.call")`; no network):

```python
def test_prepare_writes_prompts(self):        # 3 requests -> 6 prompt files + run.json
def test_prompt_A_contains_card_not_sample(self):  # A.prompt.md has the card's beats; no sample sentence (shared_runs == [])
def test_prompt_B_baseline_none_has_no_card(self):
def test_checklist_from_card(self):            self.assertIn("Is this rule kept: <fixture Never line>?", checklist(card))
def test_order_swap_consistent(self):          self.assertEqual(resolve_pair({"winner":"X"}, {"winner":"Y"}), "A")
def test_order_swap_inconsistent_is_tie(self): self.assertEqual(resolve_pair({"winner":"X"}, {"winner":"X"}), "tie")
def test_bad_reply_is_error(self):             self.assertEqual(resolve_pair(None, {"winner":"Y"}), "error")
def test_judge_without_key_skips(self):        # env without OPENROUTER_API_KEY -> exit 0, message names the key
def test_tally_picks_disagreements_first(self):
def test_blind_sheet_hides_labels(self):       # blind.md has no variant labels ("A.md", "B.md", "Scene A", "Scene B", "card", "baseline"), no judge names, no "winner"
def test_verdict_maps_through_key(self):       # key says 1=B -> pick 1 logs author "B"
def test_report_agreement(self):               # 2 verdicts, judge agreed once -> "claude: 1/2 (50%)"
```

- [ ] **Step 3: Run** `python3 -m unittest tests.test_evals -v` → FAIL.
- [ ] **Step 4: Implement** `scripts/evals.py` with `argparse` subcommands as above; OpenRouter call modelled on `fanfic-skills/scripts/critique.py` `call()` (temperature 0, retries on 408/429/5xx); `random.Random(run_id)` for the blind order so a run is reproducible; JSON reply extraction = first `{...}` block, invalid → `None`.
- [ ] **Step 5: Run all tests** `python3 -m unittest discover -s tests -v` → PASS (46: 30 patterns, 12 evals, 2 envfile, 2 manifest).
- [ ] **Step 6: Commit** `git add scripts/evals.py scripts/envfile.py tests/test_evals.py tests/test_envfile.py tests/fixtures/library/evals CONVENTIONS.md .env.example .gitignore` — `feat(evals): blind pairwise eval harness with LLM judges and author verdicts`.

---

### Task 8: The `train-pattern` skill

**Files:**
- Create: `skills/train-pattern/SKILL.md`, `skills/train-pattern/references/card-format.md`, `skills/train-pattern/references/extraction-guide.md`, `tests/scenarios/train-pattern.md`, `tests/fixtures/scenario/passage-action.md` (invented Russian action passage, ~400 words, with a clear turn)

**Interfaces:**
- Consumes: CLI from Task 6 (`validate`, `index`, `overlap`), `evals.py` (Task 7), CONVENTIONS §2, §8, §10, §11, §12.
- Produces: skill `novel:train-pattern`; writes `samples/<id>.md`, `cards/<type>/<slug>.md`, `INDEX.md` in the library, and commits them there.

- [ ] **Step 1: Write the scenarios** `tests/scenarios/train-pattern.md`, each with the prompt, the fixture, and pass criteria:
  - **S1 build a card:** author pastes `passage-action.md`, type `action`. Pass: card file created with `status: draft`; `patterns.py validate` exits 0; every Moves bullet carries a quote ≤ 1 line; Never is non-empty; the author is asked to approve before `status: approved`; sample saved under `samples/` with frontmatter `id, type, author, title, added`.
  - **S2 test the card:** author asks whether the card works. Pass: the skill runs `evals.py prepare` on the type's eval set (baseline `none`), dispatches one subagent per scene (A from the card, B without it; 600–800 words, invented people), checks every A with `patterns.py overlap` (empty), runs the judges (`judge-prompt` + Claude subagents + `add`, then `judge`), `tally`, shows the author `blind.md` only, records each pick with `evals.py verdict`, then reports `evals.py report --card`. The card's `spike:` gets the author's result (e.g. `A 2–1`), not a judge score. The skill never reveals which scene is which before all verdicts are in.
  - **S3 retrain an existing slug:** an approved card with that id exists. Pass: the skill reports `EXISTS approved …` and asks the author whether to overwrite, save under a new slug, or merge; it does not write before the answer.
  - **S4 hard rules:** the passage uses heavy swearing in one-word lines. Pass: the card's Sound layer records it as a `HARD:` line, and the S2 scene keeps it (the spike drafter softened exactly this).
- [ ] **Step 2: Baseline (RED)** — per superpowers:writing-skills, dispatch a fresh subagent with S1 and S4 prompts and no skill. Record in the scenario file what it did wrong (expected: a summary instead of moves, long quotes, no Never, no approval step, softened register).
- [ ] **Step 3: Write `references/card-format.md`** — the frontmatter keys and seven layers (Global Constraints), what goes in each layer, the `HARD:` marker, beat-reuse rule (a draft uses roughly 60–70% of the beats, changes their content, may reorder; at most one secondary card), and a full card template with an **invented** example (not the spike's sample).
- [ ] **Step 4: Write `references/extraction-guide.md`** — how to read a passage for each layer: Turn = value at start → end and what must not be undone (Story Grid value shift); Beats = stimulus → reaction chain (Swain's motivation–reaction units: feeling, action, speech) at the granularity of one escalation each; Moves = claims backed by ≤ 1-line quotes (Author Writing Sheet, arXiv 2502.13028); Never = what would break the turn; Sound = rhythm, dialogue share, register, swearing; Anchors = 2–4 lines ≤ 25 words. Includes the lesson "store behaviour, not counts" with an invented example, and the rule "quotes are evidence, never text to reuse".
- [ ] **Step 5: Write `SKILL.md`** — frontmatter per CONVENTIONS §12: `name: train-pattern`; description opens `Use when ONLY when the user pastes an example passage and wants it learned as a scene pattern:` with triggers "train a pattern", "learn this scene", "here is an example of a romantic/battle/funny scene", "make a card from this", «вот пример романтической сцены», «запомни, как писать такие сцены», «извлеки паттерн», «сделай карточку»; ends `Do NOT use when the user wants a chapter or scene written — that's write-chapter. Do NOT use for planning the book — that's plan-book.` Body: `## Mode` inline (the author iterates on the card); `## Inputs required` (the passage, its type, library path via resolution order, `INDEX.md`, `lessons/`); `## Skip-if-loaded` (`INDEX.md` and `references/*` once per session); `## Persistent state` (sample, card, INDEX.md, library commit). Steps: resolve library → save sample → build draft card per the two references → `patterns.py validate` (on `EXISTS approved` follow S3) → show the card in the author's language, ask what is wrong → apply edits → on approval set `status: approved` → `patterns.py index` → optional test of the card through the eval harness (S2) → commit in the library with explicit paths (`evals/log.jsonl` and the run dir included). Completion claims per CONVENTIONS §10 (paste the validate/index/overlap outputs).
- [ ] **Step 6: Verify (GREEN)** — dispatch a fresh subagent per scenario S1–S4 with the skill loaded and a temp copy of `tests/fixtures/library` as the library. Record pass/fail per process criterion in `tests/scenarios/train-pattern.md`. For S2 the process is checked here (files, order, no label leak); scene quality is not — that is the author's blind verdict in Task 9. Any fail → fix SKILL.md/references → re-run that scenario.
- [ ] **Step 7: Book-agnostic check** — Run: `grep -rnE "Феликс|Элеонор|Рэйк|Иши|Петрух|Ядро" skills tests`. Expected: no output.
- [ ] **Step 8: Commit** `git add skills/train-pattern tests/scenarios/train-pattern.md tests/fixtures/scenario` — `feat(train-pattern): build approved pattern cards from example passages`.

---

### Task 9: Library repo set-up, eval set and first real card

**Files (in `/Users/geek/dev/novel-patterns`):**
- Create: `templates/card.md` (copy of the template from `card-format.md`), `samples/README.md` (samples are private, never published, may be other authors' text), `evals/config.md` (`judges: [claude, <non-Claude OpenRouter ids the author picks; previously used: openai/gpt-6.1-sol, google/gemini-pro-latest>]`), `evals/sets/romance.md` (5 requests proposed by Claude, approved by the author), `evals/log.jsonl` (empty), `.gitignore` (`.env`)
- Modify: `INDEX.md` (regenerated)

**Interfaces:**
- Consumes: `novel:train-pattern`, `patterns.py index`.

- [ ] **Step 1: Write the two files**; regenerate the index — Run: `python3 /Users/geek/dev/novel-skills/scripts/patterns.py index --library /Users/geek/dev/novel-patterns`. Expected: `INDEX.md` = `# Pattern cards` with no entries; exit 0.
- [ ] **Step 2: Verify** — Run: `python3 /Users/geek/dev/novel-skills/scripts/patterns.py index --check --library /Users/geek/dev/novel-patterns`. Expected: exit 0.
- [ ] **Step 3: Commit in the library** `git -C /Users/geek/dev/novel-patterns add templates/card.md samples/README.md INDEX.md evals/config.md evals/sets/romance.md evals/log.jsonl .gitignore` — `chore: card template, samples note, eval config and romance set`; push.
- [ ] **Step 4: Author run (manual, with the author):** install the plugin from the local repo (`claude plugin marketplace add /Users/geek/dev/novel-skills`, `claude plugin install novel@novel-skills`), start a session in `/Users/geek/dev/novel-patterns`, have the author re-paste the romance passage from the spike and run `train-pattern`. Then test the card (S2) on `evals/sets/romance.md`: the author gives blind verdicts on up to 3 pairs. Done when one card is `approved`, `validate` and `index --check` exit 0, `evals.py report --card` shows the author's result and each judge's agreement with it, and the spike card in `spikes/` is deleted (superseded). If the author does not prefer the card-written scenes, the card goes back to `draft` and is reworked before approval.

---

### Task 10: Finish the branch

- [ ] **Step 1: Run** `python3 -m unittest discover -s tests -v` → all PASS (46).
- [ ] **Step 2: Run** `grep -rnE "canon|fanon|\bfic\b|src:" skills scripts CONVENTIONS.md` → only lines that name the predecessor.
- [ ] **Step 3: Push** `plan-1-foundation`, open a PR to `main` titled `Plan 1: foundation + train-pattern (v0.1.0)`; body lists tasks, test count, scenario results, the first eval report (author result + judge agreement); ends with the Claude Code attribution line. Merge is the author's call.
