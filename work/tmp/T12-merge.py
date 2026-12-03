#!/usr/bin/env python3
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H))
ld = lambda n: json.load(open(os.path.join(H, n)))
A = ld('T12-part-a.json'); B = ld('T12-part-b.json'); C = ld('T12-part-c.json')
Dp = ld('T12-part-d.json') if os.path.exists(os.path.join(H, 'T12-part-d.json')) else {"regions": [], "signalPaths": [], "crossSheet": []}
for j in B.get("jumpers", []): j["region"] = "cpu-protection-digital-inputs"
out = {}
for k in ("_doc", "_task", "_pages", "sheet", "summary"): out[k] = A[k]
out["regions"] = C + Dp["regions"]
out["cpuLinesNote"] = B["cpuLinesNote"]; out["cpuLines"] = B["cpuLines"]
out["serialControlBus"] = B["serialControlBus"]
out["ics"] = B["ics"]; out["icPinoutFigures"] = B["icPinoutFigures"]
out["transistors"] = B["transistors"]; out["diodes"] = B["diodes"]
out["connectors"] = A["connectors"]
out["jacks"] = B["jacks"]; out["relays"] = B["relays"]; out["fuses"] = B["fuses"]; out["switches"] = B["switches"]; out["absentNote"] = B["absentNote"]
out["trimmers"] = B["trimmers"]; out["crystals"] = B["crystals"]; out["jumpers"] = B["jumpers"]
out["busLabels"] = B["busLabels"]; out["pathLabels"] = B["pathLabels"]
out["waveforms"] = A["waveforms"]; out["tables"] = A["tables"]; out["notes"] = A["notes"]; out["symbols"] = A["symbols"]
out["signalPaths"] = Dp["signalPaths"]; out["crossSheet"] = Dp["crossSheet"]

out["_doc"] += (
    " serialControlBus[] maps the CPU control outputs to their series resistors and receiving pins. "
    " capacitors[] includes the repair-critical C21, with its parts-list source. protectionInputs[] joins "
    "the four alarm traces to DIAG history and readings. partsListCoverage records the scope of the checklist. "
    "Connector pin indices follow drawing order, with the filled-circle position recorded separately."
)
for connector in out["connectors"]:
    ref = connector["ref"]
    connector["pinNumbering"] = "Drawing order, starting at the top or left as shown."
    mark = connector.pop("pin1", None)
    if ref == "CB13":
        mark = "top (TH1 end)"
    if mark:
        connector["filledCircleAt"] = mark
    if ref in {"CB1", "CB2", "CB3", "CB4", "CB5", "CB6", "CB7", "CB8", "CB9", "CB10"}:
        connector["pinNote"] = (
            "Indices follow the listed contacts in drawing order. Use the signal label to match the other end "
            "of a ribbon, which may show different numbering. The filled circle is recorded separately."
        )
    if ref == "CB4":
        connector["pinNote"] += " Cable #4 numbers the CEL1 end 1 on the FUNCTION side and 13 on the DSP side. The FUNCTION connector symbol's filled circle is at FAN."
    for pin in connector.get("pins", []):
        if isinstance(pin.get("pin"), int):
            pin["drawingPosition"] = pin["pin"]
    # astra-B-004: for CB3, CB5 and CB6 the numbered cable-end drawing next to the FUNCTION connector numbers the
    # contacts from the other end, so drawing order is NOT the connector pin number. "pin" is now the connector pin
    # (FUNCTION-end cable numeral); "drawingPosition" keeps the top/left-first index.
    CABLE_END = {
        "CB3": ("#3", "The #3 cable-end numerals beside CB3 put 1 at +10 (the filled-circle contact) and 10 at +5V, so PRV2 is connector pin 4 (seventh from the top)."),
        "CB5": ("#5", "The #5 cable-end numerals beside CB5 put 1 at the right-hand E contact (also the filled circle) and 19 at CET: +15 = 15, -15 = 16, CET = 19."),
        "CB6": ("#6", "The #6 cable-end numerals beside CB6 put 1 at -5V (the filled-circle contact) and 12 at CLK. The DSP (1) sheet (pdfPage 56) also numbers its own CB8 with -5V = 1 and CLK = 12, so the two sheets' drawings of the far end of cable #6 disagree with each other; match the two ends by signal name (and board artwork) before quoting a probe pin on the other board."),
    }
    if ref in CABLE_END:
        n = len(connector["pins"])
        for pin in connector["pins"]:
            pin["pin"] = n + 1 - pin["drawingPosition"]
        connector["pinNumbering"] = ("pin = connector pin number from the numbered " + CABLE_END[ref][0] +
                                     " cable-end drawing on the FUNCTION side; drawingPosition = index in drawing order (top or left first).")
        connector["pinNote"] = CABLE_END[ref][1] + " Use the signal label to match the other end of the ribbon."
    else:
        connector["pinNumbering"] = ("pin = index in drawing order, starting at the top or left as shown (drawingPosition is the same). "
                                     "For CB1 and CB4 this matches the FUNCTION-end cable numerals.") if ref in {"CB1", "CB4"} else connector["pinNumbering"]

