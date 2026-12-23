# The market sheet — `editions/<lang>/SHEET.md`

A table `decision | rule | example`, then two short parts: **What this reader likes** (what to turn up inside a
paragraph) and **Settled** (rules learned later). Examples are invented or from this book. The writer and
the native reader both get this file, so keep it to one page.

## Questions

| Decision | Recommend |
|---|---|
| Which readers | one country's usage; do not mix |
| Names | keep the sound, in letters this reader can say; replace a name only when it is unreadable or funny by accident |
| Short names, patronymics | keep the difference in closeness, not the form: who may call whom what |
| Formal and informal address | see the language below. The change from one to the other is often a romantic beat: name the marker for it here |
| Titles, ranks, institutions | a word with a meaning is translated, a coined word keeps its sound |
| Genre terms | the ones this genre's readers already know; look at a few popular serials of the market, do not guess |
| The hero's origin | keep, or the local equivalent. Only if the bible marks it variable; then list every reference used so far |
| Creatures, food, rituals marked variable | the local cousin, or a plain descriptive name. Its powers and limits stay |
| Money and measures | the world's own stay, but where a joke or a touch depends on the size, make the size plain; ours become the reader's, rounded as a person would say them |
| Swearing | the same strength |
| Narration tense and spelling | one, for the whole series |
| Letters, notices, system messages | same layout, text localized |

## Usual practice by language
Defaults to confirm, not laws.

- **English.** Dialogue in quotation marks, `"Hello," he said.` No formal *you*: mark the change by surname with
  title → first name, and by looser speech. US spelling unless decided otherwise. Past tense.
- **French.** Dialogue opens with `—` and a space, or `« »`; pick one. *Vous* → *tu* carries the beat directly. Choose
  *passé simple* or *passé composé* for narration; a chatty first person often suits the second. A thin or
  non-breaking space before `; : ! ?` and inside `« »`. Capitals only on the first word of a title.
- **Spanish (Latin America).** Raya without a space after it: `—Hola —dijo Ana—. Ven.` *Usted* → *tú*; plural always
  *ustedes*, never *vosotros*; no *voseo*. Neutral vocabulary; check that a word is not rude in some country. `¿ ¡`
  always open.

## Glossary columns

| source | match | target | avoid | kind | page | note |
|---|---|---|---|---|---|---|
| Паромщик Гурий | Гури* | Gury | Guriy, Yuri | name | characters/gury.md | — |
| Верный щит | Верн* щит* | True Shield | Faithful Shield | term | — | отряд, не предмет |
| домовой | домов* | brownie | domovoi | skin | creatures/domovoi.md | правила те же, облик местный |

- `match`: stems, separated by commas; `*` stands for any ending. Do not let a stem catch other words.
- `target`: what the text must hold; a comma separates allowed forms.
- `avoid`: whole words that must never appear; `*` allowed. `page`: the page under `bible/`, separated by commas.
- `kind`: `name`, `place`, `term`, `skin`, `origin`, `saying`, `pun`. A saying may bend to its sentence.

## package.md

`title` · `blurb` (what the hero wants, what stands in the way, the tone; no ending) · `tags` as the market's site
names them · `why this title` in the author's language. A blurb is written anew for each market from
`SYNOPSIS.md` and `intent.md`, not translated.
