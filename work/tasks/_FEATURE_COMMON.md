# Building a feature of the DSP-A1 site — read this first

Project: the definitive interactive, rebuilt service manual for the Yamaha DSP-A1 (1997 seven-channel DSP/AV
amplifier). Root: /Users/karan-vijayakumar/Downloads/dsp-a1 (not a git repo; do not init one).
The owner wants it to identify and fix any fault, be understandable by someone with no electrical background
AND useful to a medium-skill technician, capture every fact in the manual with provenance, and look superb.

## Read before writing code
1. `site/CONTRIBUTING-AGENTS.md` — the contract (ownership, registry, widgets, links, data loading, NOTES.md).
2. `work/BUILD_SPEC.md` — full app spec; §11 (advanced workbench) and §12 (guided journeys + question wizard)
   apply to every feature: deep links, "add to my case file", split view, provenance on every fact.
3. `design/DESIGN.md` + the artboards in `design/project/*.dc.html` named in your brief — the visual target
   ("bench instrument": graphite ground, FL-amber accent, signal cyan, IBM Plex Sans/Mono, three provenance chip
   styles). The artboards contain bracketed placeholders like `[PRICE]`: fill them from real data or show a
   proper empty state — never ship a bracket or an invented value.
4. Your data: `data/manual/*.json`, `data/research/*.json`, `data/notes/*.md` (each JSON has a `_doc` describing
   its fields). The pipeline copies them into `site/public/data/` (`npm run data`); load them through
   `src/lib/data.ts` as CONTRIBUTING describes. Notes files list each extractor's doubts — surface `uncertain`,
   `sic`, `discrepancy` flags in the UI (a small "check" marker with the reason), never hide them.

## Ownership
- You own `site/src/features/<id>/` for the feature ids in your brief, plus optionally one transformer per id in
  `site/scripts/data/<id>.ts`. Nothing else. Foundation changes you need: work around them in your folder and
  write them in `site/NOTES.md` under a heading with your feature id.
- Other agents are building other features in the same checkout at the same time.

## Running things (shared checkout — avoid stepping on others)
- Do NOT run `npm run check`, `npm run build`, `npm run smoke` or `npm install`; the orchestrator integrates.
- Typecheck with `cd site && npm run typecheck 2>&1 | grep -E "src/features/(<your ids>)/"` and fix every error in
  your folders (errors in other folders belong to other agents).
- Run `npm run data` only if you added/changed your transformer.
- To look at your pages: `cd site && npx vite --port <your port> --strictPort` in the background, then take
  Playwright screenshots (Playwright is installed; see `scripts/smoke.ts` for how) at 1440×900 and 390×844, dark and
  light, into `site/.shots/<id>/`. Look at them and fix what is wrong. Kill your dev server when done.

## Content rules
- Plain language first: every screen must make sense to a beginner; technician detail is one click away
  (use the shared `Explain` / reading-level setting). Rewrite the manual's language freely for clarity, but keep the
  printed text available behind the source chip.
- Provenance on every fact: `SourceChip` → opens the original page zoomed to the bbox. Derived statements carry
  the dashed "derived" chip with the basis; outside knowledge the dotted "external" chip with the URL.
- Safety: anything involving mains or the power-amp rails gets the warning callout from DESIGN.md.
- Unofficial: no Yamaha logos or trade dress; the site is a community rebuild.
- Accessibility: real links/buttons, keyboard-reachable, visible focus, 44 px touch targets, no sideways scroll at
  390 px.

## Finish
Write a short section in `site/NOTES.md` (your id): what you built, routes, data used, gaps, foundation requests.
Final message: routes built, data used, screenshots path, known gaps — readable cold.
