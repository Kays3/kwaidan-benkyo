# Daily lesson prompt

The prompt I give an AI assistant (with a shell, Python and web access) each morning. Replace the parts in angle brackets. It assumes this repository is checked out and `tools/setup_tts.sh` has been run once.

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
4. **Audio.** Record both voices in parallel: `gongitsune` with `tools/gen_audio.py` and `ryusei` with `tools/gen_audio_voicevox.py` (VOICEVOX engine running), then `tools/attach_audio.py`. If recording fails, publish the lesson text-only and tell me.
5. **Publish.** Upload the two mp3s to the Google Drive audio folder (see `docs/audio.md`) and add their file ids to `audio.json`. Append `{"date": …, "day": …, "label": "<work short name> <part>"}` to `days/index.json`. Run `python3 tools/validate.py` until it passes. Commit only the new lesson, source, day file, `days/index.json` and `audio.json` (never the mp3s or `.times.json`), with the message `Day: <label>`, and push. Do not rewrite `index.html` unless I ask.
6. **Report** in a few lines: the passage with its first words, the number of new words, the two grammar points, whether audio is included, and the page link.
