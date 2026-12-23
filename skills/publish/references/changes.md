# Changing what was sent

`release.py status` marks a text that differs from what was sent `CHANGED`. CONVENTIONS §15 has the rule.

## A queued chapter
Nobody has read it. When the author asks:
1. The skill that owns the change makes it; `reconcile` again if facts moved, then `localize` for the editions behind.
2. `release.py errata --chapter <N> --lang <l>` lists what changed. Show it.
3. `export`; put the new text into the same chapter **without losing its timer**; read the timer again: it must equal
   the ledger's `at`. If it does not, stop and restore it before anything else.
4. `verify`, then `record` without `--at`: a new version under the same moment. All editions, not one.

## A live chapter
1. `release.py errata`: exit 0 means every change is typo-sized. `REWRITE` → it does not go out; the author takes it
   back or keeps it for a later edition of the book. It sees size, not meaning: a one-letter change that makes
   another word is yours to notice.
2. The author's yes, then edit the live chapter, `verify`, `record`. If the site offers to save without telling
   followers, use that.
3. A typo in the original may not exist in the editions, and the other way round. Refreeze the source
   (`edition.py stale`, `prepare --refreeze`) so the editions are not reported as behind.

A mistake of fact that readers already have: do not repair it silently. Tell the author; the usual way out is a
later chapter that makes it true.

## Another moment or rhythm
Move the timer on the site first, check it, then `release.py move --chapter <N> --lang <l> --at <UTC>`, one edition at
a time, all editions of the chapter. Moving several chapters later: start from the last; earlier: from the first,
so the order on the site never inverts. A new rhythm goes in `SITES.md`; chapters already queued stay where they are
unless the author says otherwise. Show the table of old and new moments; one yes covers it.

## The blurb
Not chapter text, so it may change, but it is public: a yes each time. Say so when the outline has turned away
from what the posted blurb promises.
