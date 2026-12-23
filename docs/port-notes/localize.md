# Port notes — localize

Source: `fanfic-skills` v0.28.0 — `translate`, `translation.py`, `openrouter_translate.py`, the parser of
`export_chapter.py`.

| Old part | Fate | Reason |
|---|---|---|
| Block-for-block rule, frozen source, `stale`, `status` | kept | What makes omissions countable |
| Glossary with stems and `avoid` | kept | Plus `page`: ties a row to a bible page, so a variable element without a rendering is found |
| Phrasebook | merged into the glossary | Same columns, same check |
| Report of a misaligned text | rewritten | It pointed at the wrong paragraph; blocks are now paired by length |
| Style interview | rewritten | Market sheet for three languages, with adaptation depth |
| "Never repair the original", "voice before smoothness" | kept | |
| "Translate the joke or note it" | rewritten | The joke is rebuilt on the same event; the author decided on editions, not translations |
| Meaning pass by the translator | rewritten | Said back by one fresh reader, compared by another |
| `naturalize` on the result | rewritten | A reader for the market, not told it is a translation |
| OpenRouter engine, bake-off, harvest, proposals | dropped | One engine was chosen for all editions |
| Notes file per chapter | dropped | Rebuilt jokes and doubts are in the report |
| v0 snapshot | dropped | The commit after `check` holds it |
