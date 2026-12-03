#!/usr/bin/env python3
"""T16: third reading: tesseract on each row's ref / partNo / description cells, compared with the JSON."""
import json, subprocess, os, re, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
LB = {63: (234, 1339), 64: (256, 1361), 65: (212, 1318), 66: (260, 1363)}
RULE_OFF = {'L': (0, 128, 321, 556, 930), 'R': (0, 128, 318, 549, 927)}
d = json.load(open(f'{ROOT}/data/manual/parts-a.json'))
draft = json.load(open(f'{ROOT}/work/tmp/T16-draft.json'))
cy = {(r['page'], r['col'], r['idx']): r['cy'] for r in draft}
tmpd = f'{ROOT}/work/tmp/T16-tess'; os.makedirs(tmpd, exist_ok=True)
ims = {}
def tess(img, wl, psm=7):
    p = f'{tmpd}/c.png'; img.save(p)
    r = subprocess.run(['tesseract', p, '-', '--psm', str(psm), '-c', 'tessedit_char_whitelist=' + wl], capture_output=True, text=True)
    return r.stdout.strip().replace(' ', '')
def canon(s):
    # fold the glyph pairs this font makes ambiguous for tesseract only where they cannot matter for a mismatch report
    return s.replace('µ', 'u').replace('Ω', '').replace(' ', '')
n = 0; mism = []
for r in d['rows']:
    pg, col = r['src'][0], r['pageCol']
    if pg not in ims: ims[pg] = Image.open(f'{ROOT}/work/pages/full/p-{pg}.png').convert('L')
    lb = LB[pg][0 if col == 'L' else 1]; ru = [lb + o for o in RULE_OFF[col]]
    c = cy[(pg, col, r['rowInCol'] - 1)]
    def cell(a, b):
        im = ims[pg].crop((a + 8, c - 24, b - 8, c + 24))
        return im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    got_pn = tess(cell(ru[1], ru[2]), 'ABCDEFGHIJKLMNOPQRSTUVWXYZi0123456789')
    got_ref = tess(cell(ru[0], ru[1]), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789') if r['ref'] else ''
    got_desc = tess(cell(ru[3], ru[4]), 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,-/()')
    n += 1
    exp_desc = canon(r['desc'])
    row = (pg, col, r['rowInCol'], r['ref'], r['partNo'], r['desc'])
    if got_pn != r['partNo']: mism.append(('partNo', row, got_pn))
    if r['ref'] and got_ref != r['ref']: mism.append(('ref', row, got_ref))
    if got_desc != exp_desc: mism.append(('desc', row, got_desc))
print(n, 'rows;', len(mism), 'cell mismatches')
for m in mism: print(m)
