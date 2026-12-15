#!/usr/bin/env python3
"""Record one VOICEVOX voice for one day: audio/<date>/<voice>.mp3 plus <voice>.times.json.

Same layout as tools/gen_audio.py, so the page and tools/attach_audio.py work unchanged: every sentence
(0.3 s tail), then every vocab reading (0.1 s tail + 0.3 s gap), then every grammar example (same).

Needs a running VOICEVOX engine (https://github.com/VOICEVOX/voicevox_engine), by default on 127.0.0.1:50021:
    ~/opt/voicevox/engine/run --host 127.0.0.1 --cpu_num_threads 8 &

Usage: python tools/gen_audio_voicevox.py <date> <voice> [--speaker ID] [--speed 1.0] [--site .]
  voice: a key from VOICES below (it names the mp3 and the entry in the day file), or any name with --speaker.
  --list prints the engine's speakers and style ids.

Each VOICEVOX character has its own terms; most require a credit such as "VOICEVOX:玄野武宏" wherever the audio
is used. The page shows the credit from VOICES (see VN/credit in index.html and docs/audio.md).
"""
import argparse, io, json, os, shutil, subprocess, sys, tempfile, urllib.parse, urllib.request
import numpy as np, soundfile as sf

# key: (style id in VOICEVOX 0.26, credit line)
VOICES = {
    'takehiro': (11, 'VOICEVOX:玄野武宏'),
    'kotaro':   (12, 'VOICEVOX:白上虎太郎'),
    'ryusei':   (13, 'VOICEVOX:青山龍星'),
    'mesuo':    (21, 'VOICEVOX:剣崎雌雄'),
}
SR = 24000
MP3_LEVEL = 0.74   # libsndfile: 48 kbit/s CBR at 24 kHz mono (same as gen_audio.py)

ap = argparse.ArgumentParser()
ap.add_argument('date', nargs='?'); ap.add_argument('voice', nargs='?')
ap.add_argument('--speaker', type=int); ap.add_argument('--speed', type=float, default=1.0)
ap.add_argument('--pitch', type=float, default=0.0, help='VOICEVOX pitchScale, about -0.15..0.15')
ap.add_argument('--intonation', type=float, default=1.0)
ap.add_argument('--site', default='.'); ap.add_argument('--engine', default='http://127.0.0.1:50021')
ap.add_argument('--list', action='store_true')
a = ap.parse_args()

def call(path, params, body=None):
    url = a.engine + path + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, data=body if body is not None else b'', method='POST',
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()

if a.list:
    for s in json.load(urllib.request.urlopen(a.engine + '/speakers')):
        print(s['name'], [(st['name'], st['id']) for st in s['styles']])
    sys.exit(0)
if not (a.date and a.voice): ap.error('date and voice are required')
speaker = a.speaker if a.speaker is not None else VOICES[a.voice][0]

def clip(text, speed, tail):
    q = json.loads(call('/audio_query', {'text': text, 'speaker': speaker}))
    q.update(speedScale=speed * a.speed, pitchScale=a.pitch, intonationScale=a.intonation,
             prePhonemeLength=0.05, postPhonemeLength=0.05, outputSamplingRate=SR, outputStereo=False)
    x, sr = sf.read(io.BytesIO(call('/synthesis', {'speaker': speaker}, json.dumps(q).encode())), dtype='float32')
    assert sr == SR, sr
    if x.ndim > 1: x = x.mean(axis=1)
    return np.concatenate([x, np.zeros(int(SR * tail), np.float32)])

day = json.load(open(os.path.join(a.site, 'days', a.date + '.json'), encoding='utf-8'))
outdir = os.path.join(a.site, 'audio', a.date); os.makedirs(outdir, exist_ok=True)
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
        add(clip(s['say'], 0.95, 0.3))
        print(a.voice, 'sentence', len(times), '/', n, flush=True)
for w in day['vocab']:
    add(clip(w[4] if len(w) > 4 else w[1].split('／')[0], 0.95, 0.1), 0.3)
for g in day['grammar']:
    add(clip(g['ex'][0], 0.95, 0.1), 0.3)

mp3 = os.path.join(outdir, a.voice + '.mp3')
pcm = np.clip(np.concatenate(parts), -1, 1)
if shutil.which('ffmpeg'):
    with tempfile.NamedTemporaryFile(suffix='.wav') as wav:
        sf.write(wav.name, pcm, SR)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav.name, '-ac', '1', '-b:a', '48k', mp3], check=True)
else:
    sf.write(mp3, pcm, SR, format='MP3', bitrate_mode='CONSTANT', compression_level=MP3_LEVEL)
json.dump(times, open(os.path.join(outdir, a.voice + '.times.json'), 'w'))
print(a.voice, a.date, 'done', round(pos / SR, 1), 's', flush=True)
