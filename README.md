# novel-skills

Claude Code plugin (`novel`) for planning and writing an original novel series from a one-line idea:
interview-driven planning, scene pattern cards trained from example passages, chapter drafting with
card checks, parallel localized editions (RU/EN/FR/ES) and simultaneous multi-site serial publishing.

Design: [docs/superpowers/specs/2026-12-07-novel-skills-design.md](docs/superpowers/specs/2026-12-07-novel-skills-design.md).

| Skill | Does | State |
|---|---|---|
| `plan-book` | idea → promises, bible, lines, parts, chapters, scenes of the next arc | ready |
| `develop-character` | creates or deepens one character, with a voice | ready |
| `train-pattern` | turns an example passage into a scene card | ready |
| `write-chapter` | one chapter: sheet, scenes from cards, fresh readers | ready |
| `naturalize` | clumsy or machine-made sentences, meaning untouched | ready |
| `reconcile` | final check, new facts into the bible by your word, continuity | ready |
| `localize` | English, French and Spanish editions, checked by fresh readers | ready |
| `publish` | one release on every site, by your word | ready |
| `brainstorm` | many ideas, most of them killed, before a plan | ready |
| `cover` | a cover for each edition; the text is set with a real font | ready |
| `illustrate` | chapter pictures with the same faces and one style: frames as from a film, or drawings | ready |
| `refine-harness` | rules learned from your edits, by your word | ready |
| `bible-lint` | what in the bible contradicts, is missing or will hurt later | ready |

Pattern cards live in a separate private library repo; this plugin holds no cards and no sample text.

## Install

```bash
claude plugin marketplace add shuvava/novel-skills
claude plugin install novel@novel-skills
```

`cover` needs ImageMagick, and librsvg for an SVG emblem: `brew install imagemagick librsvg`.

## Test

```bash
python3 -m unittest discover -s tests -v
```
