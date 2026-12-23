---
name: localize
description: >
  Use when ONLY when the author wants a finished chapter, the title or the blurb in another language, or an
  edition brought up to date: "localize chapter 3", "make the English edition", "translate the chapter",
  "the Russian text changed, fix the editions", «сделай издания главы 3», «переведи главу»,
  «локализуй на французский», «обнови издания», «какие издания отстают». Do NOT use to improve prose in the
  book's own language — that's naturalize. Do NOT use to put a chapter on a site — that's publish.
---

# Localize

## Mode
Mixed. The market's decisions are an interview; each edition of a chapter is written by its own subagent, all
at once; fresh readers check them.

## Inputs required
- A chapter with `status: final` (`reconcile` sets it), its scene rows, `SERIES.md` → `editions:`.
- `editions/<lang>/SHEET.md` and `GLOSSARY.md`; for a new market, `bible/` and `bible/style.md`.
- `HARNESS.md` → `Localization`, if it exists.

## Skip-if-loaded
`SERIES.md`, `bible/style.md`.

## Persistent state
```
editions/<lang>/
  SHEET.md                  # the market's decisions
  GLOSSARY.md               # one rendering per name, term, saying, variable element
  <NN>/package.md           # title, blurb, tags of the book
  <NN>/ch<NN>-<slug>.md     # the edition, same file name as the draft
  <NN>/source/ch<NN>.md     # the exact text it was made from; written by edition.py only
```

`<scripts>` is `${CLAUDE_PLUGIN_ROOT}/scripts`; quote it, and resolve it as in CONVENTIONS §8 if it has no
`edition.py`. CONVENTIONS is [CONVENTIONS.md](../../CONVENTIONS.md). Run from the series root.

---

An edition is the same book written for another reader. **Plot, magic, characters and their ages, and the ending
are the same in every edition; how the reader meets them may change.** Nobody will proofread it by hand, so what a script
and a fresh reader can catch must be caught here.

| May change | How far |
|---|---|
| Voice: jokes, sayings, address, titles, money, measures | freely, to the same effect |
| Title, blurb, tags, chapter titles | freely |
| The hero's origin and references, when the bible marks them variable | as the sheet says, the same in every chapter |
| Look of a creature, food, ritual marked variable | name and look only; what it does and costs stays |
| Emphasis inside a paragraph | lightly; never a cut or a new event |
| Anything marked `fixed`, order of events, numbers that matter | never |

## 1. The market — once per language
`editions:` missing in `SERIES.md` → propose the list, get a yes. Then interview for each language with
[references/sheet.md](references/sheet.md): one question at a time, each with your recommendation, and only
what the bible does not already answer. Ask about all languages together where the question is the same.

Seed `GLOSSARY.md` from the bible: every character page and every page marked `variable` gets a row with its
`page`. The author may not read the language: explain each choice in theirs, and what it will make the reader
think of. Then `package.md`: title, blurb, tags; two or three variants of the title with a reason each.

## 2. Prepare
For each language:
1. `python3 "<scripts>/edition.py" prepare --lang <l> --chapter <N>`. It refuses a chapter that is not final.
2. `edition.py terms --lang <l> --chapter <N>`: bible pages without a row, and capitalised words the glossary
   does not know. These are candidates. Also read the chapter yourself for what has no capital: ranks, dishes,
   nicknames, sayings, puns, the hero's memories of home.

Show the new rows of all languages in **one** table (source · en · fr · es · why), get one yes, add them. No new
terms → no question. A name costs one row now and a replacement across the book later.

## 3. Write
One fresh subagent per language, together:

> Write the `<lang>` edition of `<source file printed by prepare>` to `<target>`. Read `SHEET.md` and
> `GLOSSARY.md` of this edition, the end of the previous chapter's edition, `bible/style.md`, and the pages of
> the people who speak: `<paths>`. What each scene is for: `<Point and Value of each scene row>`.
> Read a scene whole, then tell it again as a native author of this genre would, paragraph for paragraph: one
> paragraph for each source paragraph, scene breaks and images in place. Frontmatter: only `title:`, then the
> heading. Same facts, same order, nothing added or dropped. A joke must be funny here: if the wording cannot
> be carried over, build another on the same event, in the same place, about the same thing. Tension between
> two people stays as strong as it was; do not cool it down or explain it. Glossary targets exactly; never a
> word from `avoid`. If the original looks wrong, translate it as it is and tell me.
> Return only: jokes you rebuilt (old → new, in the author's language), and doubts about the original.

An odd place in the original is a question to the author about the original. It is never repaired in one edition.

## 4. Check, in this order
`$D` is a temporary folder per language.

1. `edition.py check`. `ERROR` → fix and run again until there is none. `look` → open the paragraph beside its
   source and decide; a missing number or a short paragraph is usually a lost clause.
2. **Native reader:** `readers.py prompt <edition> --check native --dir $D`; a fresh subagent answers in JSON;
   `readers.py add`, sort as in `naturalize` step 2, `apply`, and reread each joined sentence: a fix written
   for the quote alone can break the line around it.
3. **Said back:** `edition.py back --dir $D`; one fresh subagent: «`$D/back.prompt.md` is your whole task. Write to
   `$D/back.md`». Then `edition.py same --dir $D`; another fresh subagent answers in JSON;
   `readers.py add <source file> --check same --dir $D --reply …`. Whole chapter for chapters 1–3 of a new
   market; later `--blocks` with the card scenes, the last page and every `look` paragraph.
   The flags quote the original: open the edition at that paragraph. Fix what really changed; a slip made only
   when saying it back is dropped, with the reason.
4. After fixes, `edition.py check` once more. Commit the edition with its source file.

## 5. Report
Per language: the last `check` line; flags of both readers, fixed and dropped; jokes rebuilt; whether the native
reader guessed it was translated. `$D/back.md` is the edition in the author's own language: give its path, it is
the one way they can read it.

## When something changes
- **The chapter:** `edition.py status`, then for each stale edition `edition.py stale`. Redo **only those
  paragraphs**, then `prepare --refreeze`, `check`, and step 4.3 with `--blocks`. Refreezing first loses the list of
  what changed.
- **A rendering:** put the new one in `target`, the old one in `avoid`; `check` of every chapter then names each
  place to fix. For chapters readers have already seen, ask first.
- **The bible:** a changed fact changes the original chapter, and the editions follow it. A page turned from
  `variable` to `fixed` → compare its rows with the original.

## Rules
- Editions are never read as facts about the book (CONVENTIONS §1).
- One paragraph for one paragraph. The script can see nothing else.
- The ages of people in a romantic scene are never changed or blurred.
- Do not pretend the author is from the market: a pen name is fine, a false nationality is not.
- "The French edition is ready" means `check` printed `errors=0` after the last change and both readers ran.
