#!/usr/bin/env python3
# make overlay json files from the output JSON: kinds = regions | comps | volts | pins | misc
import json, sys
page, kind, out = sys.argv[1], sys.argv[2], sys.argv[3]
d = json.load(open('/Users/karan-vijayakumar/Downloads/dsp-a1/data/manual/schematic-p%s.json' % page))
items = []
if kind == 'regions':
    for r in d['regions']: items.append({"label": r['id'].split('-', 1)[1], "bbox": r['bbox']})
elif kind == 'comps':
    for r in d['regions']:
        for k in r['keyComponents']: items.append({"label": k['ref'], "at": k['at']})
elif kind == 'volts':
    for r in d['regions']:
        for v in r['voltages']: items.append({"label": v['value'], "at": v['at']})
elif kind == 'pins':
    for ic in d['ics']:
        for p in ic['pins']:
            if 'at' in p: items.append({"label": "%s.%d" % (ic['ref'][2:], p['pin']), "at": p['at']})
    for c in d['connectors']:
        for p in c['pins']:
            if 'at' in p: items.append({"label": "%d" % p['pin'], "at": p['at']})
elif kind == 'misc':
    for ic in d['ics']:
        for b in ic.get('bboxes', [ic['bbox']]): items.append({"label": ic['ref'], "bbox": b})
    for c in d['connectors']: items.append({"label": c['ref'], "bbox": c['bbox']})
    for j in d.get('jacks', []): items.append({"label": j['label'][-12:], "at": j['at']})
    for j in d.get('jackBlocks', []): items.append({"label": j['ref'], "bbox": j['bbox']})
    for t in d.get('tables', []): items.append({"label": t['title'], "bbox": t['bbox']})
    for f in d.get('figures', []): items.append({"label": f['id'], "bbox": f['bbox']})
    for n in d.get('notes', []): items.append({"label": "note", "bbox": n['bbox']})
    for w in d.get('waveforms', []):
        items.append({"label": w['id'], "bbox": w['figureBbox']}); items.append({"label": "cap", "bbox": w['captionBbox']})
        if w.get('at'): items.append({"label": w['id'], "at": w['at']})
        if w.get('markerAt'): items.append({"label": w['id'] + " marker", "at": w['markerAt']})
    for c in d.get('crystals', []): items.append({"label": c['ref'], "at": c['at']})
    for k in ('diodes', 'inductors'):
        for c in d.get(k, []): items.append({"label": c['ref'], "at": c['at']})
    if 'titleBbox' in d['sheet']: items.append({"label": "title", "bbox": d['sheet']['titleBbox']})
    if 'boardOutline' in d['sheet']: items.append({"label": "board", "bbox": d['sheet']['boardOutline']})
    if 'boardLabelBbox' in d['sheet']: items.append({"label": "board label", "bbox": d['sheet']['boardLabelBbox']})
    if 'notesJapaneseBbox' in d: items.append({"label": "JP", "bbox": d['notesJapaneseBbox']})
elif kind.startswith('src'):
    source_page = int(kind[3:] or page)
    def walk(value, label):
        if isinstance(value, dict):
            label = value.get("ref") or value.get("id") or label
            source = value.get("src", {})
            if source.get("pdfPage") == source_page and "bbox" in source:
                items.append({"label": label, "bbox": source["bbox"]})
            for key, child in value.items():
                if key != "src":
                    walk(child, label if isinstance(child, dict) else key)
        elif isinstance(value, list):
            for child in value:
                walk(child, label)
    walk(d, "sheet")
    unique = {tuple(item["bbox"]): item for item in items}
    items = list(unique.values())
json.dump(items, open(out, 'w')); print(len(items), 'items ->', out)
