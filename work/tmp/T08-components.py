from pathlib import Path
from collections import defaultdict

# Candidate crops were visually reviewed at 2–3× before recording the transcription.
# Numerical entry keys address the rectangular-label contact sheet. Coordinate
# entries address labels identified during the direct sweep of the source drawing.
def add_components(pages, context, tmp):
    records = defaultdict(dict)
    for line in (Path(tmp) / 'T08-refs.txt').read_text().splitlines():
        if line.startswith('['):
            view_id = line[1:-1]
        elif '=' in line:
            for pair in line.split():
                key, ref = pair.split('=')
                records[view_id][int(key)] = ref
        elif line:
            ref, x, y, *flags = line.split()
            records[view_id][int(x), int(y)] = (ref, flags)
    for page in pages:
        for view in page['views']:
            components = []
            view['components'] = components
            inputs = records[view['id']]
            if not inputs:
                continue
            crops = json.loads((Path(tmp) / f"T08-scan-{view['id']}.json").read_text())
            for key, value in inputs.items():
                if isinstance(key, int):
                    ref = value
                    bbox = crops[key][:4]
                else:
                    ref, flags = value
                    x, y = key
                    w, h = max(16, 8 * len(ref)), 14
                    if 'v' in flags:
                        w, h = h, w
                    bbox = [x - w // 2, y - h // 2, w, h]
                    if '?' in flags:
                        ref += '?'
                x, y, w, h = bbox
                entry = {
                    'ref': ref.rstrip('?'), 'bbox': bbox, 'at': [x + w // 2, y + h // 2],
                    'src': context(page['pdfPage']).src(bbox=bbox),
                }
                if ref.endswith('?'):
                    entry.update(uncertain=True, note='Small or partly obscured label in the scan. Reading needs confirmation.')
                components.append(entry)
