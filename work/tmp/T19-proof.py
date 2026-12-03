#!/usr/bin/env python3
"""Proof sheets: each transcribed row's image crop next to the transcription text, for visual comparison.
usage: T19-proof.py <which: tone|chip|carbon> <rows-per-sheet> <scale>"""
import json, sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
which, per, scale = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
rows = json.load(open(ROOT + '/work/tmp/T19-rows.json'))[which]
font = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 24)
small = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 14)
pages = {}
def page(p):
    if p not in pages: pages[p] = Image.open(ROOT + '/work/pages/full/p-%02d.png' % p).convert('L')
    return pages[p]
def text_of(r):
    if which == 'tone':
        return '%s%-5s %s %s | %s' % ('*' if r['new'] else ' ', r['ref'] or '-', r['partNo'], r['type'], r.get('descPrinted', r['desc']))
    if which == 'chip':
        return '%s %s | %s  %s' % (r['partNo'], r['type'], r['value'], r['rating'])
    return '%s | %s | %s' % (r['value'], r['partNo_quarterW'], r['partNo_sixthW'] or r.get('sixthW_printed'))
TW = {'tone': 520, 'chip': 430, 'carbon': 470}[which]
for n in range(0, len(rows), per):
    chunk = rows[n:n + per]; tiles = []
    for r in chunk:
        p, x, y, w, h = r['src']
        if which == 'carbon':   # squeeze out empty space: value | 1/4W | 1/6W strips
            if r['group'] == 1: strips = [(320, 505), (612, 860), (982, 1230)]
            else: strips = [(1335, 1520), (1630, 1878), (2000, 2248)]
            parts = [page(p).crop((a, y - 4, b, y + h + 4)) for a, b in strips]
            im = Image.new('L', (sum(q.width for q in parts) + 16, h + 8), 255); xx = 0
            for q in parts: im.paste(q, (xx, 0)); xx += q.width + 8
        else:
            x1 = min(x + w, x + (930 if which == 'tone' else 900))
            im = page(p).crop((x - 6, y - 4, x1, y + h + 4))
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.BICUBIC)
        tiles.append((im, r))
    W = max(t[0].width for t in tiles) + TW; H = sum(t[0].height for t in tiles)
    sheet = Image.new('RGB', (W, H), (255, 255, 255)); d = ImageDraw.Draw(sheet); yy = 0
    for i, (im, r) in enumerate(tiles):
        sheet.paste(im.convert('RGB'), (0, yy))
        d.line([(0, yy), (W, yy)], fill=(200, 200, 255), width=1)
        d.text((im.width + 10, yy + (im.height - 26) // 2), text_of(r), fill=(160, 0, 0), font=font)
        d.text((W - 30, yy + 2), str(n + i + 1), fill=(0, 0, 160), font=small)
        yy += im.height
    out = ROOT + '/work/tmp/T19-proof-%s-%02d.png' % (which, n // per + 1); sheet.save(out); print(out, sheet.size)
