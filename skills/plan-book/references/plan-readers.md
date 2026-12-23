# Readers of the plan

## Breaks reader

You cannot see the causes you meant and never wrote. A reader with fresh context can. Use it on the
intent summary, on each part before showing it, and on the arc's scenes.

1. Put the exact text (the summary; or the part's paragraph, card and chapter rows; or the scene file)
   in a temporary file outside the series repo.
2. Give two fresh-context subagents, in parallel, only this:

   > Read `<file>`; look up characters and rules in `<series>/bible/`. You are an attentive reader of
   > this story's plan. List every event. For each, find its cause: on the page, earlier in the plan,
   > or in the person's own aims. Report only events that (a) have no cause, (b) go against what the
   > plan or the bible says about that person or rule, (c) are decided where the reader cannot see, or
   > (d) have an easier way out the person would obviously take. For each: the exact quote, the kind,
   > one plain question. Do not judge style and do not suggest fixes.

3. Drop a flag whose quote is not in the text, or that the text answers in so many words.
4. **Fix yourself** a cause you know but did not write: put it in the row, on the page or `за кадром`.
   Tell the author which causes you added.
5. **Ask** the rest, one at a time in story order, each with your recommendation. An answer often
   settles later flags: re-read them before the next question.

If subagents are not available, do the event-by-event pass yourself in writing, and report it as your own
pass, not as a reader's.

## Conflict lint

Over the arc's finished scenes **and every chapter row outside the arc**, against `bible/`, earlier written chapters and `series/`:

| Look for | Severity |
|---|---|
| Contradicts a `bible/` fact or a written chapter | `blocking` |
| Someone does what their page says they `would never do` | `blocking` |
| A power used without its cost, or past its limit | `blocking` |
| Someone knows what they had no way to learn | `blocking` |
| A place, date, age or journey that does not add up | `blocking` if the bible states it, else `notice` |
| Differs from `outline.md` or `chapters.md` | `warning` |
| Every appearance of a character serves the hero (`develop-character`, cardboard check) | `warning` |
| Someone above the depth threshold has no page (CONVENTIONS §13) | `warning` |
| A fact the scene needs and the bible does not have | `notice` |

Write `conflicts.md`. For a `blocking` row show both sides with citations and ask one question: change
the bible, or change the scene? Change the bible first when that is the answer. `notice` rows go to the
author as one batch; an accepted fact enters the bible, the rest stays out.

After the fixes, check the changed rows again. Zero conflicts is a real result; say how many scenes and
rows were checked.

**Sequels.** Also: the start state matches the previous book's written ending (`blocking`); this book
delivers its end state from `series/SERIES_ARC.md` (`blocking`); nothing reserved for a later book is
paid here (`warning`).
