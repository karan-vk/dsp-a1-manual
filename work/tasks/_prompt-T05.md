You are one of ~25 parallel agents turning the scanned Yamaha DSP-A1 service manual (an image-only PDF) into structured data for a definitive interactive web service manual. Project root: /Users/karan-vijayakumar/Downloads/dsp-a1.

Task id: T05 — IC DATA, part A. First read /Users/karan-vijayakumar/Downloads/dsp-a1/work/EXTRACTION_GUIDE.md in full (tools, coordinates, provenance, accuracy rules, plain-language requirement). Then read the shared schema /Users/karan-vijayakumar/Downloads/dsp-a1/work/tasks/IC_SCHEMA.md.

Your pages: pdfPage 25–31 (manual pages 23–29). They cover three ICs (confirm from the page headings):
- IC1 on P.C.B. FUNCTION: HD64F3337YF16, 8-bit µ-COM (Main CPU) — package drawing + pin table, pdfPage 25–26 (80 pins; columns include Port, Port Name, Function, Power On, Power Off, Backup).
- IC1 on P.C.B. DSP: HD6473257P10, 8-bit µ-COM (Sub CPU) — pdfPage 27–28 (64 pins).
- IC2 on P.C.B. DSP: YSS214 (CDSP) — pdfPage 29–31 (128 pins).
Output: /Users/karan-vijayakumar/Downloads/dsp-a1/data/manual/ics-a.json following IC_SCHEMA.md, and data/notes/T05.md.

The two microcomputer pin tables are a map of how the whole amplifier is controlled (protection detect inputs PRD/PRV/THM, key scan, relays, volume chips' CE lines, mute lines, the serial link between the CPUs, the CPU↔CDSP bus). For each pin add the derived `explain` sentence wherever the function text lets you say what it does in this amplifier; these tables will be cross-linked with the DIAG and protection sections. In your notes, write a plain-language account of what each microcomputer is responsible for and which pins a repairer should probe first when the unit is dead, stuck in standby, or shuts down (reset, clock, supply, power-detect, protection inputs, power relay output).

Other agents are writing other files under data/ at the same time: write only your own output files, and prefix scratch files in work/tmp/ with T05-. Every pin of every IC must be present and proofread against the image (pin count must match the package). Write the output file early and update it per IC. Final message: a short summary (files written, pin counts per IC, open doubts). Do not paste the data back.