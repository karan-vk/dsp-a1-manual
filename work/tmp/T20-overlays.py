from collections import defaultdict
from pathlib import Path
import json
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

tmp = Path('work/tmp')
data = json.loads(Path('data/manual/mechanical.json').read_text())
markers = defaultdict(list)
boundaries = defaultdict(list)

for b in data['balloons']:
    page = b['src']['pdfPage']
    markers[page].append({'label': ' ', 'bbox': b['src']['bbox'], 'color': '#008480'})

for r in data['rows']:
    page, *bbox = r['src']
    markers[page].append({'label': ' ', 'bbox': bbox, 'color': '#008480'})

for obj in data['figures'] + data['pageNotes']:
    src = obj['src']
    boundaries[src['pdfPage']].append({'label': ' ', 'bbox': src['bbox'], 'color': '#008480'})


def overlay(page, filename, items, trace=None, max_edge=1600):
    boxfile = tmp / f'T20-boxes-{filename}.json'
    boxfile.write_text(json.dumps(items))
    subprocess.run([
        sys.executable, 'work/tools/overlay.py', str(page), str(boxfile),
        *(map(str, trace) if trace else []), '--max', str(max_edge),
        '--out', str(tmp / f'T20-proof-{filename}.png')
    ], check=True, stdout=subprocess.DEVNULL)


for page in range(79, 85):
    overlay(page, f'bounds-{page}', boundaries[page])
    if page == 79:
        for y in (360, 1130, 1900, 2520):
            for x in (515, 1470, 2425, 3380):
                overlay(page, f'{page}-{x}-{y}', markers[page], (x, y, 1130, 850), 1130)
    elif page == 80:
        for y in (405, 1378, 1940, 2545):
            overlay(page, f'{page}-detail-{y}', markers[page], (419, y, 1890, 910 if y == 405 else 700), 1500)
    else:
        for y in (500, 1390, 2280):
            if page == 84 and y >= 2280:
                continue
            overlay(page, f'{page}-detail-{y}', markers[page], (250, y, 1960, 915), 1500)

font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 13)
for page in (79, 80):
    group = [b for b in data['balloons'] if b['src']['pdfPage'] == page]
    scan = Image.open(f'work/pages/full/p-{page}.png').convert('L')
    for n, start in enumerate(range(0, len(group), 84)):
        labels = group[start:start+84]
        sheet = Image.new('RGB', (12*100, 7*93), 'white')
        draw = ImageDraw.Draw(sheet)
        for j, b in enumerate(labels):
            x, y = b['at']
            image = scan.crop((x-29, y-27, x+29, y+27))
            left = (j % 12) * 100 + 20
            top = (j // 12) * 93 + 2
            sheet.paste(image, (left, top))
            draw.text((left, top + 57), b['id'][-3:]+'  '+b['ref'], fill='#004850', font=font)
            if 'sub' in b:
                draw.text((left + 48, top + 57), b['sub'], fill='#004850', font=font)
        sheet.save(tmp / f'T20-proof-labels-{page}-{n}.png')
