# Audio

## Set-up

```bash
./tools/setup_tts.sh          # .venv + kokoro-onnx + misaki[ja] + unidic-lite + model files in ./models (~350 MB)
. .venv/bin/activate
```

Needs Python 3.10–3.12 and ffmpeg. The model files come from the kokoro-onnx GitHub release (`kokoro-v1.0.onnx`, `voices-v1.0.bin`); they are the Kokoro-82M v1.0 weights, so no Hugging Face or PyTorch download is needed. `.venv/` and `models/` are git-ignored.

If `python3` is 3.13 or newer, put a 3.12 interpreter first on `PATH` for the set-up only (before `.venv` exists, so
`uv` does not return `.venv`'s own Python):

```bash
mkdir -p /tmp/py312 && ln -sf "$(uv python find 3.12)" /tmp/py312/python3   # uv python install 3.12, if needed
PATH=/tmp/py312:$PATH ./tools/setup_tts.sh
```

If there is no ffmpeg, either `brew install ffmpeg` or keep a static binary inside `.venv`:

```bash
.venv/bin/pip install imageio-ffmpeg
ln -sf "$(.venv/bin/python -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())')" .venv/bin/ffmpeg
```

`gen_audio.py` needs ffmpeg; `gen_audio_voicevox.py` uses it when it is on `PATH` and otherwise writes the mp3 with soundfile.

`tools/gen_audio_torch.py` does the same with the PyTorch `kokoro` package (weights from huggingface.co/hexgrad/Kokoro-82M); days 1–3 were recorded that way.

## Male voice: VOICEVOX

The male voice is VOICEVOX:青山龍星 (style ノーマル, id 13), recorded with `tools/gen_audio_voicevox.py`, which keeps
the same layout and timings file as `gen_audio.py`. It replaced Kokoro's `jf_tebukuro` on 2026-12-09: Kokoro's only
Japanese male voice (`jm_kumo`) had poor pitch accent, and VOICEVOX is built for Japanese.

Install the engine once (CPU build, about 2 GB, from https://github.com/VOICEVOX/voicevox_engine/releases).
For an Intel Mac the `macos-x64 …vvppp` parts concatenate into a zip:

```bash
mkdir -p ~/opt/voicevox && cd ~/opt/voicevox
B=https://github.com/VOICEVOX/voicevox_engine/releases/download/0.26.2
curl -L -o p1 $B/voicevox_engine-macos-x64-0.26.2.001.vvppp
curl -L -o p2 $B/voicevox_engine-macos-x64-0.26.2.002.vvppp
cat p1 p2 > engine.zip && unzip -q engine.zip -d engine && rm p1 p2 engine.zip
~/opt/voicevox/engine/run --host 127.0.0.1 --cpu_num_threads 8 &
python tools/gen_audio_voicevox.py --list        # speakers and style ids
```

Terms: audio made with 青山龍星 may be used free, commercially or not, with the credit 「VOICEVOX:青山龍星」.
If a company is involved, ask ななはぴ first (https://v.seventhh.com/contact/). The page shows the credit under the
lesson. Other male voices tried: 玄野武宏 (11), 白上虎太郎 (12), 剣崎雌雄 (21).

## Words in the female voice

Kokoro reads isolated words badly: bare kana gets split in odd places, stray vowels appear at the ends, and it takes no
pitch accent. Since 2026-12-23 the vocabulary clips of the `gongitsune` track are therefore spoken by VOICEVOX:四国めたん
(ノーマル, id 2), with each word's accent written by hand in `lessons/accents.json`. The passage and the grammar examples
stay Kokoro. `tools/gen_words.py <date>` makes the swap without re-encoding the passage; run it after
`attach_audio.py`, with the engine still running. The notation is described at the top of the script. Check doubtful
accents in a dictionary (NHK or 大辞林); the engine's own guess for bare kana is sometimes wrong.

四国めたん was the clearest to speech recognition of the four female voices compared (also 九州そら, 東北ずん子, 東北イタコ).
Terms (https://zunko.jp/con_ongen_kiyaku.html): free, commercially or not, with the credit 「VOICEVOX:四国めたん」,
which the page shows under the lesson.

## Recording a day

```bash
. .venv/bin/activate
python tools/check_readings.py days/2026-12-10.json      # fix readings first (misaki, i.e. the Kokoro voice)

~/opt/voicevox/engine/run --host 127.0.0.1 --cpu_num_threads 8 > /tmp/voicevox.log 2>&1 &
ENGINE=$!
until curl -s 127.0.0.1:50021/version >/dev/null; do sleep 2; done   # the engine takes a few seconds to start

python tools/gen_audio.py 2026-12-10 gongitsune & A=$!
python tools/gen_audio_voicevox.py 2026-12-10 ryusei & B=$!
wait $A $B                                               # not a bare `wait`: it would also wait for the engine

python tools/attach_audio.py . 2026-12-10
python tools/gen_words.py 2026-12-10                     # female voice: words with set accents (lessons/accents.json)
kill $ENGINE
python3 tools/validate.py
```

`attach_audio.py` attaches the voices listed in the day file's `voices`. `build_day.py` sets it to
`["gongitsune", "ryusei"]`; a day file made any other way (2026-12-09 was built with `tools/build_mimi1.py` and
started as `[]`) needs that list set before attaching. `python tools/attach_audio.py . <date> ryusei` re-attaches one
voice and keeps the other's timings.

`check_readings.py` shows misaki's readings, which are what Kokoro speaks. VOICEVOX reads `say` with its own
dictionary (Open JTalk), so a fix for one voice can be wrong for the other. To see how VOICEVOX will read a line,
ask the running engine for its kana:

```bash
curl -s -X POST "127.0.0.1:50021/audio_query?speaker=13" --data-urlencode "text=幾箇かの石碑" -G | python3 -c "import json,sys;print(json.load(sys.stdin)['kana'])"
```

Each Kokoro voice runs on one CPU thread; about 3,000 characters take 10–15 minutes (2026-12-09: 2,721 characters,
about 12 minutes). Both scripts print a line per sentence and write the mp3 at the end.

What is recorded, in order (the page relies on this order):

| Item | Speed (Kokoro / VOICEVOX) | Silence after |
|---|---|---|
| every sentence's `say` | 0.88 / 0.95 | 0.3 s |
| every vocab reading (first one before `／`) | 0.9 / 0.95 | 0.1 s + 0.3 s |
| every grammar example `ex[0]` | 0.9 / 0.95 | 0.1 s + 0.3 s |

Output: `audio/<date>/<voice>.mp3` (mono, 48 kbit/s, 24 kHz; about 4–5 MB for a 12-minute Kokoro day and 2–3 MB
for VOICEVOX), which is committed (see Hosting below), and `<voice>.times.json`, which `attach_audio.py` copies into
the day file and which is git-ignored.

Kokoro voices in the model: `jf_alpha`, `jf_gongitsune`, `jf_nezumi`, `jf_tebukuro` (female), `jm_kumo` (male).
`jf_tebukuro` was the second voice until 2026-12-09. The page labels voices in `VN` near the top of the script in
`index.html`.

## Hosting

The mp3s are committed to the repository as `audio/<date>/<voice>.mp3` and served by GitHub Pages from the same
site as the page. Pages answers byte-range requests, so the player can jump to any sentence at once, and there are
no third-party cookies or download interstitials in the way. About 5 MB per voice per day.

The player plays the file continuously and works out the highlighted sentence from `currentTime`, on every
`timeupdate` event and every animation frame. `timeupdate` keeps firing in background tabs and with a phone screen
off, so the text stays in step with the voice.

`audio.json` lists Google Drive copies of the `gongitsune` files for 2026-12-05 to 12-08 (folder:
https://drive.google.com/drive/folders/1G1PKW4hXRrws-gn7vs1hd2YDREdFD3GQ). The player tries it only if the local
file fails to load, and then offers a link to Drive's own player. Browsers usually refuse to stream from
`drive.usercontent.google.com` inside a page (it worked with curl but not in Chrome in testing on 2026-12-09), which
is why the site does not depend on it. Adding a Drive id for a new day is optional.

After recording a day:

1. Keep `audio/<date>/gongitsune.mp3` and `ryusei.mp3` in place and commit them (the `*.times.json` files are ignored).
2. Optionally upload them to the Drive folder as `<date>_<voice>.mp3` and add the file ids to `audio.json`.
3. Run `python3 tools/validate.py`. It checks that each mp3 exists and is long enough for its timings.
4. After pushing, wait for the Pages build (`gh api repos/Kays3/kwaidan-benkyo/pages/builds/latest --jq .status`
   shows `built`) and check that the live file answers a range request with 206:

   ```bash
   curl -s -o /dev/null -w '%{http_code}\n' -r 0-1023 https://kays3.github.io/kwaidan-benkyo/audio/2026-12-10/ryusei.mp3
   ```

## Why one file per day

An earlier version stored one mp3 per sentence; a day had about 280 files. One file per voice with timings keeps the repository small, loads faster, and the player still starts at any sentence.
