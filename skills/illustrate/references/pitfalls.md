# Pitfalls

Each line cost the predecessor at least one paid round. Name the id in the rounds table.

## I — a locked look
- **I1** What identifies the person at a thumbnail comes first; then age, build, face, hair, eyes, skin, clothes, thing.
- **I2** Only what can be drawn: «a thin white scar through the left eyebrow», not «battle-worn».
- **I3** No expression in a look: «narrow eyes», not «suspicious eyes». The mood belongs to the scene.
- **I4** Tie a colour the style would lighten to another one: «irises as dark as his hair».
- **I5** Do not name what should not show: «ears hidden by hair» draws ears. Say what covers them.
- **I6** A comparison is taken literally: for eyes «like mother-of-pearl» name the property, «shifting rainbow colours».
- **I7** «A tiny scar» comes out large. Leave barely visible things out.
- **I8** Use the model's own words for hair and cut: «sidelocks», «blunt fringe».
- **I10** Clothes name what a model would guess: sleeves, how it closes, what is over what, neck, cuffs.
- **I11** A uniform for men and women shares colour and details, not the cut.
- **I12** What a picture adds and nobody asked for (laces, a belt) goes into the block, or it changes every time.
- **I13** A changed draft block is changed in every file it was pasted into: `check` with every sheet.

## B — a body sheet

A body sheet exists so a character can be re-clothed, injured, or undressed without losing identity. The
body is what stays; the costume and the mood change.

- **B1** Reuse the face from the wardrobe sheet: the wardrobe sheet's face close-up panel is the same face.
  If they drift, fix the body, not the wardrobe.
- **B2** Minimal covering is era-correct, not modern. "Shorts" gives elastic and zippers. Name the cloth
  («undyed linen loincloth», «simple linen bandeau and short wrap»); add the era block to `AVOID:`.
- **B3** Same scale and same even light as the wardrobe sheet. Otherwise the model resizes the character.
- **B4** Back view is for the body sheet; the wardrobe sheet keeps the face close-up as its fourth panel.
  The face is locked in the casting photo or the wardrobe; the body sheet's job is build and posture.
- **B5** Skin texture on the body sheet is the same lighting test as the casting photo. After two edits
  compare with `E6`; smooth skin on the body means smooth skin everywhere.
- **B6** The body sheet's `locked-full` has no `clothes` line. What covers the body in the picture is named
  in the `prompt` block, not in `locked-full`; otherwise it follows the character into scenes.

## W — the world
- **W1** Read what the bible says of a place before inventing its furniture.
- **W2** Draw what a visitor would see, not how it works inside.
- **W3** Name the things and shut the door: «silver cups; no animal heads».
- **W4** A creature that appears twice has its own sheet.
- **W5** A thing on a wall needs what holds it: «brass sconces, each with a glass globe».
- **W6** Two rounds could not get a thing right in words → draw it alone and attach it.
- **W7** «No modern things» stops nothing. Name them: phone, zipper, ballpoint pen.
- **W8** Say what the writing looks like and ban the wrong kind: «small angular signs, never Latin letters».

## S — a scene, before `check`
- **S1** Posture for everyone: seated, standing, on all fours. «Reaches over» makes a seated person stand.
- **S2** What does the place forbid? In a silent hall nobody stands on a table.
- **S3** Tie positions to the room, not to the camera: «one step higher than he is».
- **S4** Name the point of contact: «the quill touches his back, not his head».
- **S5** Each hand has one job. When two people touch: «each person has exactly two hands».
- **S6** Two actions for one hand → drop one. Do not give her a second quill.
- **S7** Name what is held, or a pen and a phone appear. A book has «a blank cover».
- **S8** Similar clothes are tied to the wearer: «Mark wears the grey coat, Leya the blue one».
- **S9** Others are dressed too, or they come in suits.
- **S10** Adults or writing in the shot → the full era block, never the short one.
- **S11** «Small in the distance» gives a dwarf. Say where they stand, and «normal human scale».
- **S12** Choose a camera that has the main thing in the frame.
- **S13** Others have «ordinary faces (drawn: simply drawn), not resembling Leya or Mark», a number and a place. «Blurred» gives
  faceless dolls.
- **S14** Ban doubles: «anyone else with Mark's face», «no other black-haired man».
- **S15** Someone planted for later is small and does only what the text says.
- **S16** A scene never argues with a look: a hood hides the hair, the hair does not change.
- **S17** Height comes from a height picture, attached last («copy only their relative height»), and a landmark: «Leya is
  shorter: the top of her head is level with his mouth». Words alone lose.
- **S18** A held thing is gripped: «between thumb and fingers». Paper shows «its blank back».
- **S19** A lunge always arrives. If the dog must not reach the bone, put the bone a step away from the fence.

## E — edits
- **E1** Edits fix details. Pose, size and place need a new round.
- **E2** One change per edit. Given three, the model makes one.
- **E3** Order: limbs and furniture, then gaze, then colour.
- **E4** An edit redraws everything: name what must stay, and compare with the best earlier round.
- **E5** What an edit spoiled elsewhere can be copied back from the good round with ImageMagick and a soft mask. A face
  the model never sees cannot drift: cut out the bad corner, edit only that, paste it back.
- **E6** After a chain compare the saturation with the first round (`-colorspace HSL -format "%[fx:mean.g]" info:`) and
  bring it back with `-modulate`.
- **E7** A gaze on a small face hardly changes. If it matters, put it in `SHOT:` from the start.
- **E8** A whole sheet as reference is copied whole. Changing the clothes → attach only the face.
- **E9** Three rounds on one thing: stop adding words. Edit, accept, or ask.
- **E10** A round that got worse is thrown away, not repaired.
- **E11** Recolouring one flat area is a job for ImageMagick, not for the model.
- **E12** «Wide honest eyes» undoes narrow ones. When mood and look fight, ask which wins.
- **E13** After three or four edits start afresh, with everything learned written into `SHOT:`.
