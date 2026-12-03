#!/usr/bin/env python3
"""T03: collect every bbox/point in data/manual/diag.json per pdfPage and render overlays.
usage: T03-boxes.py <page> [big|small] [x y w h]
"""
import json, sys, os, subprocess
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
d = json.load(open(ROOT + '/data/manual/diag.json'))
items = {}


def short(path):
    p = path.replace('/menus/', 'm').replace('/subMenus/', '.s').replace('/signalPath', '.sp').replace('/protection/displays/', 'prot')
    p = p.replace('/troubleCauses/', 'tc').replace('/causes/', '.c').replace('/sequence/', '.seq').replace('/bits/', '.b')
    p = p.replace('/statusBytes/', '.sb').replace('/hexTable/', '.hx').replace('/table/', '.t').replace('/openDoubts/', 'od')
    p = p.replace('/usage', 'us').replace('/src', '').replace('/bbox', '')
    return p.strip('/')


def walk(o, path, page):
    if isinstance(o, dict):
        if isinstance(o.get('src'), dict) and 'pdfPage' in o['src']:
            page = o['src']['pdfPage']
        if isinstance(o.get('pdfPage'), int):
            page = o['pdfPage']
        for k, v in o.items():
            if k == 'src' and isinstance(v, dict):
                if v.get('bbox'):
                    items.setdefault(v['pdfPage'], []).append({'label': short(path), 'bbox': v['bbox']})
            elif (k == 'bbox' or k.endswith('Bbox')) and isinstance(v, list) and len(v) == 4 and all(isinstance(t, int) for t in v):
                if page:
                    items.setdefault(page, []).append({'label': short(path + '/' + k), 'bbox': v})
            elif k in ('at', 'textAt') and isinstance(v, list) and len(v) == 2:
                if page:
                    items.setdefault(page, []).append({'label': short(path + '/' + k), 'at': v})
            else:
                walk(v, path + '/' + k, page)
    elif isinstance(o, list):
        for i, x in enumerate(o):
            walk(x, path + '/%d' % i, page)


walk({k: v for k, v in d.items() if k not in ('openDoubts', 'usage')}, '', None)
if len(sys.argv) < 2:
    for p in sorted(items):
        print(p, len(items[p]))
    sys.exit()
page = int(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else 'small'
rect = sys.argv[3:7]
sel = []
for it in items.get(page, []):
    if 'bbox' in it:
        big = it['bbox'][2] * it['bbox'][3] > 900000
        if (mode == 'big') != big:
            continue
        if rect:
            x, y, w, h = map(int, rect)
            bx, by, bw, bh = it['bbox']
            if bx + bw < x or bx > x + w or by + bh < y or by > y + h:
                continue
    elif mode == 'big':
        continue
    sel.append(it)
for i, it in enumerate(sel):
    it['name'] = it['label']; it['label'] = str(i)
    print(i, it['name'], it.get('bbox') or it.get('at'))
f = ROOT + '/work/tmp/T03-boxes-p%02d-%s.json' % (page, mode)
json.dump(sel, open(f, 'w'))
out = ROOT + '/work/tmp/T03-ov-p%02d-%s%s.png' % (page, mode, ('-' + rect[1]) if rect else '')
cmd = ['python3', ROOT + '/work/tools/overlay.py', str(page), f] + rect + ['--max', '1500', '--out', out]
print(subprocess.run(cmd, capture_output=True, text=True).stdout.strip())
