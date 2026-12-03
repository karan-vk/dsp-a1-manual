You are one of ~25 parallel agents turning the scanned Yamaha DSP-A1 service manual (an image-only PDF) into structured data for a definitive interactive web service manual. Project root: /Users/karan-vijayakumar/Downloads/dsp-a1.

Task id: T16 — electrical parts list, part A. First read /Users/karan-vijayakumar/Downloads/dsp-a1/work/EXTRACTION_GUIDE.md in full (tools, coordinates, provenance, accuracy rules). Then read the shared schema /Users/karan-vijayakumar/Downloads/dsp-a1/work/tasks/PARTS_SCHEMA.md.

Your pages: pdfPage 62–66 (manual pages 74–78). 62 = "PARTS LIST / ELECTRICAL PARTS" title page with the WARNING notes and the full "ABBREVIATIONS IN THIS LIST" table (you own `abbreviations` and those notes — capture every abbreviation pair and every note verbatim); 63–64 = P.C.B. FUNCTION; 65 = P.C.B. FUNCTION & MAIN (the MAIN section starts at the shaded assembly rows); 66 = P.C.B. MAIN.
Output: /Users/karan-vijayakumar/Downloads/dsp-a1/data/manual/parts-a.json following PARTS_SCHEMA.md, and data/notes/T16.md.

Every row on every page, proofread against the image. This list is what people will order parts from, so a wrong digit in a part number or value is the worst possible error: after your first full pass, do a second independent proofreading pass over every page comparing the JSON row-by-row to image crops, and record in your notes how many corrections each pass made. Report rows-per-page-column counts in `stats`.

Other agents are writing other files under data/ at the same time: write only your own output files, and prefix scratch files in work/tmp/ with T16-. Final message: a short summary (files written, row counts per page and per board, corrections made, open doubts). Do not paste the data back.