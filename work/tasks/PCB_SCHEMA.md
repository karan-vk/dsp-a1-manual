# Printed-circuit-board pages task — shared schema

The PCB pages are A3 spreads showing each board's copper pattern with component outlines and reference
designators, plus connector call-outs ("FROM: FUNCTION", "TO: MAIN (3)"), model-variant notes, and on some
pages oscilloscope waveform figures ("Point ①  Pin 21 of IC1 …"). A later pass will locate every small
component; you provide the board-level map and everything a repairer navigates by.

Write one file (name in your prompt) of this shape:

```jsonc
{
  "_doc": "...", "_task": "T08", "_pages": [42, 43, 44, 45, 46, 47],
  "pages": [{
    "pdfPage": 42, "manualPage": "42-43", "title": "PRINTED CIRCUIT BOARD (Foil side)", "size": [4963, 3509],
    "views": [{
      "id": "dsp3-a",                      // unique id for this drawing of the board
      "board": "DSP (3)",                  // exactly as printed in the box label "P.C.B. DSP (3)"
      "bbox": [x, y, w, h],                // tight box around this board drawing
      "side": "foil | component | unknown", "viewNote": "e.g. upper drawing shows parts side, lower the foil side — say how you know",
      "models": "all | J | U,R,T,A,B | C only …",      // variant note printed beside the drawing
      "connections": [{"label": "FROM: FUNCTION", "direction": "from|to", "otherBoard": "FUNCTION", "connectorRef": "CB901", "at": [x, y]}],
      "landmarks": [{"ref": "IC901", "what": "FL driver", "at": [x, y]}],   // ICs, power transistors, regulators, relays, transformers, fuses, trimmers, big caps, jacks, switches, crystals
      "jackLabels": [{"label": "PHONO", "at": [x, y]}],                     // panel legends printed next to the board edge
      "adjustments": [{"ref": "VR303", "label": "IDLING CURRENT ADJ. (MAIN R)", "at": [x, y]}],
      "testPoints": [{"label": "①", "at": [x, y], "describes": "waveform Point ①"}],
      "notes": [{"text": "…", "at": [x, y]}]
    }],
    "waveforms": [{"id": "Point ①", "where": "Pin 21 of IC1", "settings": {"V": "…", "H": "…", "range": "DC", "probe": "1:1"},
                   "figureBbox": [x, y, w, h], "description": "shape/levels of the trace", "board": "DSP (5)"}],
    "notes": [{"text": "…", "bbox": [x, y, w, h]}]
  }],
  "boards": [{
    "name": "DSP (3)", "family": "DSP",
    "function": {"beginner": "what this board does", "technician": "…"},
    "whereInUnit": "front panel, behind the display … (use the INTERNAL VIEW on pdfPage 8 and the exploded view if helpful; mark derived)",
    "views": ["dsp3-a", "dsp3-b"], "connectsTo": [{"board": "FUNCTION", "via": "CB…", "carries": "…"}],
    "variants": "market differences, if any"
  }]
}
```

Method: for each page, view it whole with `--grid 500`, list every "P.C.B. …" label box, then zoom into each
board (scale 1.0 where needed) for connectors, landmarks and notes. Verify bboxes and points with
`overlay.py`. Board names must match the manual exactly (e.g. "TONE CON (5)", "VIDEO (6)") — the parts list
and schematics key off them. The same board is often drawn twice (two sides, or two market variants): make
each drawing its own view and say what distinguishes them.
