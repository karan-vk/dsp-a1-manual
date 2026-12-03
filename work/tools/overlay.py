#!/usr/bin/env python3
"""Draw boxes/points on a page to VERIFY coordinates you extracted.

  python3 tools/overlay.py <pdfPage> <boxes.json> [x y w h] [--max 1600] [--out path.png]

boxes.json: a JSON list of items  {"label": "IC301", "bbox": [x,y,w,h]}  or  {"label": "R431", "at": [cx,cy]}
(page pixel coords). Optional "color": "#rrggbb". The optional region crops the view. Prints output path.
"""
import sys, os, json, argparse
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE)
ap = argparse.ArgumentParser(); ap.add_argument('page', type=int); ap.add_argument('boxes'); ap.add_argument('rect', nargs='*', type=int)
ap.add_argument('--max', type=int, default=1600); ap.add_argument('--out', default=None)
a = ap.parse_args()
im = Image.open(os.path.join(WORK, 'pages', 'full', 'p-%02d.png' % a.page)).convert('L'); W, H = im.size
x, y, w, h = a.rect if len(a.rect) == 4 else (0, 0, W, H)
crop = im.crop((x, y, x + w, y + h)); s = min(2.0, a.max / max(w, h))
crop = crop.resize((round(w * s), round(h * s)), Image.LANCZOS).convert('RGB'); d = ImageDraw.Draw(crop, 'RGBA')
try: font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 16)
except Exception: font = ImageFont.load_default()
items = json.load(open(a.boxes))
if isinstance(items, dict): items = items.get('items') or items.get('regions') or items.get('components') or []
pal = ['#e6194b', '#3cb44b', '#4363d8', '#f58231', '#911eb4', '#008080', '#9a6324', '#800000', '#000075', '#d81b60']
for i, it in enumerate(items):
    col = it.get('color') or pal[i % len(pal)]; rgb = tuple(int(col[j:j + 2], 16) for j in (1, 3, 5))
    lab = str(it.get('label') or it.get('id') or it.get('ref') or i)
    if it.get('bbox'):
        bx, by, bw, bh = it['bbox']; r = [(bx - x) * s, (by - y) * s, (bx + bw - x) * s, (by + bh - y) * s]
        d.rectangle(r, outline=rgb + (255,), width=3, fill=rgb + (28,)); tx, ty = r[0] + 4, r[1] + 4
    elif it.get('at'):
        cx, cy = it['at']; px, py = (cx - x) * s, (cy - y) * s
        d.ellipse([px - 9, py - 9, px + 9, py + 9], outline=rgb + (255,), width=3); tx, ty = px + 11, py - 9
    else: continue
    tb = d.textbbox((tx, ty), lab, font=font); d.rectangle([tb[0] - 2, tb[1] - 2, tb[2] + 2, tb[3] + 2], fill=(255, 255, 255, 230)); d.text((tx, ty), lab, fill=rgb + (255,), font=font)
out = a.out or os.path.join(WORK, 'tmp', 'overlay-p%02d-%s.png' % (a.page, os.path.splitext(os.path.basename(a.boxes))[0]))
os.makedirs(os.path.dirname(out), exist_ok=True); crop.save(out); print(out); print('scale %.3f' % s)
