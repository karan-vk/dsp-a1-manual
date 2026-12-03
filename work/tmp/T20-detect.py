# T20: find balloon candidates (closed circles / ovals with a number inside) on the exploded-view pages.
import cv2, json, sys, os, re
import numpy as np
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
def detect(p, thr=150):
    im = cv2.imread(os.path.join(ROOT, 'work/pages/full/p-%02d.png' % p), cv2.IMREAD_GRAYSCALE)
    white = (im >= thr).astype(np.uint8)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(white, connectivity=4)
    out = []
    for i in range(1, n):
        x, y, w, h, a = stats[i]
        if not (26 <= h <= 52 and 26 <= w <= 120): continue
        if w < h - 6: continue
        sub = (lab[y:y + h, x:x + w] == i).astype(np.uint8)
        cs, _ = cv2.findContours(sub, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)
        ca = cv2.contourArea(c)
        ratio = ca / float(w * h)
        ink = ca - a            # dark pixels enclosed (the number)
        if not (0.70 <= ratio <= 0.93): continue
        if ink < 40: continue
        # roundness of the ends: compare with hull
        hull = cv2.convexHull(c); ha = cv2.contourArea(hull)
        if ca / ha < 0.93: continue
        out.append({'bbox': [int(x), int(y), int(w), int(h)], 'at': [int(round(x + w / 2)), int(round(y + h / 2))], 'ratio': round(ratio, 3), 'ink': int(ink)})
    return out
def ocr_label(p, cands):
    d = json.load(open(os.path.join(ROOT, 'work/ocr/p-%02d.json' % p)))
    words = []
    for ln in d['lines']:
        words.append((ln['x'], ln['y'], ln['w'], ln['h'], ln['t'], ln.get('conf', 1)))
        for w in ln.get('words', []): words.append((w['x'], w['y'], w['w'], w['h'], w['t'], ln.get('conf', 1)))
    for c in cands:
        x, y, w, h = c['bbox']
        got = []
        for wx, wy, ww, wh, t, cf in words:
            cx, cy = wx + ww / 2, wy + wh / 2
            if x - 4 <= cx <= x + w + 4 and y - 4 <= cy <= y + h + 4 and ww <= w + 14 and wh <= h + 14:
                t2 = t.strip('()[]{} ')
                if re.fullmatch(r'\d{1,3}(-\d{1,2})?', t2): got.append((t2, ww * wh, cf))
        if got:
            got.sort(key=lambda g: (-len(g[0]), -g[2]))
            c['ocr'] = got[0][0]; c['ocrAll'] = sorted(set(g[0] for g in got))
    return cands
if __name__ == '__main__':
    for p in (79, 80):
        c = ocr_label(p, detect(p))
        c.sort(key=lambda k: (k['at'][1] // 150, k['at'][0]))
        json.dump(c, open(os.path.join(ROOT, 'work/tmp/T20-cand-%d.json' % p), 'w'), indent=1)
        print(p, len(c), 'candidates;', sum(1 for k in c if 'ocr' in k), 'with OCR label')
