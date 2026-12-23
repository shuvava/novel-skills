# HANDOFF.md

Context for continuing work on the `novel` plugin. The files encode *what* the plugin does; this records
*why*. The history before v0.1.0 — the lessons of a serialised fanfic — is in the
predecessor's `fanfic-skills/HANDOFF.md`; read it before removing a rule that looks arbitrary.

Design: `docs/superpowers/specs/2026-12-07-novel-skills-design.md`. Build plans:
`docs/superpowers/plans/`.

---

## What this is

A plugin for writing an **original** novel series (no source text) from a one-line idea: interview
planning, a shared library of scene pattern cards trained from example passages, chapter drafting
checked against those cards, localized editions in several languages, and simultaneous serial
publishing on several sites. Built in six plans; plan 1 is the foundation and `train-pattern`.

---

## Decisions and their reasons

### 1. Readers found the predecessor's book boring — that is the problem this solves

The romance went unnoticed (a handful of one-to-three-line moments, each closed by a joke), the jokes
and the action scenes were weak. The planning had no way to track a sub-line or a reader promise, and
the drafting had no model of what a *good* scene of a given kind looks like for this author.

### 2. Pattern cards store moves, not counts

The predecessor recorded style as counts (punctuation per 1000 words). Matching the counts changed
nothing a reader noticed; giving the narrator his comic *behaviour* back did. So a card records how a
scene works — its turn, its beat chain, its moves with quoted evidence, its hard prohibitions — and only
then its sound. Invented example: "the joke may deflate the moment only at its peak and only from the
plot (*'— You forgot to lock the shop, didn't you?'*); the warmth comes back; the body, not the joke, gets
the last word."

### 3. Quality is judged blind and pairwise; the author decides

Every metric the predecessor tried — edit-rate scoring of critics, style counts, a fine-tune — was
overturned by the author's blind read. So unit tests cover only deterministic code. Whether a card
improves scenes is decided by comparing two versions blind: LLM judges from two model families
pre-filter, the author's verdicts decide, and the judges' agreement with the author is tracked.

### 4. The bible wall

Chapters never write into the bible. New facts go to `bible/drafted/` and enter the bible only when the
author approves them. Without the wall, each chapter's inventions become the next chapter's facts and
errors compound (CONVENTIONS §3).

### 5. Interview, one question at a time

Planning is an interview: one question per message, each with a recommended answer, ratified layer by
layer. Several questions at once get half-answered; a question about something the files already say
wastes the author's attention.

### 6. Book-agnostic plugin, three repos

The plugin holds methods; the library holds the author's taste and samples; the series repo holds the
book. One author's habits or another author's text must never ship with the plugin (CONVENTIONS §2, §8).

### 7. Clean port, one skill at a time

The predecessor was not forked. Each skill is copied only after review, with a port note listing what
was kept, rewritten or dropped and why (`docs/port-notes/`), so no fanfic assumption (canon tiers,
source citations) leaks in unnoticed.

### 8. Counted checks are scripts, judged checks are prompts (plan 2)

"No sub-line vanishes for ten chapters" was the kind of rule the predecessor stated and nobody ran. In
`plan.py check` it is a count, with a stable key, so a deliberate break is a recorded choice
(`choices.md`) and everything else keeps being reported. The part checks, the conflict lint and the
breaks reader need judgement and stay in `plan-book`.

### 9. A repeated card must say what is new (plan 2)

Scenes written from one card tend to share devices: in tests, fight after fight had the hero caught and
breaking free. The planner sees the whole arc and the drafter sees one scene, so the difference is
decided in the plan, in the scene's `New` field.

### 10. A lesson can stand where a card would (plan 2)

For funny scenes a short plain request beat every card in the author's blind reading. So a scene type
may default to `lesson/<name>`; the planner and the drafter treat it like a card without layers.

### 11. Card scenes are written by a fresh writer (plan 3)

Cards were tested with writers who saw a short request and the card, nothing else. A drafter who holds the
whole plan writes from the plan and treats the card as advice. So `write-chapter` gives a fight, a romantic
moment or a funny scene to a fresh subagent with `draft.py brief --scene`, then sets it into the chapter.

### 12. The cold reader (plan 3)

The predecessor checked chapters against the plan and shipped a romance nobody noticed: the checker knew it
was there. The cold reader gets only the page, says where it was bored and whether it saw any attraction, and
its answer is compared with the plan. It is the check aimed at the problem in §1.

### 13. Spent moves (plan 3)

`reconcile` records which moves each card or lesson spent in a chapter, and `draft.py brief` hands that list to
the next writer. With `New` in the scene row (§9) this is the guard against one fight written ten times.

### 14. Paragraph for paragraph, and said back (plan 4)

Four editions and no paid proofreader. One edition paragraph per source paragraph turns a dropped line, a
drifting name and a stale passage into things `edition.py` can count. What it cannot count is meaning, and a
reader who sees both texts tends to approve what looks right. So one fresh reader says the edition back in the
book's language without seeing the original, and another compares the two. It also gives the author something
to read in a language they do not know.

The predecessor's engine choice, model bake-off, term harvest and phrasebook were dropped: one model writes all
editions, and a saying is a glossary row like any other.

### 15. One release, and one record (plan 5)

The predecessor kept each publication in three places and spent a lint on keeping them in step. With four
editions that would be twelve, so the ledger is the only record and `sent/` holds the text. The unit is the release:
`gate` looks at all editions at once, drafts are verified on every site before the first timer is set, and
`record` refuses a different moment without `--late`.

### 16. The label is true (plan 5)

Sites changed their rules on AI text several times in 2026, and some show marked books lower. The plugin
makes the author read the current rule and record a true label (`gate` blocks without one), and does not help to
avoid detection: a hidden book or a lost account costs more than a lower place in a list.

### 17. The author's edits are the only judge (plan 6)

`edits.py` compares the frozen draft with the text the author kept, or with the text first sent. It counts words that
short edits keep removing, and leaves the meaning to a reader. A rule needs three instances in two chapters. The
predecessor's comparison with a source author's habits had no counterpart here: there is no source.

### 18. The bible check leaves nothing behind (plan 6)

`bible.py` counts, a fresh reader looks for contradictions, and the report stays in the conversation. The
predecessor's report files were read once and then lied.

### 19. One picture script (plan 6)

Prompt check, generation, placement and cleaning were four scripts; they share the prompt format, so they are one.
Whether a chapter is live is read from the ledger. A request whose connection broke is not repeated: it may have
been paid for.
