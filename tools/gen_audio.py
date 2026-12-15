#!/usr/bin/env python3
"""Record one voice for one day: audio/<date>/<voice>.mp3 plus <voice>.times.json.

Usage: python tools/gen_audio.py <date> <voice> [--site .] [--models models] [--pitch SEMITONES]
  voice: gongitsune | tebukuro | alpha | nezumi (Kokoro jf_* voices) | kumo (jm_kumo, male)
  --pitch: raise (or lower) the pitch by this many semitones without changing the pace. The speech is
           synthesised that much slower and then resampled, so timings stay comparable. The site's kumo
           narration uses --pitch 2 for a younger, livelier sound.

Uses kokoro-onnx with the Kokoro-82M v1.0 ONNX weights (see docs/audio.md; tools/setup_tts.sh downloads them)
and misaki's Japanese G2P. Layout: every sentence (speed 0.88, 0.3 s tail), then every vocab reading
(speed 0.9, 0.1 s tail + 0.3 s gap), then every grammar example (same). One [start, end] pair per item.
Run tools/attach_audio.py afterwards to copy the timings into days/<date>.json.
"""
import argparse, json, os, shutil, subprocess, tempfile
import numpy as np, soundfile as sf, onnxruntime as ort
from kokoro_onnx import Kokoro
from misaki import ja

ap = argparse.ArgumentParser()
ap.add_argument('date'); ap.add_argument('voice')
ap.add_argument('--site', default='.'); ap.add_argument('--models', default='models')
ap.add_argument('--threads', type=int, default=1)
ap.add_argument('--pitch', type=float, default=0.0)
a = ap.parse_args()
SR = 24000
MP3_LEVEL = 0.74  # libsndfile compression level for the no-ffmpeg path: 48 kbit/s CBR at 24 kHz mono (measured; 0.76 drops to 40)
day = json.load(open(os.path.join(a.site, 'days', a.date + '.json'), encoding='utf-8'))
outdir = os.path.join(a.site, 'audio', a.date)
os.makedirs(outdir, exist_ok=True)
so = ort.SessionOptions(); so.intra_op_num_threads = a.threads; so.inter_op_num_threads = 1
k = Kokoro.from_session(ort.InferenceSession(os.path.join(a.models, 'kokoro-v1.0.onnx'), so, providers=['CPUExecutionProvider']),
                        os.path.join(a.models, 'voices-v1.0.bin'))
g2p = ja.JAG2P()

VOICE = {'kumo': 'jm_kumo'}.get(a.voice, 'jf_' + a.voice)
R = 2 ** (a.pitch / 12)          # pitch ratio

def resample(x, r):
    """Shorten x by factor r (r > 1 raises the pitch) by cutting or padding its spectrum."""
    if r == 1: return x
    n = len(x); m = max(1, int(round(n / r)))
    X = np.fft.rfft(x); Y = np.zeros(m // 2 + 1, complex); c = min(len(X), len(Y)); Y[:c] = X[:c]
    return (np.fft.irfft(Y, m) * (m / n)).astype(np.float32)

def clip(text, speed, tail):
    ph, _ = g2p(text)
    audio, sr = k.create(ph, voice=VOICE, speed=speed / R, is_phonemes=True)
    assert sr == SR
    return np.concatenate([resample(np.asarray(audio, np.float32), R), np.zeros(int(SR * tail), np.float32)])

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
    add(clip(w[4] if len(w) > 4 else w[1].split('／')[0], 0.9, 0.1), 0.3)
for g in day['grammar']:
    add(clip(g['ex'][0], 0.9, 0.1), 0.3)
mp3 = os.path.join(outdir, a.voice + '.mp3')
pcm = np.clip(np.concatenate(parts), -1, 1)
if shutil.which('ffmpeg'):
    with tempfile.NamedTemporaryFile(suffix='.wav') as wav:
        sf.write(wav.name, pcm, SR)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav.name, '-ac', '1', '-b:a', '48k', mp3], check=True)
else:   # libsndfile's own MP3 encoder (soundfile >= 0.12): constant bitrate, so browsers seek accurately
    sf.write(mp3, pcm, SR, format='MP3', bitrate_mode='CONSTANT', compression_level=MP3_LEVEL)
json.dump(times, open(os.path.join(outdir, a.voice + '.times.json'), 'w'))
print(a.voice, a.date, 'done', round(pos / SR, 1), 's', flush=True)
