# Daily lesson prompt

The prompt I give an AI assistant (with a shell, Python and web access) each morning. Replace the parts in angle brackets. It assumes this repository is checked out, `tools/setup_tts.sh` has been run once, and the VOICEVOX engine is installed in `~/opt/voicevox` (see `docs/audio.md`).

---

Build today's Japanese reading lesson (`<YYYY-MM-DD>`) in the repository at `<path to kwaidan-benkyo>` and publish it.

**Before you start**, read `docs/day-format.md`, `docs/audio.md`, the newest `lessons/*.json` (as a model) and every `days/*.json` (to know which vocabulary and grammar have been taught). Follow the docs exactly.

**Plan.** Texts are Meiji–Taishō works published before 1929, read in long daily passages (about 2,500–3,000 characters) so each work is finished in 2–7 days. Today: `<work, e.g. 夏目漱石『夢十夜』>`, from `<start marker, e.g. 第八夜>` to `<end marker, or "the end of 第八夜">`. Aozora page: `<URL>`.

1. **Text.** Run `tools/fetch_aozora.py <URL> --start … --end … -o sources/<date>.txt`. If the site can't be reached, ask me for a saved copy of the page and run the script on that. Never type the text from memory. Check the first and last lines against the plan.
2. **Lesson file.** Write `lessons/<date>.json`:
   - `meta` (`date`, `day`, `work`, `part`, `title` = opening words, `source`, `next` = the opening words of tomorrow's passage, copied from the text)
   - `fix_base` for every greedy ruby base of 3+ kanji; `study` readings for harder kanji-only words
   - an English translation per paragraph (`en`), faithful and plain
   - `notes` on old spellings, 当て字, dialect and period words in today's passage
   - 8–12 `vocab` items that are **not** in any earlier day, each `[word, reading, meaning, modern equivalent]`
   - 2 `grammar` points **not** taught before, each quoting today's passage and with a natural modern example sentence and its English
   - an optional `n1` line
   - 6 `quiz` questions: 3 on today's passage, 3 reviewing earlier words or grammar; correct answer first, 3 plausible distractors, short explanation
3. **Readings.** `python3 tools/build_day.py lessons/<date>.json --say-only`, then build and run `tools/check_readings.py`. Fix every wrong reading with `keep`, `say_fix` or `study`, rebuild, and check again.
4. **Audio.** Follow "Recording a day" in `docs/audio.md`: start the VOICEVOX engine, record `gongitsune` with `tools/gen_audio.py` and `ryusei` with `tools/gen_audio_voicevox.py` in parallel, run `tools/attach_audio.py . <date>`, add the day's words with their pitch accents to `lessons/accents.json`, run `tools/gen_words.py <date>`, then stop the engine. Check that the day file's `voices` is `["gongitsune", "ryusei"]` before attaching. If a reading sounds wrong in only one voice, check it with that voice's tool (misaki for Kokoro, the engine's `audio_query` kana for VOICEVOX). If recording fails, publish the lesson text-only (`"voices": []`, no `audio`) and tell me.
5. **Picture.** Add one public-domain or CC0 picture that fits the passage: `art/<date>.jpg` (the existing ones are at most 900 px on the long side and under 200 KB) a 240 px copy as `art/thumb/<date>.jpg` (`sips -Z 240 art/<date>.jpg --out art/thumb/<date>.jpg`) for the lesson card, and an entry in `art.json` with `src`, `title`, `artist`, `date`, `medium`, `credit`, `license`, `link` to the museum or Commons page, `alt`, and `why`. Use the Met, the Cleveland Museum of Art or Wikimedia Commons; the Art Institute of Chicago's image server blocks scripted downloads. Then add three or four extra pictures in the same way under `more` (see `docs/day-format.md`), each tied to a paragraph. Never use an image whose licence you have not read on its source page.
6. **Publish.** Append `{"date": …, "day": …, "label": "<work short name> <part>"}` to `days/index.json` (`day` restarts at 1 with each new work), add the day to `works.json` → `days` with `work`, `parts`, a one-line `cue` and a short `today` summary, and add the lesson to its work's table under "Lessons so far" in the README (link `#<work>-<n>`, Audio ✓ or "text only", the date under Added; start a new table for a new work). Run `python3 tools/validate.py` until it prints `ok`. Commit the lesson, source, day file, `days/index.json`, README, `audio/<date>/gongitsune.mp3` and `ryusei.mp3`, `art/<date>.jpg`, `art/thumb/<date>.jpg`, `art/more/<date>-*.jpg`, `lessons/accents.json`, `art.json` and `works.json` (never `*.times.json`, `.venv/` or `models/`) with the message `Day: <label>`, and push. Uploading the mp3s to the Google Drive folder and adding them to `audio.json` is optional; the page plays the files in the repository. Do not rewrite `index.html` unless I ask.
7. **Check the live page.** After the Pages build finishes, check that `https://kays3.github.io/kwaidan-benkyo/audio/<date>/ryusei.mp3` answers a range request (`curl -r 0-1023`) with 206, and that `days/<date>.json` on the site lists both voices.
8. **Report** in a few lines: the passage with its first words, the number of new words, the two grammar points, whether audio is included, the picture, and the page link (`https://kays3.github.io/kwaidan-benkyo/#<work>-<n>`).
