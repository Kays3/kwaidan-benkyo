# Audio

## Set-up

```bash
./tools/setup_tts.sh          # .venv + kokoro-onnx + misaki[ja] + unidic-lite + model files in ./models (~350 MB)
. .venv/bin/activate
```

Needs Python 3.10–3.12 and ffmpeg. The model files come from the kokoro-onnx GitHub release (`kokoro-v1.0.onnx`, `voices-v1.0.bin`); they are the Kokoro-82M v1.0 weights, so no Hugging Face or PyTorch download is needed. `models/` is git-ignored.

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

## Recording a day

```bash
python tools/check_readings.py days/2026-12-10.json      # fix readings first
python tools/gen_audio.py 2026-12-10 gongitsune &
python tools/gen_audio_voicevox.py 2026-12-10 ryusei &   # needs the VOICEVOX engine, below
wait
python tools/attach_audio.py . 2026-12-10
python3 tools/validate.py
```

Each voice runs on one CPU thread; about 3,000 characters take 10–15 minutes per voice, and the two voices run in parallel. The script prints a line per sentence and writes the mp3 at the end.

What is recorded, in order (the page relies on this order):

| Item | Speed | Silence after |
|---|---|---|
| every sentence's `say` | 0.88 | 0.3 s |
| every vocab reading (first one before `／`) | 0.9 | 0.1 s + 0.3 s |
| every grammar example `ex[0]` | 0.9 | 0.1 s + 0.3 s |

Output: `audio/<date>/<voice>.mp3` (git-ignored; see Hosting below) (mono, 48 kbit/s, 24 kHz, about 5 MB for a 13-minute day) and `<voice>.times.json`, which `attach_audio.py` copies into the day file and which is not committed.

Voices available in the model: `jf_alpha`, `jf_gongitsune`, `jf_nezumi`, `jf_tebukuro` (female), `jm_kumo` (male). The page labels them in `VN` near the top of the script in `index.html`.

## Hosting

The mp3s are committed to the repository as `audio/<date>/<voice>.mp3` and served by GitHub Pages from the same
site as the page. Pages answers byte-range requests, so the player can jump to any sentence at once, and there are
no third-party cookies or download interstitials in the way. About 5 MB per voice per day.

The player plays the file continuously and works out the highlighted sentence from `currentTime`, on every
`timeupdate` event and every animation frame. `timeupdate` keeps firing in background tabs and with a phone screen
off, so the text stays in step with the voice.

`audio.json` still lists a Google Drive copy of each file (folder:
https://drive.google.com/drive/folders/1G1PKW4hXRrws-gn7vs1hd2YDREdFD3GQ). The player tries it only if the local
file fails to load, and then offers a link to Drive's own player. Browsers usually refuse to stream from
`drive.usercontent.google.com` inside a page (it worked with curl but not in Chrome in testing on 2026-12-09), which
is why the site does not depend on it. Adding a Drive id for a new day is optional.

After recording a day:

1. Keep `audio/<date>/gongitsune.mp3` and `ryusei.mp3` in place and commit them (the `*.times.json` files are ignored).
2. Optionally upload them to the Drive folder as `<date>_<voice>.mp3` and add the file ids to `audio.json`.
3. Run `python3 tools/validate.py`. It checks that each mp3 exists and is long enough for its timings.

## Why one file per day

An earlier version stored one mp3 per sentence; a day had about 280 files. One file per voice with timings keeps the repository small, loads faster, and the player still starts at any sentence.
