#!/usr/bin/env python3
# T07 builder: execs the part files, validates the graph and writes data/manual/block-diagram.json
import json, os, sys, collections
ROOT = "/Users/karan-vijayakumar/Downloads/dsp-a1"
TMP = ROOT + "/work/tmp/"
G = {}
for part in ["T07-p1-base.py", "T07-p2-nodes40a.py", "T07-p2-nodes40b.py", "T07-p3-nodes41.py", "T07-p4-edges.py", "T07-p5-paths.py"]:
    if not os.path.exists(TMP + part):
        print("missing part", part); continue
    exec(compile(open(TMP + part, encoding="utf-8").read(), part, "exec"), G)

NODES, EDGES, TERMS, IDS = G["NODES"], G["EDGES"], G["TERMS"], G["IDS"]
SHEETS, SHEETLINKS = G["SHEETS"], G["SHEETLINKS"]
CONTROL_STUBS, CONTROL_LINKS = G.get("CONTROL_STUBS", []), G.get("CONTROL_LINKS", [])

# ---------------------------------------------------------------- layout overrides (clean redraw grid) and collision check
LAY = {
    # bass-management sub-grid
    "sw-bass-main-l": ("bass", 0, 0), "sw-bass-main-r": ("bass", 0, 1), "sw-center-bass": ("bass", 0, 2),
    "sw-bass-rear-l": ("bass", 0, 4), "sw-bass-rear-r": ("bass", 0, 5),
    "pad-lfe-swl": ("bass", 1, 0), "pad-lfe-swr": ("bass", 1, 1), "pad-c-swl": ("bass", 1, 2), "pad-c-swr": ("bass", 1, 3),
    "sum-swl": ("bass", 2, 0), "sum-swm": ("bass", 2, 1), "sum-swr": ("bass", 2, 2),
    "lpf-swl": ("bass", 3, 0), "lpf-swm": ("bass", 3, 1), "lpf-swr": ("bass", 3, 2),
    "sw-swl-main": ("bass", 4, 0), "sw-swr-main": ("bass", 4, 2),
    # channel grid tail
    "pad-3db-center": ("channels", 13, 2), "mute-main": ("channels", 14, 0), "sum-main-l": ("channels", 15, 0), "sum-main-r": ("channels", 15, 1),
    "hp-mute-20db": ("channels", 11, -2), "hp-mute": ("channels", 12, -2), "hp-amp-l": ("channels", 13, -2), "hp-amp-r": ("channels", 13, -1),
    # output grid (sheet 41)
    "mute-20db": ("output", 0, 2), "center-level": ("output", 1, 2), "subwoofer-level": ("output", 1, 3), "front-level": ("output", 1, 6), "rear-level": ("output", 1, 8),
    "buf-ic27-fl": ("output", 2, 6), "buf-ic27-fr": ("output", 2, 7), "sw-front-mix": ("output", 3, 6),
    "sum-frontmix-l": ("output", 4, 0), "sum-frontmix-r": ("output", 4, 1), "buf-ic22-l": ("output", 5, 0), "buf-ic22-r": ("output", 5, 1),
    "main-level": ("output", 6, 0), "muting": ("output", 7, 0),
    "pa-main-l": ("output", 9, 0), "pa-main-r": ("output", 9, 1), "pa-center": ("output", 9, 2), "pa-front-l": ("output", 9, 6), "pa-front-r": ("output", 9, 7),
    "pa-rear-l": ("output", 9, 8), "pa-rear-r": ("output", 9, 9), "speaker-relay": ("output", 10, 0), "center-speaker-sw": ("output", 11, 2),
}
SPAN = {"sw-front-mix": 2}
for n in NODES:
    if n["id"] in LAY:
        r, c, w = LAY[n["id"]]
        n["layout"]["region"], n["layout"]["col"], n["layout"]["row"] = r, c, w
    if n["id"] in SPAN:
        n["layout"]["rowSpan"] = SPAN[n["id"]]
# normalise rows per region so that the smallest row is 0
mins = collections.defaultdict(int)
for n in NODES:
    mins[n["layout"]["region"]] = min(mins[n["layout"]["region"]], n["layout"]["row"])
for n in NODES:
    n["layout"]["row"] -= mins[n["layout"]["region"]]
