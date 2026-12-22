#!/usr/bin/env python3
"""Replace the vocabulary clips in a day's female track with a VOICEVOX voice that is given each word's pitch accent.

Kokoro (gongitsune) reads sentences well but isolated words badly: a bare kana word gets split in odd places, picks up
stray vowels, and there is no way to give it an accent. So the words of the gongitsune track are spoken by
VOICEVOX:四国めたん, from the readings in lessons/accents.json.

Usage: python tools/gen_words.py <date> [...] [--voice gongitsune] [--speaker 2] [--site .]
Run it after tools/attach_audio.py, with the VOICEVOX engine running. It can be run again at any time.

lessons/accents.json: {date: [one entry per vocab item]} in VOICEVOX kana notation. ' comes after the accented mora
(after the last mora for a flat word), / separates accent phrases, _ marks a devoiced mora, long vowels are written
out (ヒョオバン').

The passage is not re-encoded: its mp3 frames are kept byte for byte up to the silence after the last sentence, then
the words and the grammar examples (decoded from the old file) are encoded and added. days/<date>.json gets the new
timings and audio.rev, which the page adds to the mp3 address so that a cached old file is never used with them.
"""
import argparse, hashlib, io, json, os, re, shutil, struct, subprocess, urllib.parse, urllib.request
import numpy as np, soundfile as sf

ap = argparse.ArgumentParser()
ap.add_argument('dates', nargs='+'); ap.add_argument('--voice', default='gongitsune')
ap.add_argument('--speaker', type=int, default=2); ap.add_argument('--speed', type=float, default=0.9)
ap.add_argument('--site', default='.'); ap.add_argument('--engine', default='http://127.0.0.1:50021')
a = ap.parse_args()
SR, SPF, DELAY = 24000, 576, 1105      # samples per frame; LAME encoder + decoder delay that players skip
FF = shutil.which('ffmpeg') or os.path.join(a.site, '.venv', 'bin', 'ffmpeg')
RATES = [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160]

def call(path, body=None, **params):
    req = urllib.request.Request(a.engine + path + '?' + urllib.parse.urlencode(params), data=body or b'', method='POST',
                                 headers={'Content-Type': 'application/json'})
    return urllib.request.urlopen(req, timeout=300).read()

def say(kana):
    q = json.loads(call('/audio_query', text='あ', speaker=a.speaker))
    q['accent_phrases'] = json.loads(call('/accent_phrases', text=kana, speaker=a.speaker, is_kana='true'))
    q.update(speedScale=a.speed, prePhonemeLength=0.05, postPhonemeLength=0.1, outputSamplingRate=SR, outputStereo=False)
    x, sr = sf.read(io.BytesIO(call('/synthesis', json.dumps(q).encode(), speaker=a.speaker)), dtype='float32')
    assert sr == SR and x.ndim == 1
    return x

def decode(mp3):
    r = subprocess.run([FF, '-v', 'error', '-i', mp3, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)

def encode(pcm):
    r = subprocess.run([FF, '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '48k', '-reservoir', '0',
                        '-write_xing', '0', '-id3v2_version', '0', '-f', 'mp3', '-'], input=pcm.astype(np.float32).tobytes(), capture_output=True, check=True)
    return r.stdout

def frames(b):
    """Split an mp3 (24 kHz MPEG-2 layer III) into its ID3 header and a list of frames."""
    p = 10 + sum((b[6 + i] & 127) << (21 - 7 * i) for i in range(4)) if b[:3] == b'ID3' else 0
    head, out = b[:p], []
    while p + 4 <= len(b) and b[p] == 0xFF and b[p + 1] & 0xFE == 0xF2:
        n = 72 * RATES[b[p + 2] >> 4] * 1000 // SR + (b[p + 2] >> 1 & 1)
        out.append(b[p:p + n]); p += n
    return head, out

def crc16(b):
    c = 0
    for x in b:
        c ^= x
        for _ in range(8): c = c >> 1 ^ (0xA001 if c & 1 else 0)
    return c

def patch_info(f, audio):
    """Write the new length into the Info frame (constant bitrate, so the seek table is a straight line)."""
    f = bytearray(f); i = f.index(b'Info'); size = len(f) + sum(map(len, audio))
    f[i + 8:i + 16] = struct.pack('>II', len(audio), size)
    f[i + 16:i + 116] = bytes(min(255, k * 256 // 100) for k in range(100))
    t = i + 120                                              # LAME tag
    f[t + 22] &= 0xF0; f[t + 23] = 0                         # no end padding to trim
    f[t + 28:t + 32] = struct.pack('>I', size)
    f[t + 34:t + 36] = struct.pack('>H', crc16(f[:t + 34]))
    return bytes(f)

def level(x):
    e = np.array([np.sqrt((x[i:i + 480] ** 2).mean()) for i in range(0, len(x) - 480, 480)])
    return np.sqrt((e[e > e.max() * 0.1] ** 2).mean())

ACC = json.load(open(os.path.join(a.site, 'lessons', 'accents.json'), encoding='utf-8'))
for date in a.dates:
    dp = os.path.join(a.site, 'days', date + '.json'); mp3 = os.path.join(a.site, 'audio', date, a.voice + '.mp3')
    day = json.load(open(dp, encoding='utf-8')); T = day['audio']['t'][a.voice]; kana = ACC[date]
    ns = sum(len(p['s']) for p in day['paras']); nw = len(day['vocab'])
    assert len(kana) == nw, (date, 'accents.json has', len(kana), 'entries for', nw, 'words')
    old = decode(mp3); head, fr = frames(open(mp3, 'rb').read())
    has_info = b'Info' in fr[0][:60]
    assert has_info, 'no Info frame'
    end = int(T[ns - 1][1] * SR)
    cut = (end - int(0.1 * SR) + DELAY) // SPF               # inside the 0.3 s of silence after the last sentence
    assert np.abs(old[end - int(0.2 * SR):end]).max() < 0.01, (date, 'no silence after the last sentence')
    pos0 = cut * SPF                                         # sample of the final file where the new part starts
    parts, times, pos = [np.zeros(end - pos0 + int(0.2 * SR), np.float32)], [], 0
    pos = len(parts[0])
    def add(x):
        global pos
        times.append([round((pos0 + pos) / SR, 3), round((pos0 + pos + len(x)) / SR, 3)])
        parts.extend([x, np.zeros(int(0.3 * SR), np.float32)]); pos += len(x) + int(0.3 * SR)
    words = [say(k) for k in kana]
    gain = level(old[:end]) / level(np.concatenate(words))
    gain = min(gain, 0.97 / max(np.abs(w).max() for w in words))
    for w in words: add(np.concatenate([w * gain, np.zeros(int(0.1 * SR), np.float32)]))
    for s, e in T[ns + nw:]: add(old[int(s * SR):int(e * SR)])
    new = fr[1:1 + cut] + frames(encode(np.concatenate(parts)))[1]
    data = head + patch_info(fr[0], new) + b''.join(new)
    open(mp3, 'wb').write(data)
    chk = decode(mp3); n = end - int(0.15 * SR)
    assert np.array_equal(chk[:n], old[:n]), (date, 'the passage changed')
    day['audio']['t'][a.voice] = T[:ns] + times
    day['audio'].setdefault('rev', {})[a.voice] = hashlib.sha1(data).hexdigest()[:8]
    json.dump(day, open(dp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(date, a.voice, nw, 'words replaced; gain %.2f; %.1f s' % (gain, len(chk) / SR), flush=True)
