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
