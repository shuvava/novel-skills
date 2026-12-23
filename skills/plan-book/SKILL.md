---
name: plan-book
description: >
  Use when ONLY when the author wants to plan an original book or the next part of one: "plan a
  book", "I have an idea for a novel", "outline the chapters", "plan the next arc", "check the plan",
  "write the synopsis", «давай спланируем книгу», «есть идея для книги», «разбей на главы»,
  «распиши сцены следующей арки», «проверь план», «напиши аннотацию». Do NOT use to deepen or create
  one named character — that's develop-character. Do NOT use to learn a scene from an example —
  that's train-pattern. Do NOT use to write chapter prose — that's write-chapter.
---

# Plan Book

## Mode
Inline. The author decides every layer; a wrong turn costs one question here and a rewrite later.

## Inputs required
- `SERIES.md`, `bible/`, `series/`, and `books/<NN>/plan/` of the current book, where they exist.
- `books/<NN>/plan/HARNESS.md` and `<library>/lessons/*.md` if they exist (CONVENTIONS §7).
- `<library>/INDEX.md` — before step 6 (library: CONVENTIONS §2).
- [files.md](references/files.md) — the format of every file below. Read it before writing any.

## Skip-if-loaded
Everything above, once per session. A file you or another skill changed since is stale.

## Persistent state
- `SERIES.md`, `bible/*.md`, `series/*.md`
- `books/<NN>/plan/`: `intent.md`, `promises.md`, `lines.md`, `outline.md`, `chapters.md`,
  `scenes/arc-<NN>.md`, `conflicts.md`, `choices.md`, `SYNOPSIS.md`

`<scripts>` is `${CLAUDE_PLUGIN_ROOT}/scripts`; quote it in commands. If that folder has no `plan.py`,
resolve it as in CONVENTIONS §8. CONVENTIONS is [CONVENTIONS.md](../../CONVENTIONS.md). Run every
command from the series root.

---

## The interview

- **One question per message, then stop.** Never a list of questions.
- **Every question carries your recommended answer** and one line of why, so the author can say "yes".
  Recommend something specific to this story, not the genre's default.
- **Look up facts, ask decisions.** What the files or the author already said is stated, not asked.
- **Dependency order.** Do not ask about a scene while the ending is open.
- If the author asks for options, give three that differ in kind, say which you would keep and why. If they want
  many, or have no idea yet, switch to `brainstorm` and come back with what survived.
- "Decide for me" → decide, show the whole layer, and still get one yes.
- **A layer is written to disk only after the author approves it**, and the next one starts after that.
- Talk and plan in plain words: a row the author would not say aloud to a friend («динамика доверия»)
  is drafted the same way later. Say what happens: «она даёт ему ключ от дома».

**Resume.** Find the first step whose file is missing or empty and say where you are starting. A
finished step is not asked again.

## Steps

### 0. Idea → `intent.md`
Read `series/IDEAS.md` and `SERIES_ARC.md` if they exist; a shortlisted idea is a candidate, still to be asked about.
Settle, in this order: book 1 of a series, a standalone, or a sequel · genre and what its reader comes
for · the hero, what they want, what in them stands in the way · the central conflict and who or what
pushes back · the ending · what the book is about under the plot · point of view and tense · length and
chapter size · serial or not · content limits.

Once the author names the first answer and a working title exists:
`python3 "<scripts>/plan.py" init --title "<title>" --language <book_language> --library <path>`.
It never overwrites. For a sequel, run it with `--book <N>`, then read `series/` and the previous
book's `outline.md` end state first: the end of book N-1 is the start of book N, and written
chapters outrank the plan when they disagree.

Keep asking *why now* and *what does it cost* until the central conflict cannot be solved by one honest
conversation or by walking away. Show the summary, run the **breaks reader** on it
([plan-readers.md](references/plan-readers.md)), and write the file after the yes.

### 1. Promises → `promises.md`
What the title, the genre and the first chapters make the reader wait for. For each: the scene the
genre owes them, and the chapter by which it must be paid. Three to seven; more means no one will feel
them. A promise that outlives the book goes to `series/promises.md`.

### 2. Bible → `bible/`
Only what the plot leans on: how the world's special rule works, **what it costs and what it cannot
do**, places, powers that be. Every page carries `localization: fixed | variable` (CONVENTIONS §9).
Then the cast: for every character above the depth threshold (CONVENTIONS §13), follow
`develop-character`, one at a time, main opponent and love interest first. The author's word is fact;
your proposal is not until they accept it. "Not decided yet" is a valid entry: `Shift` and `Reveal
schedule` are filled in after step 5.

