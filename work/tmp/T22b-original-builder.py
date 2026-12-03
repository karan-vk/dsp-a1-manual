#!/usr/bin/env python3
"""Merge scratch part batches into data/research/semiconductors.json and attach manual cross-references."""
import json, glob, os, re, collections, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SCR = os.path.join(HERE, '..')
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
OUT = os.path.join(ROOT, 'data/research/semiconductors.json')

def norm(s):
    return re.sub(r'[\s.\-,()/]', '', (s or '').upper().replace('µ', 'U').replace('Μ', 'U'))

# manual rows
rows = []
for f in sorted(glob.glob(os.path.join(ROOT, 'data/manual/parts-*.json'))):
    try:
        d = json.load(open(f))
    except Exception as e:
        print('skip', f, e); continue
    for r in d.get('rows', []):
        rows.append((os.path.basename(f), r))

def refkey(x):
    m = re.match(r'([A-Za-z]+)(\d+)(.*)', x or '')
    return (m.group(1), int(m.group(2)), m.group(3)) if m else (x or '', 0, '')

parts = []
seen = {}
for f in sorted(glob.glob(os.path.join(SCR, 'parts', '*.json'))):
    for p in json.load(open(f)):
        if p['type'] in seen:
            sys.exit('duplicate type %s in %s and %s' % (p['type'], f, seen[p['type']]))
        seen[p['type']] = f
        parts.append(p)

used_rows = set()
for p in parts:
    pats = p.pop('_match', None)
    if pats is None:
        pats = [p['type']]
    hits = collections.OrderedDict(); marks = collections.Counter(); pn = set()
    for i, (fn, r) in enumerate(rows):
        t = r.get('type') or ''
        if t in ('P.C.B.',): continue
        d = norm(r.get('desc'))
        if not d: continue
        if any(d.startswith(norm(x)) for x in pats):
            used_rows.add(i)
            hits.setdefault(r.get('board') or '?', [])
            if r.get('ref') and r['ref'] not in hits[r.get('board') or '?']:
                hits[r.get('board') or '?'].append(r['ref'])
            marks[(r.get('desc') or '').strip()] += 1
            if r.get('partNo'): pn.add(r['partNo'])
    if hits:
        p['manualRefs'] = [{'board': b, 'refs': sorted(v, key=refkey), 'count': len(v)} for b, v in hits.items()]
        p['manualMarking'] = [k for k, _ in marks.most_common()]
        p['yamahaPartNo'] = sorted(pn)
    p.setdefault('kind', 'external')

meta = json.load(open(os.path.join(SCR, 'meta.json')))
general = json.load(open(os.path.join(SCR, 'general.json'))) if os.path.exists(os.path.join(SCR, 'general.json')) else []
out = collections.OrderedDict()
out['_doc'] = meta['_doc']; out['_task'] = 'T22b'; out['_pages'] = []
out['searchedOn'] = '2026-12-03'
for k in meta:
    if k not in ('_doc', 'deadEnds'): out[k] = meta[k]
out['parts'] = parts
out['general'] = general
out['deadEnds'] = meta.get('deadEnds', [])
json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=2)
print('wrote', OUT, 'parts', len(parts), 'general', len(general))

# coverage report: semiconductor-ish rows in the manual not matched by any part entry
semi = {'DIODE','DIODE.BRG','DIODE.SHOT','DIODE.ZENR','FET','FL.DSPLY','IC','L.DTCT','L.EMIT','POSISTOR','RELAY','RESONATOR','RSNR.CE','RSNR.CRYS','TR','TR.CHP','TR.DGT','C.TRIM','THRMST','LED','PHOT.CPL'}
miss = collections.Counter()
for i, (fn, r) in enumerate(rows):
    if i in used_rows: continue
    if (r.get('type') or '') in semi:
        miss[(r.get('type'), r.get('desc'))] += 1
if '-v' in sys.argv:
    for k, c in sorted(miss.items(), key=lambda kv: str(kv[0])): print('UNCOVERED', k, c)
print('uncovered semiconductor-type rows:', sum(miss.values()), 'distinct', len(miss))
