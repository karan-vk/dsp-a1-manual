# T20: assemble the final balloon list from detector candidates + manual review edits.
import json, os, sys, math
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
# --- manual review edits (page coords are approximate; matched to nearest candidate within 30 px) ---
FIX = {79: [((1274, 567), '132'), ((3218, 1260), '8'), ((4396, 923), '144'), ((1239, 1666), '8'), ((2832, 2164), '138'),
            ((3853, 1602), '11'), ((4026, 1716), '9'), ((3817, 1986), '102'), ((1894, 2744), '2-25'), ((3638, 2427), '9'),
            ((3436, 3105), '135')],
       80: [((1192, 1716), '13'), ((1190, 2307), '13'), ((627, 3108), '9')]}
ADD = {79: [('132', [788, 606, 42, 42]), ('3-2', [2527, 1800, 52, 40])], 80: []}
# sub-board index printed beside a P.C.B. balloon: (approx balloon centre) -> (text, side)
SUB = {79: [((1956, 937), '(8)', 'below'), ((2520, 1218), '(5)', 'right'), ((3291, 912), '(6)', 'right'), ((3695, 1237), '(7)', 'right'),
            ((3829, 1230), '(4)', 'right'), ((3218, 1260), '(2)', 'below'), ((1556, 1589), '(9)', 'above'), ((1239, 1666), '(3)', 'right'),
            ((1583, 2192), '(3)', 'right'), ((2830, 1467), '(9)', 'right'), ((3456, 1477), '(1)', 'below'), ((3594, 1500), '(2)', 'below'),
            ((3853, 1602), '(5)', 'below'), ((4026, 1716), '(5)', 'below'), ((3429, 1829), '(1)', 'right'), ((2316, 2008), '(1)', 'right'),
            ((1078, 2313), '(7)', 'below'), ((1316, 2419), '(2)', 'left'), ((1586, 2704), '(1)', 'right'), ((1855, 2670), '(4)', 'right'),
            ((1651, 2966), '(6)', 'below'), ((2750, 2548), '(3)', 'left'), ((2654, 2696), '(4)', 'below'), ((3638, 2427), '(1)', 'below'),
            ((3945, 2459), '(2)', 'below')],
       80: [((627, 3108), '(6)', 'below')]}
def near(c, pt, r=30):
    return abs(c['at'][0] - pt[0]) <= r and abs(c['at'][1] - pt[1]) <= r
def build(p):
    cands = json.load(open(os.path.join(ROOT, 'work/tmp/T20-cand-%d.json' % p)))
    for pt, ref in FIX[p]:
        m = [c for c in cands if near(c, pt)]
        assert len(m) == 1, (p, pt, ref, [(c['at'], c.get('ocr')) for c in m])
        m[0]['ref'] = ref
    out = []
    for c in cands:
        ref = c.get('ref') or c.get('ocr')
        if not ref: continue          # unlabelled candidates were all checked on the tiles: none is a balloon
        if p == 80 and ref == '3' and c['at'][1] < 2100 and c['at'][0] < 520: continue   # the 'B' of the "B model" banner
        out.append({'ref': ref, 'bbox': c['bbox'], 'at': c['at'], 'det': c.get('src', 'cc')})
    out.sort(key=lambda b: (b['at'][1] // 100, b['at'][0]))
    for i, b in enumerate(out): b['n'] = i + 1
    for ref, bb in ADD[p]:
        out.append({'ref': ref, 'bbox': bb, 'at': [bb[0] + bb[2] // 2, bb[1] + bb[3] // 2], 'det': 'manual', 'n': len(out) + 1})
    for pt, sub, side in SUB[p]:
        m = [c for c in out if near(c, pt)]
        assert len(m) == 1, (p, pt, sub, [(c['at'], c['ref']) for c in m])
        m[0]['sub'] = sub; m[0]['subSide'] = side
    return out
if __name__ == '__main__':
    allb = {}
    for p in (79, 80):
        b = build(p); allb[p] = b
        from collections import Counter
        cnt = Counter(x['ref'] for x in b)
        print(p, len(b), 'balloons;', len(cnt), 'distinct refs')
        print('  ', sorted(cnt.items(), key=lambda kv: [int(t) for t in kv[0].split('-')]))
    json.dump(allb, open(os.path.join(ROOT, 'work/tmp/T20-balloons.json'), 'w'), indent=1)
