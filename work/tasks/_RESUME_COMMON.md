# Resuming an interrupted extraction task — read this first

Project: an interactive, rebuilt web service manual for the Yamaha DSP-A1 (1997 seven-channel DSP/AV amplifier).
Root: /Users/karan-vijayakumar/Downloads/dsp-a1 (not a git repo; do not init one).
Source: yamaha_dsp-a1_service.pdf — 91 image-only scanned pages, rendered at 300 dpi to work/pages/full/p-NN.png.

An earlier agent started your task and was cut off by a usage limit. Its work so far is on disk. Your job is to
FINISH it to the same standard, not to start over unless what exists is wrong.

## Read, in this order
1. `work/EXTRACTION_GUIDE.md` — page map, coordinates (page pixels of the 300-dpi PNG, origin top-left,
   `bbox=[x,y,w,h]`, `at=[cx,cy]`), tools, accuracy rules, provenance kinds (manual / derived / general /
   external), the two reading levels (`beginner` / `technician`), the plain-language rule, JSON rules.
2. Your original brief: `work/tasks/_prompt-<TASK>.md` (and any file it points to, e.g. `work/tasks/<TASK>-*.md`,
   `work/tasks/SCHEMATIC_SCHEMA.md`, `PCB_SCHEMA.md`, `PARTS_SCHEMA.md`, `IC_SCHEMA.md`).
3. What the earlier agent left:
   - its scratch files and builder scripts: `work/tmp/<TASK>-*` (builder scripts usually regenerate the JSON —
     prefer extending them over hand-editing JSON);
   - any output already written in `data/manual/`, `data/research/` or `data/notes/` for your task;
   - its transcript (JSONL, one event per line; the last ~50 lines show where it stopped):
     `/private/tmp/claude-1000895165/-Users-karan-vijayakumar-Downloads-dsp-a1/0a00617f-59c3-4e2d-986a-a992e83f0d66/tasks/<AGENT_ID>.output`
     Read only the tail with `tail -n 60 <file> | cut -c1-2000`; it is large.
4. Completed sibling outputs you can cross-check against (do not edit them): `data/manual/*.json`, `data/notes/*.md`.
   Parts lists (`parts-a/b/c/d.json`) are complete and double-proofread; use them as checklists of refs per board.

## Tools (already built)
- `python3 work/tools/view.py <pdfPage> [x y w h] [--max 1500] [--grid 200] [--rot 90] [--out f.png]` — crop with a
  page-coordinate grid. Open the PNG to look at it.
- `python3 work/tools/overlay.py <pdfPage> <boxes.json> [x y w h]` — draw `{label,bbox}` / `{label,at}` to verify
  coordinates. Every bbox/at you emit must be overlay-checked.
- `python3 work/tools/ocr_find.py '<regex>' [pages] [--word]` or `--region <page> x y w h` — search the OCR
  (`work/ocr/p-NN.json|txt`). OCR is a draft: good on tables, ~40–50% recall on schematic/PCB art. Never trust it
  without looking at the image.
- Use absolute paths for coreutils (`/bin/ls`, `/usr/bin/tail`, `/usr/bin/wc`); keep scratch files under
  `work/tmp/<TASK>-*`.

## Rules
- Write ONLY your task's output files (named in your brief) plus `work/tmp/<TASK>-*`. Never touch `site/`,
  `design/`, or other tasks' outputs.
- Transcribe what is printed; flag `uncertain` / `sic` / `discrepancy` instead of guessing. Never invent values.
- Known manual erratum (settled): the idling-current table (pdfPage 10) prints R455 (CENTER) and R551 (REAR L);
  the drawing, schematic and parts list say R445 and R511. Use R445/R511 as the parts to measure; keep the printed
  text with a discrepancy note.
- Validate JSON before finishing: `python3 -I -c "import json,sys; json.load(open(sys.argv[1]))" <file>`.
- Write `data/notes/<TASK>.md`: coverage, what each part of the page means in plain words, every doubt,
  cross-references to other pages.
- Final message: files written, item counts, open doubts — readable cold.
