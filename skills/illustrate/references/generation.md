# Generating: money, models, commands

## Who runs a round

`image_autorun` in `SERIES.md` is the author's standing permission to spend. Default `false`: give the command, or run
a round they just asked for. With `true` you run one round at a time, only for a prompt or a fix they have agreed to.

Stop and ask, even with `true`, when: a choice is open (the moment, a look nobody approved) · `check` did not exit 0 ·
several models are compared · the last round has not been seen by the author · three rounds failed on one defect.
A yes to a picture, a look or a style is never automatic. Say the cost the script printed after every round.

The key is `OPENROUTER_API_KEY` in `.env` (CONVENTIONS §11). Never ask for it in chat, never read `.env`.

## Commands

```bash
python3 "<scripts>/image.py" models
python3 "<scripts>/image.py" generate illustration/STYLE.md --model <id> <id> --out illustration/refs/compare
python3 "<scripts>/image.py" generate illustration/01/ch05.md --model <id> --resolution 2K \
  --ref illustration/refs/Anna-v1.png illustration/refs/Mark-v1.png --out illustration/images/01 --name ch05-r1
python3 "<scripts>/image.py" generate illustration/01/ch05-edit.md --block 2 --model <id> \
  --ref illustration/images/01/ch05-r1.png --out illustration/images/01 --name ch05-r2
```

`<scripts>` is the plugin's scripts folder, as in the SKILL.md. `--ref` goes in the order of the `Image N` labels.
`--dry-run` shows the request and sends nothing. A provider error (429, 5xx) is retried and not billed. After a
broken connection the script does not retry, since the picture may have been paid for: look at the account first.

## Choosing a model

Lineups and prices change monthly. **Look up today's** list and prices (`https://openrouter.ai/api/v1/images/models`,
and `…/models/<id>/endpoints` for one) before proposing a table; `image.py models` holds limits collected on 2026-09-21.

- **Past the hard limit** a prompt is refused or its tail silently cut: the style goes first, being last.
  `context_length` on OpenRouter is not that limit.
- **Past the soft one** the model drops details: posture, relative height, the second prop. Write to the soft limit.
- What helped on the predecessor's real book: Nano Banana 2 held several labelled references well; Seedream kept a
  scene well under 300 words and drifted in colour with each edit; FLUX, Seedream and Qwen take a seed.
- Text inside a picture (a sign) stays in its own language, in quotation marks. Many models garble Cyrillic: avoid it.

What keeps a face, strongest first: the approved picture attached · the same words in the same order · the two or three
marks that identify the person first · a seed, only while working on one sheet.

There is no field for a negative prompt: exclusions are the `AVOID:` line, as short «no X» phrases.
