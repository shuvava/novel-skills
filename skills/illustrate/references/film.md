# Film: pictures that look like frames of a live-action film

For `picture_look: film` in `SERIES.md`. The test of every round: **would a stranger take it for a still from a film
that was really shot?** Real people, real cloth, real places, a real camera. Not a painting, not a game render, not
anime. `files.md`, the lists and the order of work stay; this page replaces what they say about a drawing.

## The style block

`medium: film` in the frontmatter of `STYLE.md`, `aspect_ratio: "16:9"` (or `"21:9"`: wider, more of a cinema, small on
a phone). A `21:9` picture is no use for a face alone.

````markdown
```locked-full
Style: a photorealistic still from a live-action film, shot on a real camera on location; <film stock or sensor look,
grain>; <lens habit: wide for places, 50 to 85 mm for people, shallow or deep focus>; <colour grade: two or three
colours by name>; light only from sources that exist in the scene; real skin with pores and small flaws, no
retouching; worn, creased, hand-made cloth; <how it is framed>.
```

```locked-short
Style: a photorealistic still from a live-action film, <stock>, <grade>, natural skin, real cloth.
```
````

- «Cinematic» alone gives a glossy poster. Name the camera's work: distance, height, lens, focus, where the light is.
- «8K, masterpiece, ultra-detailed, epic, stunning» pull towards a render. Leave them out.
- No film title, director or actor, as everywhere. Turn «like that film» into grade, lens, light, weather, dirt.
- The three directions differ in **grade, light and distance**, not in medium: for example cold and documentary, warm
  and lamplit, wide and misty.

## A person: casting, not drawing

1. **The face first.** One casting photo, head and shoulders, plain grey background, daylight from a window, neutral
   face, no styling. Three to four different faces from the same block, so the author picks a person, not a prompt.
2. Then the four-view sheet, with the chosen photo attached as `Image 1`. Approved → both go to `refs/`:
   `<name>-v<N>-face.png` and `<name>-v<N>.png`. Close shots attach the face, full figures the sheet.

What the block says instead of what a drawing would need:

| In a drawing | In a film |
|---|---|
| big eyes, perfect face | an ordinary, particular face: uneven brows, a crooked tooth, chapped lips, freckles |
| hair as a shape and a colour | how it is cut, by whom, how clean: «cut at home with a knife, dusty» |
| a costume | cloth, weave, wear and dirt, who mended it: «undyed hemp, patched at the left elbow» |
| a colour nobody has | a natural one. If the story needs it, say what it is: «pale grey, almost white irises» |
| the age as a word | the age in the body: height against an adult, hands, neck, wrinkles |

Beauty is allowed when the bible says so; it still has pores. Faces of one village are related, not copies.

```prompt
SHOT: Casting photo for a live-action film: head and shoulders of one person, facing the camera, eye level, plain grey
wall, soft daylight from a window on the left, neutral expression.
CHARACTER: <locked-full>
<style, locked-short>
AVOID: make-up, retouched skin, studio glamour, text, other people.
```

**Children and teenagers** look exactly their age: a child's proportions, a child's face, everyday covering clothes, a
neutral or story emotion. I9 is strict here, and stricter than in a drawing. An injury on a child is shown by a bandage,
dirt or a face, not by an open wound. Some services refuse realistic children: try the youngest hero on the model
**before** choosing it. A refusal is not argued with and not worded around; change the shot or the model, or tell the
author.

## A scene: choose the shot as a director

`SHOT:` begins with the frame, then who does what:

1. **Size:** wide (the place rules), full, medium (two people and what is between them), close (one face), detail (a
   hand, a thing).
2. **Camera:** height and place, tied to the room: «from the doorway, at the child's eye level», «low, behind the tiger».
3. **Lens and focus:** what is sharp and what is not.
4. **The caught moment:** mid-action, nobody looks into the camera, nobody poses.
5. **Light:** its source, side and colour: «one oil lamp on the table, from below left; blue dusk in the window».
6. **Air and dirt:** mist, smoke, rain, dust, breath in the cold, mud on the hems.

**Magic is filmed as if it stood on the set.** It has weight, throws its own light on faces, cloth and ground, and moves
dust, hair and water. Say which side of whom it lights and what stays dark. «Glowing aura», «energy swirls» and coloured
outlines give a game screenshot. A figure made of light is see-through and brighter than the scene behind it.

**A beast** is an animal: the real species it is built on, wet fur, weight on the paws, scale against a man. What is not
real about it is one or two features.

**A fight** is one instant with feet on the ground: who is off balance, where the blade is, what flies up. No speed
lines, no pose in mid-air unless the story lifts him there.

`AVOID:` for film, added to the era block: «illustration, anime, cartoon, 3D render, video game look, plastic skin,
retouched beauty, posing, looking into the camera, clean new costumes, glowing outlines».

## Reviewing a round

After the usual review, at full size:

| Sign that it is not a film | Fix |
|---|---|
| wax or porcelain skin, everyone beautiful | a new round: name two flaws of each face, «no retouching» |
| big eyes, small chin, hair in locks | the reference is a drawing, or the block has drawing words: clean them |
| costume from a shop | dirt, creases and mends by place; a better `locked-full`, as a new version |
| light from nowhere, a rim on everyone | name one source, and what stays in the dark |
| all sharp, nothing near or far | the lens and what is out of focus |
| a pose for a poster | the instant before or after, eyes on each other or on the thing |
| the same face on two people | casting photos of both, attached |

- **A drawing attached as a reference makes a drawing.** Never attach old drawn sheets to a film prompt.
- Edits smooth the skin a little each time: after two, compare the skin with the first round (see E6, E13).
- Look at it 400 pixels wide too: that is how a phone reader sees it. A night scene must still be read there.

A film-like picture can be taken for a real photo. Its caption names the scene, and a site that asks about AI images
gets a true answer (CONVENTIONS §15).
