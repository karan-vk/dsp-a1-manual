#!/usr/bin/env python3
"""Merge raw multi-pass OCR (ocr/raw/p-NN.*.json) into ocr/p-NN.json + ocr/p-NN.txt (reading-order text with coords)."""
import json, glob, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE)
def iou(a, b):
    ax, ay, aw, ah = a; bx, by, bw, bh = b
    ix = max(0, min(ax + aw, bx + bw) - max(ax, bx)); iy = max(0, min(ay + ah, by + bh) - max(ay, by))
    inter = ix * iy; u = aw * ah + bw * bh - inter
    return inter / u if u > 0 else 0
def norm(t): return re.sub(r'\s+', ' ', t.strip())
pages = sorted(set(os.path.basename(p).split('.')[0] for p in glob.glob(os.path.join(WORK, 'ocr', 'raw', 'p-*.json'))))
for pg in pages:
    lines = []; W = H = 0
    for f in sorted(glob.glob(os.path.join(WORK, 'ocr', 'raw', pg + '.*.json'))):
        try: d = json.load(open(f))
        except Exception as e: print('skip', f, e); continue
        W, H = d['width'], d['height']; cfg = os.path.basename(f).split('.')[1]
        for l in d['lines']:
            l['t'] = norm(l['t']); l['cfg'] = cfg
            if l['t'] and l['w'] > 0 and l['h'] > 0: lines.append(l)
    # dedupe: same text + overlapping box -> keep highest confidence; prefer pass A (native res) on ties
    lines.sort(key=lambda l: (-l['conf'], l['cfg']))
    kept = []; grid = {}
    def cells(l):
        for gx in range(l['x'] // 400, (l['x'] + l['w']) // 400 + 1):
            for gy in range(l['y'] // 400, (l['y'] + l['h']) // 400 + 1): yield (gx, gy)
    for l in lines:
        box = (l['x'], l['y'], l['w'], l['h']); dup = False
        for c in cells(l):
            for k in grid.get(c, ()):
                if k['t'] == l['t'] and iou(box, (k['x'], k['y'], k['w'], k['h'])) > 0.3: dup = True; break
                if iou(box, (k['x'], k['y'], k['w'], k['h'])) > 0.8 and k['rot'] == l['rot']: dup = True; break
            if dup: break
        if dup: continue
        kept.append(l)
        for c in cells(l): grid.setdefault(c, []).append(l)
    kept.sort(key=lambda l: (l['y'], l['x']))
    json.dump({'page': int(pg[2:]), 'width': W, 'height': H, 'lines': kept}, open(os.path.join(WORK, 'ocr', pg + '.json'), 'w'))
    # reading-order text: cluster rot-0 lines into rows by y-centre
    rows = []; 
    for l in sorted([k for k in kept if k['rot'] == 0], key=lambda l: l['y'] + l['h'] / 2):
        cy = l['y'] + l['h'] / 2
        if rows and abs(rows[-1]['cy'] - cy) < max(12, l['h'] * 0.45): rows[-1]['items'].append(l); rows[-1]['cy'] = (rows[-1]['cy'] * (len(rows[-1]['items']) - 1) + cy) / len(rows[-1]['items'])
        else: rows.append({'cy': cy, 'items': [l]})
    with open(os.path.join(WORK, 'ocr', pg + '.txt'), 'w') as f:
        f.write('# OCR of PDF page %d (%dx%d px @300dpi). Format: y | x:text  x:text ...  (rot-0 text, row-clustered). Sideways text listed at the end.\n' % (int(pg[2:]), W, H))
        for r in rows:
            its = sorted(r['items'], key=lambda l: l['x'])
            f.write('%5d | ' % round(r['cy']) + '   '.join('%d:%s' % (l['x'], l['t']) for l in its) + '\n')
        side = [k for k in kept if k['rot'] != 0]
        if side:
            f.write('\n# SIDEWAYS TEXT (rot=90 means text reads top-to-bottom... i.e. page must be rotated to read): x,y,w,h rot | text\n')
            for l in sorted(side, key=lambda l: (l['x'], l['y'])): f.write('%d,%d,%d,%d r%d | %s\n' % (l['x'], l['y'], l['w'], l['h'], l['rot'], l['t']))
    print(pg, len(kept), 'lines')
