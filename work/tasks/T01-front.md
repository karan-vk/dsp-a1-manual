# T01 — front matter: cover, safety, rear panels, specifications, SET MENU, dimensions

Pages: pdfPage 2, 3, 4, 5, 7. (pdfPage 6, the sideways parameter table, belongs to T02.)

Outputs:

## `data/manual/overview.json`
```jsonc
{
  "_doc": "...", "_task": "T01", "_pages": [2, 3, 4],
  "product": {"model": "DSP-A1", "type": "DSP/AV AMPLIFIER", "maker": "…", "manualCode": "… (the code/number printed on the cover, e.g. 100611)",
              "printed": "… (print date/place as printed)", "src": {...}},
  "contents": [{"title": "TO SERVICE PERSONNEL", "manualPages": "1", "pdfPages": [3]}],        // the full contents list, mapped to pdf pages
  "importantNotice": [{"heading": "WARNING", "text": "verbatim", "plain": "what this means in plain words", "src": {...}}],
  "toServicePersonnel": [{"n": 1, "title": "Critical Components Information", "text": "verbatim", "plain": "…", "src": {...}}],
  "leakageTest": {"appliesTo": "…", "steps": ["…"], "limits": [{"what": "leakage current", "value": "…"}],
                  "figure": {"bbox": [...], "description": "what the diagram shows: equipment, wiring"},
                  "beginner": "why this test exists and what it protects against", "src": {...}},
  "chemicalNotice": {"text": "verbatim", "plain": "…", "src": {...}},
  "markets": [{"code": "U", "name": "U.S.A. model", "src": {...}}],     // the model-code legend (find it on the spec page too)
  "finishes": ["Black", "Titanium", "Gold", "…as the manual states, with which markets get which"]
}
```

## `data/manual/rear-panels.json`
One entry per rear-panel drawing (R,T / U / C / A / B / G …): `{"models": ["R","T"], "bbox": [...], "pdfPage": 3,
"differences": "what is different on this variant vs the others (voltage selector, AC outlets, impedance
selector, power cord…)", "features": [{"label": "IMPEDANCE SELECTOR", "at": [x, y], "what": "…"}]}`.
Zoom in properly (scale 1.0) and list every labelled jack group / terminal / switch / outlet you can read on
the largest drawing (inputs, outputs, speaker terminals, AC outlets, selectors), each with `at` and a
one-line `beginner` explanation. Include the IMPEDANCE SELECTOR warning verbatim with its figure bbox.

## `data/manual/specs.json`
```jsonc
{ "groups": [{ "title": "Minimum RMS Output Power Per Channel",
    "items": [{"label": "Main (20Hz–20kHz, 0.015% THD, 8Ω)", "value": "110W + 110W", "models": null, "src": {...}}],
    "beginner": "what this spec means and why a repairer cares", "src": {...} }],
  "footnotes": ["* Specifications subject to change without notice", "…"],
  "legal": ["licensing / trademark paragraphs, verbatim"] }
```
Every line of the specification page, in order, with model restrictions (e.g. "(U, C, R, T models only)")
captured in `models`. Power supply and power consumption per market are important — get them exactly.

## `data/manual/set-menu.json`
The SET MENU table (No., item, preset value, setting ranges — all rows incl. sub-items like 1A–1F) and the
dimension drawings (black vs titanium/gold models: every dimension in mm and inches, weight).
```jsonc
{ "setMenu": [{"no": "1A", "group": "1. SPEAKER SET", "item": "CENTER SPEAKER", "preset": "LARGE", "range": "LARGE/SMALL/NONE",
               "beginner": "what this setting does", "src": {...}}],
  "dimensions": [{"models": "Black model", "bbox": [...], "values": [{"what": "width", "mm": 435, "inch": "17-1/8"}]}] }
```

Finish with `data/notes/T01.md` per the guide.
