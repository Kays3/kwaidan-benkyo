#!/usr/bin/env python3
"""Check every day file against docs/day-format.md, that its audio is in audio/<date>/<voice>.mp3 and covers every timing,
and that art.json points at images that exist. Exit code 1 on any problem.
Usage: python3 tools/validate.py [site_dir]
"""
import json, os, re, sys
site = sys.argv[1] if len(sys.argv) > 1 else '.'
bad = []
aj = os.path.join(site, 'audio.json')
DRIVE = json.load(open(aj, encoding='utf-8')).get('files', {}) if os.path.exists(aj) else {}
arj = os.path.join(site, 'art.json')
ART = json.load(open(arj, encoding='utf-8')).get('files', {}) if os.path.exists(arj) else {}
wj = os.path.join(site, 'works.json'); WK = json.load(open(wj, encoding='utf-8')) if os.path.exists(wj) else {}
acj = os.path.join(site, 'lessons', 'accents.json'); ACC = json.load(open(acj, encoding='utf-8')) if os.path.exists(acj) else {}
def err(m): bad.append(m)
idx = json.load(open(os.path.join(site, 'days', 'index.json'), encoding='utf-8'))
for e in idx:
    p = os.path.join(site, 'days', e['date'] + '.json')
    if not os.path.exists(p):
        err(f'{e["date"]}: listed in index.json but days/{e["date"]}.json is missing'); continue
    d = json.load(open(p, encoding='utf-8'))
    for k in ('date', 'day', 'work', 'part', 'title', 'source', 'chars', 'paras', 'notes', 'vocab', 'grammar', 'voices'):
        if k not in d: err(f'{e["date"]}: missing "{k}"')
    for i, para in enumerate(d.get('paras', [])):
        if 'en' not in para: err(f'{e["date"]}: paragraph {i} has no "en"')
        for j, s in enumerate(para['s']):
            if re.search(r'<(?!/?(ruby|rt)>)', s['h']): err(f'{e["date"]}: {i}_{j} "h" has tags other than ruby/rt')
            if re.search(r'[「」（）｜<]', s['say']): err(f'{e["date"]}: {i}_{j} "say" still has 「」（）｜ or markup')
    for q in d.get('quiz', []):
        if len(q['o']) != 4: err(f'{e["date"]}: quiz "{q["q"][:12]}" does not have 4 options')
    n = sum(len(x['s']) for x in d.get('paras', [])) + len(d.get('vocab', [])) + len(d.get('grammar', []))
    acc = ACC.get(e['date'])
    if 'gongitsune' in d.get('voices', []):
        if not acc: err(f'{e["date"]}: no entry in lessons/accents.json (needed by tools/gen_words.py)')
        elif len(acc) != len(d['vocab']): err(f'{e["date"]}: lessons/accents.json has {len(acc)} words, the day has {len(d["vocab"])}')
        elif 'gongitsune' not in d.get('audio', {}).get('rev', {}): err(f'{e["date"]}: the word clips of gongitsune are still Kokoro; run tools/gen_words.py')
    if 'audio' in d:
        for v in d['voices']:
            t = d['audio']['t'].get(v, [])
            if len(t) != n: err(f'{e["date"]}: {v} has {len(t)} timings, expected {n}')
            mp3 = os.path.join(site, 'audio', e['date'], v + '.mp3')
            if not os.path.exists(mp3):
                err(f'{e["date"]}: audio/{e["date"]}/{v}.mp3 is missing (the page plays this file; a Drive copy is only a fallback)')
            elif t:
                secs = os.path.getsize(mp3) * 8 / 48000   # recordings are 48 kbit/s CBR
                if t[-1][1] > secs + 0.5: err(f'{e["date"]}: {v} timings run to {t[-1][1]:.1f} s but the mp3 is about {secs:.1f} s')
    else:
        print(f'{e["date"]}: text only (no audio)')
    a = ART.get(e['date'])
    if not a: print(f'{e["date"]}: no picture in art.json')
    else:
        for k in ('src', 'title', 'artist', 'credit', 'license', 'link'):
            if not a.get(k): err(f'{e["date"]}: art.json entry has no "{k}"')
        if a.get('src') and not os.path.exists(os.path.join(site, a['src'])): err(f'{e["date"]}: {a["src"]} is missing')
        for i, m in enumerate(a.get('more', [])):
            for k in ('src', 'title', 'artist', 'credit', 'license', 'link', 'jp', 'why', 'alt', 'w', 'h'):
                if not m.get(k): err(f'{e["date"]}: extra picture {i + 1} has no "{k}"')
            if not re.match(r'(Public domain|CC0)', m.get('license', '')): err(f'{e["date"]}: extra picture {i + 1} is not public domain or CC0')
            if not os.path.exists(os.path.join(site, m.get('src', '-'))): err(f'{e["date"]}: {m.get("src")} is missing')
            if not 0 <= m.get('at', -1) < len(d['paras']): err(f'{e["date"]}: extra picture {i + 1}: "at" is not a paragraph of the text')
        th = os.path.join('art', 'thumb', e['date'] + '.jpg')
        if not os.path.exists(os.path.join(site, th)): err(f'{e["date"]}: {th} is missing (the lesson list shows it; make it from the picture, 240 px)')
    wd = (WK.get('days') or {}).get(e['date'])
    if not wd: err(f'{e["date"]}: no entry in works.json "days"')
    elif not wd.get('cue'): err(f'{e["date"]}: works.json day has no "cue" (one short line for the lesson list)')
print('\n'.join(bad) if bad else f'ok: {len(idx)} days')
sys.exit(1 if bad else 0)
