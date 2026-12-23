---
name: naturalize
description: >
  Use when ONLY when the author says prose sounds clumsy, machine-made or not native, or when
  write-chapter calls it: "sounds like AI", "fix clumsy phrasing", "clean up the text", «текст
  механический», «звучит как ИИ», «почисти корявые фразы», «проверь естественность», «примени правки».
  Same language, same meaning. Do NOT use to change events, jokes or characters — that's write-chapter.
  Do NOT use for another language — that's localize.
---

# Naturalize

## Mode
Mixed. Fresh subagents read; you sort what they found; the author decides.

## Inputs required
- The text: a chapter, or any plan file.
- `SERIES.md` (`naturalness`, `critics`), `bible/style.md`, and `HARNESS.md` → `Naturalness examples`: the
  author's verdicts. They outrank every reader and every rule here.

## Skip-if-loaded
All but the text.

## Persistent state
- The text itself, by accepted fixes only.
- `books/<B>/plan/reviews/ch<NN>.md` — the open review, deleted when it is applied.
- `HARNESS.md` → `## Naturalness examples` — the author's rejections and own versions, at most twenty rows.

`<scripts>` is `${CLAUDE_PLUGIN_ROOT}/scripts`; quote it, and resolve it as in CONVENTIONS §8 if it has no
`readers.py`. CONVENTIONS is [CONVENTIONS.md](../../CONVENTIONS.md). Run from the series root.

---

A sentence can be grammatical and still be one nobody would write. Counting punctuation or overused words
does not find it; reading does, and different readers stumble on different sentences.

## 1. Read
1. `python3 "<scripts>/readers.py" prompt <text> --check prose --dir $D` (`$D`: a temporary folder).
2. `critics:` in `SERIES.md` (default `[claude]`). `claude` → one fresh subagent: «Read `$D/prose.prompt.md`;
   it is your whole task. Write your JSON to `$D/claude.json`». Other entries → `readers.py run <text> --check
   prose --dir $D`; without a key it says so and you go on.
3. `readers.py add <text> --check prose --dir $D --reply <each file>`.
4. Read the text once yourself, for what they missed.

## 2. Sort
A flag is a claim, not a verdict. Drop it when it:
- touches the narrator's deliberate pomposity, slang, or a character's way of speaking;
- is a preference with no stumble;
- changes a fact, an action, or who feels what;
- goes against a row in `Naturalness examples`, or against a card's rhythm rule.

For what stays, the fix is the smallest one, in the plainest words, with the same meaning. Never swap one
flourish for another. A garbled proverb gets its real form, not a paraphrase. No safe fix → leave it empty and
say what is unclear.

## 3. Decide
- `auto-safe`: apply without asking only a broken collocation, an agreement error or a garbled proverb, at most
  three words, same meaning. List each one. Never in a plan file. Never in a sentence that carries a joke or
  ends a chapter.
- Everything else, and all of it in `review` mode, goes to the review file:

```markdown
### 1. <what a reader stumbles on, in plain words>
- было: <exact quote>
- стало: <fix, or empty>
- решение:
```

The heading is the reader's stumble («непонятно, кто кому должен»), never an editor's term («канцелярит»). Tell
the author the path and the number of items. They write `да`, `нет` or their own version after `решение:`.

**Before hand-off** (`write-chapter` step 4) there is no author to ask yet: apply what is safe, attach the rest
to the hand-off.

## 4. Apply
On «примени правки»: replace each accepted quote exactly, reread the joined sentence, report any quote that no
longer matches. Record each `нет` and each own version in `Naturalness examples` (`было | вердикт | почему`).
Delete the review file.

## Plan files
The same reading, for another defect: words nobody says aloud («реализует стратегию независимости»). The fix
is an image or a sharp contrast, as one would explain it to a friend, and it adds nothing new. Always review,
never applied on its own.

## Completion report
Flags raised, dropped by reason, applied, left for the author; which readers ran. After applying: the text was
reread and each replacement is there.
