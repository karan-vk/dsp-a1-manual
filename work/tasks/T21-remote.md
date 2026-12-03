# T21 — remote control transmitter

Pages: pdfPage 85 (schematic), 86 (key arrangement + list of fixed codes), 87 (learning and macro keys +
list of action when each key is pushed), 88 (lighting point, control transmission, all-key lighting, macro
transmission), 89 (exploded view + parts table).

Output: `data/manual/remote.json`
```jsonc
{
  "_doc": "...", "_task": "T21", "_pages": [85, 86, 87, 88, 89],
  "model": {"partNo": "…", "name": "REMOTE CONTROL TRANSMITTER", "type": "… (e.g. RAV160 if printed)", "src": {...}},
  "schematic": {
    "pdfPage": 85, "size": [w, h],
    "summary": {"beginner": "how a learning remote works: key matrix, microcontroller, IR LED, IR receiver for learning, EEPROM/RAM, backlight", "technician": "…"},
    "ics": [{"ref": "IC1", "type": "…", "function": "…", "bbox": [...]}],
    "regions": [{"id": "key-matrix", "name": "…", "bbox": [...], "beginner": "…", "technician": "…", "keyComponents": [{"ref": "…", "type": "…", "role": "…", "at": [x, y]}]}],
    "components": [{"ref": "Q1", "type": "…", "value": "…", "at": [x, y]}],        // this sheet is small: list every component you can read
    "notes": ["verbatim"], "failureModes": [{"symptom": "…", "suspects": ["…"], "why": "…", "check": "…", "kind": "derived", "confidence": "…"}]
  },
  "keyArrangement": {"pdfPage": 86, "bbox": [...], "description": "views shown (front, cover open, side…), switch SW1/SW2/SW3 positions, 'ZXX : LED point' note",
                     "keys": [{"no": 1, "name": "TAPE", "at": [x, y]}]},             // key numbers ↔ names ↔ position on the drawing
  "fixedCodes": {"columns": ["Key No.", "SW 1 …as printed"], "rows": [{"key": 1, "name": "TAPE", "codes": {"…": "7A-18"}}], "notes": ["…"], "src": {...}},
  "learningMacro": {"rows": [{"key": 1, "name": "…", "learn": "○|●|×|—", "macro": "○|×"}], "legend": ["verbatim LEARN / MACRO legend"], "src": {...}},
  "keyActions": {"columns": ["as printed"], "rows": [{"key": 1, "name": "…", "cells": {"…": "A"}}],
                 "legend": [{"code": "A", "meaning": "Transmit the fixed code (non-learning key)"}], "src": {...}},
  "lightingPoint": {"columns": [...], "rows": [...], "legend": ["…"], "src": {...}},
  "controlTransmission": {"text": "verbatim", "table": {"columns": [...], "rows": [...]}, "src": {...}},
  "allKeyLighting": {"text": "verbatim", "table": {...}, "src": {...}},
  "macroTransmission": {"text": "verbatim", "table": {...}, "src": {...}},
  "explodedView": {"pdfPage": 89, "bbox": [...], "balloons": [{"ref": "1", "at": [x, y]}]},
  "parts": [{"ref": "1", "partNo": "…", "desc": "…", "remarks": "…", "markets": "…", "new": false, "src": [89, x, y, w, h]}]
}
```
The code tables are small print with many near-identical cells: view at scale 1.5–2.0, use the OCR as a
draft, and proofread cell by cell. Where a cell truly cannot be read, give your best reading with
`"uncertain": true`. Keep the manual's column structure (the tables are keyed by slide-switch positions /
cover open-closed); describe that structure in `_doc`.

Finish with `data/notes/T21.md`: explain in plain language how the remote's modes work (switch positions,
learning, macros, backlight) and how to troubleshoot a dead/weak remote (derived/general, labelled).
