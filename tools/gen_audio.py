#!/usr/bin/env python3
"""Record one voice for one day: audio/<date>/<voice>.mp3 plus <voice>.times.json.

Usage: python tools/gen_audio.py <date> <voice> [--site .] [--models models]
  voice: gongitsune | tebukuro | alpha | nezumi (Kokoro jf_* voices)

Uses kokoro-onnx with the Kokoro-82M v1.0 ONNX weights (see docs/audio.md; tools/setup_tts.sh downloads them)
and misaki's Japanese G2P. Layout: every sentence (speed 0.88, 0.3 s tail), then every vocab reading
(speed 0.9, 0.1 s tail + 0.3 s gap), then every grammar example (same). One [start, end] pair per item.
Run tools/attach_audio.py afterwards to copy the timings into days/<date>.json.
"""
import argparse, json, os, subprocess, tempfile
import numpy as np, soundfile as sf, onnxruntime as ort
from kokoro_onnx import Kokoro
from misaki import ja

ap = argparse.ArgumentParser()
ap.add_argument('date'); ap.add_argument('voice')
ap.add_argument('--site', default='.'); ap.add_argument('--models', default='models')
ap.add_argument('--threads', type=int, default=1)
a = ap.parse_args()
SR = 24000
day = json.load(open(os.path.join(a.site, 'days', a.date + '.json'), encoding='utf-8'))
outdir = os.path.join(a.site, 'audio', a.date)
os.makedirs(outdir, exist_ok=True)
so = ort.SessionOptions(); so.intra_op_num_threads = a.threads; so.inter_op_num_threads = 1
k = Kokoro.from_session(ort.InferenceSession(os.path.join(a.models, 'kokoro-v1.0.onnx'), so, providers=['CPUExecutionProvider']),
                        os.path.join(a.models, 'voices-v1.0.bin'))
g2p = ja.JAG2P()

def clip(text, speed, tail):
    ph, _ = g2p(text)
    audio, sr = k.create(ph, voice='jf_' + a.voice, speed=speed, is_phonemes=True)
    assert sr == SR
    return np.concatenate([np.asarray(audio, np.float32), np.zeros(int(SR * tail), np.float32)])

parts, times, pos = [], [], 0
def add(x, gap=0.0):
    global pos
    times.append([round(pos / SR, 3), round((pos + len(x)) / SR, 3)])
    parts.append(x); pos += len(x)
    if gap:
        z = np.zeros(int(SR * gap), np.float32); parts.append(z); pos += len(z)

n = sum(len(p['s']) for p in day['paras'])
for p in day['paras']:
    for s in p['s']:
        add(clip(s['say'], 0.88, 0.3))
        print(a.voice, 'sentence', len(times), '/', n, flush=True)
for w in day['vocab']:
    add(clip(w[1].split('／')[0], 0.9, 0.1), 0.3)
for g in day['grammar']:
    add(clip(g['ex'][0], 0.9, 0.1), 0.3)
with tempfile.NamedTemporaryFile(suffix='.wav') as wav:
    sf.write(wav.name, np.concatenate(parts), SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav.name, '-ac', '1', '-b:a', '48k',
                    os.path.join(outdir, a.voice + '.mp3')], check=True)
json.dump(times, open(os.path.join(outdir, a.voice + '.times.json'), 'w'))
print(a.voice, a.date, 'done', round(pos / SR, 1), 's', flush=True)
