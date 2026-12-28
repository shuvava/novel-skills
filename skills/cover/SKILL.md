---
name: cover
description: >
  Use when ONLY when the author wants the cover of a book: "make a cover", "book cover", "cover for the English
  edition", "check this cover", «сделай обложку», «обложка для книги», «обложка для английского издания», «подойдёт
  ли эта обложка». Do NOT use for a picture inside a chapter — that's illustrate. Do NOT use to upload it — that's
  publish.
---

# Cover

## Mode
Inline. The author looks at each round and says what to change.

## Inputs required
- `books/<NN>/plan/intent.md`, `SYNOPSIS.md`, `SERIES.md`; for an edition its `package.md`.
- `books/<NN>/publish/SITES.md`, if it exists: the sites the cover goes to.
- For painted art: `illustration/STYLE.md` and [generation.md](../illustrate/references/generation.md).

## Skip-if-loaded
All of the above, unless changed since.

## Persistent state
- `books/<NN>/cover/COVER.md` — names, direction, prompt, rounds
- `books/<NN>/cover/cover-r<N>.jpg` — rounds, deleted after approval; `cover.jpg`, `cover-<lang>.jpg` — approved

`<scripts>` is `${CLAUDE_PLUGIN_ROOT}/scripts`; quote it, and resolve it as in CONVENTIONS §8 if it has no
`cover.py`. CONVENTIONS is [CONVENTIONS.md](../../CONVENTIONS.md). Run from the series root.

---

**The text is set by `cover.py`, never drawn by an image model.** Models misspell names, and a cover with a wrong
letter in the author's name is waste. Text and background are separate, so each is changed without the other.

## 1. The words
One question at a time, with your recommendation; then copy them letter for letter.
- **Author:** the pen name for the reader. An edition may spell it in its own alphabet: ask once per language.
- **Title:** from `SERIES.md` or `package.md`. A long one gets a break where the sense breaks: `Соль\nи колокола`.
- **Bottom line:** series and number («Соль и колокола · Книга 1»), or nothing for a single book.

## 2. The direction
A cover tells a stranger the genre in one second, at the size of a stamp. Look up what covers of this genre look like
now on the sites in `SITES.md`, say what they share, then offer three with your recommendation:

| Direction | How | Cost |
|---|---|---|
| Typographic | a gradient or `parchment`, one emblem | free |
| Painted | art through `image.py`, text over it | paid rounds |
| The author's own picture | `--background file`; ask whether they have the right to use it | free |

**Emblem:** one thing from this book, not from its genre. Draw an SVG with a `viewBox`, plain shapes, one colour, no
text, and look at it alone first.

**Painted art.** A ```` ```prompt ```` block in `COVER.md`: the locked style, locked people if any, then:
- `picture_look: film` in `SERIES.md` → a frame from the same film: [film.md](../illustrate/references/film.md);
- one figure or thing, one feeling. Not a scene that needs the book to be understood; no turn of the plot given away;
- `--aspect-ratio 2:3`, the subject in the middle, the top third and the bottom tenth calm for the text;
- posture in plain words («stands»), and its opposites in `AVOID:`, with «text, letters, title, logo, watermark».

Models fill the frame even when asked for room. If pose and look are right but the head is too high, do not beg again:
put the picture smaller on a 2:3 canvas filled with its own sky and ground colours, blurred, and generate afresh with
that as `Image 1`, «blurred layout guide only, draw everything new». Then look along the old edges for a straight line
in mist or wall: that is the seam.

Money and who runs a round: as in `generation.md`.

## 3. Rounds
`python3 "<scripts>/cover.py" make --author "…" --title "…" --line "…" --background … --out books/<NN>/cover/cover-r1.jpg`

`make --help` lists the rest: `--ink`, `--scrim COLOUR` (soft bands behind text on busy art), `--no-frame`, `--font` and
`--font-title` (a file that **has this alphabet**; for a licence, ask where it came from), and the positions.

Every round, before the author sees it:
1. Look at it whole, then at each line of text enlarged: every letter present, in the right alphabet, no boxes.
2. Look at it 200 pixels wide. A title you cannot read there needs fewer words, a bolder font or more contrast.
3. Nothing on a face or a hand, nothing touching the frame.

Show it with one line on what you would still change. Change only what they name. Log the round in `COVER.md`: the
command, what they said.

## 4. Done
«Да, эта» closes it; «лучше» does not. Copy the round to `cover.jpg`, run `cover.py check` on that file with the limits
of each site (`--min 200x285 --max-mb 15`, from the site's own page today, not from memory), delete the rounds, commit.

**Editions:** the same art and layout with that market's words → `cover-<lang>.jpg`. If the market reads the picture
differently, `SHEET.md` says so: offer another one.

## Rules
- The author's name on the cover is theirs to give. Never guess it, never take it from an account or `git config`.
- No living artist's name, no other book's cover, in a prompt.
- "It fits the site" means `check` ran on this exact file now (CONVENTIONS §10).
- A site that asks about AI images gets a true answer (CONVENTIONS §15): note in `COVER.md` how the art was made.
