# T20: second balloon detector - Hough circles (catches balloons whose digits touch the outline), merged with detector 1.
import cv2, json, sys, os, re
import numpy as np
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
import importlib.util
spec = importlib.util.spec_from_file_location('d1', os.path.join(ROOT, 'work/tmp/T20-detect.py'))
d1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(d1)
def hough(p):
    im = cv2.imread(os.path.join(ROOT, 'work/pages/full/p-%02d.png' % p), cv2.IMREAD_GRAYSCALE)
    blur = cv2.GaussianBlur(im, (5, 5), 1.2)
    cs = cv2.HoughCircles(blur, cv2.HOUGH_GRADIENT, dp=1, minDist=24, param1=100, param2=16, minRadius=17, maxRadius=27)
    out = []
    if cs is None: return out
    dark = im < 150
    H, W = im.shape
    for cx, cy, r in cs[0]:
        cx, cy, r = float(cx), float(cy), float(r)
        # verify: fraction of the circle perimeter that is dark (ring coverage), tolerate +-2 px
        best = 0
        for rr in np.arange(r - 3, r + 3.5, 0.5):
            th = np.linspace(0, 2 * np.pi, 120, endpoint=False)
            hit = 0
            for t in th:
                ok = False
                for dr in (-1, 0, 1):
                    xx = int(round(cx + (rr + dr) * np.cos(t))); yy = int(round(cy + (rr + dr) * np.sin(t)))
                    if 0 <= xx < W and 0 <= yy < H and dark[yy, xx]: ok = True; break
                hit += ok
            best = max(best, hit / 120)
        if best < 0.8: continue
        # inside must contain some ink but not be solid
        x0, y0, x1, y1 = int(cx - r * 0.62), int(cy - r * 0.62), int(cx + r * 0.62), int(cy + r * 0.62)
        fill = dark[y0:y1, x0:x1].mean()
        if not (0.06 <= fill <= 0.6): continue
        out.append({'bbox': [int(round(cx - r)), int(round(cy - r)), int(round(2 * r)), int(round(2 * r))], 'at': [int(round(cx)), int(round(cy))], 'ring': round(best, 2), 'fill': round(float(fill), 2), 'src': 'hough'})
    return out
if __name__ == '__main__':
    for p in (79, 80):
        a = d1.detect(p)
        b = hough(p)
        merged = list(a)
        for h in b:
            if any(abs(h['at'][0] - m['at'][0]) < 22 and abs(h['at'][1] - m['at'][1]) < 22 for m in merged): continue
            merged.append(h)
        d1.ocr_label(p, merged)
        merged.sort(key=lambda k: (k['at'][1] // 150, k['at'][0]))
        json.dump(merged, open(os.path.join(ROOT, 'work/tmp/T20-cand-%d.json' % p), 'w'), indent=1)
        print(p, 'cc', len(a), 'hough', len(b), 'merged', len(merged), 'with OCR', sum(1 for k in merged if 'ocr' in k))
