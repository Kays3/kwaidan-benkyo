#!/usr/bin/env python3
"""Same as gen_audio.py but with the PyTorch `kokoro` package (weights from huggingface.co/hexgrad/Kokoro-82M).
Days 1-3 on the page were recorded this way. Usage: python tools/gen_audio_torch.py <date> <voice> [--site .]
Install: pip install --extra-index-url https://download.pytorch.org/whl/cpu torch "kokoro>=0.9" "misaki[ja]" soundfile unidic-lite
"""
import argparse, json, os, subprocess, tempfile
import numpy as np, soundfile as sf
ap = argparse.ArgumentParser(); ap.add_argument('date'); ap.add_argument('voice'); ap.add_argument('--site', default='.')
a = ap.parse_args()
SR = 24000
day = json.load(open(os.path.join(a.site, 'days', a.date + '.json'), encoding='utf-8'))
outdir = os.path.join(a.site, 'audio', a.date); os.makedirs(outdir, exist_ok=True)
from kokoro import KPipeline
pipe = KPipeline(lang_code='j', repo_id='hexgrad/Kokoro-82M')
def clip(text, speed, tail):
    x = np.concatenate([r.audio for r in pipe(text, voice='jf_' + a.voice, speed=speed)]).astype(np.float32)
    return np.concatenate([x, np.zeros(int(SR * tail), np.float32)])
parts, times, pos = [], [], 0
def add(x, gap=0.0):
    global pos
    times.append([round(pos / SR, 3), round((pos + len(x)) / SR, 3)]); parts.append(x); pos += len(x)
    if gap:
        z = np.zeros(int(SR * gap), np.float32); parts.append(z); pos += len(z)
for p in day['paras']:
    for s in p['s']:
        add(clip(s['say'], 0.88, 0.3))
for w in day['vocab']:
    add(clip(w[1].split('／')[0], 0.9, 0.1), 0.3)
for g in day['grammar']:
    add(clip(g['ex'][0], 0.9, 0.1), 0.3)
with tempfile.NamedTemporaryFile(suffix='.wav') as wav:
    sf.write(wav.name, np.concatenate(parts), SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav.name, '-ac', '1', '-b:a', '48k', os.path.join(outdir, a.voice + '.mp3')], check=True)
json.dump(times, open(os.path.join(outdir, a.voice + '.times.json'), 'w'))
print(a.voice, a.date, 'done', round(pos / SR, 1), 's')
