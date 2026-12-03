# T04 — display data (FL tube) and the semiconductor pin-connection chart

Pages: pdfPage 23 (lower part, "DISPLAY DATA" onward), 24, and the right half of pdfPage 53 ("PIN CONNECTION
DIAGRAM" — outline drawings of ICs, transistors and diodes).

## `data/manual/display.json`
The fluorescent display V901 (the part number / type is printed in the heading — capture exactly).
```jsonc
{
  "_doc": "...", "_task": "T04", "_pages": [23, 24],
  "tube": {"ref": "V901", "type": "…", "heading": "as printed", "src": {...}},
  "patternArea": {"bbox": [...], "description": "…"},
  "gridAssignment": {"bbox": [...], "grids": [{"grid": "1G", "covers": "which characters / icons this grid lights"}],
                     "icons": ["every legend/indicator text printed in the display artwork, e.g. DOLBY DIGITAL, DTS, PRO LOGIC, SLEEP …"]},
  "segmentDesignation": {"bbox": [...], "description": "5×7 dot matrix naming scheme, as drawn", "groups": ["1GA–16GA", "1GB–16GB"]},
  "pinConnection": [{"pin": 1, "connection": "F1"}],                // the full PIN CONNECTION table, every pin
  "pinNotes": ["F1, F2 : Filament", "NP : No Pin", "…verbatim"],
  "anodeConnection": [{"table": "1GA–16GA …", "rows": [{"anode": "P1A", "cells": {"1GA-15GA": "1-1A", "16GA": "—", "…": "…"}}]}],  // every table, every cell
  "beginner": "how a vacuum fluorescent display works (filament, grids, anodes), what 'dim display' or 'missing segments' points to, and how the driver ICs scan it (derived/general, labelled)",
  "technician": "multiplex scheme: N grids × M anodes, filament drive, which ICs drive it (cross-check the DSP (3) schematic on pdfPage 58 if useful)"
}
```
The anode tables are small print: view at scale 1.5–2.0 and proofread each cell. If a table is too degraded
to read fully, transcribe what is certain and mark the rest `uncertain`.

## `data/manual/semiconductors.json`  (pdfPage 53, right half)
Each cell of the chart shows a package outline with pin identification and the list of type numbers that
use that package.
```jsonc
{ "_pages": [53],
  "groups": [{"category": "ICs | Transistors | Diodes", "cells": [{
      "types": ["µPC4570G2", "NJM2068MD", "…every type number printed in the cell, exactly"],
      "bbox": [...],
      "package": "your identification, e.g. 8-pin SOP / TO-3P / mini-mold SOT-23 / DO-35 (derived)",
      "pinout": "as drawn: e.g. 'B C E left to right, viewed from the marked face' or pin-1 position and count",
      "pins": [{"n": 1, "label": "E"}],
      "note": "anything else printed (e.g. marking codes, colour bands)"
  }]}] }
```
This chart is what tells a repairer which leg is base/collector/emitter on each transistor used in the unit —
get every type number and every lead order exactly right; if a lead order is not clearly legible, say so.

Finish with `data/notes/T04.md` per the guide.
