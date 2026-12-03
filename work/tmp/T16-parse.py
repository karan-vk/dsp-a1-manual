#!/usr/bin/env python3
"""T16: build a DRAFT of parts-list rows for pdf pages 63-66 from the Vision OCR.
Output: work/tmp/T16-draft.json  (list of {page,col,idx,mark,ref,partNo,type,desc_tokens:[[x,text]],bbox,cy})
The draft is only a starting point: every row is then proofread against image crops (see T16-build.py)."""
import json, os, re, sys
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
# column field boundaries (page px), read off the ruled lines of the table
COLS = {
    'L': dict(mark=(150, 237), ref=(237, 364), partNo=(364, 557), type=(557, 793), desc=(793, 1260)),
    'R': dict(mark=(1270, 1341), ref=(1341, 1468), partNo=(1468, 1661), type=(1661, 1893), desc=(1893, 2400)),
}
OFF = {63: (0, 0), 64: (22, 21), 65: (-22, -21), 66: (26, 24)}   # per-page x shift of the L / R table vs page 63
PG = [63]
def field_of(xc):
    for col, f in COLS.items():
        o = OFF[PG[0]][0 if col == 'L' else 1]
        for name, (a, b) in f.items():
            if a + o <= xc < b + o: return col, name
    return None, None
out = []
for pg in (63, 64, 65, 66):
    PG[0] = pg
    d = json.load(open(f'{ROOT}/work/ocr/p-{pg}.json'))
    lines = [l for l in d['lines'] if l['rot'] == 0 and l['h'] >= 30 and 520 < l['y'] + l['h'] / 2 < 3200]
    # words with provenance
    words = []
    for l in sorted(lines, key=lambda l: (-l['conf'], 0 if l['cfg'] == 'A' else 1, -len(l['t']))):
        for w in l['words']:
            words.append(dict(x=w['x'], y=w['y'], w=w['w'], h=w['h'], t=w['t'], cy=w['y'] + w['h'] / 2, pri=len(words)))
    for col in ('L', 'R'):
        o = OFF[pg][0 if col == 'L' else 1]
        lo = COLS[col]['mark'][0] + o; hi = COLS[col]['desc'][1] + o
        cw = [w for w in words if lo <= w['x'] + min(w['w'], 40) / 2 < hi]
        # mark words ("*") are small; keep everything, cluster rows by cy using non-mark words
        body = sorted([w for w in cw if w['x'] >= COLS[col]['ref'][0] + o - 5], key=lambda w: w['cy'])
        rows = []
        for w in body:
            if rows and abs(rows[-1]['cy'] - w['cy']) < 18:
                r = rows[-1]; r['ws'].append(w); r['cy'] = sum(x['cy'] for x in r['ws']) / len(r['ws'])
            else:
                rows.append(dict(cy=w['cy'], ws=[w]))
        marks = [w for w in cw if w['x'] < COLS[col]['ref'][0] + o - 5]
        for i, r in enumerate(rows):
            for m in marks:
                if abs(m['cy'] - r['cy']) < 22: r['ws'].append(m)
            # dedupe overlapping words (keep earlier = higher priority)
            kept = []
            for w in sorted(r['ws'], key=lambda w: w['pri']):
                dup = False
                for k in kept:
                    ix = min(w['x'] + w['w'], k['x'] + k['w']) - max(w['x'], k['x'])
                    if ix > 0.4 * min(w['w'], k['w']): dup = True; break
                if not dup: kept.append(w)
            kept.sort(key=lambda w: w['x'])
            f = dict(mark=[], ref=[], partNo=[], type=[], desc=[])
            for w in kept:
                c, name = field_of(w['x'] + min(w['w'], 60) / 2)
                if c == col: f[name].append(w)
            x0 = min(w['x'] for w in kept); x1 = max(w['x'] + w['w'] for w in kept)
            y0 = min(w['y'] for w in kept); y1 = max(w['y'] + w['h'] for w in kept)
            out.append(dict(page=pg, col=col, idx=i,
                            mark=''.join(w['t'] for w in f['mark']),
                            ref=''.join(w['t'] for w in f['ref']),
                            partNo=''.join(w['t'] for w in f['partNo']),
                            type=''.join(w['t'] for w in f['type']),
                            desc=[[w['x'], w['t']] for w in f['desc']],
                            bbox=[x0, y0, x1 - x0, y1 - y0], cy=round(r['cy'])))
json.dump(out, open(f'{ROOT}/work/tmp/T16-draft.json', 'w'), ensure_ascii=False, indent=1)
from collections import Counter
print(Counter((r['page'], r['col']) for r in out))
if len(sys.argv) > 1:
    for r in out:
        if f"{r['page']}{r['col']}" in sys.argv[1:]:
            print(r['page'], r['col'], '%2d' % r['idx'], r['cy'], '|', r['mark'], '|', r['ref'], '|', r['partNo'], '|', r['type'], '|', r['desc'])
