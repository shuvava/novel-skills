---
name: illustrate
description: >
  Use when ONLY when the author wants pictures inside the book, or the look of a character or the drawing style
  settled: "illustrate chapter 5", "picture for this scene", "character sheet for X", "the drawing style of the
  book", "make the pictures look like a film", «иллюстрация к главе», «нарисуй эту сцену», «как выглядит героиня на
  картинках», «стиль иллюстраций», «кадр как из фильма», «реалистичные иллюстрации», «промпт для картинки». Do NOT use for the book's cover — that's cover. Do NOT use to change who a character is —
  that's develop-character.
---

# Illustrate

## Mode
Inline. The author approves the style, each face and each picture by looking.

## Inputs required
- `illustration/`, where it exists; `SERIES.md` (`picture_look`, `pictures`, `image_autorun`); the chapter's row and
  text.
- `bible/characters/<name>.md` and the pages of the places in the shot.
- [files.md](references/files.md) before creating a file; [pitfalls.md](references/pitfalls.md) at the steps that name
  its lists, every time; [generation.md](references/generation.md) before the first round and for a new model.
- **With `picture_look: film`: [film.md](references/film.md)**, before anything is written.

## Skip-if-loaded
Bible pages and locked sheets. Never `pitfalls.md`: lists run from memory lose items.

## Persistent state
- `illustration/STYLE.md`, `characters/`, `world/`, `refs/`, `<NN>/ch<NN>.md`, `images/<NN>/ch<NN>.png`
- one picture line in the chapter, by `image.py place`

`<scripts>` is `${CLAUDE_PLUGIN_ROOT}/scripts`; quote it, and resolve it as in CONVENTIONS §8 if it has no
`image.py`. CONVENTIONS is [CONVENTIONS.md](../../CONVENTIONS.md). Run from the series root.

---

An image model remembers nothing. A face stays the same only if it is described **in the same words, in the same
order**, with the approved picture attached. So what never changes is locked and pasted, and only the scene is new:

| Layer | Changes | Where |
|---|---|---|
| Style | never within a series | `STYLE.md` |
| A face | new version when the face changes for good | `refs/<name>-v<N>-face.png` |
| A person (body + usual wardrobe) | new version when build, hair, or usual clothes change | `characters/<name>-v<N>.md` + `refs/<name>-v<N>.png` |
| A body alone (no wardrobe) | new version when build or marks change, wardrobe stays | `characters/<name>-v<N>-body.md` + `refs/<name>-v<N>-body.png` |
| A costume, thing, place, creature seen twice | by a new version | `world/<name>-v<N>.md` |
| The scene | every picture | `<NN>/ch<NN>.md` |

**Prompts are in English**, whatever the book's language; notes around them are in `book_language`. A looks decision
made for a picture is marked `[visual: <date>]` and stays here. If the author wants it true in the story, it goes to the
character's page by their word.

**Film or drawing** is `picture_look` in `SERIES.md`, one for the series:
- `film`: photorealistic frames, as if from a live-action film. Read `film.md`; where it differs from this page, it wins.
- `drawn`: any drawn or painted medium.
- No such line → ask once, before the style, and write the answer there. Changing it later makes every sheet a new
  version: a drawn sheet attached to a film prompt gives a drawing.

**Where to start:** no locked style → step 1, even if a chapter was asked for; say why in one line. Someone
recognisable without a sheet → step 2. Otherwise step 3.

## 1. Style
1. Three directions, a line each and why it suits this book; recommend one. If the author names a work they like, turn
   it into traits: line, colour, light, faces, backgrounds (film: grade, lens, light, dirt). **Never a title or an
   artist's name in a prompt.**
2. Write `locked-full`, `locked-short` and a test prompt: a neutral scene, one unnamed figure. No subject in the style:
   a style that mentions swords puts a sword in every picture.
3. Choose the model by comparing: the same test prompt on two or three, prices from `generation.md` first, with the
   cost of the whole book (pictures × rounds). Show them side by side with your verdict.
4. Rounds: change only what the author names. The style may be judged on the hero's face; then both lock together.

## 2. A person, a thing, a place

A character can have up to three sheets. Skip the body sheet until a scene needs it.

