# Schematic sheet task — shared schema

You own one or two schematic sheets. For each sheet write `data/manual/schematic-pNN.json` (NN = pdfPage).
A separate later pass will locate *every* small component (each R/C/D), so do not spend your effort listing
all passives. Your job is **understanding**: carve the sheet into functional blocks, explain each one at two
reading levels, record every IC / transistor / connector / trimmer / relay / fuse / jack with its position,
capture printed voltages, waveforms, notes and tables, and say how each block fails.

Method: view the whole sheet once small with `--grid 500` to map it; then sweep it region by region
(about 2000×1400 page-px per view at `--max 1500`, zooming to scale 1.0 wherever text is small). Write each
block to your output file as you finish it — do not hold the whole sheet in your head. Verify every bbox with
`overlay.py` before finishing (regions should tile the drawn circuitry; dashed boxes printed on the sheet
with a caption like "PHONO EQ AMP" are the manual's own block boundaries — use them where they exist).

```jsonc
{
  "_doc": "...", "_task": "T15", "_pages": [61],
  "sheet": {
    "pdfPage": 61, "manualPage": "72-73", "title": "SCHEMATIC DIAGRAM (MAIN)",   // as printed
    "size": [8609, 6063],
    "boards": ["MAIN (1)", "MAIN (2)"],          // which P.C.B.s this sheet draws (as labelled on the sheet)
    "designatorSeries": "300-599",               // observed ref-number ranges per board, if a pattern exists
    "gridRefs": {"cols": "A-N", "rows": "1-10", "colEdges": [x...], "rowEdges": [y...]}  // printed margin grid, if present
  },
  "summary": {"beginner": "...", "technician": "..."},
  "regions": [{
    "id": "main-center-power-amp",               // kebab-case, unique in file
    "name": "Center channel power amplifier",
    "printedLabel": "…",                         // caption printed on the sheet, if any
    "bbox": [x, y, w, h],
    "board": "MAIN (1)",
    "category": "power-amp | preamp | input-select | tone | volume | dac | adc | dsp | decoder | mcu | memory | clock | digital-io | video | osd | display | power-supply | regulator | protection | muting | relay | fan | standby | headphone | connector-field | other",
    "channel": "CENTER",                          // when the block belongs to one channel
    "beginner": "what this block is for, in plain words; how you'd notice it failing",
    "technician": "topology and operation: stage by stage, part refs, bias/feedback, DC conditions, levels",
    "keyComponents": [{"ref": "Q382C", "type": "2SC5200", "role": "NPN output transistor", "at": [x, y]}],
    "signalsIn":  [{"name": "…", "from": "region id or connector ref"}],
    "signalsOut": [{"name": "…", "to": "region id or connector ref"}],
    "supplies": ["+B", "-B", "+15", "…"],
    "voltages": [{"where": "Q381C collector", "value": "47.7", "unit": "V", "at": [x, y]}],   // DC values printed on the sheet
    "adjustments": [{"ref": "VR305", "purpose": "idling current (CENTER)", "at": [x, y]}],
    "failureModes": [{
      "symptom": "what the owner sees/hears", "suspects": ["Q382C", "R445"], "why": "mechanism",
      "check": "what to measure and what a good reading is", "kind": "derived", "confidence": "high|medium|low"
    }],
    "src": {"pdfPage": 61, "bbox": [x, y, w, h]}
  }],
  "ics": [{"ref": "IC301", "type": "µPC4570G2", "function": "…", "package": "…", "bbox": [x, y, w, h], "region": "region id",
           "pins": [{"pin": 1, "label": "as printed", "net": "what it connects to, if you traced it"}]}],  // pins: only what the sheet shows
  "transistors": [{"ref": "Q382C", "type": "C5200", "fullType": "2SC5200", "polarity": "NPN", "role": "…", "at": [x, y], "region": "…"}],
  "connectors": [{
    "ref": "CB301", "at": [x, y], "bbox": [x, y, w, h], "pinCount": 12,
    "label": "TO: FUNCTION CB7  (as printed)", "toBoard": "FUNCTION", "toRef": "CB7",
    "pins": [{"pin": 1, "signal": "…"}]            // every pin label printed on the sheet
  }],
  "jacks": [{"ref": "PJ301", "label": "SPEAKERS MAIN A L", "at": [x, y]}],
  "relays": [...], "fuses": [...], "trimmers": [...], "switches": [...], "crystals": [...],   // same {ref,type/value,purpose,at,region}
  "waveforms": [{"id": "Point ①", "where": "Pin 21 of IC1", "at": [x, y], "settings": {"V": "0.2V/div", "H": "…", "probe": "1:1", "coupling": "DC"},
                 "figureBbox": [x, y, w, h], "description": "what the trace looks like"}],
  "tables": [{"title": "…", "bbox": [x, y, w, h], "columns": [...], "rows": [[...]], "explains": "what the table is for"}],  // e.g. model-variant value tables
  "notes": [{"text": "verbatim note printed on the sheet (English)", "bbox": [x, y, w, h]}],
  "symbols": [{"symbol": "△", "meaning": "…"}],   // legend of marks used on the sheet
  "signalPaths": [{"id": "center-audio", "name": "Center channel, line level to speaker", "beginner": "…",
                   "steps": [{"region": "region id", "what": "…", "refs": ["IC…","Q…"]}]}],
  "crossSheet": [{"signal": "…", "leavesVia": "CB301", "goesTo": "FUNCTION sheet (pdfPage 57)"}]
}
```

Guidance on depth:
- Regions: a big sheet has 15–40. Seven near-identical power-amp channels are seven regions (each with its
  own bbox, refs and voltages) — describe the topology fully once and reference it from the others, but give
  every channel its own key component refs.
- Printed DC voltages are precious to a repairer: capture all of them you can read, attached to the pin/node.
- `failureModes` is where your understanding becomes useful. Think like a repair tech: what dies in this
  block in a 25-year-old amplifier, what does the owner notice, what do you measure. Label these `derived`.
- Record transistor type markings exactly as printed (the sheets abbreviate: "C5200" = 2SC5200, "A1943" =
  2SA1943); put the expansion in `fullType`.
- Japanese text on the sheets duplicates the English notes; transcribe the English.
