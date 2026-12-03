import json
from pathlib import Path

doc = json.loads(Path('data/manual/remote.json').read_text())
sections = {
    '84': [('model', 89)],
    '85': [('model', 89), ('schematic', 85)],
    '86-keys': [('keyArrangement', 86)],
    '86-fixed': [('fixedCodes', 86)],
    '87': [('learningMacro', 87), ('keyActions', 87)],
    '88': [(section, 88) for section in ('lightingPoint', 'controlTransmission', 'allKeyLighting', 'macroTransmission')],
    '89': [(section, 89) for section in ('model', 'explodedView', 'partsTable', 'parts')],
}
def collect(value, page, wanted, out, label):
    if isinstance(value, list):
        for item in value:
            collect(item, page, wanted, out, label)
        return
    if not isinstance(value, dict):
        return
    page = value.get('pdfPage', page)
    label = str(value.get('ref') or value.get('key') or value.get('no') or value.get('id') or label)
    for key, child in value.items():
        if page == wanted and key in ('bbox', 'titleBbox', 'textBbox', 'legendBbox', 'at', 'atOpen', 'atSide', 'label_at', 'atOpenView', 'atClosedView', 'atSideView'):
            shape = 'bbox' if 'bbox' in key.lower() else 'at'
            out[(shape, tuple(child))] = {'label': label, shape: child}
        elif page == wanted and key == 'tableBboxes':
            for box in child:
                out[('bbox', tuple(box))] = {'label': label, 'bbox': box}
        elif key == 'src' and isinstance(child, list):
            if child[0] == wanted:
                out[('bbox', tuple(child[1:]))] = {'label': label, 'bbox': child[1:]}
        else:
            collect(child, page, wanted, out, label)

for group, roots in sections.items():
    wanted = int(group[:2])
    out = {}
    for name, page in roots:
        collect(doc[name], page, wanted, out, name)
    Path(f'work/tmp/T21-overlay-{group}.json').write_text(json.dumps(list(out.values())))
    print(group, len(out))
