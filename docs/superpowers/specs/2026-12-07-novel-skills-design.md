# Novel skills — design

Date: 2026-12-07. Status: draft for approval.
Target: a new, empty git repo (Claude Code plugin of skills) the author creates; `fanfic-skills` is not changed.

## 1. Intent and why

The author finished book 1 (a 69-chapter Russian fanfic, serialised on author.today) with the `fanfic-skills` plugin. Reader feedback: the book is boring; the romantic line went unnoticed; jokes and all three action episodes were weak. Diagnosis on the book itself:

- romance was planned to be denied: ~4 moments of 1–3 lines across 69 chapters, each closed by the narrator's joke; the girl had no actions of her own; nothing at stake;
- humour and action had no models of what "good" looks like for this author; rules described devices and counts, not how a scene works;
- the planning pipeline had no tracking of sub-lines, reader promises, or tension rhythm across the book.

The next book is **original** (no source text), and the author starts from a **one-line idea**. The new plugin must take that idea through planning to published chapters, and must let the author **teach it** how a given kind of scene (romance, battle, humour, …) should be written by pasting example passages.

## 2. Goals

1. Plan a whole original book from a one-liner, by interview.
2. Training: build reusable **pattern cards** from example passages; write scenes from them.
3. Planning-time and draft-time checks aimed at boredom: every line moves, every scene changes something, action has stakes, romance stays visible.
4. Keep what worked in `fanfic-skills` (naturalness edits, part checks, critics, publishing, translation, illustration), carried over only after review.

## 3. Non-goals

- Changing `fanfic-skills` or the published fanfic.
- Fine-tuning models (tried before, negative result).
- Generating the book without the author: every planning layer and every card is approved by the author.

## 4. Anti-goals (failure even if it "works")

- Scenes that retell the sample passage (copied beats, names swapped, or copied lines).
- A card treated as a soft suggestion: the drafter softens hard rules (in the spike, it softened the swearing the card required).
- Fanfic assumptions leaking in: canon tiers, `[src:]` citations to a source book, "fic" wording.
- The plugin containing anything specific to one book (plugin stays book-agnostic; lessons are written as rules + invented examples).
- A planning interview that asks what can be looked up, or several questions at once.

## 5. Constraints

- Language: books are written in Russian; author-facing text in book sessions is Russian. Skill files may be English (as in `fanfic-skills`).
- Claude Code skills (`skills/<name>/SKILL.md` + `references/`), plus small Python scripts where needed (as in `fanfic-skills/scripts`).
- Serial publishing, all editions at once: RU author.today, EN Royal Road, FR/ES Wattpad (proposed); chapter ~2–3k words.
- Cost awareness: a chapter costs ~$25 in the old pipeline; do not add heavy loops without need.
- Samples may be other authors' text: cards store **moves** and short anchor quotes, never long text; drafts must not reproduce sample sentences.

## 6. Approaches considered

| | Approach | Trade-off |
|---|---|---|
| A | Fork `fanfic-skills` with history, then strip fanfic parts | keeps every rule and its history; fanfic assumptions are spread across files and leak |
| **B** | **Empty repo; carry skills over one at a time after review (keep / rewrite / drop)** | clean, no fanfic leftovers; more work; lessons may be lost in transit unless each port is checked |
| C | New repo with only new skills; depend on installed `fanfic-skills` for the rest | least work; couples books to the fanfic repo, `reconcile`/`write-chapter` stay canon-bound — works against the why |

