# 朗読と読解: daily Japanese reading lessons

Daily reading lessons built from Japanese literature first published before 1929, taken from
[Aozora Bunko](https://www.aozora.gr.jp/). Each day is one short passage with furigana, a per-paragraph
English translation, notes on old spellings, 8–12 vocabulary items, two grammar points and a six-question
quiz, aimed at JLPT N1 reading. Most days also have recorded audio, one Kokoro-82M voice per file, with
per-sentence timings.

## Contents

| Path | What it is |
| --- | --- |
| `site/index.html` | The reader. Static HTML; open it through a local web server (`python3 -m http.server -d site`). |
| `site/days/` | One JSON file per lesson and `index.json`. Schema: `claude/japanese-reading-audio.md`. |
| `site/audio/` | MP3 per voice per day (2026-12-05 to 2026-12-08). |
| `claude/` | Working notes for the agent that builds each day: plan, log, vocabulary bank, grammar covered, file schema. |
| `tools/` | Build scripts. `build_mimi1.py` builds a day from an Aozora XHTML file. |
| `sources/aozora/` | The Aozora files each day was built from. |

## Lessons so far

| Date | Work | Part |
| --- | --- | --- |
| 2026-12-05 | 夏目漱石『夢十夜』 | 第一夜 |
| 2026-12-06 | 夏目漱石『夢十夜』 | 第二夜・第三夜 |
| 2026-12-07 | 夏目漱石『夢十夜』 | 第四夜・第五夜 |
| 2026-12-08 | 夏目漱石『夢十夜』 | 第六夜・第七夜 |
| 2026-12-09 | 小泉八雲『怪談』戸川明三訳 | 耳無芳一の話（一）, text only |

## Sources and rights

The Japanese texts are public domain and come from Aozora Bunko, which asks that its files keep
their colophon (入力・校正 credits); the source files in `sources/aozora/` keep it. 夏目漱石 died in
1916, 小泉八雲 in 1904, and 戸川明三 (戸川秋骨) in 1939.

The English translations, notes, vocabulary, grammar notes and quiz questions were written for these
lessons. The audio was synthesised with [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M)
(Apache-2.0).

License for the lesson material and code: not chosen yet.

## Known gaps

- The audio scripts (`gen_day2.py`, `attach_audio.py`) and the original working notes were lost;
  `claude/` holds versions rebuilt from the published day files.
- The vocabulary bank starts on 2026-12-05; earlier lessons are not included.
