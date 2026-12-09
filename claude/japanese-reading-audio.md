# Day file schema, ruby and TTS rules, audio

Rebuilt on 2026-12-09 from the published day files and from `site/index.html`, which is the code that
reads them. The original version of this doc, including the Kokoro setup steps and the scripts
`gen_day2.py` and `attach_audio.py`, was not available. The sections marked MISSING need the
original or a fresh implementation.

## Files on the reading page

```
index.html                       the reader; do not regenerate it
days/index.json                  [{"date","day","label"}, …] in reading order; the last entry opens by default
days/<YYYY-MM-DD>.json           one lesson (Asia/Tokyo date)
audio/<YYYY-MM-DD>/<voice>.mp3   one file per voice per day (audio v2)
```

`day` restarts at 1 when a new work starts (怪談 day 1 = 2026-12-09). A link to a day is
`#dYYYYMMDD`.

## Day JSON

| Key | Type | Notes |
| --- | --- | --- |
| date | "YYYY-MM-DD" | Asia/Tokyo |
| day | int | day number within the current work |
| work | string | e.g. 「小泉八雲『怪談』戸川明三訳」; shown in the header and the source line |
| part | string | e.g. 「耳無芳一の話（一）」 |
| title | string | first words of the passage, ending in … |
| source | URL | Aozora XHTML file |
| chars | int | characters of the passage without ruby readings |
| next | string | where the next day starts, with its first words |
| paras | list | `{"s":[{"h","say"},…],"en"}` per paragraph |
| notes | list of strings | 表記メモ: old spellings, ateji, gaiji |
| vocab | list | `[word, reading, English meaning, modern equivalent]`, 8–12 items not in the bank |
| grammar | list | 2 × `{"t": point, "f": form, "n": note quoting the text, "ex": [Japanese, English]}` |
| n1 | string, optional | one N1-oriented line |
| luck | string, optional | shown under the quiz (used on the first two days only) |
| quiz | list | 6 × `{"q","o":[4 options],"x": explanation}`; **the first option is the correct one** (the page shuffles them); 3 on today's text, 3 reviewing earlier words or grammar |
| voices | list | voice ids that have audio, e.g. `["gongitsune","ryusei"]`; `[]` on a day without audio |
| audio | object, optional | `{"v":2,"t":{voice:[[start,end],…]}}`; omit on a day without audio |

### Ruby (`h`)

- Only `<ruby>` and `<rt>` tags are allowed; the page escapes everything else.
- Start from the Aozora XHTML. Convert `<ruby><rb>X</rb><rp>（</rp><rt>Y</rt><rp>）</rp></ruby>` to
  X（Y） and keep every original ruby.
- Add study-aid ruby for N1-hard or unusual readings, once per paragraph, on the kanji only (not
  the okurigana): `<ruby>祟<rt>たた</rt></ruby>られて`.
- Gaiji images (`※(「廴＋囘」…)`) are replaced by the ordinary character with a ruby and a note.

### TTS text (`say`)

`say` is `h` with each ruby replaced by its reading, plus fixes for words Kokoro misreads.
Fixes used so far: 云う→いう (all forms), 何故→なぜ, 御座います→ございます, 這入る→はいる,
方方→かたがた, 〜得ない→えない. Ordinary kanji stay as kanji. Check readings with misaki before
recording (MISSING: the exact check procedure).

### Audio v2 (MISSING: original scripts)

- One mp3 per voice per day: `audio/<date>/<voice>.mp3`.
- `audio.t[voice]` lists `[start, end]` in seconds for every sentence in reading order, then every
  vocab item (`vocab[i][0]`), then every grammar example (`grammar[i].ex[0]`). The page seeks to
  `start` and stops at `end`.
- Voices used: `gongitsune` (語り・やわらか, Kokoro-82M female voice) and `ryusei` (男声, VOICEVOX:青山龍星, tools/gen_audio_voicevox.py). `tebukuro` was replaced by `ryusei` on 2026-12-09.
  Their exact voice blends were defined in `gen_day2.py`, which is missing.
- Kokoro venv: `~/japanese-reading/tts-env`, python3 from Homebrew, plain `pip install torch`
  (MISSING: the rest of the setup steps).

## Sentence splitting

Split after 。！？ and any closing 』」） that follow, but not when the next character is ——, the
quotative と or 、 after a closing quote, or a full-width space inside a quote
(「これ誰れか内のもの！　芳一を連れて来た」). See `tools/build_mimi1.py`.
