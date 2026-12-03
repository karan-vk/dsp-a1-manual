#!/usr/bin/env python3
"""Crop a region of a manual page (300-dpi render) for reading, optionally with a coordinate grid.

  python3 tools/view.py <pdfPage> [x y w h] [--max 1500] [--grid 200] [--out path.png] [--rot 90]

- <pdfPage>: PDF page number 1..91  (file work/pages/full/p-NN.png)
- x y w h : region in FULL-PAGE pixel coords (origin top-left). Omit for whole page.
- --max   : longest side of the output image in px (default 1500). Output is downscaled to fit, never upscaled >2x.
- --grid N: draw red grid lines every N page-pixels, labelled with PAGE coordinates (so you can read off bboxes).
- --rot D : rotate the output clockwise by D degrees (90/180/270) for sideways text.
Prints the output path, the region and the scale factor (output px per page px).
"""
import sys, os, argparse
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE)
ap = argparse.ArgumentParser()
ap.add_argument('page', type=int); ap.add_argument('rect', nargs='*', type=int)
ap.add_argument('--max', type=int, default=1500); ap.add_argument('--grid', type=int, default=0)
ap.add_argument('--out', default=None); ap.add_argument('--rot', type=int, default=0)
a = ap.parse_args()
im = Image.open(os.path.join(WORK, 'pages', 'full', 'p-%02d.png' % a.page)).convert('L')
W, H = im.size
x, y, w, h = (a.rect + [0, 0, W, H])[:4] if len(a.rect) == 4 else (0, 0, W, H)
x = max(0, x); y = max(0, y); w = min(w, W - x); h = min(h, H - y)
crop = im.crop((x, y, x + w, y + h))
s = min(2.0, a.max / max(w, h))
ow, oh = max(1, round(w * s)), max(1, round(h * s))
crop = crop.resize((ow, oh), Image.LANCZOS if s < 1 else Image.BICUBIC).convert('RGB')
if a.grid:
    d = ImageDraw.Draw(crop, 'RGBA')
    try: font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 15)
    except Exception: font = ImageFont.load_default()
    gx = (x // a.grid + (1 if x % a.grid else 0)) * a.grid
    while gx < x + w:
        px = (gx - x) * s; d.line([(px, 0), (px, oh)], fill=(230, 30, 30, 120), width=1)
        d.rectangle([px + 2, 2, px + 8 + 9 * len(str(gx)), 20], fill=(255, 255, 255, 220)); d.text((px + 4, 3), str(gx), fill=(200, 0, 0, 255), font=font)
        gx += a.grid
    gy = (y // a.grid + (1 if y % a.grid else 0)) * a.grid
    while gy < y + h:
        py = (gy - y) * s; d.line([(0, py), (ow, py)], fill=(30, 30, 230, 120), width=1)
        d.rectangle([2, py + 2, 8 + 9 * len(str(gy)), py + 20], fill=(255, 255, 255, 220)); d.text((4, py + 3), str(gy), fill=(0, 0, 200, 255), font=font)
        gy += a.grid
if a.rot: crop = crop.rotate(-a.rot, expand=True)
out = a.out or os.path.join(WORK, 'tmp', 'view-p%02d-%d-%d-%d-%d%s%s.png' % (a.page, x, y, w, h, ('-g%d' % a.grid) if a.grid else '', ('-r%d' % a.rot) if a.rot else ''))
os.makedirs(os.path.dirname(out), exist_ok=True); crop.save(out)
print(out); print('page %d size %dx%d | region x=%d y=%d w=%d h=%d | scale %.3f' % (a.page, W, H, x, y, w, h, s))
