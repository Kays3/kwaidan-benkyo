"""Copy recorded timings into the day file.
Usage: python tools/attach_audio.py <site> <date> [voice ...]
With voices, only those are (re)attached and the other voices' timings are kept; without, every voice in "voices"."""
import json, sys, os
site, date, only = sys.argv[1], sys.argv[2], sys.argv[3:]
p = os.path.join(site, 'days', date + '.json')
d = json.load(open(p, encoding='utf-8'))
old = (d.get('audio') or {}).get('t', {})
t = {v: old[v] for v in d['voices'] if v in old and only and v not in only}
for v in (only or d['voices']):
    t[v] = json.load(open(os.path.join(site, 'audio', date, v + '.times.json')))
n = sum(len(x['s']) for x in d['paras']) + len(d['vocab']) + len(d['grammar'])
assert all(len(x) == n for x in t.values()), (n, {k: len(v) for k, v in t.items()})
assert set(t) == set(d['voices']), ('timings missing for', set(d['voices']) - set(t))
d['audio'] = {'v': 2, 't': {v: t[v] for v in d['voices']}}
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(date, 'ok', n, list(d['audio']['t']))
