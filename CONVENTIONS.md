# Conventions

Shared rules for every skill in the `novel` plugin. When a SKILL.md says "follow the shared
conventions", it means this file. Ported from the predecessor plugin (`fanfic-skills`); what was kept,
rewritten or dropped is in `docs/port-notes/CONVENTIONS.md`.

---

## 1. Language

**The book is written in one language, `book_language` (default `ru`), set in `SERIES.md`.**

| Content | Language |
|---|---|
| Bible pages, plans, scene rows, chapter prose | `book_language` |
| Pattern cards: layer text | the language the author works in (usually `book_language`) |
| Anchor and evidence quotes in a card | **the sample's own language, never translated** |
| Conversation with the author, questions, reports, warnings | the author's language |
| Localized editions (EN, FR, ES …) | produced only by `localize`, from approved chapters |

**Editions are never read back as fact.** No stage reads an edition to learn what happened in the
book; the bible and the `book_language` chapters are the only source.

**Never silently switch languages.** If a skill is about to produce book text in a language other than
`book_language`, it says so first and asks.

---

## 2. Repos and config

Three kinds of repo, each with one job:

| Repo | Holds | Visibility |
|---|---|---|
| **skills** (this plugin) | skills, scripts, the card *format* and templates. No cards, no sample text | may be public |
| **patterns** (the library) | approved cards, pasted samples, learned lessons, eval sets and runs — shared by every book | private |
| **series** (one per series) | `SERIES.md`, the series bible and lines, then one folder per book | private |

**Why three.** Cards inside the plugin would ship one author's taste and other authors' text with a
public plugin; cards inside a series repo could not be reused by the next series.

**`SERIES.md`** sits at the series repo root. Its YAML frontmatter is the series config. Keys owned by
the training part of the plugin:

```yaml
book_language: ru
patterns_library: ~/dev/novel-patterns     # path to the library repo
patterns: [romance/closeness-under-task]   # cards this series may use, by id
default_patterns:                          # the card used when a scene names only its type
  romance: romance/closeness-under-task
```

`default_patterns` may name a tested request instead of a card: `humour: lesson/funny-scenes` is
`<library>/lessons/funny-scenes.md`. Planning keys (`title`, `promise_gap`, `line_gap`, `flat_gap`) are in
`skills/plan-book/references/files.md`. Later skills document their keys where they are defined.

**Finding the library.** First hit wins: the `--library` argument → env `NOVEL_PATTERNS` →
`patterns_library:` in `SERIES.md` at the cwd → the cwd itself, if it has both `cards/` and
`INDEX.md`. A `--library` or `NOVEL_PATTERNS` that names a missing folder is an error, never a
fall-through to the next source. `scripts/patterns.py` implements this order; skills never guess a path.

---

## 3. Provenance tiers

Every fact carries a tier. This is what stops generated prose from turning into "truth" that later
chapters build on.

| Tier | Meaning | Location | Who changes it |
|---|---|---|---|
| `bible` | Decided by the author | `bible/` | the author, directly or by approving a proposal |
| `planned` | In a plan, scene row or card choice, not yet written | `books/<NN>/plan/` | planning stages, author ratifies |
| `drafted` | Asserted by a chapter, not yet reviewed | `bible/drafted/` | `reconcile` writes; nobody reads it as fact |

**Rules:**
- A chapter never writes into `bible/`. New facts a chapter invents land in `bible/drafted/`.
- Promotion `drafted → bible` happens only when the author approves it, in `reconcile`.
- `write-chapter` reads as fact only `bible/` and earlier chapters whose new facts were reviewed.
- Facts derived by reasoning rather than read directly carry `(inferred)` whatever their tier.

**Why the wall matters.** A bible answers confidently by design. If chapter 3's inventions are written
straight into what chapter 7 reads as truth, every invention compounds, and drift grows with each
chapter — the same self-consuming loop that degrades models trained on their own output. The wall is
cheap; the author's review is the only way in.

---

## 4. Citation format

```
[bible: places/harbour.md#The east pier]   # an author fact
[plan: b01/outline.md#Arc 2]               # a planned fact
[draft: b01/ch03]                          # asserted by a chapter, unreviewed
[sample: sample-07]                        # evidence in a pattern card
(inferred)                                 # reasoned, not read
```

A chapter is identified across a series as `b<NN>/ch<NN>`; chapter numbers restart at 1 in each book.
A citation path is resolvable or it is not a citation.

---

## 5. Conflict severity

| Severity | Condition | Behaviour |
|---|---|---|
| `blocking` | Contradicts a `bible` fact | Stop. Ask the author: change the bible, or an error? |
| `warning` | Contradicts a `planned` fact | Report; the author decides. |
| `notice` | Asserts something the bible is silent on | Report in a batch. |

