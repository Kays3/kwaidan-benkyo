# Day file format and reading rules

## days/index.json

An array, oldest first. `day` counts days within the current work. Start `label` with the work's `title` from
`works.json` (夢十夜, 怪談): the lesson list shows it once as the group heading and the rest on the button.

```json
[{"date": "2026-12-05", "day": 1, "label": "夢十夜 第一夜"}]
```

The page groups the lessons by work, in the order of `works` in `works.json`, using each date's `work` in
`works.json` → `days`. Inside a work, lessons are ordered by the first part they cover (`parts`), then by date, and
numbered from 1. A lesson's link is `#<work>-<n>`, for example `#kwaidan-2`. The page opens the newest lesson unless
the URL has such a link; old `#dYYYYMMDD` links still open the same lesson.

## days/&lt;date&gt;.json

| Key | Meaning |
|---|---|
| `date`, `day` | `YYYY-MM-DD`; day number within the work |
| `work` | e.g. `夏目漱石『夢十夜』(1908)` |
| `part` | e.g. `第六夜・第七夜` |
| `title` | opening words, shown in the header |
| `source` | Aozora Bunko URL |
| `chars` | passage length without ruby or full-width spaces |
| `next` | where the next lesson starts |
| `paras` | `[{"s": [{"h": …, "say": …}, …], "en": …}]`: one item per paragraph; `s` is the list of sentences |
| `h` | display HTML; only `<ruby>…<rt>…</rt></ruby>` tags are allowed (the page escapes everything else) |
| `say` | the text the voice reads (see the rules below) |
| `en` | English translation of the whole paragraph |
| `notes` | old spellings, 旧仮名, 当て字, dialect, historical words |
| `vocab` | `[[word, reading, meaning, modern everyday equivalent]]`; alternative readings split by `／` (the first one is recorded). An optional 5th item is the text to record instead of the reading, for a reading the voices get wrong in kana (`["略称", "りゃくしょう", …, "略称"]`: misaki reads the kana *ryakushi yo u*) |
| `grammar` | `[{"t": title, "f": form, "n": note quoting the passage, "ex": [modern example, English]}]` |
| `n1` | optional line linking the day's grammar to JLPT N1 question patterns |
| `quiz` | `[{"q": question, "o": [correct, wrong, wrong, wrong], "x": explanation}]`; the page shuffles the options |
| `voices` | the recorded voices, e.g. `["gongitsune", "ryusei"]` (what `build_day.py` writes); `tools/attach_audio.py` attaches exactly these, so set the list before attaching |
| `audio` | `{"v": 2, "t": {"<voice>": [[start, end], …]}}` in seconds: one pair per sentence in reading order, then per vocab item, then per grammar example (written by `tools/attach_audio.py`) |
| `luck` | optional closing line |

A day without `audio` is shown as text only; the player says the audio is missing. Each day also has a picture:
`art/<date>.jpg`, a 240 px copy in `art/thumb/<date>.jpg` for the lesson card (`sips -Z 240 art/<date>.jpg --out art/thumb/<date>.jpg`), and an entry in `art.json` (`src`, `title`, `artist`, `credit`, `license`, `link` are required;
every day so far also has `date`, `medium`, `alt` and `why`), public domain or CC0 only. `tools/validate.py` checks the entry and the file.

`more` in the same entry lists three or four extra pictures (`art/more/<date>-<n>.jpg`, at most 900 px, under 170 KB), each with
the same fields plus `w`, `h`, `alt`, `jp` (the Japanese label), `why` (a short caption) and `at`, the number of
the first paragraph it belongs to (from 0; give the first one 0). They are shown in a row before the text and again beside their
paragraphs. Only public domain or CC0.

`lessons/accents.json` needs one entry per vocab item for the date (see `docs/audio.md`, "Words in the female voice").

## From Aozora text to `h`

`tools/fetch_aozora.py` writes one Aozora line per line, ruby as `漢字（よみ）`, gaiji (characters Aozora shows as images) as their Unicode character (e.g. 戢 for 第3水準1-84-66).

`tools/build_day.py` converts ruby with `｜?([一-龥々〆]+)（([ぁ-んァ-ヶー]+)）`. That pattern is greedy over a run of kanji, so check every ruby base of 3 or more characters (`build_day.py --say-only` and the `h` output make them easy to spot) and add a `fix_base` entry that puts `｜` before the real start, e.g. `["委細頓着（とんじゃく）", "委細｜頓着（とんじゃく）"]`. Real three-kanji words (護国寺, 烏帽子) need nothing.

Extra study readings (`study`) go only on kanji-only words, never on a base with okurigana inside it.

## Paragraphs and sentences

- Paragraph = one Aozora line. A line that starts with `　「`, `　　` (verse) or `と` (…と唄いながら) joins the previous paragraph.
- Sentences split after `。` outside quotes, and between `」「`. A quote followed by と/も stays in the same sentence.

## The `say` text

1. Every ruby'd word becomes its reading. A word ruby'd once in the passage is read the same way everywhere in it (`仁王（におう）` once → every 仁王).
2. Words in `keep` stay as kanji, because the TTS reads them correctly as kanji but wrongly as kana — for example `運慶は` is read *unkei wa*, but `うんけいは` is read *unkei ha*. Same for 仁王, 委細, 今時分, 派手, 衣裳.
3. Passage-specific `say_fix` pairs run next, then the general list in `build_day.py`: 云→い, 眼→め, 傍→そば, 逢→あ, 真白→まっしろ, 真黒→まっくろ, 女→おんな (天探女→あまのじゃく first), 自分→じぶん, 坐→すわ, 百年→ひゃくねん, 和尚→おしょう, 御前→おまえ, 置時計→おきどけい, 表には→おもてには, 爺さん→じいさん, 神さん→かみさん, 箱→はこ, 真直→まっすぐ, 第四夜→だいよや, 一応→いちおう, こけこっこう→こけこっこー, 判然→はっきり, and the 第N夜 headings.
4. `say_after` undoes a general fix inside a kept word (`今じぶん`→`今時分`).
5. 「」 are dropped, `」と` becomes `、と`, `――` becomes `、`, repeated `、` collapse.
6. Keep 刃 and 絵 as kanji: kana は/え after a noun is read as a particle.

Check every line with `tools/check_readings.py` before recording. Typical problems: a kana word followed by は/へ, compounds split in the wrong place (はでないしょう → *hade nai shō*), numbers with counters (五六間 → ごろっけん), and 当て字 (判らない, 解った → わからない, わかった).

## Before-you-read notes (`works.json`)

Step 0 of the reader comes from `works.json`, not from the day file:

- `works.<id>`: title, reading, English title, author, a facts table, and three short paragraphs: `about`, `author_note`, `context`. `parts` lists the work's chapters for the "where today's reading sits" strip.
- `timeline`: the shared timeline. `w` is a work id, `both` (Sōseki and Hearn), or empty for an era marker. 夢十夜 and 怪談 share a two-column timeline; any other work gets one column with only its own events and the era markers.
- `days.<date>`: `work` (an id above), `parts` (indexes into that work's `parts`), `cue`, one short line (under about 60 characters) naming the passage's main images, shown on the lesson card, and `today`, a two- or three-sentence summary of the day's passage.

Add a `days` entry for every new day. If it is missing, the reader hides step 0 for that day.
