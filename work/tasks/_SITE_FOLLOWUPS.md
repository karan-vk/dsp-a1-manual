# Task: site follow-ups (new data fields, the safety-critical trimmer popups, speed, report links)

Root: /Users/karan-vijayakumar/Downloads/dsp-a1. The app is in `site/`: Vite 8, React 19, TypeScript strict, Bun.
Read `site/CONTRIBUTING-AGENTS.md`, `design/DESIGN.md`, and the section "## Needed in synth/site" (items 5–8) in
`work/verify/astra-C-applied-part1.md`. Run `cd site && bun run data` first so `public/data` is current.

## A. Show the new data fields (verifier follow-ups 5–8). Item 8 is safety-critical, so do it first.
1. **Item 8, boards** (`site/src/features/boards/*`):
   - The p48/p51 bias-trimmer `procedure` now has `plain`, `steps[]`, `audience`, `centralised` and `textNote`.
     Render `steps` as numbered steps, with the stop-hazard step visually marked.
   - The clickable trimmer popups must use these steps and must no longer show the old "warm up for 10 minutes
     then adjust" sentence. The safe order is: discharge, clip meter on with power off, watch at switch-on, stop
     on 0 mV or a fast rise, warm up and adjust. Keep the scanned wording available as "As printed".
   - The p44 CB8 connection has `netMap`, `netMapSrc`, `endNumberingNote` and `pinsKind`. Show the foil lettering
     as printed, with the electrical-net map beside it.
   - The p48 harness `also` points moved. No code change should be needed, but check them visually.
2. **Item 5, semiconductors** (`site/src/features/parts/semis.ts` and the replacement card):
   - Show the new replacement fields `maker`, `package`, `leadMap`, `limits`, `distinctDevice`, `capacitance`,
     `pinCrosswalk` and `pinCrosswalkNote`. Make the DTA144EK → PDTA144EK terminal-number difference
     unmissable.
   - Make lookup also search `replacements[].type`, so candidate names like TTC5200 resolve to the original's
     entry.
3. **Item 6, refurbish** (`site/src/features/refurbish/*`):
   - Show `firstPowerUp.audience`/`neverTouch`, the tier fields `ownerSafeWork`/`qualifiedOnlyWork`, and
     `idlingCurrent.procedure.audience`/`neverTouch`.
   - C21 is a single figure ($3.07), and effort `difficulty` can be "qualified person only": style it as a hazard.
4. **Item 7, research/unit facts:** wherever `data/research/unit.json` facts and fault reports are shown, display
   `correction` (text, kind, evidence[]) and `manualEvidence`.

## B. Speed (the app is already fast; these are targeted polish)
Measured on the production build at 4× CPU throttle:
- **Glossary:** 8,200 DOM nodes, longest task 82 ms.
- **`/ics/semiconductors`:** 4,500 nodes.
- **`/how-it-works`:** 3,400 nodes.

1. **Long lists:**
   - Make these pages cheaper: `content-visibility: auto` with `contain-intrinsic-size` on repeated sections or
     cards, and/or render the list progressively.
   - `@tanstack/react-virtual` is allowed (`bun add @tanstack/react-virtual`) if a list really needs it. Keep
     in-page search (Ctrl/Cmd+F) and anchor links working; that is why `content-visibility` is preferred over
     virtualising prose.
   - Target: longest task under 50 ms at 4× throttle on these routes.
2. **Prefetch on intent:** when a nav link, palette entry or in-content route link is hovered (after ~80 ms) or
   focused, preload that route's lazy chunk and its main data file(s).
   - Find a clean hook point: the feature registry, `site/src/app/registry.ts`, knows each route's lazy import.
   - `loadData` already caches.
   - Don't prefetch on touch scroll, and respect `navigator.connection.saveData`.
3. **Measure before and after:**
   - Build into `.build-followups` (`bunx vite build --outDir .build-followups`) and serve it with
     `bunx vite preview --outDir .build-followups --port 5341`.
   - Adapt `/private/tmp/claude-1000895165/-Users-karan-vijayakumar-Downloads-dsp-a1/0a00617f-59c3-4e2d-986a-a992e83f0d66/scratchpad/perf3.ts`.
   - Delete the folder afterwards.

## C. "Report a problem" everywhere a fact is shown
- `site/src/lib/links.github.ts` exists (`issueUrl(template, title)`). Add a small "Report a problem with this"
  action to the source chip popover (`site/src/ui/SourceChip*`) and to the component inspector.
- It opens a prefilled `1-data-correction.yml` issue with this title: `[Data] <ref or label> (pdf p.<page>)`.
- Add `&url=` and `&page=` query params too. GitHub issue forms prefill a field whose `id` matches the param;
  the form has fields with ids `url` and `page`.
- Also add a "Report a problem" link in the app footer or the help menu that opens the template chooser.

## D. Small fix
The "Modern replacements" nav item (`parent: '/parts'`) does not appear indented under Parts. Look at
`site/src/app/nav.ts` and the nav renderer, and fix child rendering generally.

## Rules
- **No em dashes (—) in any text you write.**
- Plain language first, exact values kept. Accessible.
- Both themes plus bench, and phone width with no horizontal scroll.
- **Don't touch `site/src/features/home/**`:** another agent is building a 3D hero there. Re-read shared files
  right before editing them.
- If you `bun add`, re-read `package.json` and `bun.lock` right before.
- **Checks:**
  - Run `bun run typecheck` (errors in `features/home/hero3d` are not yours; report them).
  - Run `bun scripts/validate.ts` and `bun scripts/contrast.ts`.
  - Run your own dev server: `bunx vite --port 5340 --strictPort --host 127.0.0.1 --bypass-lock`.
  - Take Playwright (`playwright-core`, `channel: 'chrome'`) screenshots into `site/.shots/followups/` of each
    change in light, dark, desktop and phone. Look at them.
- Don't build into `dist/` and don't deploy.

## Final message
What changed per item, the perf numbers before and after, screenshot paths, and doubts.