A deliberate change is legitimate; the fix is to change the bible first, with the author, and then
the chapter. What is not acceptable is *accidental* drift.

---

## 6. Honest silence

If the bible has no answer, say so. Never synthesise an answer from thin evidence and never file such
an answer back. An empty section reading "not decided yet" is correct and useful; invented filler is
worse than nothing, because every later stage treats bible pages as fact.

---

## 7. Harness and lessons

Two places hold learned rules:

| File | Holds | Written by |
|---|---|---|
| `books/<NN>/plan/HARNESS.md` | rules that hold for this book only | `refine-harness`, ratified by the author |
| `<library>/lessons/*.md` | rules that hold for any book: taste, drafting habits | `refine-harness`, ratified by the author |

`refine-harness` asks which kind each new rule is. **Every skill reads both if they exist**, after its
own instructions and before acting.

**Precedence:** `SERIES.md` (the author's explicit settings) > book `HARNESS.md` > library `lessons/`
> plugin defaults. A learned rule may never override a language setting, a tier rule or a gate: it
tunes *how* a stage works, never *whether* it runs.

**Scope:** learned rules are never written back into the plugin's SKILL.md files — one author's habits
must not leak into the plugin.

---

## 8. Locating the plugin's own files

| Reference | Resolved relative to |
|---|---|
| Markdown links inside a SKILL.md (`../../CONVENTIONS.md`) | that SKILL.md's own directory |
| **Paths in bash commands** | **the cwd — the project root** |

A bash command never uses `../../scripts/...`. Skills write `<scripts>/patterns.py`, and each SKILL.md
says that `<scripts>` is `${CLAUDE_PLUGIN_ROOT}/scripts`. Claude Code replaces that variable with the
real path only in the SKILL.md itself: it is not set in the shell, and it is not replaced in this file
or in references. Without an installed plugin, find the folder, first hit wins:

```bash
for d in .agents/scripts ~/.agents/scripts scripts; do
  [ -f "$d/patterns.py" ] && SCRIPTS="$d" && break
done
```

**The plugin is book-agnostic.** Skills, references and scripts hold what is true for every book:
methods, platform facts, lessons. Anything about one book — its title, characters, chapter ids, URLs,
the author's decisions, a run's results, verdicts on its sentences, sample passages — belongs in the
series repo or the library. A lesson learned on a real run enters the plugin as the rule plus an
**invented** example; the real case stays where it happened. Before committing a plugin change, grep it
for the current book's names.

---

## 9. Series and book scope

```
<series>/
  SERIES.md                 # config (§2) + one-paragraph series premise
  bible/                    # world, cast, facts — shared by every book (tier: bible)
  bible/drafted/            # facts asserted by chapters, awaiting review
  series/                   # series promise ledger, long lines, SERIES_ARC.md, IDEAS.md (ideas are not facts)
  books/<NN>/plan/          # this book's promises, lines, parts/arcs, chapters, scene rows, HARNESS.md
  books/<NN>/drafts/        # chapters: ch<NN>-<slug>.md
  books/<NN>/publish/       # SITES.md, LEDGER.md, sent texts, exports (publish)
  books/<NN>/cover/         # COVER.md, cover.jpg, cover-<lang>.jpg (cover)
  illustration/             # STYLE.md, characters/, world/, refs/, <NN>/chNN.md, images/<NN>/ (illustrate)
  editions/<lang>/          # market sheet, glossary, <NN>/ch<NN>-<slug>.md (localize)
```

A standalone book is a series of one: the same layout, one folder under `books/`. Each book records
the state it starts from (where the previous book left everyone) and the state it ends in.
Planning details (what each file holds) are owned by `plan-book`; `scripts/plan.py init` creates the layout.

**Fixed or variable.** The book is localized into several editions, so every page in `bible/` carries
`localization: fixed | variable` from the moment it is created. Fixed in every edition: events, chapter
order and numbering, the rules of magic, who the characters are, the ending. Variable: names, the look
of a creature, food or ritual, the hero's origin and references. `plan.py check` reports a page
without it.

---

## 10. Completion claims

**No completion claim without fresh evidence.** A skill's closing report is an assertion about files
on disk made by the model that just wrote them — the worst available witness. Before saying anything is
done, checked or clean:

1. **Identify** the command or read that would prove the claim false.
2. **Run** it, freshly and in full.
3. **Read** the whole output, exit code included.
4. **Verify** that the output supports *this* claim, not an adjacent one.
5. **Then** assert, and say what the evidence was.

| Claim | Evidence |
|---|---|
| "the card is valid" | `patterns.py validate <card>` exit 0, output pasted |
| "the index is current" | `patterns.py index --check` exit 0 |
| "the scene copies nothing from the sample" | `patterns.py overlap <scene> --sample <id>` printed nothing |
| "the author preferred the card" | `evals.py report --card <id>` output, from the author's logged verdicts |

Red flags in your own output: a hedge standing in for evidence ("should be", "looks fine"),
satisfaction before output ("Done!"), a count with no source, trusting an earlier turn. *Unchecked* is
a legitimate thing to report; it is always better than a confident guess.

---

## 11. Secrets: one `.env` at the project root

API keys live in **one** file, `.env` at the root of the repo the script runs from (the cwd, §8).
Scripts load it with `scripts/envfile.py` (`from envfile import load_env`); a variable already set in
the shell wins over the file.

| Key | Used by |
|---|---|
| `OPENROUTER_API_KEY` | `evals.py judge` — the non-Claude judges of `train-pattern`'s card test; `readers.py run` — outside `critics:` of the prose, if any; `image.py generate` — pictures |

A new key is added to this table and to the plugin's root `.env.example`, never to a skill folder.

**Before handing the author the first command that needs a key**, a skill:

1. Checks that `.env` is ignored: `git check-ignore -q .env` (exit 0 = ignored). If not, appends to
   `.gitignore` and says so:

   ```
   # secrets — API keys for the plugin's scripts (CONVENTIONS.md §11)
   .env
   .env.*
   !.env.example
   ```
2. If the repo has no `.env.example`, writes one listing every key in the table above with an empty
   value (names, never values).
3. Tells the author to copy `.env.example` to `.env` and fill in the key.

**Never** create `.env`, ask for a key in chat, or read, `cat` or print `.env`.

---

## 12. Skill metadata shape

Every `skills/<name>/SKILL.md` has the same shape, so the always-loaded description stays small and the
body stays focused.

**Description (frontmatter, always loaded):**
- Opens with `Use when ONLY when …` and lists trigger phrases in English and Russian. Under ~600
  characters.
- Ends with `Do NOT use when … — that's <skill>` clauses that **name the adjacent skill**.
- Never summarises the workflow: a description that lists steps makes the model follow the description
  and skip the body.

**Body** opens with four short sections, in order:

1. `## Mode` — `inline`, `subagent` or `mixed`, with a one-sentence reason. Inline when the author
   iterates on the output; subagent when the output is bounded and judged as a whole.
2. `## Inputs required` — every file the skill needs before it starts.
3. `## Skip-if-loaded` — inline skills only: files likely already in context, and what makes that copy
   stale.
4. `## Persistent state` — every file the skill writes. The output is the state; no separate session
   notes.

**References** live in `skills/<name>/references/<topic>.md`, linked from the body with a one-line
summary. SKILL.md → reference is the only chain; a reference never links to another reference (nested
references get read only partly).

---

## 13. Character depth threshold

**A character who is on the page more than fleetingly gets a page in `bible/characters/`**, built by
`develop-character`. Above the threshold is anyone who has a line of dialogue, appears in two or more
scenes, changes a scene's outcome, or is named and returns. Below it: the guard, the waiter, one
appearance with no act.

| Stage | A missing page for someone above the threshold |
|---|---|
| `plan-book` | `warning`: offer `develop-character` |
| `write-chapter` | `blocking`: build the page before writing their scene |

Depth is not exposition: the page is the planner's knowledge, and its reveal schedule decides what
reaches the reader.

---

## 14. One chapter per session; lookups outside it

Every call re-reads the whole conversation, so a session's cost grows with its length. Measured on the
predecessor: three chapters in one session cost about twice as much as three sessions, and re-reading was
72% of the spend.

- **One chapter, one session.** Everything a chapter needs is on disk, and `draft.py brief` collects it. If
  this session already wrote another chapter, say so and suggest a fresh one before loading anything.
- **Revisions in a fresh session too**, with only what `write-chapter` step 6 lists.
- **Lookups go to a subagent**: the question, the places to look, an answer of a few lines with exact quotes.
- **Several edits to one file go in one call.**
- Readers whose answers are checked against the text (`voice`, `facts`, `prose`) may run on a cheaper model
  where the host allows it. Prose is written by the session's model.

---

## 15. Published text

Readers remember what they read. `books/<NN>/publish/LEDGER.md` says what went out, per chapter and edition;
`release.py status` prints it.

| State | Meaning | What may change |
|---|---|---|
| **queued** | on a site's timer, the moment is ahead | anything, when the author asks; then upload again under the same moment |
| **live** | the moment has passed | typos only: a misspelt word, punctuation, a word split or joined |

- For a later chapter live text outranks the plan and the bible. A contradiction with it is `blocking`, and the new
  chapter gives way.
- One edition live makes the story fixed for all: the original and the other editions keep the same events.
- **Only the author makes text public.** A skill prepares and asks. A scheduled run stops before publishing.
- **How the text was made is said truthfully**, by whatever label the site has. No skill helps to hide it from a
  site, its readers or a detector.
