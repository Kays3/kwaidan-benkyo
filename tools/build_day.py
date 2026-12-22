#!/usr/bin/env python3
"""Build days/<date>.json from a source passage and a lesson file.

Usage:
  python3 tools/build_day.py lessons/2026-12-08.json            # writes days/2026-12-08.json
  python3 tools/build_day.py lessons/2026-12-08.json --say-only # print the TTS text, one sentence per line

The lesson file (see lessons/*.json and docs/day-format.md) holds:
  meta      date, day, work, part, title, source, next
  text      path of the passage (from tools/fetch_aozora.py): one Aozora line per line, ruby as 漢字（よみ）
  fix_base  [[from, to], ...]  insert ｜ where the greedy ruby regex would grab too many kanji
  study     [[from, to], ...]  extra study readings, e.g. ["位地", "｜位地（いち）"]
  keep      [kanji words left as kanji in "say" because the TTS reads them right]
  say_fix   [[from, to], ...]  passage-specific reading fixes (applied before the general list)
  en        one English translation per paragraph
  notes, vocab, grammar, n1, quiz, luck   copied as they are
"""
import json, os, re, sys

RUBY = re.compile(r'｜?([一-龥々〆]+)（([ぁ-んァ-ヶー]+)）')

# General TTS reading fixes collected over earlier lessons (docs/day-format.md explains each).
GENERAL_FIX = [
    ('天探女', 'あまのじゃく'), ('第一夜', 'だいいちや'), ('第二夜', 'だいにや'), ('第三夜', 'だいさんや'),
    ('第四夜', 'だいよや'), ('第五夜', 'だいごや'), ('第六夜', 'だいろくや'), ('第七夜', 'だいななや'),
    ('第八夜', 'だいはちや'), ('第九夜', 'だいくや'), ('第十夜', 'だいじゅうや'),
    ('判然', 'はっきり'), ('真直', 'まっすぐ'), ('まっすぐに行った', 'まっすぐにいった'),
    ('置時計', 'おきどけい'), ('表には', 'おもてには'), ('爺さん', 'じいさん'), ('神さん', 'かみさん'),
    ('百年', 'ひゃくねん'), ('和尚', 'おしょう'), ('御前', 'おまえ'), ('一応', 'いちおう'),
    ('こけこっこう', 'こけこっこー'), ('真白', 'まっしろ'), ('真黒', 'まっくろ'),
    ('云', 'い'), ('眼', 'め'), ('傍', 'そば'), ('逢', 'あ'), ('女', 'おんな'), ('自分', 'じぶん'),
    ('坐', 'すわ'), ('箱', 'はこ'),
]

def prep(line, L):
    for a, b in L.get('fix_base', []):
        line = line.replace(a, b)
    for a, b in L.get('study', []):
        line = re.sub(re.escape(a) + r'(?!（)', b, line)
    return line

def to_h(t):
    return RUBY.sub(r'<ruby>\1<rt>\2</rt></ruby>', t).replace('｜', '')

def to_say(t, L, glob):
    keep = set(L.get('keep', []))
    t = RUBY.sub(lambda m: m.group(1) if m.group(1) in keep else m.group(2), t)
    for k in sorted(glob, key=len, reverse=True):          # unruby'd repeats of words ruby'd elsewhere
        if len(k) >= 2 and k not in keep:
            t = t.replace(k, glob[k])
    for a, b in L.get('say_fix', []) + GENERAL_FIX:
        t = t.replace(a, b)
    for a, b in L.get('say_after', []):                     # undo a general fix inside a kept word
        t = t.replace(a, b)
    t = t.replace('――', '、').replace('——', '、')
    t = re.sub(r'」(?=[とも])', '、', t)
    t = t.replace('「', '').replace('」', '').replace('｜', '')
    t = re.sub(r'、+', '、', t)
    t = re.sub(r'([！？])、', r'\1', t)
    return t.strip('　 ')

def split_sents(t):
    out, buf, depth = [], '', 0
    for i, c in enumerate(t):
        buf += c
        if c == '「':
            depth += 1
        elif c == '」':
            depth = max(0, depth - 1)
            if depth == 0 and t[i + 1:i + 2] == '「':
                out.append(buf); buf = ''
        elif c == '。' and depth == 0:
            out.append(buf); buf = ''
    if buf.strip():
        out.append(buf)
    out = [s.strip('　 ') for s in out if s.strip('　 ')]
    for i in range(len(out) - 1, 0, -1):                    # a trailing …… or ―― belongs to the sentence before it
        if re.fullmatch(r'[…―—]+', out[i]):
            out[i - 1] += out.pop(i)
    return out

def build(L, root):
    lines = [l for l in open(os.path.join(root, L['text']), encoding='utf-8').read().split('\n') if l.strip()]
    prepped = [prep(l, L) for l in lines]
    glob = {}
    for l in prepped:
        for m in RUBY.finditer(l):
            glob.setdefault(m.group(1), m.group(2))
    paras = []
    for l in prepped:
        if paras and (l.startswith('　「') or l.startswith('　　') or l.startswith('と')):
            tgt = paras[-1]          # verse lines and 「…」と continuations join the previous paragraph
        else:
            tgt = {'s': []}; paras.append(tgt)
        for s in split_sents(l if l.startswith('　「') else l.lstrip('　')):
            tgt['s'].append({'h': to_h(s), 'say': to_say(s, L, glob)})
    chars = sum(len(re.sub(r'（[^）]*）', '', l).replace('｜', '').replace('　', '')) for l in lines)
    return paras, chars

def main():
    path = sys.argv[1]
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    L = json.load(open(path, encoding='utf-8'))
    paras, chars = build(L, root)
    if '--say-only' in sys.argv:
        for i, p in enumerate(paras):
            for j, s in enumerate(p['s']):
                print(f'{i}_{j}\t{s["say"]}')
        return
    en = L.get('en', [])
    if len(en) != len(paras):
        raise SystemExit(f'en has {len(en)} items but the passage has {len(paras)} paragraphs')
    for p, e in zip(paras, en):
        p['en'] = e
    m = L['meta']
    day = {**{k: m[k] for k in ('date', 'day', 'work', 'part', 'title', 'source')}, 'chars': chars, 'next': m.get('next', ''),
           'paras': paras, 'notes': L.get('notes', []), 'vocab': L.get('vocab', []), 'grammar': L.get('grammar', [])}
    for k in ('n1', 'quiz', 'luck'):
        if k in L:
            day[k] = L[k]
    day['voices'] = L.get('voices', ['gongitsune', 'ryusei'])
    out = os.path.join(root, 'days', m['date'] + '.json')
    old = json.load(open(out, encoding='utf-8')) if os.path.exists(out) else {}
    if 'audio' in old and '--keep-audio' in sys.argv:
        day['audio'] = old['audio']
    json.dump(day, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(out, len(paras), 'paragraphs', sum(len(p['s']) for p in paras), 'sentences', chars, 'chars')

if __name__ == '__main__':
    main()
