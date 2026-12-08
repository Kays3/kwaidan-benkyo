#!/usr/bin/env python3
"""Download an Aozora Bunko XHTML file and extract a passage as plain text with ruby kept as 漢字（よみ）.

Usage:
  python3 tools/fetch_aozora.py URL --start 第六夜 --end 第八夜 -o sources/2026-12-08.txt
  python3 tools/fetch_aozora.py saved_page.html --start 第六夜 --end 第八夜 -o out.txt   # a saved copy also works

- Aozora pages are Shift_JIS (CP932); the file is decoded here.
- <ruby><rb>X</rb><rp>（</rp><rt>Y</rt><rp>）</rp></ruby> becomes X（Y）.
- Gaiji images whose alt text names a JIS X 0213 code (e.g. 第3水準1-84-66) become the Unicode character.
- One output line per Aozora line; empty lines are dropped. --end is exclusive (omit it to read to the end).
"""
import argparse, html, re, sys, urllib.request

def load(src):
    if re.match(r'https?://', src):
        req = urllib.request.Request(src, headers={'User-Agent': 'kwaidan-benkyo'})
        raw = urllib.request.urlopen(req, timeout=60).read()
    else:
        raw = open(src, 'rb').read()
    for enc in ('utf-8', 'cp932', 'shift_jisx0213'):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    raise SystemExit('could not decode ' + src)

def jis0213(plane, row, cell):
    # plane 1 -> EUC-JIS-2004 two bytes; plane 2 -> 0x8F prefix
    b = bytes([0xA0 + row, 0xA0 + cell])
    if plane == 2:
        b = b'\x8f' + b
    return b.decode('euc_jisx0213')

def gaiji(m):
    alt = m.group(0)
    c = re.search(r'第[34]水準(\d)-(\d+)-(\d+)', alt)
    if c:
        try:
            return jis0213(int(c.group(1)), int(c.group(2)), int(c.group(3)))
        except Exception:
            pass
    u = re.search(r'U\+([0-9A-Fa-f]{4,5})', alt)
    if u:
        return chr(int(u.group(1), 16))
    print('warning: unmapped gaiji', alt, file=sys.stderr)
    return '※'

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('--start', required=True); ap.add_argument('--end')
    ap.add_argument('-o', '--out', required=True)
    a = ap.parse_args()
    page = load(a.src)
    m = re.search(r'<div class="main_text">(.*?)<div class="bibliographical_information">', page, re.S)
    body = m.group(1) if m else page
    body = re.sub(r'<img[^>]*class="gaiji"[^>]*>', gaiji, body)
    body = re.sub(r'<ruby><rb>(.*?)</rb>.*?<rt>(.*?)</rt>.*?</ruby>', r'\1（\2）', body, flags=re.S)
    body = re.sub(r'<br\s*/?>|</h\d>|</div>', '\n', body)
    text = html.unescape(re.sub(r'<[^>]+>', '', body))
    i = text.find(a.start)
    if i < 0:
        raise SystemExit('start marker not found: ' + a.start)
    j = text.find(a.end, i + len(a.start)) if a.end else len(text)
    if j < 0:
        raise SystemExit('end marker not found: ' + a.end)
    lines = [l.rstrip() for l in text[i:j].split('\n') if l.strip()]
    open(a.out, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print(a.out, len(lines), 'lines', sum(len(re.sub(r'（[^）]*）', '', l).replace('　', '')) for l in lines), 'chars')

if __name__ == '__main__':
    main()
