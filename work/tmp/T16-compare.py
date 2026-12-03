#!/usr/bin/env python3
"""T16: compare my image transcription (T16-tx-NN.txt) with the OCR draft; plus pixel checks (row bands, mark ink)."""
import json, re, sys
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS = None
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
def load_tx():
    tx = {}
    for pg in (63, 64, 65, 66):
        key = None
        for ln in open(f'{ROOT}/work/tmp/T16-tx-{pg}.txt'):
            ln = ln.rstrip('\n')
            if not ln or ln.startswith('#'): continue
            if ln.startswith('@'): key = ln[1:]; tx[key] = []; continue
            mark, ref, pn, typ, desc = ln.split('|')
            tx[key].append(dict(mark=mark, ref=ref, partNo=pn, type=typ, desc=desc))
    return tx
def norm(s):
    s = s.replace(' ', '')
    for a, b in (('С', 'C'), ('В', 'B'), ('З', '3'), ('Р', 'P'), ('Е', 'E'), ('М', 'M'), ('А', 'A'), ('О', 'O'), ('Т', 'T'), ('Н', 'H'), ('К', 'K'), ('Х', 'X'), ('І', 'I')):
        s = s.replace(a, b)
    return s
if __name__ == '__main__':
    tx = load_tx()
    draft = json.load(open(f'{ROOT}/work/tmp/T16-draft.json'))
    by = {}
    for r in draft: by.setdefault(f"{r['page']}{r['col']}", []).append(r)
    VR = {63: (234, 362, 555, 1339, 1467, 1657), 64: (256, 384, 577, 1360, 1488, 1679), 65: (212, 339, 532, 1318, 1444, 1635), 66: (260, 388, 580, 1363, 1491, 1681)}
    for key in sorted(tx):
        pg = int(key[:2]); col = key[2]
        t = tx[key]; d = by.get(key, [])
        print(f'== {key}: tx {len(t)} rows, ocr {len(d)} rows')
        # pixel row bands in partNo column
        im = np.array(Image.open(f'{ROOT}/work/pages/full/p-{pg}.png').convert('L')) < 128
        v = VR[pg]; a, b = (v[1], v[2]) if col == 'L' else (v[4], v[5])
        prof = im[522:3184, a + 6:b - 6].sum(axis=1)
        bands = []; inb = False
        for i, c in enumerate(prof):
            y = i + 522
            if c > 2 and not inb: inb = True; y0 = y
            elif c <= 2 and inb:
                inb = False
                if y - y0 >= 12: bands.append((y0, y))
        print(f'   pixel text bands in partNo column: {len(bands)}')
        # mark ink
        lb = v[0] if col == 'L' else v[3]
        inkrows = []
        for i, (y0, y1) in enumerate(bands):
            ink = im[y0 - 6:y1 + 6, lb - 62:lb - 6].sum()
            if ink > 25: inkrows.append((i, int(ink)))
        txm = [i for i, r in enumerate(t) if r['mark']]
        print('   rows with ink in mark zone:', inkrows)
        print('   rows with mark in tx     :', txm, 'MATCH' if [i for i, _ in inkrows] == txm else '*** DIFF ***')
        for i, r in enumerate(t):
            if i >= len(d): print('   no ocr row', i); continue
            o = d[i]
            diffs = []
            if norm(o['ref']) != r['ref']: diffs.append(f"ref ocr={o['ref']!r} tx={r['ref']!r}")
            if norm(o['partNo']) != r['partNo']: diffs.append(f"partNo ocr={o['partNo']!r} tx={r['partNo']!r}")
            if norm(o['type']) != r['type']: diffs.append(f"type ocr={o['type']!r} tx={r['type']!r}")
            od = norm(''.join(w[1] for w in o['desc'])); td = r['desc'].replace(' ', '')
            if od != td: diffs.append(f"desc ocr={od!r} tx={td!r}")
            if diffs: print(f'   {key} row {i:2d} cy={o["cy"]}: ' + ' ; '.join(diffs))
