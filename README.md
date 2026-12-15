# novel-skills

Claude Code plugin (`novel`) for planning and writing an original novel series from a one-line idea:
interview-driven planning, scene pattern cards trained from example passages, chapter drafting with
card checks, parallel localized editions (RU/EN/FR/ES) and simultaneous multi-site serial publishing.

Status: design approved, build not started. Design: [docs/superpowers/specs/2026-12-07-novel-skills-design.md](docs/superpowers/specs/2026-12-07-novel-skills-design.md).

Pattern cards live in a separate private library repo; this plugin holds no cards and no sample text.

## Install

```bash
claude plugin marketplace add shuvava/novel-skills
claude plugin install novel@novel-skills
```

## Test

```bash
python3 -m unittest discover -s tests -v
```
