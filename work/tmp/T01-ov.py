#!/usr/bin/env python3
"""Collect every src bbox / at from a T01 JSON file for one pdf page into an overlay list."""
import json, sys
f, page, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
only = sys.argv[4] if len(sys.argv) > 4 else None
d = json.load(open(f)); items = []
def walk(o, path, curpage=None):
    if isinstance(o, dict):
        s = o.get('src')
        pg = curpage
        if isinstance(s, dict):
            pg = s.get('pdfPage', curpage)
            if s.get('pdfPage') == page and s.get('bbox'):
                lab = str(o.get('no') or o.get('n') or o.get('code') or o.get('label') or o.get('title') or o.get('what') or o.get('heading') or path.split('.')[-1])[:22]
                items.append({'label': lab, 'bbox': s['bbox']})
        if 'pdfPage' in o and 'src' not in o: pg = o['pdfPage']
        if 'at' in o and pg == page:
            items.append({'label': str(o.get('label') or o.get('text') or o.get('asPrinted') or o.get('what'))[:18], 'at': o['at']})
        if 'bbox' in o and 'src' not in o and pg == page and path.split('.')[-1] != 'src':
            items.append({'label': str(o.get('id') or o.get('view') or o.get('label') or path.split('.')[-1])[:18], 'bbox': o['bbox']})
        for k, v in o.items():
            if k == 'src': continue
            walk(v, path + '.' + k, pg)
    elif isinstance(o, list):
        for i, v in enumerate(o): walk(v, path + '[%d]' % i, curpage)
walk(d, '')
if only: items = [i for i in items if only in i['label']]
json.dump(items, open(out, 'w'), ensure_ascii=False)
print(len(items), 'items ->', out)
