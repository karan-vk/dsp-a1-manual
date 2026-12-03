# Electrical parts list task — shared schema

Pages are two-column tables: `Schm Ref. | PART NO. | Description` (description = type abbreviation, then
value/rating/remarks). A page header names the board(s) ("P.C.B. FUNCTION & MAIN"); **shaded rows** inside
the table are the P.C.B. assembly entries that start a new board section (they have a part number and a
description like "P.C.B. MAIN (UC)" and no schematic ref). Marks left of the ref: `*` / `★` = New Parts
(see footer), `△` = safety-critical part, `#` = not included in the P.C.B. ass'y (see pdfPage 62 note).
Suffixes in parentheses such as (UC), (RTABG), (J) are market restrictions.

OCR on these pages is very good: build rows from `work/ocr/p-NN.json` with a script (cluster by y, split the
two table columns by x, assign fields by the header x-positions), then **proofread every page against the
image** in ~1300×1100 px crops and correct. Watch for: 0/O, 1/I, 5/S, 8/B, U/V in part numbers (Yamaha part
numbers are 2 letters + 6 digits, e.g. `UT452470`, or 1 letter+… — check the image), dropped marks (`*`, `△`),
µ read as u (store `µ`), Ω read as Q/0 (store `Ω`), rows split or merged, and value/rating fused together.

Output (file name in your prompt):

```jsonc
{
  "_doc": "...", "_task": "T16", "_pages": [62, 63, 64, 65, 66],
  "rows": [{
    "board": "FUNCTION",                 // current board section (from the shaded P.C.B. row / page header)
    "ref": "C320",                       // schematic reference, exactly as printed; null for assembly rows
    "partNo": "UT452470",
    "type": "C.PP",                      // the abbreviation column, as printed
    "desc": "470pF 100V",                // everything after the type, as printed, single-spaced
    "value": "470pF", "rating": "100V",  // split out when the row has them; else omit
    "remarks": "(UC)",                   // trailing remarks/market restriction, as printed; omit if none
    "markets": ["U", "C"],               // parsed from remarks when it is a market list; omit if none
    "new": false, "safety": false, "notInAssy": false,   // the * / △ / # marks
    "isAssembly": false,                 // true for shaded P.C.B. assembly rows
    "src": [66, 277, 526, 830, 39]       // [pdfPage, x, y, w, h] of the row in page pixels
  }],
  "abbreviations": [{"abbr": "C.EL", "meaning": "ELECTROLYTIC CAP"}],     // only the task that owns pdfPage 62
  "pageNotes": [{"pdfPage": 62, "text": "verbatim warnings/notes printed on the page"}],
  "stats": {"rowsPerPage": {"63": 240}, "rowsPerBoard": {"FUNCTION": 400}}
}
```

Keep the printed order. One printed row = one object (if a description wraps onto a second line, merge it).
If the same ref appears twice with different market remarks, keep both rows. Count rows per page column
against the image at the end and report the counts in `stats`.
