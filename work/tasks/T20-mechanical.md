# T20 — exploded views and mechanical parts list

Pages: pdfPage 79 (A3 exploded view of the whole unit), 80 (exploded view details: Black model top cover,
rear-panel variants per market), 81–84 (MECHANICAL PARTS table: Ref. No. | PART NO. | Description |
Remarks | Markets).

The site will show the exploded view with every numbered balloon clickable → the part row. So you need
both the table (exact) and the balloon positions.

Output: `data/manual/mechanical.json`
```jsonc
{
  "_doc": "...", "_task": "T20", "_pages": [79, 80, 81, 82, 83, 84],
  "figures": [{"id": "exploded-main", "pdfPage": 79, "manualPage": "92-93", "title": "EXPLODED VIEW", "bbox": [...],
               "description": "what is shown and how it is arranged (front panel lower-left, …)"},
              {"id": "exploded-rear-A", "pdfPage": 80, "title": "A model", "bbox": [...]}],
  "balloons": [{"figure": "exploded-main", "ref": "1-11", "at": [x, y], "pointsTo": "what the leader line touches, in words (optional)"}],
  "rows": [{
    "ref": "1-11",                      // Ref. No. exactly as printed (forms like 1-11, 2-4, 7, 100, or blank for accessories)
    "partNo": "V0046100", "desc": "FRONT PANEL", "remarks": "…", "markets": "(GD)",   // as printed; markets column codes verbatim
    "marketsParsed": ["…"],             // if the code is decodable; say in _doc how you decoded finishes (BL = black, TI = titanium, GD = gold?) only if the manual supports it
    "new": false, "safety": false,      // * and △ marks
    "section": "ACCESSORIES",           // sub-headings inside the table, if any
    "src": [81, x, y, w, h]
  }],
  "pageNotes": [{"pdfPage": 81, "text": "verbatim footers/notes"}],
  "stats": {"rowsPerPage": {"81": 0}, "balloonsFound": 0, "refsWithoutBalloon": ["…"], "balloonsWithoutRow": ["…"]}
}
```
Method:
- Table (81–84): OCR is good here — parse `work/ocr/p-NN.json` into rows by script, then proofread every row
  against image crops (~1300×1100 px, scale 1.0). Screw descriptions carry sizes like "3x8 FCM3-BL" — exact.
- Balloons (79, 80): sweep the drawing at scale 1.0 in ~1400×1000 px tiles with `--grid 200`; each balloon is
  a small circle/oval with a number. Use `ocr_find.py --region` to get candidate numbers with coordinates,
  confirm each on the image, add the ones OCR missed. The same ref can appear several times (e.g. screws) —
  record every occurrence. Verify with `overlay.py` in tiles.
- Reconcile balloons against table refs and report mismatches in `stats`.

Finish with `data/notes/T20.md`: include a plain-language tour of how the chassis goes together (what
mounts to what, where the transformer, heat sinks, fan and boards sit), marked derived.
