# DSP-A1 service manual — extraction guide (read this first)

We are turning the scanned **Yamaha DSP-A1 DSP/AV amplifier service manual** (91-page image-only PDF,
no text layer) into the data behind a definitive, interactive, web-based service manual. Readers range from
people with **no electrical background** to working technicians, so the data must be (a) complete and exact
where the manual is exact, and (b) accompanied by genuine understanding — what each thing is, why it matters,
how it fails — not a transcription dump.

Your job is one slice of that. Your prompt names your pages, your output files and your schema.

## Layout

    /Users/karan-vijayakumar/Downloads/dsp-a1/
      yamaha_dsp-a1_service.pdf          the source (do not modify)
      work/pages/full/p-NN.png           every PDF page rendered at 300 dpi, grayscale (NN = 01..91)
      work/pages/thumb/p-NN.png          ~620 px thumbnails (quick orientation only)
      work/ocr/p-NN.json                 Apple-Vision OCR: lines + words with bounding boxes (page px)
      work/ocr/p-NN.txt                  the same OCR, row-clustered into reading order, with x/y coords
      work/tools/                        helper scripts (below)
      work/tmp/                          your scratch space (name files with your task id prefix)
      data/manual/*.json                 OUTPUT: structured data extracted from the manual
      data/notes/*.md                    OUTPUT: your written understanding / anything that doesn't fit JSON

Work from `/Users/karan-vijayakumar/Downloads/dsp-a1` and use absolute paths. Only write inside `data/` and
`work/tmp/`. Never modify `work/pages`, `work/ocr`, `work/tools` or another task's output file.

## Page numbering — two systems, always record the PDF page

`pdfPage` = index in the PDF / PNG file name (1..91). `manualPage` = the number printed on the page.

| pdfPage | manualPage | content |
|---|---|---|
| 1 | – | HiFi Engine cover sheet (not Yamaha; ignore) |
| 2 | cover | cover, IMPORTANT NOTICE, contents |
| 3–4 | 1–2 | To service personnel, rear panels per market model |
| 5 | 3 | specifications |
| 6 | 4 | DSP parameter table (page is printed sideways) |
| 7 | 5 | SET MENU table, dimensions |
| 8–9 | 6–7 | internal view, disassembly procedures |
| 10 | 8 | adjustments (idling current), test points |
| 11–22 | 9–20 | self-diagnosis function (DIAG) |
| 23–24 | 21–22 | DIAG ver/ext; display data (FL tube V901) |
| 25–39 | 23–37 | IC data (pin tables) |
| 40–41 | 38–41 | block diagrams (A3 spreads) |
| 42–53 | 42–64 | printed circuit boards (A3 spreads); 53 also has the semiconductor pin-connection chart |
| 54–61 | 65–73 | schematic diagrams (large fold-outs) |
| 62–78 | 74–91 | electrical parts list (78 is an A3 spread: TONE CONTROL + chip resistor table) |
| 79–80 | 92–94 | exploded views |
| 81–84 | 95–98 | mechanical parts list |
| 85–89 | 99–103 | remote control transmitter |
| 90 | 104 | parts list for carbon resistors |
| 91 | – | back cover |

A3 spreads carry two printed page numbers; record `manualPage` as printed (e.g. `"42-43"`). If you can read
the printed number on your page, trust it over this table and say so in your notes.

## Coordinates

All positions are **pixels in the 300-dpi full-page PNG** (`work/pages/full/p-NN.png`), origin top-left.
`bbox` = `[x, y, w, h]`. `at` = `[cx, cy]` (a point). Integers. Sheet sizes vary (A4 = 2480×3509,
A3 = 3509×4963 or rotated, schematics up to 8609×6063) — `work/ocr/p-NN.json` has `width`/`height`.

## Tools

    python3 work/tools/view.py <pdfPage> [x y w h] [--max 1500] [--grid 200] [--rot 90] [--out f.png]
        Crop a region for reading (then open the printed path with your image Read tool).
        --grid N overlays grid lines every N page-px labelled with PAGE coordinates: use it to read off bboxes.
        Full pages are far too big to read in one image — the Read tool downsamples to ~1500 px. A full A4
        page in one view is legible for headings only. For body text and tables view ~1200×1600 px regions;
        for parts lists, pin tables and schematics view ~1400×1000 px regions at scale 1.0 (the tool prints
        the scale it used). Sweep systematically with ~10% overlap; do not sample.
    python3 work/tools/overlay.py <pdfPage> <boxes.json> [x y w h]
        Draws your boxes/points ({"label","bbox"} or {"label","at"}) on the page so you can CHECK them.
        Always verify coordinates you emit this way before finishing.
    python3 work/tools/ocr_find.py '<regex>' [pages e.g. 54-61] [--word]
    python3 work/tools/ocr_find.py --region <page> <x> <y> <w> <h>
        Search the OCR / dump OCR words in a region, with coordinates.

OCR quality: excellent on clean horizontal text and tables (parts lists, pin tables); **partial** on
schematics and PCB artwork (~40–50% of reference designators, plus misreads like O/0, I/1, Q/G, 8/B, 5/S).
Treat OCR as a draft and a source of coordinates, never as ground truth: **the image is the authority**.
Verify everything you emit against the image. For big tables, the efficient method is: parse the OCR into rows
with a small script, then proofread every row against image crops and fix it.

## Accuracy rules (these matter more than speed)

- Transcribe exact values exactly: part numbers, voltages, pin names, bit meanings, menu strings. Keep the
  manual's own spelling of names/labels. Fix obvious OCR damage only when the image confirms it.
- **Never invent.** If something is illegible or ambiguous, set `"uncertain": true` with a `"note"` saying
  what is doubtful and give your best reading. If something is absent, leave it out.
- Completeness: every row of every table in your pages, every numbered step, every note, every caption,
  every warning, every model-variant remark. If the manual prints it, it is in your output.
- Market codes used throughout: U = U.S.A., C = Canada, R = General, T = China, A = Australia, B = British,
  G = European, J = Japan (some figures). Keep them as printed.

## Provenance (required on everything)

Every object that states a fact carries `"src"`:

    "src": {"pdfPage": 10, "manualPage": 8, "bbox": [x, y, w, h]}     // bbox optional but strongly preferred

plus `"kind"` when it is not a plain transcription:

    "kind": "manual"     printed in the manual (default; may be omitted)
    "kind": "derived"    your reasoning from the manual (e.g. reading the schematic, connecting two tables).
                         Add "basis": "…what you derived it from…" and "confidence": "high" | "medium" | "low".
    "kind": "general"    general electronics practice, not specific to this manual. Add "confidence".
    "kind": "external"   from outside the manual (only the research task produces these). Needs "url".

Explanations for beginners are `derived`/`general` — that is expected and wanted — but they must be labelled,
and anything safety-relevant must be conservative (this is a mains-powered amplifier with ±60–70 V rails and
large reservoir capacitors).

## Two reading levels

Wherever your schema has `"beginner"` and `"technician"` text:
- `beginner`: assume no electronics background. Plain language, define a term the first time, say what the
  thing is *for* and how you would notice it failing. No jargon chains.
- `technician`: concise and exact — topology, part numbers, pin numbers, DC conditions, signal levels.

## JSON rules

- UTF-8, valid JSON, 2-space indent. Write real Ω, µ, ±, ° characters. No trailing commas, no comments.
- Top level of each file: `"_doc"` (a paragraph describing the file's shape and any fields you added beyond
  your schema), `"_task"` (your task id), `"_pages"` (pdf pages covered), then the data.
- The schema in your prompt is a floor, not a ceiling: add fields when the manual has information the schema
  did not anticipate, and describe them in `_doc`.
- Write your output files early and update them as you go (so nothing is lost if you are interrupted).
- Validate before finishing: `python3 -c "import json;json.load(open('<file>'))"`.

## Finishing

Also write `data/notes/<taskId>.md`: what you covered, what you understood (the prose understanding of your
pages — how the thing works, what a repairer should take from it), every doubt/illegible spot, and any
cross-references another section should know about. Your final message should be a short summary: files
written, row/item counts, open doubts. Do not paste the data back.

## Plain language is the product (owner's instruction)

The owner has explicitly allowed — and wants — the manual's wording **rewritten** so that the target readers
(no electrical background up to hobbyist level) can follow it. So for every piece of prose the manual
prints (procedures, cautions, descriptions, notes) store **both**:

- the manual's wording, verbatim, in `text` (the site shows it on demand as "original wording"), and
- your clear rewrite in `plain` (or `beginner`): short sentences, everyday words, one action per step, the
  reason for a step when it prevents damage or injury, units spelled the modern way (µF, mV, kΩ).

The 1998 manual's English is terse and sometimes awkward ("the protection function works") — say what is
meant ("the amplifier shuts itself down to protect itself"). Never change a value, a part number, a key
name, a menu string or a safety limit while rewriting. Tables stay exact; you may add a `meaning`/`explain`
field beside a cryptic column or code.
