# Files of `illustration/`

`image.py` finds blocks by their fence tag, so `locked-full`, `locked-short` and `prompt` are part of the format.
Blocks are in English, everything else in `book_language`. `name` in prompts is one transliteration, fixed for good.

## STYLE.md

````markdown
---
status: draft            # draft | locked
version: 1
medium: drawn            # film | drawn, the same as `picture_look` in SERIES.md
model:                   # chosen by comparing
aspect_ratio: "3:2"      # film: "16:9" or "21:9"; pass it to every generate
resolution: 2K
---
# Style
Two sentences in the author's words: how the pictures should feel.

```locked-full
Style: <medium>; <line>; <palette>; <light>; <texture>; <how detailed>; <how it is framed>.
```

```locked-short
Style: <medium, palette and light in one line>.
```

```prompt
SHOT: <a neutral scene of this world, one unnamed figure, standing>.
<locked-full>
AVOID: text, watermark, signature.
```

## Rounds
| # | date | model | what the author said | what changed |
|---|---|---|---|---|
````

The blocks above are for `drawn`. A film's style block, casting photo and shot are in [film.md](film.md).

## characters/<name>-v<N>.md and world/<name>-v<N>.md

````markdown
---
name: Лея
prompt_name: Leya
status: draft
from: b01/ch01           # the first chapter this look is true for
to:                      # set when the next version is made
reference:               # illustration/refs/Leya-v1.png once approved
---
# Лея, облик 1

| feature | value | source |
|---|---|---|
| age as drawn | 27 | [bible: characters/leya.md] |
| height | half a head shorter than Mark | [visual: 2027-01-10] |

```locked-full
Leya: <marks that identify her at a thumbnail>, <age, build>, <face>, <hair>, <eyes>, <skin>, <usual clothes>, <usual thing>.
```

```locked-short
Leya: <three marks>, <age>, <usual clothes>.
```

```prompt
SHOT: Character reference sheet of one person on a plain light-grey background: full body front view, three-quarter
view, side profile, and a close-up of the face, the same person in all four, neutral expression, even light.
CHARACTER: <locked-full>
<style, locked-full>
AVOID: text, labels, other people, things not listed, scenery.
```

## Rounds
| # | date | model | what the author said | what changed |
|---|---|---|---|---|
````

A torn shirt or a wound is the scene's. A new version is for what stays: a scar, cut hair, ten years.
Two people who will stand together also get `refs/height-<a>-<b>.png`: both front views on one ground line, scaled to
their heights (S17).

## characters/<name>-v<N>-body.md

A second sheet for the same character, used when a scene needs the body without the wardrobe (a costume change,
an injury, a wound, a state of undress, a swim). The face is reused from the wardrobe sheet's face close-up
panel — do not regenerate it.

````markdown
---
name: Лея
prompt_name: Leya
status: draft
from: b01/ch03           # the first chapter this look is true for
to:                      # set when the next version is made
reference:               # illustration/refs/Leya-v1-body.png once approved
---
# Лея, тело, облик 1

| feature | value | source |
|---|---|---|
| age as drawn | 27 | [bible: characters/leya.md] |
| build | slim, narrow shoulders | [visual: 2027-01-10] |

```locked-full
Leya: <marks that identify her at a thumbnail>, <age, build>, <face>, <hair>, <eyes>, <skin>.
```

```locked-short
Leya: <three marks>, <age>, <build>.
```

```prompt
SHOT: Character body reference sheet of one adult person on a plain light-grey background: full body front
view, three-quarter view, side profile, and back view, all at the same scale; A-pose, arms slightly away
from the body, feet visible; <era-appropriate minimal covering, named in cloth not in modern cut>; neutral
expression, even soft daylight, no shadows on the wall.
CHARACTER: <locked-full>
<style, locked-full>
AVOID: text, labels, other people, props, modern clothing (no elastic, no zippers, no synthetic weave),
make-up, retouched skin, studio glamour, bodybuilder pose, looking into the camera, <era block>.
```

## Rounds
| # | date | model | what the author said | what changed |
|---|---|---|---|---|
````

The body sheet's `locked-full` has no `clothes` line and no `usual thing` — those live in the wardrobe
sheet. What covers the body in the picture is named in `SHOT:` (era-appropriate, named in cloth), with the
era block in `AVOID:` to keep modern cuts out. That way the body layer never drags a costume into a scene
it was not chosen for.

## world/era.md

A list of what this world does not have, item by item. Made at the first anachronism (W7). Pasted into
every `AVOID:` so the model stops guessing.

````markdown
---
era: <short name of this world>
---
# <Era name>

What this world does not have:
- <thing>: <what it would break in a picture, e.g. «a phone is a glass slab; nothing in the story uses one»>
- <thing>: <...>
````

A film series also adds render and glamour items to the `AVOID:` of every shot (see [film.md](film.md));
the era block is the world part, the film block is the medium part, both go in.

## <NN>/ch<NN>.md

````markdown
---
chapter: b01/ch05
model:
status: draft            # draft | placed
---
# b01/ch05
What happens, in two sentences. Why this moment, and what it does not give away.

> «The exact quote the picture stands after»

```prompt
SHOT: <who does what and where; everyone's posture; how far and from where we look>.
CHARACTERS:
Image 1 is Leya, the woman, as on her reference sheet. <locked block>
Image 2 is Mark, the man, as on his reference sheet. <locked block>
SCENE: <what each hand does and holds>; <faces>; <who wears what today>; <others: how many, where, ordinary faces>;
<the place, world blocks>; <light>; <mood>.
<style, locked block>
AVOID: watermark, signature, faceless or blank-faced people, anyone else with Leya's or Mark's face, <era block>.
```

## Rounds
| # | date | what the author said, what the review found | what changed (S7, E2…) |
|---|---|---|---|
````

`SHOT:` leads because an overloaded prompt loses its end.

## <NN>/ch<NN>-edit.md

One change per block, each with a label:

````markdown
```prompt 2
Edit Image 1. Make exactly one change: <the change, and where>. Keep everything else exactly as it is: <faces, eyes,
hair, and what earlier edits fixed>.
```
````
