#!/usr/bin/env python3
"""Print misaki's phonemes for every "say" line of a day, so wrong readings can be fixed before recording.
Usage: python tools/check_readings.py days/2026-12-08.json [--grep 運慶]
Look for: particles は/へ read as ha/he after kana words, compounds split wrongly, 当て字 read literally.
Fix them with "keep", "say_fix" or "study" in the lesson file and rebuild.
"""
import json, sys
from misaki import ja
d = json.load(open(sys.argv[1], encoding='utf-8'))
pat = sys.argv[sys.argv.index('--grep') + 1] if '--grep' in sys.argv else None
g = ja.JAG2P()
for i, p in enumerate(d['paras']):
    for j, s in enumerate(p['s']):
        if pat and pat not in s['say'] and pat not in s['h']:
            continue
        print(f'{i}_{j}', s['say']); print('     ', g(s['say'])[0])
for w in d.get('vocab', []):
    r = w[1].split('／')[0]; print('vocab', r, g(r)[0])
