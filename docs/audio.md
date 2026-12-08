# Audio

## Set-up

```bash
./tools/setup_tts.sh          # .venv + kokoro-onnx + misaki[ja] + unidic-lite + model files in ./models (~350 MB)
. .venv/bin/activate
```

Needs Python 3.10–3.12 and ffmpeg. The model files come from the kokoro-onnx GitHub release (`kokoro-v1.0.onnx`, `voices-v1.0.bin`); they are the Kokoro-82M v1.0 weights, so no Hugging Face or PyTorch download is needed. `models/` is git-ignored.

`tools/gen_audio_torch.py` does the same with the PyTorch `kokoro` package (weights from huggingface.co/hexgrad/Kokoro-82M); days 1–3 were recorded that way.

## Recording a day

```bash
python tools/check_readings.py days/2026-12-10.json      # fix readings first
python tools/gen_audio.py 2026-12-10 gongitsune &
python tools/gen_audio.py 2026-12-10 tebukuro &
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

## Hosting on Google Drive

The mp3s are not in the repository. They live in a public Google Drive folder:
https://drive.google.com/drive/folders/1G1PKW4hXRrws-gn7vs1hd2YDREdFD3GQ (shared as "anyone with the link can view").

`audio.json` in the repository root maps each day and voice to its Drive file id:

```json
{"url": "https://drive.usercontent.google.com/download?export=download&id={id}",
 "view": "https://drive.google.com/file/d/{id}/view",
 "files": {"2026-12-08": {"gongitsune": "1s7s…", "tebukuro": "1tfQ…"}}}
```

The player streams `url` with the id filled in. If a browser refuses the stream, it shows a link to `view`, Drive's own player. A day with no entry falls back to a local `audio/<date>/<voice>.mp3`, which is handy for testing before upload.

After recording a day:

1. Upload `audio/<date>/gongitsune.mp3` and `tebukuro.mp3` to the Drive folder, named `<date>_<voice>.mp3` (they inherit the folder's link sharing).
2. Copy each file id (the part after `/d/` in its share link) into `audio.json`.
3. Run `python3 tools/validate.py`.

Keep the file ids stable: replacing a recording means uploading a new version of the same Drive file (Manage versions), not a new file.

## Why one file per day

An earlier version stored one mp3 per sentence; a day had about 280 files. One file per voice with timings keeps the repository small, loads faster, and the player still starts at any sentence.
