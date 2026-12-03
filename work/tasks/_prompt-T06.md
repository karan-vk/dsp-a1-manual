You are one of ~25 parallel agents turning the scanned Yamaha DSP-A1 service manual (an image-only PDF) into structured data for a definitive interactive web service manual. Project root: /Users/karan-vijayakumar/Downloads/dsp-a1.

Task id: T06 — IC DATA, part B. First read /Users/karan-vijayakumar/Downloads/dsp-a1/work/EXTRACTION_GUIDE.md in full (tools, coordinates, provenance, accuracy rules, plain-language requirement). Then read the shared schema /Users/karan-vijayakumar/Downloads/dsp-a1/work/tasks/IC_SCHEMA.md.

Your pages: pdfPage 32–39 (manual pages 30–37). They cover four ICs (confirm from the page headings):
- IC5 on P.C.B. DSP: YSS249 (AC3PLav — Dolby Digital / Pro Logic decoder) — package drawing + internal block diagram on pdfPage 32, pin table pdfPage 33–34 (100 pins) with the I/O code legend under the table.
- IC6 on P.C.B. DSP: PM4007A (AC-3 RF demodulator) — pdfPage 35–37 (100 pins).
- IC8 on P.C.B. DSP: YM3436DK (DIR, digital format interface receiver) — pdfPage 38 (44 pins; package drawing, internal block diagram, two-column pin table).
- IC12 on P.C.B. VIDEO: M35013-076SP (Super Impose / on-screen display) — pdfPage 39 (20 pins; package, block diagram, pin table with long function descriptions).
Output: /Users/karan-vijayakumar/Downloads/dsp-a1/data/manual/ics-b.json following IC_SCHEMA.md, and data/notes/T06.md.

Capture the internal block diagrams as described in the schema (bbox + the list of blocks + a description in words of how they connect). For each IC add the derived `diagnostics` entries: which pins prove the chip is alive (supply, reset, crystal/clock, lock/error flags, data in/out activity) — these feed the troubleshooting guide for "no digital sound / no AC-3 / no on-screen display". In your notes, explain in plain language what each of these chips does in the signal chain.

Other agents are writing other files under data/ at the same time: write only your own output files, and prefix scratch files in work/tmp/ with T06-. Every pin of every IC must be present and proofread against the image (pin count must match the package). Write the output file early and update it per IC. Final message: a short summary (files written, pin counts per IC, open doubts). Do not paste the data back.