manual = os.path.join(ROOT, "data", "manual")
bom = [row for suffix in "abcd"
       for row in json.load(open(os.path.join(manual, f"parts-{suffix}.json")))["rows"]
       if row["board"] == "FUNCTION"]
backup = next(row for row in bom if row["ref"] == "C21")
switch = next(row for row in bom if row["ref"] == "IC5")
ic5 = next(ic for ic in out["ics"] if ic["ref"] == "IC5")
assert ic5["type"] == switch["model"]
ic5["partNo"] = switch["partNo"]
ic5["partsListSrc"] = {"pdfPage": switch["src"][0], "manualPage": switch["manualPage"], "bbox": switch["src"][1:]}
ic5["related"] = [{"pdfPage": 45, "what": "FUNCTION foil-side layout"},
                  {"pdfPage": 58, "what": "Display IC901 shares CEL2"}]
out["capacitors"] = [{
    "ref": "C21", "type": "C.EL", "valuePrinted": "47000/5.5", "value": "47000 µF", "voltageRating": "5.5 V",
    "partNo": backup["partNo"], "at": [1316, 4568], "bbox": [1297, 4514, 67, 98],
    "region": "standby-5v-regulator-and-backup", "role": "Holds up the IC1 +5BU memory supply when mains is removed.",
    "positiveNet": "+5BU at D9 cathode and IC1 VCC pins 8 and 47",
    "negativeNet": "R31 (220 Ω) to ground", "kind": "derived", "confidence": "high",
    "basis": "Polarity and wire trace on the FUNCTION schematic; value and rating agree with the parts list.",
    "src": {"pdfPage": 57, "bbox": [1297, 4514, 67, 98]},
    "partsListSrc": {"pdfPage": backup["src"][0], "manualPage": backup["manualPage"], "bbox": backup["src"][1:]},
}]
out["protectionInputs"] = [
    {"name": name, "cpuPin": pin, "printedVoltage": voltage, "voltageUnit": "V",
     "sources": sources, "conditioning": conditioning, "diagHistory": history,
     "diag": diag, "at": point, "kind": "derived", "confidence": "high",
     "basis": "FUNCTION schematic wire trace, main CPU IC DATA and DIAG descriptions",
     "src": {"pdfPage": 57, "bbox": [point[0] - 75, point[1] - 20, 135, 40]},
     "related": [{"pdfPage": 26, "what": "Main CPU pin table"},
                 {"pdfPage": 11, "what": "Protection history and timing"},
                 {"pdfPage": 21, "what": "AD DATA CHK (for the analog inputs)"}]}
    for name, pin, voltage, sources, conditioning, history, diag, point in [
        ("PRV", 30, "0.5", ["CB4 PRV1 (position 8), via DSP (3) from MAIN (3)",
                            "CB3 PRV2 (connector pin 4 by the #3 cable-end numbering; drawing position 7) from TONE CON (4)"],
         "PRV1 and PRV2 join on FUNCTION. C6 and D3 shunt the combined line to ground.", "PS PRT",
         "Normal 3–20% (0.15–1.0 V on the 5 V scale).", [1080, 3747]),
        ("PRD", 31, "0.4", ["CB1 PRD (position 20) from MAIN power-amplifier DC detector"],
         "R10 100 kΩ pulls the signal up to +5M.", "DC PRT",
         "Normal 1–13% (0.05–0.65 V on the 5 V scale).", [1080, 3770]),
        ("THM", 34, "1.3", ["CB13 TH4 (position 2), heat-sink sensor lead #61; TH1 is supplied by CB3 +5V"],
         "R1 is series. C11 and C3 shunt to ground on either side. R14 feeds the D4/R2 clamp on the IC1 side.", "TMP PRT",
         "Normal 6–40% (0.3–2.0 V). The reading falls with heat. Below 5% shuts down. Above 40% points to the sensing circuit.", [1080, 3840]),
        ("PRI", 65, "0", ["CB1 PRI (position 16) from MAIN excess-current detector"],
         "R49 100 kΩ pulls the signal down; D11 clamps to ground.", "I PROTECTION",
         "Digital input. The sheet marks 0 V. There is no PRI percentage in menu 9.", [1678, 3885]),
    ]
]
out["protectionInputs"][2].update(uncertain=True, note="The small printed THM voltage reads about 1.3 V and could be 1.5 V. Use the DIAG range.")

coverage = {}
for prefix, key in [("IC", "ics"), ("Q", "transistors"), ("D", "diodes"), ("CB", "connectors"), ("VR", "trimmers"), ("XL", "crystals")]:
    expected = {row["ref"] for row in bom if re.fullmatch(prefix + r"\d+", row.get("ref") or "")}
    actual = {item["ref"] for item in out[key]}
    assert expected == actual, (prefix, expected - actual, actual - expected)
    coverage[key] = len(actual)
