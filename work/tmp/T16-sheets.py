#!/usr/bin/env python3
"""T16 pass 2: side-by-side proof sheets. Left = the row strip cut from the page image; right = the JSON row rendered as text."""
import json, sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
LB = {63: (234, 1339), 64: (256, 1361), 65: (212, 1318), 66: (260, 1363)}
d = json.load(open(f'{ROOT}/data/manual/parts-a.json'))
draft = json.load(open(f'{ROOT}/work/tmp/T16-draft.json'))
cy = {(r['page'], r['col'], r['idx']): r['cy'] for r in draft}
font = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 25)
small = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 15)
PER = int(sys.argv[1]) if len(sys.argv) > 1 else 18
groups = {}
for r in d['rows']: groups.setdefault((r['src'][0], r['pageCol']), []).append(r)
for (pg, col), rows in groups.items():
    im = Image.open(f'{ROOT}/work/pages/full/p-{pg}.png').convert('RGB')
    lb = LB[pg][0 if col == 'L' else 1]
    x0, x1 = lb - 75, lb + 965
    SW = x1 - x0; TW = 640; RH = 54
    for s in range(0, len(rows), PER):
        part = rows[s:s + PER]
        sheet = Image.new('RGB', (SW + TW, RH * len(part) + 4), 'white')
        dr = ImageDraw.Draw(sheet)
        for j, r in enumerate(part):
            c = cy[(pg, col, r['rowInCol'] - 1)]
            strip = im.crop((x0, c - 26, x1, c + 26))
            sheet.paste(strip, (0, j * RH + 1))
            mk = ('*' if r['new'] else '') + ('!' if r['safety'] else '') + ('#' if r['notInAssy'] else '')
            txt = f"{mk:1} {r['ref'] or '--':6}{r['partNo']:9}{r['type']:11}{r['desc']}"
            dr.text((SW + 8, j * RH + 10), txt, fill=(0, 0, 160), font=font)
            dr.text((SW + TW - 34, j * RH + 34), str(r['rowInCol']), fill=(160, 0, 0), font=small)
            dr.line([(0, (j + 1) * RH), (SW + TW, (j + 1) * RH)], fill=(200, 200, 200))
        out = f'{ROOT}/work/tmp/T16-s2-{pg}{col}-{s // PER + 1}.png'
        sheet.save(out); print(out, sheet.size)
