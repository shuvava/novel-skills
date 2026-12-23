---
name: brainstorm
description: >
  Use when ONLY when the author wants many ideas before choosing one: "brainstorm", "give me ideas", "what if…",
  "what could the next book be", "where is this series going", «давай придумаем», «накидай идей», «а что если»,
  «идеи для книги», «куда идёт серия». Do NOT use when the author has picked an idea and wants it planned — that's
  plan-book. Do NOT use to deepen one character — that's develop-character.
---

# Brainstorm

## Mode
Inline. The author pushes back, joins two ideas, kills a third; that conversation is the work.

## Inputs required
- `series/IDEAS.md`, `series/SERIES_ARC.md`, `series/promises.md`, `bible/`, `SERIES.md`, where they exist.
- `HARNESS.md` and `<library>/lessons/*.md`, if they exist (CONVENTIONS §7).

## Skip-if-loaded
All of the above, once per session, unless changed since.

## Persistent state
- `series/IDEAS.md` — live and killed ideas
- `series/SERIES_ARC.md` — destination and the ladder of books, when there is more than one book

CONVENTIONS is [CONVENTIONS.md](../../CONVENTIONS.md). Files are in `book_language`; talk in the author's. No
series folder yet → ask where it should live before the first write. `plan.py init` later keeps both files.

---

`plan-book` narrows: one question at a time, towards a decision. This is the stage before it: many ideas, most of
them killed, nothing decided. An idea is not a fact: it never goes into `bible/`, and no chapter is written from it.

## 1. Ask first
What do they already have: an image, a hero, a scene, a book they wish existed? Add yours after. If you propose and
they react, it becomes your book. When they are dry, or say «накидай», give **five to seven that differ in kind**:
another hero, another trouble, another tone. Not one idea in seven coats.

## 2. An idea has a consequence
«Он целует её» is a picture. Write ideas like this:

> **Что если** он целует её → **и тогда** ей выбирать между ним и присягой → **и это меняет** его место в ордене навсегда.

No «и тогда» means it is not an idea yet: keep asking.

Where ideas come from, best first:
1. What the author already said, half-said, or laughed at.
2. In a series: promises still open in `series/promises.md`, and what the last book cost.
3. What the bible leaves undecided. Nothing has to be broken to use it.
4. One step from a character's `Would never do`.
5. The world's rule: who would abuse it, who would be ruined by it, who would sell it.

## 3. Take a position on every idea
**Agreeing with everything is how this stage fails.** Thirty welcomed ideas leave the author the sorting they
came for. Say aloud:
- «Из этих двух я бы оставил вторую, потому что…»
- «Это номер 4 в другой шляпе».
- «Он выходит из этого тем же, кем вошёл».
- «Это решается одним честным разговором».
- «Это видели сто раз. Что здесь ваше?»
- «Хорошая сцена, но книги под неё нет».

**They kill, you propose.** «Оставим всё» → name the ones you would strike and why, and ask once. Until they answer,
nothing moves to `Killed`.

Two weak ideas often make a strong one. Keep the trail: `4 + 9 → 12`.

Check against the bible in one line and go on: «мешает: она в это время в столице [bible: characters/anna.md#Knows]».
A clash is noted, not settled here. Before an idea is shortlisted, really read the pages it leans on, and mark it
`checked`. No bible yet → nothing to check, no mark.

## 4. More than one book
Settle the **destination** first: what is true when the series ends. It makes every idea judgeable: does it move the
hero there, or cost them something on the way? Then the ladder: book N ends where book N+1 starts. The next one or
two books in some detail, the rest a line each; a detailed book 7 is thrown away when book 2 changes.
What one book plants for another is a row of `series/promises.md`: offer it, `plan-book` writes it.

A single book needs no ladder.

## 5. Write down
After the author has reacted, to `series/IDEAS.md`; headings and states in English, ideas in the book's language.

```markdown
# Ideas

## Live
| # | about | idea (что если → и тогда → и это меняет) | state | from |
|---|---|---|---|---|
| 12 | book 1 | … | shortlisted, checked | 4 + 9 |

## Killed
| # | idea | why | date |
|---|---|---|---|
```

`about`: a book, the series, a scene, or `—`. `state`: `raw` with the date it came, `discussed` (the author argued about
it), `shortlisted`, `taken`; add `checked` when the bible was read for it. **Killed ideas stay with the reason**, or they come back next time. A `raw` one nobody
returned to in a month: propose killing it.

## 6. End
Three lines: what is shortlisted, which one you would take and why, what is still weak in it. Then offer
`plan-book`, which asks about it from the start. Never write `intent.md` here, however sure the author sounds.
