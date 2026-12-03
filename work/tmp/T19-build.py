#!/usr/bin/env python3
"""T19 builder: data/manual/parts-d.json from work/tmp/T19-data.py (hand-verified transcription) + OCR geometry."""
import json, re, importlib.util, os
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
s = importlib.util.spec_from_file_location('d', ROOT + '/work/tmp/T19-data.py'); D = importlib.util.module_from_spec(s); s.loader.exec_module(D)
ocr78 = json.load(open(ROOT + '/work/ocr/p-78.json'))

# ---------- geometry, pdfPage 78 -------------------------------------------------------------------------
# table frames measured from the image (vertical rules): left edge, right edge, mark column x
FR = {'A': (443, 1371, 400), 'B': (1546, 2472, 1503), 'C': (2733, 3662, None), 'D': (3835, 4766, None)}
OCRX = {'A': (395, 1375), 'B': (1495, 2475), 'C': (2725, 3665), 'D': (3830, 4770)}
C0 = {'A': 559.9, 'B': 559.9, 'C': 557.8, 'D': 557.6}; PITCH = 49.97
def row_centers(col):
    a, b = OCRX[col]
    ls = [l for l in ocr78['lines'] if l.get('rot', 0) == 0 and a <= l['x'] < b and 530 < l['y'] < 3200 and 25 <= l['h'] <= 60]
    slots = {}
    for l in ls:
        c = l['y'] + l['h'] / 2; i = round((c - C0[col]) / PITCH)
        if abs(c - (C0[col] + i * PITCH)) <= 9: slots.setdefault(i, []).append(c)
    return {i: sum(v) / len(v) for i, v in slots.items()}
CENT = {c: row_centers(c) for c in FR}
def row_bbox(col, slot, mark=False):
    c = CENT[col].get(slot, C0[col] + slot * PITCH)
    x0, x1, mx = FR[col]
    if mark and mx: x0 = mx
    return [78, int(x0), int(round(c - 25)), int(x1 - x0), 50]

MU = lambda t: t.replace('uF', 'µF').replace('uPC', 'µPC')
def split_value(typ, desc):
    """value / rating split for rows that print them."""
    m = re.fullmatch(r'([0-9.]+(?:pF|µF)) ([0-9.]+V)', desc)
    if m: return m.group(1), m.group(2)
    m = re.fullmatch(r'([0-9.]+[KM]?Ω) (1/\d+W)', desc)
    if m: return m.group(1), m.group(2)
    if typ == 'VR': return desc, None
    if typ == 'DIODE.ZENR': return desc.split(' ')[1], None
    return None, None

ROW_NOTES = {
 None: {},
}
def tone_rows():
    out = []
    for col, data in (('A', D.TONE_A), ('B', D.TONE_B)):
        for i, (mark, ref, pn, typ, desc) in enumerate(data):
            printed = desc; desc = MU(desc)
            r = {'board': 'TONE CONTROL', 'ref': ref, 'partNo': pn, 'type': typ, 'desc': desc}
            v, rt = split_value(typ, desc)
            if v: r['value'] = v
            if rt: r['rating'] = rt
            r['new'] = mark == '*'; r['safety'] = False; r['notInAssy'] = False
            r['isAssembly'] = typ == 'P.C.B.'
            if printed != desc: r['descPrinted'] = printed
            r['col'] = 1 if col == 'A' else 2
            r['src'] = row_bbox(col, i, mark == '*')
            out.append(r)
    return out

def ohms(v):
    m = re.fullmatch(r'([0-9.]+) ?([kKM]?)Ω', v); n = float(m.group(1)); k = {'': 1, 'k': 1e3, 'K': 1e3, 'M': 1e6}[m.group(2)]
    x = n * k; x = round(x, 3)
    return int(x) if x == int(x) else x

def chip_rows():
    out = []
    for col, data in (('C', D.CHIP_C), ('D', D.CHIP_D)):
        for slot, pn, typ, val, rating in data:
            out.append({'partNo': pn, 'type': typ, 'value': val, 'ohms': ohms(val), 'rating': rating,
                        'desc': val + ' ' + rating, 'col': 1 if col == 'C' else 2, 'src': row_bbox(col, slot)})
    return out

# ---------- geometry, pdfPage 90 (ruled table: horizontal rule every ~50 px) ---------------------------------
def carbon_rows():
    out = []
    for grp, data in (('L', D.CARBON_L), ('R', D.CARBON_R)):
        for i, (val, q, s6, code, code6) in enumerate(data):
            if grp == 'L': y0 = round(508 + 49.98 * i) + 1; y1 = round(508 + 49.98 * (i + 1)); x0, x1 = 274, 1287
            else:          y0 = round(507 + 49.93 * i) + 1; y1 = round(507 + 49.93 * (i + 1)); x0, x1 = 1290, 2309
            r = {'value': val, 'ohms': ohms(val), 'partNo_quarterW': '%s %s' % (q, code),
                 'partNo_sixthW': ('%s %s' % (s6, code6)) if s6 else None}
            if not s6: r['sixthW_printed'] = '※'
            r['partNo_quarterW_compact'] = q + code
            r['partNo_sixthW_compact'] = (s6 + code6) if s6 else None
            r['sameForBoth'] = bool(s6) and (q, code) == (s6, code6)
            r['group'] = 1 if grp == 'L' else 2
            if val == '39 Ω':
                r['uncertain'] = True
                r['note'] = ('The 1/4W cell is clearly printed "HJ35 4470", but every other number in the table encodes its value '
                             '(…4390 would be 39 Ω; 4470 is 47 Ω, and the 1/6W cell of this same row reads HF85 4390). The print is '
                             'transcribed as-is; it is very probably a misprint for HJ35 4390; confirm with a Yamaha parts source before ordering.')
                r['expectedByPattern_quarterW'] = 'HJ35 4390'
            r['src'] = [90, x0, y0, x1 - x0, y1 - y0]
            out.append(r)
    return out

if __name__ == '__main__':
    import sys
    json.dump({'tone': tone_rows(), 'chip': chip_rows(), 'carbon': carbon_rows()}, open(ROOT + '/work/tmp/T19-rows.json', 'w'), ensure_ascii=False, indent=1)
    t, c, k = tone_rows(), chip_rows(), carbon_rows()
    print(len(t), len(c), len(k)); print(t[0]); print(t[11]); print(c[0]); print(c[36]); print(k[0]); print(k[11]); print(k[54])
