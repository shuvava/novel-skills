# Plan files

Keys, column names and field names stay in English: `plan.py` reads them. Values are in `book_language`.
The value of `Type` is English too. A literal `|` inside a table cell is written `\|`. An empty cell is `—`.

## SERIES.md

Frontmatter only holds settings; the premise goes below it in one paragraph.

```yaml
title: "Соль и колокола"
book_language: ru
patterns_library: ~/dev/novel-patterns
patterns: [romance/closeness-under-task]     # cards this series may use
default_patterns:                            # scene type → card, or lesson/<name>
  romance: romance/closeness-under-task
  humour: lesson/funny-scenes
promise_gap: 8      # optional: chapters a promise may go without progress
line_gap: 6         # optional: chapters in a row a line may be absent
flat_gap: 4         # optional: chapters in a row without a peak
editions: [en, fr, es]      # localized editions, by language code (localize)
chapter_words: 2000-3000    # checked on every draft
naturalness: review         # review | auto-safe | off (naturalize)
critics: [claude]           # readers of the prose; an OpenRouter model id adds an outside one
picture_look: film          # film: frames as from a live-action film | drawn (illustrate)
pictures: planned           # planned: chapters with a `picture` cell | every (illustrate)
image_autorun: false        # true: Claude may run agreed picture rounds, which cost money (illustrate)
```

Fill `patterns` and `default_patterns` once, at the start of step 6: propose the whole list, get one yes. A `lesson/<name>` entry is
`<library>/lessons/<name>.md`: a tested request instead of a card.

## Bible pages — `bible/<topic>.md`, `bible/characters/<name>.md`

```yaml
---
tier: bible
type: world            # world | place | faction | rule | character
localization: fixed    # fixed | variable, see CONVENTIONS §9
---
```

A rule page has three headings: what it does, **what it costs**, **what it cannot do**.

## intent.md

Headings: Premise (one sentence) · Reader and genre · Hero (wants, what stands in the way) · Central
conflict · Ending · Underneath (what the book asks) · Telling (point of view, tense, chapter size,
length, serial or not) · Limits · Start state (sequels: where the last book left everyone).

## series/SERIES_ARC.md and series/IDEAS.md

`SERIES_ARC.md`: `## Destination` (what is true when the series ends), then a table with `book`, `start state`,
`end state`. The end of one book is the start of the next. The next one or two books in detail, later ones a line
each. What is planted in one book and paid in another is a row of `series/promises.md`.
`IDEAS.md` belongs to `brainstorm`: candidates, never facts.

## promises.md and series/promises.md

| id | promise | owed scene | payoff by |
|---|---|---|---|
| P1 | Лея вернётся в город, который её выгнал | она входит в ворота, и её узнают | гл. 30 |

Book ids start with `P`, series ids with `S`.

## lines.md and series/lines.md

| id | line | type | start | end |
|---|---|---|---|---|
| main | Лея ищет, кто продал колокол | main | изгнана | называет имя вслух |
| ferry | Лея и паромщик | romance | не верит ему | отдаёт ему свою долю |

`id` is short Latin. Each line's beats go in `outline.md` under `## Lines`.

## outline.md

`## Story` (five sentences) · `## Lines` (a beat sheet per line) · `## Parts` (per part: `### Part N —
title (ch1-ch9)`, a paragraph, the card from part-checks.md) · `## End state` (where everyone is on the last
page; the next book starts here).

## chapters.md

| ch | title | pov | event | change | lines | promises | tension | ending |
|---|---|---|---|---|---|---|---|---|
| 1 | Соль | Лея | её лодку забирают за чужой долг | она должна тому, кого презирает | main, ferry | P1 | 3 | cut: паромщик называет её настоящее имя |
| 2 | … | Лея | … | … | main | P1 | 4 | closed |

- `ch` runs from 1 without gaps, in every book.
- `event` happens on the page. `change` is the situation after it.
- `lines`, `promises`: ids of what the chapter **moves**, not mentions. `P1=paid` marks the payoff,
  `ferry=closed` the end of a line.
- `tension` 1–5; 4 and 5 are peaks.
- `ending`: `closed`, or `cut: <the moment>`. The next row opens with its continuation.
- Where the chapter must make the reader laugh, say so in `event`.
- An optional last column `picture` names the moment to draw, where a chapter gets a picture. `publish` waits for it.

## scenes/arc-NN.md

```markdown
### ch03.1 — Паром ночью

- **POV:** Лея
- **Present:** Лея, Паромщик
- **Setting:** паром, туман, час до смены стражи
- **Goal:** переправиться, не назвав имени
- **Conflict:** паромщик знает цену молчания и просит больше
- **Outcome:** она платит правдой
- **Value:** чужие → сообщники
- **Point:** он не спросил, кто её ищет, потому что уже знал
- **Lines:** main, ferry
- **Type:** romance
- **Card:** romance/closeness-under-task
- **New:** —
- **Stake:** место на последнем пароме
- **Partner acts:** гасит фонарь сам, до её просьбы
- **Because:** за кадром: он видел объявление о розыске
- **Depends on:** [bible: places/ferry.md#Цена]
```

`Type`, one or two of: `romance`, `fight`, `action` (chase, escape, stealth), `humour`, `argument`,
`discovery`, `choice`, `work`, `rest`, `farewell`. Another short English word is allowed when none fits.
`POV` is spelled as in the chapter row. `Present` lists everyone in the scene above the depth threshold
(CONVENTIONS §13), spelled as `name:` on their page or by a part of it no one
else has; the drafter is given exactly these pages.

Required: POV, Goal, Conflict, Outcome, Value, Point, Lines, Type, Card, Present. `Stake` for `action` and
`fight`. `Partner acts` for `romance` and `romance-moment`. `New` when the card was used before.
`Card` takes one primary and at most one secondary, separated by a comma, or `none`.

## conflicts.md

| severity | scene | conflict | bible or text says | plan says | resolution |
|---|---|---|---|---|---|

## choices.md

| key | reason |
|---|---|
| `line-silence:ferry:ch09-ch16` | он в тюрьме; читатель должен соскучиться |

The key is copied exactly from `plan.py check`. If a later change moves the finding, its key changes
and the author is asked again.