for r in G.get("REGIONS", []):
    ns = [n for n in NODES if n["layout"]["region"] == r["id"]]
    r["cols"] = max(n["layout"]["col"] for n in ns) + 1
    r["rows"] = max(n["layout"]["row"] + n["layout"].get("rowSpan", 1) for n in ns)
occ = {}
for n in NODES:
    L = n["layout"]
    for r in range(L["row"], L["row"] + L.get("rowSpan", 1)):
        k = (L["region"], L["col"], r)
        if k in occ:
            print("LAYOUT COLLISION", k, occ[k], n["id"])
        occ[k] = n["id"]

# ---------------------------------------------------------------- consistency checks
for n in NODES:
    x, y, w, h = n["bbox"]
    assert 0 <= x and 0 <= y and x + w <= 4963 and y + h <= 3509 and w > 0 and h > 0, n["id"]
    assert n["kind"] in ("input", "selector", "adc", "dir", "demod", "decoder", "dsp", "memory", "dac", "filter", "volume", "tone", "buffer", "amp", "power-amp",
                         "relay", "output", "mcu", "video-switch", "video-amp", "osd", "supply", "other"), (n["id"], n["kind"])
    assert n["domain"] in ("digital-audio", "analog-audio", "video", "control", "power"), n["id"]
for t in TERMS:
    assert 0 <= t["at"][0] <= 4963 and 0 <= t["at"][1] <= 3509
deg = collections.Counter()
for e in EDGES:
    deg[e["from"]] += 1; deg[e["to"]] += 1
for i in sorted(IDS):
    if deg[i] == 0:
        print("UNCONNECTED", i)

LANES = G.get("LANES", [])
laneids = {l["id"] for l in LANES}
for n in NODES:
    if LANES and n["lane"] not in laneids:
        print("UNKNOWN LANE", n["id"], n["lane"])

out = collections.OrderedDict()
out["_doc"] = G.get("DOC", "T07 block diagram (work in progress)")
out["_task"] = "T07"
out["_pages"] = [40, 41]
out["sheets"] = SHEETS
if "LEGEND" in G: out["legend"] = G["LEGEND"]
out["lanes"] = LANES
if "REGIONS" in G: out["layoutRegions"] = G["REGIONS"]
out["nodes"] = NODES
out["edges"] = EDGES
out["ioTerminals"] = TERMS
out["sheetLinks"] = SHEETLINKS
out["controlStubs"] = CONTROL_STUBS
out["controlLinks"] = CONTROL_LINKS
out["supplyLinks"] = G.get("SUPPLY_LINKS", [])
out["paths"] = G.get("PATHS", [])
out["notes"] = G.get("NOTES", [])
if "CROSSCHECKS" in G: out["crossChecks"] = G["CROSSCHECKS"]
if "DUPLICATES" in G: out["duplicateDesignators"] = G["DUPLICATES"]
if "DOUBTS" in G: out["doubts"] = G["DOUBTS"]

dst = ROOT + "/data/manual/block-diagram.json"
os.makedirs(os.path.dirname(dst), exist_ok=True)
json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
json.load(open(dst, encoding="utf-8"))
print("wrote", dst)
print("nodes", len(NODES), "edges", len(EDGES), "terminals", len(TERMS), "controlStubs", len(CONTROL_STUBS), "controlLinks", len(CONTROL_LINKS),
      "paths", len(out["paths"]), "notes", len(out["notes"]), "uncertain edges", sum(1 for e in EDGES if not e["certain"]))

# overlay boxes for checking
for p in (40, 41):
    boxes = [{"label": n["id"], "bbox": n["bbox"]} for n in NODES if n["pdfPage"] == p]
    boxes += [{"label": t["id"], "at": t["at"]} for t in TERMS if t["pdfPage"] == p]
    boxes += [{"label": "stub:" + s["node"], "at": s["at"]} for s in CONTROL_STUBS if s["pdfPage"] == p]
    for l in SHEETLINKS:
        k = "from" if p == 40 else "to"
        boxes.append({"label": "link:" + l["label"], "at": l[k]["at"]})
    for nt in out["notes"]:
        if nt.get("pdfPage") == p and "bbox" in nt:
            boxes.append({"label": "note", "bbox": nt["bbox"]})
    json.dump(boxes, open(TMP + "T07-boxes-%d.json" % p, "w"), ensure_ascii=False)
