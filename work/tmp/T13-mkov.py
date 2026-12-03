import json,sys
p=sys.argv[1]
d=json.load(open('data/manual/schematic-p%s.json'%p))
reg=[{"label":r["id"],"bbox":r["bbox"]} for r in d["regions"]]
pts=[]
for r in d["regions"]:
    for k in r.get("keyComponents",[]):
        if k.get("at"): pts.append({"label":k["ref"],"at":k["at"],"color":"#e6194b"})
    for v in r.get("voltages",[]):
        if v.get("at"): pts.append({"label":v["value"],"at":v["at"],"color":"#4363d8"})
    for a in r.get("adjustments",[]):
        if a.get("at"): pts.append({"label":a["ref"],"at":a["at"],"color":"#911eb4"})
for key in ("ics","connectors","insets","tables","notes","jacks","trimmers"):
    for i in d.get(key,[]):
        if i.get("bbox"): reg.append({"label":(i.get("ref") or i.get("title") or i.get("id") or key)[:28],"bbox":i["bbox"],"color":"#008080"})
        elif i.get("at"): pts.append({"label":i.get("ref"),"at":i["at"],"color":"#008080"})
for key in ("transistors","switches","diodes","passives","relays","fuses","crystals","jacks","trimmers"):
    for i in d.get(key,[]):
        if i.get("at"): pts.append({"label":i["ref"],"at":i["at"],"color":"#3cb44b"})
if d.get("display"): reg.append({"label":"V901","bbox":d["display"]["bbox"],"color":"#008080"})
for b in d["sheet"].get("boardOutlines",[]): reg.append({"label":b["board"],"bbox":b["bbox"],"color":"#9a6324"})
json.dump(reg,open('work/tmp/T13-ov%s-reg.json'%p,'w')); json.dump(pts,open('work/tmp/T13-ov%s-pts.json'%p,'w'))
print(len(reg),len(pts))
