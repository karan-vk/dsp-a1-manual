#!/usr/bin/env python3 -I
"""List every em dash (U+2014) in data/**/*.json, data/notes/*.md, design/DESIGN.md and work/tmp/**/*.py.

Usage: python3 -I work/tmp/emdash-scan.py [--summary] [--ctx N] [--only SUBSTR]
"""
import json, os, sys, glob

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ED = '\u2014'
args = sys.argv[1:]
summary = '--summary' in args
ctx = 40
only = None
if '--ctx' in args:
    ctx = int(args[args.index('--ctx') + 1])
if '--only' in args:
    only = args[args.index('--only') + 1]


def walk(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items():
            if ED in k:
                yield path + '/' + k + ' (KEY)', k
            yield from walk(v, path + '/' + k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, path + '[%d]' % i)
    elif isinstance(o, str) and ED in o:
        yield path, o


def snippet(s):
    out = []
    i = 0
    while True:
        j = s.find(ED, i)
        if j < 0:
            break
        out.append(s[max(0, j - ctx):j] + '[' + ED + ']' + s[j + 1:j + 1 + ctx])
        i = j + 1
    return out


counts = {}
rows = []
for f in sorted(glob.glob(os.path.join(ROOT, 'data', '**', '*.json'), recursive=True)):
    rel = os.path.relpath(f, ROOT)
    try:
        d = json.load(open(f, encoding='utf-8'))
    except Exception as e:
        print('!! cannot parse', rel, e)
        continue
    for p, s in walk(d):
        for sn in snippet(s):
            counts[rel] = counts.get(rel, 0) + 1
            rows.append((rel, p, sn))
for pat in ('data/**/*.md', 'design/DESIGN.md', 'work/tmp/*.py', 'work/tmp/**/*.py'):
    for f in sorted(set(glob.glob(os.path.join(ROOT, pat), recursive=True))):
        rel = os.path.relpath(f, ROOT)
        for n, line in enumerate(open(f, encoding='utf-8').read().split('\n'), 1):
            if ED in line:
                for sn in snippet(line):
                    counts[rel] = counts.get(rel, 0) + 1
                    rows.append((rel, 'line %d' % n, sn))
if not summary:
    for rel, p, sn in rows:
        if only and only not in rel:
            continue
        print('%s | %s | %s' % (rel, p, sn.replace('\n', '\\n')))
print('--- counts per file')
for k in sorted(counts):
    print('%5d  %s' % (counts[k], k))
print('TOTAL', sum(counts.values()))
