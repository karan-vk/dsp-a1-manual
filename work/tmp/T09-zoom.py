#!/usr/bin/env python3
"""T09 helper: crop page region and scale by arbitrary factor with grid. usage: T09-zoom.py page x y w h scale grid out"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
p, x, y, w, h = map(int, sys.argv[1:6]); s = float(sys.argv[6]); g = int(sys.argv[7]); out = sys.argv[8]
im = Image.open('/Users/karan-vijayakumar/Downloads/dsp-a1/work/pages/full/p-%02d.png' % p).convert('L')
c = im.crop((x, y, x + w, y + h)).resize((round(w * s), round(h * s)), Image.LANCZOS).convert('RGB')
d = ImageDraw.Draw(c, 'RGBA'); font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 15)
if g:
    gx = (x // g + (1 if x % g else 0)) * g
    while gx < x + w:
        px = (gx - x) * s; d.line([(px, 0), (px, c.size[1])], fill=(230, 30, 30, 110), width=1)
        d.rectangle([px + 2, 2, px + 8 + 9 * len(str(gx)), 20], fill=(255, 255, 255, 220)); d.text((px + 4, 3), str(gx), fill=(200, 0, 0, 255), font=font); gx += g
    gy = (y // g + (1 if y % g else 0)) * g
    while gy < y + h:
        py = (gy - y) * s; d.line([(0, py), (c.size[0], py)], fill=(30, 30, 230, 110), width=1)
        d.rectangle([2, py + 2, 8 + 9 * len(str(gy)), py + 20], fill=(255, 255, 255, 220)); d.text((4, py + 3), str(gy), fill=(0, 0, 200, 255), font=font); gy += g
c.save(out); print(out, c.size)