**Chosen: B** (author's decision). Mitigation for "lessons lost": each ported skill gets a port note listing which rules were kept, rewritten or dropped and why (see §9).

## 7. Decided by the author

1. Original book, planned from a one-liner by **interview**: one question at a time, each with Claude's recommended answer; author approves each layer before the next.
2. Pattern cards: a **card per pattern**, several cards per scene type; extracted from pasted passages; author approves the card before it is saved.
3. Cards store **moves** (the 7-layer card, §8.2). Validated by a spike: a romance card built from the author's sample, a new scene written from the card alone with new characters → author: "it works".
4. Pattern cards live in a **shared library** reused across books; each book enables/disables cards.
5. Clean repo, approach B.
6. Planning depth per arc (§8.5).
7. Sequels in one world: series level above books (§8.3).
8. Parallel localized editions RU/EN/FR/ES (author's earlier decision, project-ideas `localized-parallel-release`): bible marks fixed/variable now; `localize` in v1 (§8.7–8.8).
9. First book is free; no success metrics or reader-stats reading in v1.

## 8. Design

### 8.1 Skill inventory

| Skill | Fate | What changes |
|---|---|---|
| `plan-book` | **new** | steps 0–6 below, as interview; replaces `plan-story` + `plan-chapters` + `wiki-init` |
| `train-pattern` | **new** | passage → card → author approval → library |
| `develop-character` | rewrite | also *creates* original characters (want / need / wound / voice), not only deepens existing |
| `write-chapter` | rewrite | writes from scene rows + assigned cards; bible instead of canon; keeps dialogue intent, comic-register and joke-failure rules in book-agnostic form |
| `reconcile` | rewrite | audits a chapter against the bible + its scene rows + cards (adds card conformance, see §8.5) |
| `naturalize` | port | remove canon references; keep outside-readers critics |
| `wiki-lint` → `bible-lint` | rewrite | tiers become: author bible / planned / drafted-fact |
| `refine-harness` | port | learns from the author's edits; reader stats deferred (§11) |
| `localize` | **new** (replaces `translate`) | parallel localized editions RU/EN/FR/ES from one Russian manuscript (§8.8) |
| `publish` | port + extend | one release → every edition on its site at the same time (§8.9) |
| `illustrate`, `cover` | port | strip fanfic wording; logic unchanged |
| `brainstorm` | port | divergent ideas; used inside `plan-book` step 0 when the author asks for options |
| `ingest-source`, `plan-story`, `plan-chapters`, `wiki-init` | drop | their useful parts (layered expansion, part checks, conflict lint, breaks reader, synopsis) move into `plan-book` |

### 8.2 Pattern card (format)

One Markdown file per card:

```
---
id: romance/closeness-under-task      # <scene-type>/<slug>
type: romance                          # romance | action | humour | dialogue-conflict | … (open list)
source: sample-01 (author, title or "own text")
status: approved                       # draft | approved
---
1. Turn        value at start → value at end; what must NOT be undone
2. Cover       what task/plot event carries the scene; secrets/bookends
3. Beats       ordered chain, each beat a small escalation
4. Moves       claims, each with ≤1-line anchor quote as evidence
5. Never       hard prohibitions (checked)
6. Sound       sentence/paragraph rhythm, dialogue share, register, swearing — hard where stated
7. Anchors     2–4 short lines as examples (never to be copied)
```

Rules for use:
- **Never** and any Sound line marked hard are **hard rules**, checked at draft time.
- **Beat reuse limit:** a draft takes roughly 60–70% of the card's beats, changes their content and may reorder; it never reproduces anchor or sample sentences.
- A scene may combine one primary card and at most one secondary (e.g. romance inside action).

### 8.3 Shared library — three repos

| Repo | Holds | Visibility |
|---|---|---|
| skills (plugin) | skills, scripts, card *format* and templates; no cards | can be public; book-agnostic |
| patterns (library) | cards + pasted samples, shared by all books | private (samples may be other authors' text) |
| series (one per series) | series bible, series promise ledger and lines, then `books/<NN>/` each with plan, drafts, publish ledger; config listing enabled cards | private |

Why not fewer: cards inside the plugin would break book-agnosticism and ship copyrighted samples; cards inside a series repo can't be shared across series.

**Series support** (author's decision: sequels in one world). Two levels:
- **Series level:** bible (world, cast, facts), series promise ledger, long lines that cross books (e.g. the romance), `SERIES_ARC.md`. Every skill reads it.
- **Book level:** its own promises, lines, parts/arcs, chapter list, scenes, drafts. Each book records its start state (where the previous book left everyone) and end state.
- `plan-book` step 0 asks whether this is book 1 of a series or a sequel; for a sequel it reads the series level and the previous book's end state first. Series-level checks: a series promise or long line with no progress for a whole book.
- A single standalone book is a series of one; same layout.

- The library is a separate private git repo (e.g. `~/dev/patterns/`), path set in each book's config.
- Layout: `cards/<type>/<slug>.md`, `samples/<id>.md` (the pasted passage, kept private, never published), `INDEX.md` (one line per card).
- Book config lists enabled cards (`patterns: [romance/closeness-under-task, …]`) and the default card per type.

### 8.4 `train-pattern` flow

1. Author pastes a passage + names the type (and optionally a name).
2. Claude builds the card (7 layers, each claim backed by a quote).
3. Author edits/approves; card saved as `approved`; sample stored in `samples/`.
4. Optional spike: write a ~600–800-word scene from the card with invented people → author judges; verdict noted in the card.
5. Several samples of one type may be merged into one card or kept separate (author decides per case).

### 8.5 `plan-book` — pipeline (interview; author ratifies each layer)

```
0 Idea       one-liner → genre, reader promise, ending, length, serial or not
1 Promises   reader promises list + scenes the genre owes the reader (obligatory scenes)
2 Bible      world + original cast (via develop-character); author's word is canon
3 Lines      main plot + each sub-line (romance, rivalry, mystery, …): own beat sheet
4 Structure  lines braided into parts / 10–15-chapter arcs   (old Layers 1–2 + part cards)
5 Chapters   chapter list + tension map: waves, peaks, rests, chapter-end hooks
6 Scenes     per scene: value shift, goal/conflict/outcome, line(s) advanced, type + card
```

**Planning depth: per arc** (author's decision). Steps 0–5 cover the whole book down to the chapter list and tension map; step 6 (scene rows with cards) is done only for the next arc (10–15 chapters), before that arc is drafted. Book-level checks (promise ledger, line silence, flat stretch) run on the chapter list; scene-level checks (dead scene, unstaked action, romance visibility, card coverage) run per arc. A change to a later arc's chapters re-runs the book-level checks.

Carried over from `plan-chapters` (book-agnostic form): layered expansion with ratification, part card and the seven part checks, chapter-ending stakes rule, conflict lint, fresh-reader ("breaks reader") pass, synopsis/annotation.

New planning checks (warnings; a deliberate break is recorded as a choice):
- **Promise ledger:** every promise gets progress at least every N chapters and a payoff.
- **Line silence:** a sub-line absent from more than N consecutive chapters.
- **Dead scene:** a scene row with no value shift.
- **Unstaked action:** an action scene whose row names no stake beyond survival.
- **Flat stretch:** more than N chapters with no peak on the tension map.
- **Romance visibility:** the love interest has her/his own action in each romance beat.

### 8.6 Draft-time checks (`write-chapter` self-check and `reconcile`)

- Card conformance: turn reached and not undone; Never rules; hard Sound rules; beat reuse within limit; no sample sentences reproduced.
- Existing checks ported: point, precedent, who-knows-what, joke failure modes, naturalness, critics.

### 8.7 Bible: fixed vs variable

Every bible element (place, creature, food, ritual, name, the hero's origin and references) carries `localization: fixed | variable`. Fixed in every edition: events, chapter order and numbering, magic rules, characters, ending. Variable: names, cultural skin (creature names, food, rituals), the hero's origin and references, packaging. Set when the element is created (plan-book step 2, develop-character), checked by `bible-lint`.

### 8.8 `localize`

- The author writes once in Russian; `localize` produces EN, FR, ES editions in parallel.
- Per market: a localization sheet (how each variable element is rendered, voice notes) + a glossary (genre terms readers expect, e.g. qi, dantian, sect elder).
- Adaptation depth (author's earlier decision): use — packaging, voice, hero's origin and references; limited — cultural skin, emphasis within chapters; deferred — bonus scenes; never — anything marked fixed.
- No paid human review: automated checks only (glossary consistency, fixed elements unchanged, back-translation spot checks). Ported from `translate` where it fits.
- A fix to the Russian chapter or the bible flows to every edition.

### 8.9 `publish` — simultaneous multi-site release

- One release = chapter N in every language, each on its site, scheduled for the same moment: RU → author.today, EN → Royal Road, FR and ES → Wattpad (proposed; site per language set in series config, so it can change).
- One adapter per site behind a common interface (upload/schedule, edit, list published, annotation). author.today adapter ported; Royal Road and Wattpad adapters new.
- One ledger row per chapter × edition × site; a release is complete only when every edition is scheduled; a failure on one site is reported, never silently skipped.
- Before adding a site, check its rules on AI-assisted / AI-translated text (open question for Wattpad in the author's notes).

## 9. Porting procedure (approach B)

For each kept skill: copy → strip fanfic assumptions → write `references/port-notes.md` (rules kept / rewritten / dropped, with reason) → grep for `canon`, `fic`, `src:`, source-book paths → run on a small test book. Order: `train-pattern` and the library first (smallest, newest, validated by spike), then `plan-book`, `develop-character`, `write-chapter`, `reconcile`, then the rest.

## 9a. Calls made by Claude (author may override)

1. **Bible wall kept.** Drafts never write into the bible. `reconcile` lists new facts a chapter invented; the author approves each, and only then is it promoted into the bible (same promotion review as the old canon/fanon wall). `write-chapter` reads as fact only the bible and earlier approved chapters.
2. **No card for a scene type → warn, don't block.** `plan-book` step 6 marks the row `card: none` and lists uncovered types; `write-chapter` falls back to the ported generic rules (joke failure modes, dialogue intent, romance-as-scene) and offers `train-pattern`. A card-coverage report is shown before drafting starts.
3. **Port review by the builder**, done when the port note exists, the grep is clean and the test-book run passes. The author approves only new or rewritten skills (`plan-book`, `train-pattern`, `write-chapter`, `reconcile`, `develop-character`). `CONVENTIONS.md`, `HANDOFF.md` and `scripts/` are ported the same way, first, since every skill depends on them.
4. **Learned rules split.** Lessons that hold for any book (taste, drafting habits) live in the library under `lessons/`; book-specific ones stay in the book's `plan/HARNESS.md`. `refine-harness` asks which kind each new rule is.

## 10. Left to the builder

- Exact thresholds N in the planning checks (start with: promise progress ≤ 8 chapters, line silence ≤ 6, flat stretch ≤ 4; tune later).
- Script vs prompt for each check.
- File layout of a book project (mirror `fanfic-skills` where it fits: `plan/`, `drafts/`, `publish/`, `bible/` instead of `wiki/`).
- Test fixture: a small invented test book.
- Skill descriptions / trigger phrases.

## 11. Later iterations (not in v1)

| Item | When it's needed |
|---|---|
| `research` skill: sourced real-world facts / folklore into the bible | if the first book is the Japan idea (real facts) or Iron and Hills (Sidhe legends); first book not chosen yet |
| Reader stats from several platforms into `refine-harness` | after chapters are published and metrics are wanted |
