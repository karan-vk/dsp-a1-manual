# T20: render a tile of an exploded-view page with detected balloon candidates outlined and labelled OUTSIDE the balloon.
import sys, os, json
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
p = int(sys.argv[1]); src = sys.argv[2]; x, y, w, h = map(int, sys.argv[3:7]); out = sys.argv[7]
grid = int(sys.argv[8]) if len(sys.argv) > 8 else 200
im = Image.open(os.path.join(ROOT, 'work/pages/full/p-%02d.png' % p)).convert('L').crop((x, y, x + w, y + h))
s = min(2.0, 1500 / max(w, h))
if w <= 1100: s = min(2.0, 1560 / w)
im = im.resize((round(w * s), round(h * s)), Image.LANCZOS).convert('RGB'); d = ImageDraw.Draw(im, 'RGBA')
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 15)
fg = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 13)
if grid:
    gx = (x // grid + 1) * grid
    while gx < x + w:
        px = (gx - x) * s; d.line([(px, 0), (px, im.height)], fill=(230, 30, 30, 70)); d.text((px + 3, 2), str(gx), fill=(200, 0, 0, 255), font=fg); gx += grid
    gy = (y // grid + 1) * grid
    while gy < y + h:
        py = (gy - y) * s; d.line([(0, py), (im.width, py)], fill=(30, 30, 230, 70)); d.text((3, py + 2), str(gy), fill=(0, 0, 200, 255), font=fg); gy += grid
items = json.load(open(src))
if isinstance(items, dict): items = items.get('balloons') or items[str(p)]
for it in items:
    if 'bbox' in it: bx, by, bw, bh = it['bbox']
    else: bx, by, bw, bh = it['at'][0] - 22, it['at'][1] - 22, 44, 44
    if bx + bw < x or bx > x + w or by + bh < y or by > y + h: continue
    r = [(bx - x - 3) * s, (by - y - 3) * s, (bx + bw - x + 3) * s, (by + bh - y + 3) * s]
    lab = (('%d:' % it['n']) if 'n' in it else '') + str(it.get('ref') or it.get('ocr') or '?') + (it.get('sub') or '')
    col = (0, 150, 0, 255) if (it.get('ref') or it.get('ocr')) else (220, 0, 200, 255)
    d.rectangle(r, outline=col, width=2)
    tb = d.textbbox((r[2] + 2, r[1] - 8), lab, font=f)
    d.rectangle([tb[0] - 1, tb[1] - 1, tb[2] + 1, tb[3] + 1], fill=(255, 255, 160, 235)); d.text((r[2] + 2, r[1] - 8), lab, fill=(200, 0, 0, 255), font=f)
    if 'at' in it and 'bbox' not in it: pass
im.save(out); print(out, 'scale %.3f' % s)
