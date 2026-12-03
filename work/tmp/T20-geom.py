# T20: locate each printed table row on the page image (pixel projection), compute tight ink boxes per cell,
# and cross-check the manual transcription against the OCR.
import json, re, sys, os
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
sys.path.insert(0, os.path.join(ROOT, 'work/tmp'))
import importlib.util
spec = importlib.util.spec_from_file_location('t20rows', os.path.join(ROOT, 'work/tmp/T20-rows.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
rows = m.parse()
# nominal vertical rules (x) per page: left edge, ref|part, part|name, name|spec, spec|remarks, remarks|markets, right edge
V = {81: [342, 473, 665, 1238, 1611, 1927, 2152], 82: [390, 520, 712, 1283, 1658, 1975, 2200],
     83: [332, 463, 654, 1228, 1601, 1917, 2141], 84: [368, 499, 691, 1264, 1639, 1955, 2181]}
TOP = {81: 512, 82: 516, 83: 510, 84: 518}; BOT = {81: 3178, 82: 3183, 83: 3173, 84: 3182}
COLS = ['marks', 'ref', 'partNo', 'name', 'spec', 'remarks', 'markets']
def bands(p, im):
    v = V[p]
    dark = im < 128
    # text bands: project the PART NO. + name columns (every row has ink in one of them)
    prof = dark[TOP[p]:BOT[p], v[1] + 8:v[2] - 8].sum(axis=1) + dark[TOP[p]:BOT[p], v[2] + 8:v[3] - 8].sum(axis=1)
    prof = np.where(prof >= 2, prof, 0)
    out = []; s = None
    for i, c in enumerate(prof):
        if c > 0 and s is None: s = i
        if c == 0 and s is not None:
            if i - s >= 12: out.append([TOP[p] + s, TOP[p] + i])
            s = None
    # merge fragments closer than 6 px (apostrophes etc.)
    mg = []
    for b in out:
        if mg and b[0] - mg[-1][1] < 6: mg[-1][1] = b[1]
        else: mg.append(b)
    return mg
def cellbox(dark, x0, x1, y0, y1):
    sub = dark[y0:y1, x0:x1].copy()
    # remove vertical rules: columns dark over (almost) the whole extended band
    ext = dark[max(0, y0 - 12):y1 + 12, x0:x1]
    rule = ext.mean(axis=0) > 0.92
    for i in np.where(rule)[0]:
        sub[:, max(0, i - 2):i + 3] = False
    # drop isolated specks: need columns with >=2 px
    # drop specks: remove dark pixels that have fewer than 6 dark neighbours in a 9x9 window (dust), then need real ink mass
    pad = np.pad(sub.astype(np.int32), 4)
    cs = pad.cumsum(0).cumsum(1); cs = np.pad(cs, ((1, 0), (1, 0)))
    H, W = sub.shape
    cnt = cs[9:9 + H, 9:9 + W] - cs[0:H, 9:9 + W] - cs[9:9 + H, 0:W] + cs[0:H, 0:W]
    sub = sub & (cnt >= 12)
    if sub.sum() < 40: return None
    cols = np.where(sub.sum(axis=0) >= 1)[0]
    rws = np.where(sub[:, cols[0]:cols[-1] + 1].sum(axis=1) >= 1)[0]
    if cols[-1] - cols[0] < 6 or rws[-1] - rws[0] < 8: return None
    return [x0 + int(cols[0]), y0 + int(rws[0]), int(cols[-1] - cols[0] + 1), int(rws[-1] - rws[0] + 1)]
res = []
for p in (81, 82, 83, 84):
    im = np.array(Image.open(os.path.join(ROOT, 'work/pages/full/p-%02d.png' % p)).convert('L'))
    dark = im < 128
    bs = bands(p, im)
    prow = [r for r in rows if r['page'] == p]
    print('page', p, 'bands', len(bs), 'rows+headings', len(prow), file=sys.stderr)
    assert len(bs) == len(prow), (p, len(bs), len(prow), bs)
    v = V[p]
    edges = [v[0] - 110, v[0], v[1], v[2], v[3], v[4], v[5], v[6]]
    for b, r in zip(bs, prow):
        y0, y1 = b[0] - 4, b[1] + 4
        cells = {}
        for ci, c in enumerate(COLS):
            x0, x1 = edges[ci] + (0 if ci == 0 else 4), edges[ci + 1] - (2 if ci == 0 else 4)
            bb = cellbox(dark, x0, x1, y0, y1)
            if bb: cells[c] = bb
        xs0 = min(c[0] for c in cells.values()); ys0 = min(c[1] for c in cells.values())
        xs1 = max(c[0] + c[2] for c in cells.values()); ys1 = max(c[1] + c[3] for c in cells.values())
        r2 = dict(r); r2['band'] = b; r2['cells'] = cells; r2['bbox'] = [xs0, ys0, xs1 - xs0, ys1 - ys0]
        res.append(r2)
json.dump(res, open(os.path.join(ROOT, 'work/tmp/T20-geom.json'), 'w'), indent=1)
# consistency: which cells have ink vs which fields are filled
bad = 0
for r in res:
    if 'heading' in r:
        continue
    for c in COLS:
        has = c in r['cells']; want = bool(r[c])
        if has != want:
            bad += 1; print('INK/TEXT MISMATCH p%d y%d %s ref=%s part=%s: ink=%s text=%r' % (r['page'], r['band'][0], c, r['ref'], r['partNo'], has, r[c]), r['cells'].get(c))
print('ink/text mismatches:', bad)
# row pitch
for p in (81, 82, 83, 84):
    ys = [r['band'][0] for r in res if r['page'] == p]
    d = [b - a for a, b in zip(ys, ys[1:])]
    print(p, 'first', ys[0], 'last', ys[-1], 'pitch min/max', min(d), max(d))
# OCR cross-check
def norm(s): return re.sub(r'[\s\.,\'’`]', '', s).upper().replace('Х', 'X').replace('х', 'X')
for p in (81, 82, 83, 84):
    ocr = json.load(open(os.path.join(ROOT, 'work/ocr/p-%02d.json' % p)))
    cand = []
    for ln in ocr['lines']:
        cand.append((ln['x'], ln['y'], ln['w'], ln['h'], ln['t']))
        for w in ln.get('words', []): cand.append((w['x'], w['y'], w['w'], w['h'], w['t']))
    v = V[p]; edges = [v[0] - 110, v[0], v[1], v[2], v[3], v[4], v[5], v[6]]
    for r in [r for r in res if r['page'] == p]:
        y0, y1 = r['band']
        near = [c for c in cand if y0 - 12 <= c[1] + c[3] / 2 <= y1 + 12]
        if 'heading' in r:
            ok = any(norm(r['heading']) in norm(c[4]) for c in near)
            if not ok: print('OCR? p%d y%d heading %r' % (p, y0, r['heading']), [c[4] for c in near])
            continue
        alltext = norm(' '.join(c[4] for c in near))
        for c in ('ref', 'partNo', 'name', 'spec', 'remarks', 'markets'):
            if not r[c]: continue
            parts = [norm(t) for t in (r[c].split(' ') if c == 'spec' else [r[c]])]
            for t in parts:
                if t and t not in alltext:
                    print('OCR-DIFF p%d y%d ref=%-5s %-8s mine=%r | ocr=%s' % (p, y0, r['ref'], c, r[c], sorted(set(x[4] for x in near if edges[COLS.index(c)] - 30 <= x[0] <= edges[COLS.index(c) + 1] + 10))))
                    break
