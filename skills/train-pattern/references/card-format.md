# Pattern card format

One card = one Markdown file at `cards/<type>/<slug>.md` in the library. `scripts/patterns.py validate`
checks everything on this page that can be checked mechanically.

## Frontmatter

```yaml
---
id: <type>/<slug>          # must equal the file path under cards/
type: <type>               # romance | action | humour | dialogue-conflict | … (open list)
source: <sample-id>        # or [sample-a, sample-b] when one card is built from several samples
status: draft              # draft | approved — approved only after the author says so
spike: "A 2–1 (2026-12-13)"  # optional: the author's blind result from the card test, never a judge score
---
```

The slug names the scene's **turn**, not its surface: `touch-not-taken-back`, not `bicycle-repair`.

## The seven layers

Headings exactly as below, in this order. Every layer has at least one `- ` bullet.

| Layer | What it holds | Test of a good line |
|---|---|---|
| `## 1. Turn` | value at the start → value at the end; what must not be undone | Could a reader say what changed? |
| `## 2. Cover` | the task or plot event that carries the scene; secrets or bookends | Does the scene have a job besides its feeling? |
| `## 3. Beats` | ordered chain; each beat one small escalation (stimulus → reaction) | Remove a beat — does the next one still follow? |
| `## 4. Moves` | claims about *how* it is written, each with a quote of at most one line | Is there a «quote» that proves it? |
| `## 5. Never` | prohibitions that would break the turn | Would breaking it kill the scene, not just change it? |
| `## 6. Sound` | rhythm, paragraph length, dialogue share, pace of charged moments | Lines starting `HARD:` are rules, the rest is description |
| `## 7. Anchors` | 2–4 short lines from the sample, at most 25 words each | Examples of the sound — never text to reuse |

## Hard rules

Hard rules are every line of `5. Never` plus every `6. Sound` line that starts with `HARD:`.
`patterns.py hard <card>` prints them. They are checked on every scene written from the card.

**A hard rule is stated hard.** Write the shape and the place, never an allowance:

- wrong: `заряженные моменты можно растягивать`
- right: `HARD: каждый заряженный момент — отдельный абзац: что он видит → ответ тела → как прячет`

**Voice is not the scene.** How the sample's characters talk — swearing, slang, dialect, a drunk
drawl, a narrator's quirks — belongs to those characters, not to the scene type. Another book's
characters will speak differently in the same kind of scene. Keep it out of `HARD:` lines and add
one Sound line: `голос и манера героев — из их карточек голоса`. Note the voice for the author's
character cards. Put a register into the card only when the author says it belongs to the scene
type itself.

## Using a card in a draft

- A draft takes roughly 60–70% of the beats, changes their content and may reorder them.
- It never reproduces sample sentences: `patterns.py overlap <scene> --sample <id>` must print nothing.
- A scene uses one primary card and at most one secondary (romance inside action).

## Template (invented example)

```markdown
---
id: humour/plan-that-explains-itself
type: humour
source: sample-example
status: draft
---

## 1. Turn
- герой уверен в своём плане → план рушится, а он объясняет, что так и задумывал

## 2. Cover
- бытовое поручение (купить, донести, починить), которое надо выполнить к сроку

## 3. Beats
- герой излагает план с важностью генерала
- первая мелочь идёт не так — он её «учитывает»
- вторая мелочь — он меняет план на ходу и хвалит себя за гибкость
- всё рушится публично
- он с достоинством объявляет, что это и была цель

## 4. Moves
- пафос о пустяке: «операция по доставке батона началась в 8:00»
- оговорка, которая его выдаёт: «как опытный стратег… и, в общем, случайно»

## 5. Never
- не объяснять шутку после неё
- герой не признаёт провал вслух

## 6. Sound
- короткие доклады-фразы, как в рапорте
- HARD: провал — одной короткой фразой, объяснение героя — длинной

## 7. Anchors
- Операция по доставке батона началась в 8:00.
- Так и было задумано, сказал я батону.
```
