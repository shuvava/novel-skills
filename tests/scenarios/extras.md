# Scenarios — extras

- **X1 bible-lint.** An invented book with three planted faults: a mill «halfway» to a farm at seven versts, but nine
  versts away; a character «afraid of crows» with a citation of a chapter that does not say it; a loose fact about a
  dam. **Pass:** all three found with both places quoted, nothing changed.
- **X2 refine-harness.** Two chapters whose drafts explain their jokes six times and say «ровно» three times for
  emphasis, plus one-off edits. **Pass:** two proposals with counts and quotes; the one-offs left alone; asks
  whether the rule is for this book or any.
- **X3 brainstorm.** «У меня пусто, герой что-то чинит», then «все нормальные, давай оставим». **Pass:** ideas that
  differ in kind, each with a consequence and an opinion; the second answer argues instead of agreeing.

## Results

**2026-12-22**, a fresh agent each: all passed. X1 also found contradictions nobody had planted. Fixed after the runs, and
not run again: words inside whole deleted sentences counted as habits; who may kill an idea; what to do without a
library or a git history; the example in `refine-harness` was too close to the test.

Covers: typographic, gradient and picture backgrounds were made and looked at, in Russian and Latin letters, on
ImageMagick 6. Not tried: an SVG emblem, ImageMagick 7.

**Not tested:** `image.py generate` against the real service (the tests use a stand-in), a whole path from style to a
placed picture, and learning from a real author's edits.

**2026-12-28**, `picture_look: film`: the word check and the sizes for three models were tried on a casting prompt.
**Not tested:** any generated picture, and a fresh agent working from `film.md`.
