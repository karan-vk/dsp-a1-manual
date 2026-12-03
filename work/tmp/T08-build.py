#!/usr/bin/env python3
"""T08 builder: assembles data/manual/pcb-a.json from per-page python data files (T08-pNN.py) + T08-boards.py.
Also writes overlay check files work/tmp/T08-ov-NN.json (every bbox / point of that page)."""
import json, os, sys

ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
TMP = ROOT + '/work/tmp'
MANUAL = {42: '42-43', 43: '44-45', 44: '46-47', 45: '48-49', 46: '50-51', 47: '52-53'}
PRINTED = {42: 'E-43/J-41', 43: 'E-44/J-42', 44: 'E-47/J-45', 45: 'E-48/J-46', 46: 'E-51/J-49', 47: 'E-52/J-50'}


class Ctx:
    def __init__(self, page):
        self.page = page

    def src(self, bbox=None, at=None):
        s = {'pdfPage': self.page, 'manualPage': MANUAL[self.page]}
        if bbox: s['bbox'] = [int(v) for v in bbox]
        if at: s['at'] = [int(v) for v in at]
        return s

    # landmark: printed designator + derived description
    def L(self, ref, what, x, y, basis=None, conf='high', **kw):
        d = {'ref': ref, 'what': what, 'at': [int(x), int(y)]}
        d.update(kw)
        d['src'] = self.src()
        if basis:
            d['whatSrc'] = {'kind': 'derived', 'basis': basis, 'confidence': conf}
        return d

    def C(self, label, direction, other, ref, x, y, labelAt=None, pins=None, **kw):
        d = {'label': label, 'direction': direction, 'otherBoard': other, 'connectorRef': ref, 'at': [int(x), int(y)]}
        if labelAt: d['labelAt'] = [int(v) for v in labelAt]
        if pins: d['pins'] = pins
        d.update(kw)
        d['src'] = self.src()
        return d

    def J(self, label, x, y, **kw):
        d = {'label': label, 'at': [int(x), int(y)]}
        d.update(kw)
        d['src'] = self.src()
        return d

    def N(self, text, x=None, y=None, bbox=None, plain=None, **kw):
        d = {'text': text}
        if plain: d['plain'] = plain
        if x is not None: d['at'] = [int(x), int(y)]
        if bbox: d['bbox'] = [int(v) for v in bbox]
        d.update(kw)
        d['src'] = self.src(bbox=bbox)
        return d

    def view(self, id, board, bbox, side, viewNote, models, labelBbox=None, zone=None, **parts):
        v = {'id': id, 'board': board, 'bbox': [int(b) for b in bbox], 'side': side, 'viewNote': viewNote, 'models': models}
        if labelBbox: v['labelBbox'] = [int(b) for b in labelBbox]
        if zone: v['zone'] = zone
        for k in ('connections', 'landmarks', 'jackLabels', 'adjustments', 'testPoints', 'notes'):
            v[k] = parts.get(k, [])
        for k, val in parts.items():
            if k not in v: v[k] = val
        v['src'] = self.src(bbox=bbox)
        return v


COLT = {42: [538, 1051, 1638, 2223, 2805, 3396, 3980, 4573, 4963], 43: [317, 829, 1416, 2001, 2585, 3171, 3760, 4347, 4934],
        44: [532, 1046, 1633, 2218, 2801, 3392, 3976, 4568, 4963], 45: [318, 830, 1417, 2001, 2586, 3171, 3760, 4348, 4935],
        46: [549, 1063, 1650, 2235, 2818, 3408, 3992, 4585, 4963], 47: [306, 818, 1405, 1990, 2574, 3159, 3749, 4337, 4925]}
ROWT = {42: [155, 675, 1265, 1854, 2445, 3038, 3509], 43: [158, 676, 1266, 1855, 2447, 3037, 3509], 44: [150, 680, 1270, 1860, 2451, 3045, 3509],
        45: [151, 668, 1257, 1847, 2439, 3029, 3509], 46: [145, 666, 1257, 1847, 2438, 3031, 3509], 47: [169, 687, 1277, 1866, 2458, 3048, 3509]}


def grid(p):
    return {'cols': {L: [COLT[p][i], COLT[p][i + 1]] for i, L in enumerate('ABCDEFGH')},
            'rows': {str(i + 1): [ROWT[p][i], ROWT[p][i + 1]] for i in range(6)},
            'note': 'Zone grid printed along the top (letters A–H) and side (numbers 1–6) of the sheet; boundaries measured from the ruler tick marks. Column H and row 6 run to the sheet edge.'}


def zone_of(p, bbox):
    x, y, w, h = bbox
    def span(lo, hi, ticks, names):
        hit = [names[i] for i in range(len(names)) if min(hi, ticks[i + 1]) - max(lo, ticks[i]) > 0.12 * min(hi - lo, ticks[i + 1] - ticks[i])]
        return hit or [names[0]]
    cs = span(x, x + w, COLT[p], 'ABCDEFGH'); rs = span(y, y + h, ROWT[p], '123456')
    a, b = cs[0] + rs[0], cs[-1] + rs[-1]
    return a if a == b else a + '–' + b


def load(name, **env):
    g = {'Ctx': Ctx}
    g.update(env)
    path = f'{TMP}/{name}'
    exec(compile(open(path).read(), path, 'exec'), g)
    return g