out["partsListCoverage"] = {
    "board": "FUNCTION", "rows": len(bom), "matchedByCategory": coverage,
    "indexedCapacitors": 1,
    "rowsOutsideInventory": {"capacitors": 176, "resistors": 9, "assemblies": 2, "unreferencedHardware": 2},
    "note": "C21 and the passives used to explain circuits are included. The per-passive inventory is a later task. J3/J4 are market jumpers printed on the schematic.",
    "kind": "derived", "basis": "FUNCTION rows in the electrical parts list matched by reference and connector contact count",
    "confidence": "high", "src": {"pdfPage": 63}, "related": [{"pdfPage": 64}, {"pdfPage": 65}],
}
for connector in out["connectors"]:
    row = next(row for row in bom if row["ref"] == connector["ref"])
    assert len(connector["pins"]) == connector["pinCount"] == row["pins"], connector["ref"]

p = os.path.join(ROOT, 'data', 'manual', 'schematic-p57.json'); os.makedirs(os.path.dirname(p), exist_ok=True)
json.dump(out, open(p, 'w'), ensure_ascii=False, indent=2)
ids = [r["id"] for r in out["regions"]]; assert len(ids) == len(set(ids)), "duplicate region ids"
used = set(x.get("region") for k in ("ics", "transistors", "diodes", "trimmers", "crystals", "jumpers") for x in out[k])
print('wrote', p, os.path.getsize(p), 'bytes | regions', len(ids), '| ics', len(out["ics"]), '| connectors', len(out["connectors"]))
print('region refs not defined:', sorted(u for u in used if u not in ids))
# overlay files
ov = [{"label": r["id"], "bbox": r["bbox"]} for r in out["regions"]]
json.dump(ov, open(os.path.join(H, 'T12-ov-regions.json'), 'w'))
pts = []
for i in out["ics"]:
    pts.append({"label": i["ref"], "bbox": i["bbox"]})
    for s in i.get("sections", []): pts.append({"label": i["ref"] + ("." + str(s["pins"]["out"]) if isinstance(s.get("pins"), dict) else ""), "at": s["at"]})
    for pin in i.get("pins", []):
        if "at" in pin:
            pts.append({"label": str(pin["pin"]), "at": pin["at"]})
for t in out["transistors"] + out["diodes"] + out["jumpers"]: pts.append({"label": t["ref"], "at": t["at"]})
for c in out["connectors"]:
    pts.append({"label": c["ref"], "bbox": c["bbox"]})
    for q in c["pins"]: pts.append({"label": q["signal"], "at": q["at"]})
for t in out["trimmers"]:
    pts.append({"label": t["ref"], "bbox": t["bbox"]})
    for s in t["sections"]: pts.append({"label": "VR-" + s["channel"], "at": s["at"]})
    for s in t["extras"]: pts.append({"label": s["what"], "at": s["at"]})
for x in out["crystals"]: pts.append({"label": x["ref"], "bbox": x["bbox"]})
for x in out["capacitors"]:
    pts.extend([{"label": x["ref"], "bbox": x["bbox"]}, {"label": x["ref"], "at": x["at"]}])
for line in out["serialControlBus"]:
    pts.append({"label": line["resistor"] + " " + line["name"], "at": line["at"]})
for signal in out["protectionInputs"]:
    pts.append({"label": signal["name"], "at": signal["at"]})
json.dump(pts, open(os.path.join(H, 'T12-ov-parts.json'), 'w'))
cp = [{"label": str(l["pin"]) + " " + l["name"], "at": l["at"]} for l in out["cpuLines"]]
json.dump(cp, open(os.path.join(H, 'T12-ov-cpu.json'), 'w'))
kc = []
for r in out["regions"]:
    for k in r.get("keyComponents", []): kc.append({"label": k["ref"], "at": k["at"]})
    for v in r.get("voltages", []): kc.append({"label": v["value"], "at": v["at"], "color": "#008080"})
json.dump(kc, open(os.path.join(H, 'T12-ov-kc.json'), 'w'))
misc = [{"label": "T:" + t["title"][:18], "bbox": t["bbox"]} for t in out["tables"]] + [{"label": "N" + str(i), "bbox": n["bbox"]} for i, n in enumerate(out["notes"])]
misc += [{"label": w["id"], "bbox": w["figureBbox"]} for w in out["waveforms"]] + [{"label": w["id"] + " title", "bbox": w["titleBbox"]} for w in out["waveforms"]]
for w in out["waveforms"]:
    for field in ("at", "at2", "markerAt"):
        if field in w:
            misc.append({"label": w["id"] + " " + field, "at": w[field]})
misc += [{"label": f["title"][:14], "bbox": f["bbox"]} for f in out["icPinoutFigures"]] + [{"label": "path:" + p_["text"], "bbox": p_["bbox"]} for p_ in out["pathLabels"]]
misc += [{"label": b["name"], "at": b["at"]} for b in out["busLabels"]] + [{"label": "title", "bbox": out["sheet"]["titleBbox"]}]
json.dump(misc, open(os.path.join(H, 'T12-ov-misc.json'), 'w'))
