# Port notes — CONVENTIONS.md

Source: `fanfic-skills/CONVENTIONS.md` (v0.28.0). One row per old section.

| Old section | Fate | New place | Reason |
|---|---|---|---|
| 1. Language preservation | rewritten | §1 Language | No source text: `book_language` replaces `source_language`/`output_language`/`wiki_language`. Translation becomes localized editions, still never read back as fact. Verbatim-quote rule kept for card evidence. |
| 2. Provenance tiers | rewritten | §3 | Canon/fanon tiers become `bible` / `planned` / `drafted`. The wall and its reason kept; promotion still only by the author. Author-statement rule dropped (no source author). |
| 3. Conflict severity | rewritten | §5 | `blocking` now = contradicts the bible. AU/divergence handling dropped: changing the bible first is the legitimate path. |
| 4. Citation format | rewritten | §4 | `[src:]` and `[fanon:]` dropped; `[bible:]`, `[plan:]`, `[draft:]`, `[sample:]` added. `[visual:]` deferred to plan 6 (illustrate). |
| 5. Honest silence | kept | §6 | Unchanged in substance. |
| 6. The harness override | rewritten | §7 | Split into book `HARNESS.md` and library `lessons/` (spec §9a.4). Section list of HARNESS.md deferred to plan 3 / plan 6, where the writing skills define them. |
| 7. Locating the plugin's own files | kept | §8 | Probe file is now `patterns.py`. Book-agnostic rule kept and extended to sample passages. |
| 8. Book scope | rewritten | §9 | `raw/` source books dropped. Flat/series layouts replaced by one layout (a standalone book is a series of one). Per-book key maps and flat→series migration dropped: there is only one layout. |
| 9. Metrics | dropped | — | No success metrics in v1 (spec §7 item 9). Log-line format returns with the skills that write logs. |
| 10. Completion claims | kept, evidence table rewritten | §10 | Table now names `patterns.py` and `evals.py` checks. |
| 11. Character depth threshold | kept | §13 | Signals unchanged; the page lives in `bible/characters/`. |
| 12. Secrets | kept | §11 | Key table starts empty; keys added by the plan that adds the script. |
| 13. Publication | deferred | plan 5 | Multi-site publishing changes it substantially. |
| 14. One chapter per session | kept | §14 | Shortened; the brief replaces the list of files to load. |
| Skill metadata (HANDOFF.md) | moved here | §12 | A rule every skill follows belongs in CONVENTIONS; the per-skill mode matrix dropped (skills differ). |
| — | new | §2 Repos and config | Three-repo layout, `SERIES.md` keys, library resolution order (spec §8.3). |
