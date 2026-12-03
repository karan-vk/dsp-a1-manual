import json
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import run

from PIL import Image

root = Path(__file__).resolve().parents[2]
scratch = root / "work/tmp"
data = json.loads((root / "data/manual/schematic-p60.json").read_text())
found = defaultdict(dict)
bbox_keys = ("bbox","titleBbox","figureBbox","captionBbox","legendBbox","labelBbox")
point_keys = ("at","markerAt","contactAt")

def collect(node, label="ref", page=60):
    if isinstance(node, dict):
        page = node.get("pdfPage", page)
        label = str(node.get("ref") or node.get("id") or node.get("mark") or node.get("where") or node.get("title") or label)
        for k, v in node.items():
            if k in bbox_keys + point_keys:
                key = "bbox" if k in bbox_keys else "at"
                found[page].setdefault((key, tuple(v)), {"label":label[:20], key:v})
            elif k == "sectionBboxes":
                for box in v:
                    found[page].setdefault(("bbox",tuple(box)), {"label":label, "bbox":box})
            else:
                collect(v, label, page)
    elif isinstance(node,list):
        for child in node:
            collect(child,label,page)
collect(data)

for p, entries in found.items():
    w,h = Image.open(root / f"work/pages/full/p-{p:02}.png").size
    for k, crd in entries:
        assert all(type(v) is int for v in crd), crd
        x,y = crd[:2]
        assert 0 <= x < w and 0 <= y < h, (p,crd)
        if k == "bbox":
            dw,dh = crd[2:]
            assert dw > 0 and dh > 0 and x+dw <= w and y+dh <= h, (p,crd)
    print(f"Page {p}: {sum(k=='bbox' for k,c in entries)} boxes, {sum(k=='at' for k,c in entries)} points")

seen = set()
tasks = []
def queue(id, page, rect, select, maxpx=1550):
    rows = []
    for (k,c), item in found[page].items():
        if select(k,c):
            rows.append(item)
            seen.add((page,k,c))
    name = scratch / f"T14-overlay-{id}"
    name.with_suffix(".json").write_text(json.dumps(rows))
    tasks.append(["python3",str(root / "work/tools/overlay.py"),str(page),str(name.with_suffix(".json")),
                  *map(str,rect),"--max",str(maxpx),"--out",str(name.with_suffix(".png"))])

queue("broad", 60, [0,0,8609,6063], lambda k,c:k=="bbox" and max(c[2:])>1000, maxpx=2000)
tiles = [
    ("video2a",550,885,1640,1210),("video2b",550,2050,1640,1080),
    ("frontl",2240,1060,2030,1010),("frontr",2410,1990,1860,920),
    ("reg1",4290,1070,1940,705),("reg2",4290,1730,1940,1030),
    ("primary",5770,2700,1270,1370),("right",6040,1050,980,1615),
    ("aux",6030,4280,1710,350),("rstandby",7090,3640,730,495),
    ("audio1",4640,2900,965,1510),("audio2",4680,4400,2380,1480),
    ("video1a",595,3050,2330,1060),("video1b",595,4075,2330,1000),("video1c",595,5050,2330,820),
    ("video1d",2310,3310,2230,1125),("video1e",2250,4410,2260,815),("video1f",2220,5180,2310,670),
    ("legends",1750,335,6380,690),("market",7050,870,1390,2510),
    ("diagrams",3780,2860,550,555),("rightlow",7275,3510,1220,2480),("title",360,165,1150,205),
]
for id,x,y,w,h in tiles:
    queue(id,60,[x,y,w,h],lambda k,c: (k=="at" or max(c[2:])<=1000) and x<=c[0]<x+w and y<=c[1]<y+h)
for p, entries in found.items():
    if p == 60:
        continue
    x = min(c[0] for _,c in entries)-40
    y = min(c[1] for _,c in entries)-40
    w = max(c[0]+c[2] for _,c in entries)-x+40
    h = max(c[1]+c[3] for _,c in entries)-y+40
    queue(str(p),p,[x,y,w,h],lambda k,c:True)
missed = {(p,k,c) for p,m in found.items() for k,c in m} - seen
for i,(p,k,c) in enumerate(sorted(missed)):
    x,y = max(c[0]-80,0),max(c[1]-80,0)
    w,h = (c[2]+160,c[3]+160) if k=="bbox" else (160,160)
    queue(f"extra-{i:02}",p,[x,y,w,h],lambda key,coords:key==k and coords==c)
with ThreadPoolExecutor(max_workers=6) as pool:
    list(pool.map(lambda cmd:run(cmd, check=True, capture_output=True),tasks))
print(f"{len(tasks)} overlays. {len(missed)} isolated coordinates rendered individually.")
