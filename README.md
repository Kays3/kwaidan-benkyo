# kwaidan-benkyo · 朗読と読解

Daily Japanese reading lessons built from literature first published before 1929, taken from
[Aozora Bunko](https://www.aozora.gr.jp/), with recorded narration you can follow sentence by sentence.
Aimed at JLPT N1 reading.

**Read it:** https://kays3.github.io/kwaidan-benkyo/

Each lesson is one long passage (about 2,500–3,000 characters), so a whole work is finished in a week or less. Every lesson has:

- the original text with its furigana, plus a few extra readings as study aids
- two recorded voices (a female voice, Kokoro-82M `jf_gongitsune`, and a male voice, VOICEVOX:青山龍星): tap any sentence to hear it from there, or play the whole passage with pause, resume and speed control
- an English translation of every paragraph, hidden until you switch it on
- notes on old spellings, 当て字 and period words
- 8–12 new vocabulary items with a modern everyday equivalent and audio
- 2 grammar points with a modern example sentence and audio, and a line on how they appear in N1
- a 6-question quiz: 3 on the passage, 3 reviewing earlier lessons

## Lessons so far

Grouped by work, in reading order. The date is when the lesson was added; it is also the file name under `days/`.

### 夏目漱石『夢十夜』 · 7 of 10 nights read

| Lesson | Part | Audio | Added |
| --- | --- | --- | --- |
| [1](https://kays3.github.io/kwaidan-benkyo/#yume-1) | 第一夜 | ✓ | 2026-12-05 |
| [2](https://kays3.github.io/kwaidan-benkyo/#yume-2) | 第二夜・第三夜 | ✓ | 2026-12-06 |
| [3](https://kays3.github.io/kwaidan-benkyo/#yume-3) | 第四夜・第五夜 | ✓ | 2026-12-07 |
| [4](https://kays3.github.io/kwaidan-benkyo/#yume-4) | 第六夜・第七夜 | ✓ | 2026-12-08 |

### 小泉八雲『怪談』戸川明三訳 · 耳無芳一の話 in progress, 1 of 17 stories

| Lesson | Part | Audio | Added |
| --- | --- | --- | --- |
| [1](https://kays3.github.io/kwaidan-benkyo/#kwaidan-1) | 耳無芳一の話（一） | ✓ | 2026-12-09 |
| [2](https://kays3.github.io/kwaidan-benkyo/#kwaidan-2) | 耳無芳一の話（二） | ✓ | 2026-12-10 |

### 中谷宇吉郎『百日物語』より · ハワイの三篇, 3 of 3 read

Public domain in Japan only; see [`CONTENT-LICENSE.md`](CONTENT-LICENSE.md).

| Lesson | Part | Audio | Added |
| --- | --- | --- | --- |
| [1](https://kays3.github.io/kwaidan-benkyo/#hawaii-1) | ハワイの色・ハワイの雪 | ✓ | 2026-12-16 |
| [2](https://kays3.github.io/kwaidan-benkyo/#hawaii-2) | ホノルル | ✓ | 2026-12-23 |

### 坂口安吾『真珠』より · ハワイ奇襲の日, two passages

Public domain in Japan only; see [`CONTENT-LICENSE.md`](CONTENT-LICENSE.md).

| Lesson | Part | Audio | Added |
| --- | --- | --- | --- |
| [1](https://kays3.github.io/kwaidan-benkyo/#shinju-1) | ハワイ奇襲の日（抜粋） | ✓ | 2026-12-24 |

### 芥川龍之介『藪の中』 · 4 of 7 testimonies read

| Lesson | Part | Audio | Added |
| --- | --- | --- | --- |
| [1](https://kays3.github.io/kwaidan-benkyo/#yabu-1) | 四人の証言（木樵り・旅法師・放免・媼） | ✓ | 2026-12-22 |

## How it works

The page is static: `index.html` reads `days/index.json`, then the chosen `days/<date>.json`. Narration is **one mp3 per voice per day** in `audio/<date>/<voice>.mp3`, served by GitHub Pages; the day file stores a `[start, end]` time for every sentence, vocabulary item and grammar example. The player plays the file continuously and highlights the sentence that matches the current playback time, so text and voice stay in step. Nothing is synthesised in the browser.

Each day also shows one public-domain artwork (CC0 or public domain, from the Met, the Cleveland Museum of Art or Wikimedia Commons), listed in `art.json` with its credit and source link. Three or four more pictures (`more` in `art.json`, files in `art/more/`) appear in a row before the text and again beside the paragraphs they illustrate.

| Path | What it is |
| --- | --- |
| `index.html` | The reader. Single file, no build step, no libraries. |
| `days/` | One JSON file per lesson and `index.json`. Format: [`docs/day-format.md`](docs/day-format.md). |
| `audio/` | The narration: `<date>/<voice>.mp3`. See [`docs/audio.md`](docs/audio.md). |
| `audio.json` | Google Drive copies of some mp3s (the `gongitsune` files for 2026-12-05 to 12-08, [Drive folder](https://drive.google.com/drive/folders/1G1PKW4hXRrws-gn7vs1hd2YDREdFD3GQ)); tried only if a local file fails. |
| `art.json`, `art/` | One open-access artwork per day: image, title, artist, credit, licence, source link. |
| `lessons/` | The hand-written part of a lesson: translation, notes, vocabulary, grammar, quiz, reading fixes. |
| `sources/` | The Aozora files and extracted passages each day was built from. |
| `tools/` | Fetch a passage, build a day, check readings, record audio, validate the site. |
| `docs/` | Day file format, reading rules, audio set-up and hosting. |
| `PROMPT.md` | The prompt used to have an AI assistant prepare each day's lesson. |
| `claude/` | Working notes for that assistant: plan, log, vocabulary bank, grammar covered. |

## Make a new lesson

```bash
# 1. passage: Aozora page (Shift_JIS) -> UTF-8 text with ruby as 漢字（よみ）
python3 tools/fetch_aozora.py https://www.aozora.gr.jp/cards/000148/files/799_14972.html \
        --start 第八夜 --end 第九夜 -o sources/2026-12-10.txt

# 2. lesson: copy lessons/2026-12-08.json, edit, build
python3 tools/build_day.py lessons/2026-12-10.json --say-only   # check what the voice will read
python3 tools/build_day.py lessons/2026-12-10.json

# 3. audio (once: ./tools/setup_tts.sh)
. .venv/bin/activate
python tools/check_readings.py days/2026-12-10.json
~/opt/voicevox/engine/run --host 127.0.0.1 > /tmp/voicevox.log 2>&1 & ENGINE=$!   # see docs/audio.md
until curl -s 127.0.0.1:50021/version >/dev/null; do sleep 2; done
python tools/gen_audio.py 2026-12-10 gongitsune & A=$!
python tools/gen_audio_voicevox.py 2026-12-10 ryusei & B=$!
wait $A $B; kill $ENGINE                               # a bare `wait` would also wait for the engine
python tools/attach_audio.py . 2026-12-10               # attaches the voices listed in the day file
#    commit audio/2026-12-10/*.mp3 (optional: also upload to the Drive folder and add the ids to audio.json)
#    add a picture: art/2026-12-10.jpg plus an entry in art.json (public domain / CC0 only, with credit and link)

# 4. publish
#    add {"date":"2026-12-10","day":5,"label":"夢十夜 第八夜"} to days/index.json
python3 tools/validate.py && git add -A && git commit -m "Day: 夢十夜 第八夜" && git push
```

`python3 tools/build_day.py lessons/2026-12-08.json` rebuilds the published 2026-12-08 lesson exactly, so it doubles as a test.

To try the page locally: `python3 -m http.server`, then open http://localhost:8000 (opening `index.html` from disk won't load the JSON).

## Use it yourself

Fork the repository and turn on GitHub Pages (Settings → Pages → Deploy from a branch → `main` / root). Commit your recordings as `audio/<date>/<voice>.mp3` next to the page. Corrections to readings, translations or quiz answers are welcome as issues or pull requests.

## Sources and rights

The Japanese texts are public domain and come from Aozora Bunko, which asks that its files keep
their colophon (入力・校正 credits); the source files in `sources/aozora/` keep it. 夏目漱石 died in
1916, 小泉八雲 in 1904, and 戸川明三 (戸川秋骨) in 1939.

The English translations, notes, vocabulary, grammar notes and quiz questions were written for these
lessons. The male voice is [VOICEVOX](https://voicevox.hiroshiba.jp/):青山龍星 (credit required by its terms). The female voice was synthesised with [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M)
(Apache-2.0), through [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) from 2026-12-08, with
[misaki](https://github.com/hexgrad/misaki) for Japanese readings, corrected by hand.

- Code (`index.html`, `tools/`): MIT, see [LICENSE](LICENSE).
- Lesson material and audio: CC BY 4.0, see [CONTENT-LICENSE.md](CONTENT-LICENSE.md).
- Pictures (`art/`): public domain or CC0, as each museum or Commons states; credits and links in `art.json`.

---

青空文庫の明治・大正の名作を、毎日一場面ずつ朗読つきで読む学習ページです。文を押すとその文から読み上げます。ふりがな・英訳の切り替え、語彙と文法の例文音声、確認問題つき。