### 3. Lines → `lines.md`, beats in `outline.md`
The main plot and each sub-line (romance, rivalry, mystery…). Each line gets its own beat sheet: start,
three to six turns, end. Rules:
- A line must be able to **fail**, and its turns must change the main plot at least twice.
- **Romance is a line, not a garnish.** Each beat shows what *both* want, and the love interest does
  something of their own will. A beat closed by a joke that undoes it is not a beat.
- Jokes are not a line. Mark where the book must be funny in the chapter rows.

### 4. Structure → parts in `outline.md`
The whole story in five sentences, approved first. Then each part: a paragraph and its **part card**.
Run the seven checks, writing one line of result per part, in [part-checks.md](references/part-checks.md) and fill the synopsis form in
[synopsis.md](references/synopsis.md): a field you cannot fill is a hole in the story. Run the breaks
reader on each part before showing it.

### 5. Chapters → `chapters.md`
One row per chapter for the whole book. Show it part by part. Before showing:
- Something **happens** in every chapter; two chapters in a row where the hero only reacts is one.
- The event that makes the central question urgent lands in the first tenth of the book.
- If the next chapter could open with one line summing this one up, merge them.
- Tension moves in waves: a peak, a cost, a rest that ends in a decision.
- An ending is a **cut** only when the reader would mind the worst outcome of that moment. Otherwise it
  is closed. No vague omens, no threat the next line cancels, no quota of cliffhangers.

Then run the checks (below), and go back to the cast: `develop-character` for anyone new above the
threshold, its cardboard check for the main three, their `Shift` and `Reveal schedule`. Offer the synopsis and annotation ([synopsis.md](references/synopsis.md)).

### 6. Scenes → `scenes/arc-<NN>.md`
**Only the next arc: 10–15 chapters**, ending at a part's end where one is near. Later arcs change once this one is written. Before a later
arc, read the written chapters and re-run steps 4–5 checks on what is left.

One block per scene. Every scene moves something from one state to another, has someone or something
pushing back, and has a **point**: what the reader understands at the end, with its *because*. Give
every act its cause: on the page («потому что…») or offstage («за кадром: …»).

**Cards.** For each scene pick `Type`, then `Card`: the type's entry in `default_patterns`, or a better
one from `INDEX.md` or the library's `lessons/`. A card shapes the moment inside the scene; the scene
still has its own event and point, and a lesson's word count is for that moment. Open the card and check that its turn fits the scene; a card forced onto the wrong
scene is worse than `none`. If the wanted card is not enabled, ask, then add it to `SERIES.md`.
- When a card or lesson was already used in this book, `New` names what this scene does that the
  earlier one did not: another way to win, another place, another kind of joke. Never a bigger copy.
- A fight's `Stake` is what is lost besides life. In a romance scene, `Partner acts`.
- `none` is allowed and needs no question. The check lists the types without a card; offer `train-pattern` before drafting.

## Checks

Run after steps 5 and 6, and after any change to chapters or scenes:

`python3 "<scripts>/plan.py" check --book <N>`

Exit 2 means the plan could not be checked: fix the named row and run again. For each finding, fix the
plan or ask the author, sorted by chapter, one at a time, with your recommendation. A deliberate break is
the author's choice: a row in `choices.md` with the key and their reason. **Never add a row there on your
own**, and never pad a chapter with a mention just to silence a check.

After step 6 also run the **conflict lint** and the **breaks reader**
([plan-readers.md](references/plan-readers.md)). No `blocking` conflict may remain.

## Completion report
What was approved, the last `plan.py check` output, the conflict count by severity, scene types without
a card, and the next step. A check that was not run is reported as not run (CONVENTIONS §10).

## Common mistakes

| Mistake | Instead |
|---|---|
| Six questions in one message | One, with your answer |
| Writing the layer, then asking | Show → yes → write |
| Agreeing with every idea | Say which is weaker and why |
| Scene rows for the whole book | The next arc only |
| `Value: спор → спор продолжается` | A state that changed: `чужие → сообщники` |
| Romance beat where only the hero acts | `Partner acts`, of their own will |
| Every fight won by breaking free | `New` says how this one is won |
| A finding silenced in `choices.md` unasked | Only the author accepts a break |
