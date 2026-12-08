import json, sys, os
site, date = sys.argv[1], sys.argv[2]
p = os.path.join(site, 'days', date + '.json')
d = json.load(open(p, encoding='utf-8'))
t = {v: json.load(open(os.path.join(site, 'audio', date, v + '.times.json'))) for v in d['voices']}
n = sum(len(x['s']) for x in d['paras']) + len(d['vocab']) + len(d['grammar'])
assert all(len(x) == n for x in t.values()), (n, {k: len(v) for k, v in t.items()})
d['audio'] = {'v': 2, 't': t}
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(date, 'ok', n)
