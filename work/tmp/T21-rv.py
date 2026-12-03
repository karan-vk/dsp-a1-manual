#!/usr/bin/env python3
"""T21 helper: view a region of pdfPage 85 rotated 90 deg clockwise (so the sideways schematic reads normally).

  python3 T21-rv.py <x> <y> <w> <h> [--max 1600] [--grid 100] [--out f.png] [--boxes boxes.json]

x y w h are PAGE coordinates (work/pages/full/p-85.png). The output is rotated clockwise by 90 degrees.
In the rotated picture: horizontal axis = page y, DEcreasing to the right; vertical axis = page x, increasing downwards.
--grid N draws lines every N page px, labelled 'y=....' (vertical lines) and 'x=....' (horizontal lines).
--boxes: JSON list of {"label","bbox":[x,y,w,h]} or {"label","at":[x,y]} in PAGE coords, drawn on the rotated picture.
"""
import sys, os, json, argparse
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
ap = argparse.ArgumentParser()
ap.add_argument('rect', nargs=4, type=int)
ap.add_argument('--max', type=int, default=1600)
ap.add_argument('--grid', type=int, default=0)
ap.add_argument('--out', default=None)
ap.add_argument('--boxes', default=None)
ap.add_argument('--page', type=int, default=85)
a = ap.parse_args()
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1/work'
im = Image.open(os.path.join(ROOT, 'pages', 'full', 'p-%02d.png' % a.page)).convert('L')
x, y, w, h = a.rect
crop = im.crop((x, y, x + w, y + h)).rotate(-90, expand=True)   # clockwise 90
# rotated size: (h, w). point page (px,py) -> rotated (U,V) = ((y+h) - py, px - x)
s = min(4.0, a.max / max(w, h))
ow, oh = round(h * s), round(w * s)
crop = crop.resize((ow, oh), Image.LANCZOS if s < 1 else Image.BICUBIC).convert('RGB')
d = ImageDraw.Draw(crop, 'RGBA')
try:
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 14)
except Exception:
    font = ImageFont.load_default()
def U(py): return ((y + h) - py) * s
def V(px): return (px - x) * s
if a.grid:
    g = a.grid
    gy = (y // g + 1) * g
    while gy < y + h:
        u = U(gy); d.line([(u, 0), (u, oh)], fill=(230, 30, 30, 110), width=1)
        t = 'y=%d' % gy
        d.rectangle([u + 2, 2, u + 8 + 8 * len(t), 18], fill=(255, 255, 255, 220)); d.text((u + 4, 3), t, fill=(200, 0, 0, 255), font=font)
        gy += g
    gx = (x // g + 1) * g
    while gx < x + w:
        v = V(gx); d.line([(0, v), (ow, v)], fill=(30, 30, 230, 110), width=1)
        t = 'x=%d' % gx
        d.rectangle([2, v + 2, 8 + 8 * len(t), v + 18], fill=(255, 255, 255, 220)); d.text((4, v + 3), t, fill=(0, 0, 200, 255), font=font)
        gx += g
if a.boxes:
    for b in json.load(open(a.boxes)):
        if 'bbox' in b:
            bx, by, bw, bh = b['bbox']
            u0, u1 = U(by + bh), U(by); v0, v1 = V(bx), V(bx + bw)
            d.rectangle([u0, v0, u1, v1], outline=(0, 160, 0, 255), width=2)
            d.text((u0 + 3, v0 + 2), str(b.get('label', '')), fill=(0, 120, 0, 255), font=font)
        elif 'at' in b:
            u, v = U(b['at'][1]), V(b['at'][0])
            d.ellipse([u - 6, v - 6, u + 6, v + 6], outline=(220, 0, 180, 255), width=2)
            d.text((u + 8, v - 8), str(b.get('label', '')), fill=(200, 0, 160, 255), font=font)
out = a.out or os.path.join(ROOT, 'tmp', 'T21-rv-%d-%d-%d-%d.png' % (x, y, w, h))
crop.save(out)
print(out, 'scale %.3f' % s, 'rotated size', ow, oh)
