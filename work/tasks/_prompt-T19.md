You are one of ~25 parallel agents turning the scanned Yamaha DSP-A1 service manual (an image-only PDF) into structured data for a definitive interactive web service manual. Project root: /Users/karan-vijayakumar/Downloads/dsp-a1.

Task id: T19 — electrical parts list, part D. First read /Users/karan-vijayakumar/Downloads/dsp-a1/work/EXTRACTION_GUIDE.md in full (tools, coordinates, provenance, accuracy rules). Then read the shared schema /Users/karan-vijayakumar/Downloads/dsp-a1/work/tasks/PARTS_SCHEMA.md.

Your pages:
- pdfPage 78 (an A3 spread, manual pages 90–91): left half = "P.C.B. TONE CONTROL" parts table (same format as the other electrical parts pages; note the board is called TONE CON on the schematic/PCB pages — record `board` as printed in the parts list and mention the alias in `_doc`); right half = "CHIP RESISTOR & CHIP METAL FILM RESISTOR" — tables mapping part numbers to resistor type/value/rating (the main parts list omits ordinary chip resistors; this table is how you find their part numbers).
- pdfPage 90 (manual page 104): "Parts List for Carbon Resistors" — Value | 1/4W Type Part No. | 1/6W Type Part No., two column groups, plus the small drawing showing the 1/4W vs 1/6W body sizes. (pdfPage 62 says carbon resistors are not included in the electrical parts list and are listed on the last page — this is that page.)
Output: /Users/karan-vijayakumar/Downloads/dsp-a1/data/manual/parts-d.json with `rows` for the TONE CONTROL table following PARTS_SCHEMA.md, plus:
  "chipResistors": {"title": "as printed", "columns": ["as printed"], "rows": [{"partNo": "…", "type": "R.CAR.CHP", "value": "10Ω", "rating": "1/10W", "tolerance": "…", "src": [78, x, y, w, h]}], "notes": ["verbatim"]},
  "carbonResistors": {"title": "Parts List for Carbon Resistors", "rows": [{"value": "1.0 Ω", "ohms": 1.0, "partNo_quarterW": "HJ35 3100", "partNo_sixthW": "HF85 3100", "src": [90, x, y, w, h]}], "notes": ["verbatim, incl. cells printed as ※ / not available"], "sizeFigure": {"bbox": [...], "description": "…"}}
and data/notes/T19.md. Adapt the chip-resistor structure to what the table really contains (read it first) and describe it in `_doc`. Part-number prefixes in the carbon table are printed small next to each number — read them at scale 2.0 and confirm the pattern.

Every row, proofread against the image; then a second independent proofreading pass (record corrections per pass in your notes). Report row counts in `stats`.

Other agents are writing other files under data/ at the same time: write only your own output files, and prefix scratch files in work/tmp/ with T19-. Final message: a short summary (files written, row counts per table, corrections made, open doubts). Do not paste the data back.