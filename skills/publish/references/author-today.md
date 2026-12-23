# author.today

Facts about the site, not about a book. **Seen** = on real runs of the predecessor plugin; **rules** = read on the
site 2026-12-22; **unknown** = find out and write it in `notes-author-today.md`. Describe controls by their labels.

## Rules to check again
- **AI (rules):** text made wholly or partly with a neural network must be marked by a checkbox in the work's
  settings. A warning is shown above the blurb and on the first page of chapter 1, and readers can filter such books out.
  Not needed when a network only fixed spelling and punctuation or suggested ideas; needed when it wrote,
  extended or restyled the text. The administration may set the mark itself, or hide the book. Only a
  moderator removes it. Where: `author.today/pages/rules` (rule 10 for writers), `author.today/post/835722`.
- Links to other literary sites are not allowed in the text, the blurb or comments; the author's notes and the
  "about me" page may have them. So no "also on Royal Road" in the blurb.
- 18+ status where the content needs it. One part: at most 100 000 characters.

## Seen
- A work in «черновик» is invisible; publishing its first chapter publishes the work.
- New chapter: `/work/<workId>/add/chapter`; edit: `/work/edit/chapter/<chapterId>`; reader:
  `/reader/<workId>/<chapterId>`.
- Page: «Заголовок», an editor, «Опубликовать автоматически», «Опубликовать», «Сохранить как черновик».
- Never press «Оттипографить»: it rewrites dashes and quotes. The editor itself changes nothing on save.
- Pictures: «Вставить изображение», up to 5 MB, jpeg/png/gif/webp.
- **Timer:** «Опубликовать автоматически» opens date and time **in the browser's zone**, minutes in steps of 15. The
  button then reads **«Запланировать публикацию»**; check that before pressing, because «Опубликовать» goes live at
  once. «Сохранить черновик» does not keep a timer.
- Two designs exist. The current one is a Vue page with a Froala editor and no jQuery.

## Flow
1. `/work/<workId>/edit/content`. Signed out → stop.
2. Add a chapter; set the title. Fields need the native value setter plus `input` and `change` events, or the page does
   not see the value.
3. Pictures first, through the upload dialog; put the addresses it gives into the export's `<img src>`.
4. Text through the editor, never typed: load the export with a temporary `<input type=file>` and `file.text()`, then
   `ed = document.querySelector('.fr-box')['data-froala.editor']` (it appears some seconds late), `ed.html.set(…)`,
   `ed.events.trigger('contentChanged')`.
5. «Сохранить как черновик». Read back with `ed.html.get()`. The list shows «не опубликовано» and a character count.
6. On the edit page set the timer and press «Запланировать публикацию». Reload and read the time again.
7. A tool click that does nothing: call `click()` on the button found by its label.

**Unknown:** saving new text on a queued chapter in the current design (stop if the timer changes); whether an edit
of a live chapter notifies readers; the blurb field's limit. An update counts for readers from 15 000 new
characters, effect unknown.
