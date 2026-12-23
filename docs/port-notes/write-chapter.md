# Port notes — write-chapter, naturalize, reconcile

Source: `fanfic-skills` v0.28.0 — the three skills and `critique.py`, `logic_reader.py`, `voice_check.py`.

| Old part | Fate | Reason |
|---|---|---|
| Loading eleven groups of files | rewritten | `draft.py brief` prints what the chapter needs |
| Beat card (17 fields) | rewritten | The scene row already holds goal, conflict, point; the sheet adds beats. `In short` and `To decide` kept |
| Beat gate, profile gate | kept | |
| Breaks reader, two runs | kept | Found half of the author's own objections; also used on the sheet |
| Facts reader | kept, on the draft only | One run; the breaks reader covers the sheet |
| Outside critics | kept, optional | `critics:`; `[claude]` by default |
| Voice pass after revisions | kept | Same reader script |
| Three reader scripts | merged | `readers.py`: one reply format, exact quotes, merge by sentence |
| Style fingerprint, comic register counts, non-standard orthography | dropped | There is no source author to match, and matching counts changed nothing a reader noticed. `bible/style.md` holds an approved sample |
| Overused patterns script | dropped | It compares with a source. The author's list in `HARNESS.md` is still read |
| Dialogue intent, romance as a scene, rivals in subtext | kept | `craft.md`; adult-only rule stated |
| Three ways a joke fails | kept two | The third (a shorthand label) is in the prose reader's task |
| Precedent and swap test | rewritten | Precedents are now the book's own earlier scenes |
| 19-row canon-check table | rewritten | Counted rows → `draft.py check`; read rows → readers |
| Three strikes, cause of a failure upstream | kept | |
| Snapshot, frozen at hand-off | kept | `draft.py freeze` refuses a second time |
| Picture rows, publishing rows | deferred, plans 5 and 6 | |
| Fanon tiers and review inbox | rewritten | `bible/drafted/` → `bible/` by the author's word |
| Shadow prediction, `log.md` metrics | dropped | No metrics in v1 (spec §7) |
| `auto-safe` repairs | kept | Same three conditions |

New: voice trial, fresh writers for card scenes, cold reader, spent moves, copy check against samples and
earlier chapters.
