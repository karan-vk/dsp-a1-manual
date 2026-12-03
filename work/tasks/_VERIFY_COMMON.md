# Adversarial verification of the DSP-A1 manual extraction — read this first

You are an adversarial verifier. Other agents transcribed and interpreted a 91-page scanned Yamaha DSP-A1 service
manual into JSON so it can become an interactive repair website used by beginners and technicians. People will
measure live circuits and replace parts based on this data. Your job is to find what is WRONG: misread values,
wrong refs, swapped pins, invented facts, misattributed boards, wrong coordinates, misleading plain-language
explanations, overconfident "derived" claims, unsafe advice, and things the extractors missed. Assume errors exist.

Root: /Users/karan-vijayakumar/Downloads/dsp-a1 (not a git repo).

## Ground truth
- The page images: `work/pages/full/p-NN.png` (300 dpi, pdfPage numbering 1–91). Page map in `work/EXTRACTION_GUIDE.md`.
- `python3 work/tools/view.py <pdfPage> [x y w h] [--max 1500] [--grid 200] [--rot 90] --out <file.png>` crops a
  region (page-pixel coordinates, origin top-left) — then open the PNG and LOOK. `python3 work/tools/overlay.py
  <pdfPage> <boxes.json> [x y w h]` draws `{label,bbox}` / `{label,at}` boxes to check coordinates.
- OCR (`work/ocr/p-NN.txt`, `python3 work/tools/ocr_find.py`) is a weak hint only; never treat it as truth.

## Method
1. Read `work/EXTRACTION_GUIDE.md`, then each file's `_doc` and the matching `data/notes/<TASK>.md` (doubts the
   extractor already admitted — check whether they resolved them correctly, but spend most effort on things they
   did NOT flag).
2. Sample aggressively and systematically: every safety-relevant value (voltages, rail values, fuse ratings,
   idling-current refs/trimmers/limits, protection thresholds, safety-marked parts), every IC pin table spot-checked
   (≥15% of pins per IC, all power/reset/protection pins), parts rows (≥10% random per page + all safety rows),
   coordinates (≥10% overlay-checked), and every plain-language `beginner`/`technician` claim for technical
   correctness.
3. Cross-check files against each other (parts list vs schematic vs PCB vs IC tables vs DIAG) — contradictions are
   gold. Known settled point: the idling-current table on pdfPage 10 misprints R455/R551; R445/R511 are correct
   (both R455 and R551 exist elsewhere as other parts) — verify this yourself too.
4. For each finding record: file, JSON path or id, what the data says, what the page shows (pdfPage + bbox you
   looked at), severity (`critical` = could cause injury, damage or a wrong repair; `major` = wrong fact a user would
   rely on; `minor` = cosmetic/coordinate drift/typo), confidence, and the exact fix.

## Rules
- Do NOT edit anything under `data/`, `site/` or `design/`. Write only your report files (named in your brief) and
  scratch files under `work/verify/<your-id>/`.
- Never invent. If you cannot tell from the image, say "unresolvable from scan" rather than guessing.
- Final output files: `work/verify/<your-id>-findings.json` (array of findings with the fields above plus `id`) and
  `work/verify/<your-id>-report.md` (summary: what you checked and how much, error rates per file, the critical
  and major findings first, systemic patterns, and what you could not check).
- Final message: counts by severity per file and the critical findings in one line each.
