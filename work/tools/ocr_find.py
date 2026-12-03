#!/usr/bin/env python3
"""Search merged OCR.   python3 tools/ocr_find.py <regex> [pages e.g. 54-61 or 56] [--word]
Prints: page x y w h rot | matched text   (word-level boxes when --word, else line-level). Case-sensitive regex.
Also:   python3 tools/ocr_find.py --region <page> <x> <y> <w> <h>   -> all OCR words inside a region."""
import json, re, sys, os, glob
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE)
args = sys.argv[1:]
def load(p):
    f = os.path.join(WORK, 'ocr', 'p-%02d.json' % p)
    return json.load(open(f)) if os.path.exists(f) else None
if args and args[0] == '--region':
    p, x, y, w, h = map(int, args[1:6]); d = load(p)
    for l in d['lines']:
        for wd in l['words']:
            cx, cy = wd['x'] + wd['w'] / 2, wd['y'] + wd['h'] / 2
            if x <= cx <= x + w and y <= cy <= y + h: print(p, wd['x'], wd['y'], wd['w'], wd['h'], 'r%d' % l['rot'], '|', wd['t'])
    sys.exit()
word = '--word' in args; args = [a for a in args if a != '--word']
rx = re.compile(args[0]); pages = range(1, 92)
if len(args) > 1:
    a, _, b = args[1].partition('-'); pages = range(int(a), int(b or a) + 1)
for p in pages:
    d = load(p)
    if not d: continue
    for l in d['lines']:
        if word:
            for wd in l['words']:
                if rx.search(wd['t']): print(p, wd['x'], wd['y'], wd['w'], wd['h'], 'r%d' % l['rot'], '|', wd['t'])
        elif rx.search(l['t']): print(p, l['x'], l['y'], l['w'], l['h'], 'r%d' % l['rot'], '|', l['t'])