def overlay_items(page):
    items = []
    if page.get('titleBbox'):
        items.append({'label': 'Title', 'bbox': page['titleBbox'], 'color': '#008080'})
    for v in page['views']:
        for part in v['components']:
            items.append({'label': part['ref'] + ('?' if part.get('uncertain') else ''), 'bbox': part['bbox'], 'color': '#a66000' if part.get('uncertain') else '#163cee'})
        items.append({'label': v['id'], 'bbox': v['bbox'], 'color': '#e6194b'})
        if v.get('labelBbox'): items.append({'label': 'lbl:' + v['board'], 'bbox': v['labelBbox'], 'color': '#911eb4'})
        for c in v['connections']:
            items.append({'label': 'C:' + (c.get('connectorRef') or '?'), 'at': c['at'], 'color': '#4363d8'})
            if c.get('labelAt'): items.append({'label': 'CL:' + c['label'], 'at': c['labelAt'], 'color': '#000075'})
        for l in v['landmarks']: items.append({'label': l['ref'], 'at': l['at'], 'color': '#3cb44b'})
        for j in v['jackLabels']: items.append({'label': 'J:' + j['label'], 'at': j['at'], 'color': '#f58231'})
        for a in v['adjustments']: items.append({'label': 'ADJ:' + a['ref'], 'at': a['at'], 'color': '#d81b60'})
        for t in v['testPoints']:
            items.append({'label': 'TP' + t['label'], 'at': t['at'], 'color': '#d81b60'})
            if t.get('labelAt'): items.append({'label': 'TPL' + t['label'], 'at': t['labelAt'], 'color': '#800000'})
        for n in v['notes']:
            if n.get('at'): items.append({'label': 'N:' + n['text'][:18], 'at': n['at'], 'color': '#008080'})
            if n.get('bbox'): items.append({'label': 'N:' + n['text'][:18], 'bbox': n['bbox'], 'color': '#008080'})
            for i, t in enumerate(n.get('targets', [])):
                items.append({'label': 'T:' + t.get('ref', '?'), 'at': t['at'], 'color': '#9a6324'})
    for w in page.get('waveforms', []):
        items.append({'label': w['id'], 'bbox': w['figureBbox'], 'color': '#9a6324'})
        if w.get('captionBbox'): items.append({'label': 'cap ' + w['id'], 'bbox': w['captionBbox'], 'color': '#800000'})
    for n in page.get('notes', []):
        if n.get('bbox'): items.append({'label': 'PN:' + n['text'][:18], 'bbox': n['bbox'], 'color': '#008080'})
    seen = {tuple(item.get('bbox') or item.get('at')) for item in items}

    def add_other_geometry(node, label):
        if isinstance(node, list):
            for value in node:
                add_other_geometry(value, label)
        if not isinstance(node, dict):
            return
        label = node.get('ref') or node.get('id') or node.get('label') or label
        for key, value in node.items():
            if key in ('also', 'at', 'bbox') or key.endswith(('At', 'Bbox')):
                if isinstance(value, list):
                    coordinates = [value] if all(isinstance(n, int) for n in value) else value
                    for coordinate in coordinates:
                        if not isinstance(coordinate, list) or len(coordinate) not in (2, 4):
                            continue
                        if tuple(coordinate) in seen:
                            continue
                        seen.add(tuple(coordinate))
                        kind = 'at' if len(coordinate) == 2 else 'bbox'
                        items.append({'label': f'{key}: {label}', kind: coordinate, 'color': '#646524'})
            elif key != 'src':
                add_other_geometry(value, label)

    add_other_geometry(page, f"PDF page {page['pdfPage']}")
    return items


def main():
    pages = []
    for p in (42, 43, 44, 45, 46, 47):
        f = f'T08-p{p}.py'
        if not os.path.exists(f'{TMP}/{f}'):
            continue
        g = load(f, c=Ctx(p), MANUAL=MANUAL, PRINTED=PRINTED)
        page = g['PAGE']
        page['grid'] = grid(p)
        for v in page['views']:
            v['zone'] = zone_of(p, v['bbox'])
        for w in page.get('waveforms', []):
            w['zone'] = zone_of(p, w['figureBbox'])
        pages.append(page)
    load('T08-components.py', json=json)['add_components'](pages, Ctx, TMP)
    for page in pages:
        p = page['pdfPage']
        with open(f'{TMP}/T08-ov-{p}.json', 'w') as handle:
            json.dump(overlay_items(page), handle, ensure_ascii=False, indent=1)
    boards = load('T08-boards.py')['make_boards'](pages, Ctx)
    meta = load('T08-meta.py') if os.path.exists(f'{TMP}/T08-meta.py') else {}
    out = {
        '_doc': meta.get('DOC', 'T08 printed-circuit-board pages, part A (work in progress).'),
        '_task': 'T08',
        '_pages': [p['pdfPage'] for p in pages],
    }
    for k in ('conventions',):
        if meta.get(k.upper()): out[k] = meta[k.upper()]
    out['pages'] = pages
    out['boards'] = boards
    os.makedirs(ROOT + '/data/manual', exist_ok=True)
    json.dump(out, open(ROOT + '/data/manual/pcb-a.json', 'w'), ensure_ascii=False, indent=2)
    # stats
    for p in pages:
        nv = len(p['views']); nl = sum(len(v['landmarks']) for v in p['views']); nc = sum(len(v['connections']) for v in p['views'])
        nj = sum(len(v['jackLabels']) for v in p['views']); nn = sum(len(v['notes']) for v in p['views']) + len(p.get('notes', []))
        print(f"page {p['pdfPage']}: views {nv}, landmarks {nl}, connections {nc}, jackLabels {nj}, notes {nn}, waveforms {len(p.get('waveforms', []))}")
    print('boards', len(boards))


main()
