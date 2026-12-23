# Port notes — publish

Source: `fanfic-skills` v0.28.0 — `publish`, `publication.py`, `export_chapter.py`, the author.today adapter.

| Old part | Fate | Reason |
|---|---|---|
| One platform, one text | rewritten | A release is every edition at one moment |
| Records in frontmatter, snapshots and ledger, plus `lint` | rewritten | One ledger and the sent text; nothing to cross-check |
| Queued and live, typo-only errata, order without skips | kept | CONVENTIONS §15 |
| Export with round-trip, read-back and verify | kept | One HTML for all sites, and plain text |
| `next-slot`, weekdays, `reschedule` | kept as `slot`, `move` | Kept in UTC to the minute: sites disagree about zones |
| Typo check | kept | A changed number is now always a rewrite |
| Gate from `log.md` marks | rewritten | `status: final`, edition freshness and `edition.py check` are read from files |
| author.today adapter | kept, shortened | The old site design and one-run details were dropped |
| Royal Road, Wattpad | new | From their public pages; first run by hand |
| AI labels | new | All three sites were checked |
| Deleting illustration rounds, marking the outline | dropped | Pictures are plan 6; the ledger already says it |
| Per-run cost figures | dropped | The rule they support stays: browser work in a subagent |
