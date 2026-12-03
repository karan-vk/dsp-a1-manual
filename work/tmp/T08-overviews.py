import json,subprocess
from pathlib import Path
root=Path.cwd()
tmp=root/'work/tmp'
for page in range(42,48):
    all_items=json.loads((tmp/f'T08-ov-{page}.json').read_text())
    # Display every component box in the original-image contact sheets, and
    # keep a separate structural overview so long labels don't hide artwork.
    keep = [
        item for item in all_items
        if item.get('color') not in {'#163cee', '#a66000'}
        and not (item.get('color') == '#646524' and item['label'].startswith('at:'))
    ]
    for item in keep:
        if len(item['label'])>24:
            item['label']=item['label'][:23]+'…'
    path=tmp/f'T08-layout-{page}.json'
    path.write_text(json.dumps(keep))
    subprocess.run(['python3',str(root/'work/tools/overlay.py'),str(page),str(path),
                    '--max','1700','--out',str(tmp/f'T08-finalov-{page}.png')],check=True)
