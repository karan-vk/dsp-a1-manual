# IC data task — shared schema

The IC DATA section gives, per IC: a package drawing with every pin labelled, sometimes an internal block
diagram, and a pin table (No. / name / I/O / function, and for the microcomputers the port name and the
pin's state at Power On / Power Off / Backup). OCR handles the tables well: parse, then proofread every row
against the image. The package drawing labels (often sideways) must agree with the table — use them to
cross-check pin names and report disagreements.

Output (file name in your prompt):

```jsonc
{
  "_doc": "...", "_task": "T05", "_pages": [25, 26, 27, 28, 29, 30, 31],
  "ics": [{
    "id": "function-ic1",                         // kebab: board + ref
    "ref": "IC1", "board": "FUNCTION",            // as printed: "IC1 : HD64F3337YF16 (P.C.B. FUNCTION)"
    "partNumber": "HD64F3337YF16", "title": "8 bit µ-COM (Main CPU)",
    "role": {"beginner": "what this chip does in the amplifier", "technician": "…"},
    "package": {"type": "QFP", "pinCount": 80, "pinsPerSide": [20, 20, 20, 20],
                "pin1": "which corner/side pin 1 sits at in the drawing", "numbering": "counter-clockwise",
                "sides": {"left": [1, 20], "bottom": [21, 40], "right": [41, 60], "top": [61, 80]},   // pin ranges per side as drawn
                "drawingBbox": [x, y, w, h], "pdfPage": 25},
    "pinColumns": ["No.", "Terminal", "Port", "Port Name", "Function", "Power On", "Power Off", "Backup"],   // as printed
    "pins": [{
      "pin": 1, "name": "RES", "activeLow": true,     // name as printed; overbar/slash = activeLow
      "port": "RES", "portName": "Reset",             // µ-COM tables only
      "io": "I",                                      // as printed (I, O, I/O, Is, Ip+, Ot, …)
      "function": "Reset",                            // as printed
      "powerOn": "—", "powerOff": "—", "backup": "—", // µ-COM tables only, as printed
      "explain": "one plain sentence on what this pin does in THIS amplifier, when you can tell",   // kind: derived
      "connectsTo": "e.g. sub CPU IC1 (DSP) pin 30, if the tables make it evident",
      "src": [25, x, y, w, h]
    }],
    "ioLegend": [{"code": "Is", "meaning": "Schmitt trigger input"}],     // legends printed under the tables
    "blockDiagram": {"pdfPage": 30, "bbox": [x, y, w, h], "description": "internal blocks and how they connect, in words",
                     "blocks": ["SERIAL DATA INPUT INTERFACE", "…"]},
    "diagnostics": [{"what": "how a repairer would check this IC is alive (clock pin, reset pin, supply pins, activity pins)",
                     "pins": [9, 10], "kind": "derived", "confidence": "medium"}],
    "notes": [{"text": "…", "src": [26, x, y, w, h]}]
  }]
}
```

Every pin of every IC must be present (check the count against the package). Keep "Not used (0V)" rows.
Grouped pins printed as a range or with a brace (e.g. "CDSP address" spanning MA3–MA0) get the group's
function on each pin plus `"group": "CDSP address"`.
