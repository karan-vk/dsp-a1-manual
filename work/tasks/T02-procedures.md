# T02 — DSP parameter table, internal view, disassembly, adjustments

Pages: pdfPage 6 (printed sideways — use `--rot 90` or `--rot 270` in view.py so it reads upright), 8, 9, 10.

Outputs:

## `data/manual/dsp-programs.json`  (pdfPage 6)
The PARAMETER TABLE lists every DSP sound-field program / sub-program and, per parameter column, its preset
value (and the SUPERIMPOSING / on-screen related table at the bottom, and the legend). It is dense:
view it rotated upright in ~1400×1000 crops at scale 1.0 and proofread every cell.
```jsonc
{ "columns": [{"key": "INIT.DLY", "label": "as printed", "unit": "ms", "meaning": "plain-language meaning (derived)"}],
  "programs": [{"no": 1, "group": "CONCERT HALL 1", "name": "Europe Hall A", "values": {"INIT.DLY": "45ms", "…": "…"},
                "blank": ["columns printed empty for this program"], "src": {"pdfPage": 6, "bbox": [...]}}],
  "otherTables": [{"title": "as printed", "columns": [...], "rows": [[...]], "explains": "…", "src": {...}}],
  "legend": ["verbatim legend lines / footnotes"] }
```
Record exactly what is printed; where a cell is blank, omit the key. If the table's row/column sense is the
other way round from this sketch, restructure accordingly and say so in `_doc`.

## `data/manual/internal-view.json`  (pdfPage 8 top)
The INTERNAL VIEW photo/drawing with numbered callouts → `{"figure": {"pdfPage": 8, "bbox": [...]},
"callouts": [{"n": 1, "label": "P.C.B. VIDEO (6)", "at": [x, y], "beginner": "what this board/part is"}]}`.
Give each callout the position of its marker on the drawing, and describe where it sits in the chassis in
words (front/rear, left/right as viewed from the front of the unit — state your viewing assumption).

## `data/manual/disassembly.json`  (pdfPage 8–9)
```jsonc
{ "intro": "verbatim, e.g. (Remove parts in the order as numbered.)",
  "procedures": [{
    "n": 1, "title": "Removal of Top Cover",
    "steps": [{"id": "a", "text": "verbatim", "screws": [{"mark": "①", "count": 6}], "figure": "Fig. 1"}],
    "beginner": "practical plain-language version: what to unplug first, what to watch for (derived/general, labelled)",
    "prerequisites": [/* earlier procedure numbers that must be done first */],
    "src": {...} }],
  "figures": [{"id": "Fig. 1", "pdfPage": 8, "bbox": [...], "caption": "…", "labels": [{"text": "Top Cover", "at": [x, y]}],
               "models": "Black model / Titanium (R, G only) & Gold (R, T only) …"}],
  "notes": [{"text": "verbatim Note box (e.g. about the ground wire when the rear panel is removed)", "src": {...}}] }
```

## `data/manual/adjustments.json`  (pdfPage 10)
```jsonc
{ "idlingCurrent": {
    "precondition": "verbatim",
    "rows": [{"item": "MAIN L", "testPoint": "Between terminals of R333, or R394, at both ends", "testRefs": ["R333", "R394"],
              "adjust": "VR304", "adjustBoard": "MAIN P.C.B.", "rating": "2.5mV~6mV", "ratingMin_mV": 2.5, "ratingMax_mV": 6, "src": {...}}],
    "beginner": "what idling (bias) current is, why it is measured as millivolts across a resistor, what happens if it is too high/low, and how to do the adjustment safely (derived/general, labelled)",
    "technician": "…" },
  "testPointFigure": {"pdfPage": 10, "bbox": [...], "description": "what the drawing shows",
    "labels": [{"text": "VR304", "at": [x, y]}],          // every ref / label printed on the test-point drawing, with position
    "inset": {"bbox": [...], "description": "the 'A or B' resistor terminal inset: which resistors it applies to and what A/B mean"} } }
```
The test-point drawing is the key to doing the adjustment: read every label on it at scale 1.0–2.0.

Finish with `data/notes/T02.md` per the guide.