| Sheet | What | When |
|---|---|---|
| Face | head and shoulders, plain background, casting photo | film: first; drawn: rolled into the wardrobe sheet |
| Wardrobe | four views, usual clothes | always |
| Body | four views, era-appropriate minimal covering | only when a scene needs it: costume change, wound, state of undress, swim |

Close shots attach the face; full figures attach the wardrobe sheet; the body sheet is only for the cases
above. A new face or body starts a new `v<N>`; the wardrobe follows.

1. Read the bible: `Looks and habits`, `age`, relationships. Ask only what it leaves open, one at a time, with
   your recommendation. **Height against everyone already locked is always asked.**
2. Write both blocks and go through list **I** (a world element: **I10–I13** and **W**).
3. **Film:** the casting photo comes first (see [film.md](references/film.md)). 3–4 candidates from the same
   `locked-full`; the author picks one. Locked → `refs/<name>-v<N>-face.png`.
4. The wardrobe sheet: four views of one person (front, three-quarter, profile, face close-up), plain
   background, neutral expression, even light, in the character's usual clothes. Attach the first locked
   sheet as a style reference only. Locked → `refs/<name>-v<N>.png` and `characters/<name>-v<N>.md`.
5. **Body sheet** only if a scene needs it: same person, era-appropriate minimal covering (no zippers, no
   elastic, no synthetic weave — see `world/era.md`), front + three-quarter + profile + **back** view, all
   full body at the same scale, even light. The `locked-full` here has no `clothes` line; what covers the
   body is named in the `prompt` block, not in `locked-full`. Locked → `refs/<name>-v<N>-body.png` and
   `characters/<name>-v<N>-body.md`.
6. Rounds until the author says yes.

`world/era.md` says what this world does not have, item by item («no zippers, no phones, no ballpoint pens»).
It goes into every `AVOID:`. Make it at the first anachronism.

## 3. A chapter
1. **The moment.** The row's `picture`, or two or three candidates: what happens, an exact quote from the text, who is
   in it, what it gives away. One clear action, at most three recognisable people. Recommend one. A picture shows its
   turn to anyone scrolling past: say what it spoils.
2. Read the chapter for the place: who sits, who stands, what is on the table, what light.
3. Write the prompt in the order in `files.md`. Locked blocks are pasted, never adjusted. Go through list **S**.
4. `python3 "<scripts>/image.py" check illustration/<NN>/ch<NN>.md --model <id> --sheet <every sheet used>`.
   In a film series it also finds words that turn a photo into a drawing. Too long →
   cut scene adjectives, then background, then a minor person to `locked-short`, then drop someone. **Never cut a
   locked block, a position or a line of `AVOID:`.**
5. Generate as `ch<NN>-r1` (`generation.md`: who runs it, what it costs), and review.
6. The author's yes → copy the round to `images/<NN>/ch<NN>.png` and put it into the text:
   `image.py place --chapter <N> --image <file> --anchor "<exact quote>" --caption "<the moment, a few words>"`.
   The anchor must stand in the chapter once. If the text was edited since, ask where the picture goes.
7. `image.py clean --chapter <N>`, commit. Pictures go in **before** `localize`; later, every edition falls behind.
   A live chapter is refused.

## Reviewing a picture
Look at the whole, then **zoom in on every face, hand and held thing**, next to the sheet. The author will not name
everything; a second hero in the crowd is yours to find.

| Defect | Fix |
|---|---|
| wrong pose, place, size, a modern thing | a new round with a better `SHOT:` or `SCENE:` |
| wrong hair, face, colour | an edit of the picture, with the sheet attached |
| looks painted, waxy or posed, in a film series | the table at the end of `film.md` |
| an extra hand, a floating thing | an edit, once the author likes the composition |

**Once they like the composition, stop generating**: one labelled edit per defect, in the order of list **E**. Three
rounds on one defect → stop and say so. Tell what you found and what you propose in one message.

## Rules
- Locked means the author said yes. «Лучше» is not a yes.
- A locked block is never edited to fit a shot: use the short one, change the scene, or make a new version.
- `check` proves size and wording, not that the picture is good. Only eyes do.
