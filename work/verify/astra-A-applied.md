# astra-A review: fixes applied

Date: 2026-12-03. Source: `work/verify/astra-A-report.md` / `astra-A-findings.json` (33 findings: 9 critical, 21 major, 3 minor).

**Result: 33 applied · 0 rejected · 0 partial.** Two applied findings leave a question only Yamaha or a better scan can settle, recorded in the data as it is: 004 (which Yamaha code is the current part) and 028 (one faint digit). See the notes on those rows.

Method:
- Each finding was checked against the scan (view.py crops), the local owner's manual (`work/tmp/T22a-pages/om/`) and the data sheets (`work/tmp/T22b-datasheets/`) before any change.
- Data was fixed in its builder, which was then re-run. Every builder was first checked to reproduce its current output.
- Where the manual is wrong, the printed value is kept beside the correction, with a discrepancy note that cites both sources.
- No JSON was hand-edited. The only hand edits were to `data/notes/T01.md` (a prose note with no builder) and to site code.

## Findings

| id | sev | status | where |
|---|---|---|---|
| 001 | critical | applied | `T02-build-adj.py` → adjustments.json: CENTER `testRefs` R445 (printed R455 in `testRefsPrinted`, `testRefsCorrected` R445), REAR L R511 (printed R551); testPlain rewritten. synth `j-idling-current` (`syn_journeys.py`). Site: `adjustments/AdjustmentsPage.tsx` (misprint display reads `testRefsPrinted`), `boards/IdlingPanel.tsx`, types in `safety/kit/types.ts`, `boards/model.ts`. |
| 002 | critical | applied | adjustments.json: 9-step procedure (access, discharge C111/C112, meter, clip unplugged, power on watching the meter, **stop on 0 mV / fast rise / far above 6 mV before any warm-up**, warm 10 min, adjust, re-discharge before each clip move), each step with `id`/`title`/`addedBenchGuidance`; the beginner "how to do it safely", the safety items and the technician text are updated. synth `j-idling-current`, `j-first-power-up`, `j-after-refurb`. Site: AdjustmentsPage re-keyed by step id (discharge / stop hazards, troubleshooter link on stop, 0 mV and far-high verdicts say stop and don't warm up or trim); `safety/SafetyPage.tsx` "normal" bring-up step reordered. |
| 003 | critical | applied | `T17-write.py` → parts-b.json MAIN F101/F102 (UC, VU079100): `rating` 125V, `ratingPrinted` "125A", `current` / `voltage`, `manualErratum` {printed 125A, corrected 125V, src pdf 61 market table}, `schematicMarking` 4A125V [VU07910], `replacement`. `T22c-build.py` → research/refurbishment.json. Site: `parts/PartDetail.tsx` + `parts/model.ts` (confirmed-misprint wording, marking, replacement rule); `refurbish/model.ts`, `refurbish/Reference.tsx`. |
| 004 | critical | applied | parts-b.json RTABG rows (VT943100): `schematicMarking` T4.0AL250 [KB00079] with its meaning, `fuseCharacteristics` (T time-delay, L low breaking), `partNoConflict` (VT943100 vs KB00079), `replacement` (fit the Yamaha part or one verified to match every safety characteristic). refurbishment.json fuse count text and the p-fuse-4a-t / p-fuse-4a-f notes. Site: PartDetail "Fuse type" row and the "Two part numbers" check reason; refurbish wording. *Which Yamaha code is the current part has to be confirmed with Yamaha; that question stays open in the data.* |
| 005 | critical | applied | `T04-build-semis.py` → semiconductors.json ic-02: `pins` / `pinout` give the NJR physical order (1 COMMON left, 2 IN, 3 OUT right); the printed drawing is kept in `pinsAsPrinted` / `pinoutAsPrinted`; `discrepancy` and `caution` (external, data-sheet url); plain text rewritten. Site: `ics/Semiconductors.tsx` (drawing no longer reverses leads, danger callout from the data, as-printed list shown separately), `ics/data.ts`; `parts/SemiPanel.tsx` + `parts/semis.ts` (discrepancy callout; `caution` rendered as an object, which also fixes an existing render bug). |
| 006 | critical | applied | semiconductors.json ic-03: `pins` 1 IN / 2 COMMON / 3 OUT (NJM78M00 data sheet), printed 1 OUTPUT / 3 INPUT kept in `pinsAsPrinted`, `discrepancy` and `caution`. Same site files as 005. |
| 007 | critical | applied | `T03/p7.py` (new part file; diag has a builder) → diag.json menu 2 beginner opens with the warning (CDSP DIRECT undecoded AC-3/DTS noise, so use analog/PCM; E. VOL FULL +16/+21 dB; speakers disconnected, measure at PRE OUT), then "a section to investigate, not a chip verdict". synth `j-no-digital`, `j-effects-wrong`. Site: `diag/MenuGuide.tsx` warning callout on menu 2. |
| 008 | critical | applied | `T01-build.py` → overview.json toServicePersonnel[0] beginner: the listed Yamaha part, or one verified to meet every safety-critical specification (examples given), for the same board and market. |
| 009 | major | applied | diag.json TMP PRT causeNote / technician: D101 is the RBV1306 bridge at the monitored heat sink; TH601 PTH9M04BE471 on VIDEO (9) is the drawn sensor. |
| 010 | major | applied | diag.json I PROTECTION beginner: the message is stored history; record it before any reset; only a fresh, immediate shutdown with nothing connected points to an internal fault. Site: `tools/DiagTools.tsx` summary and first checks. |
| 011 | major | applied | `T05-build.py` → ics-a.json pin 34; `T03/p7.py` diag wording (a walk-replace on the prose fields). Site: `diag/model.ts` THM >40 verdict ("detection system may be abnormal: check…"). |
| 012 | major | applied | `T06-ic5.py` → ics-b.json pin 19: 3.5 V is an operating-point observation, not a lock indicator; verify the clock frequencies. |
| 013 | major | applied | `T02-build-iv.py` → internal-view.json DSP (5): six EXTERNAL DECODER INPUT sockets are inputs, distinct from PRE OUT. |
| 014 | major | applied | internal-view.json VIDEO (3) technician: three NJM three-terminal regulators (IC201/202/204) and three PQ05RF1 four-pin regulators (IC203/205/206) with VC control. |
| 015 | major | applied | internal-view.json VIDEO (6): the mains-primary domain is separated from the isolated 11.3 V AC standby secondary, both on one hazardous assembly. |
| 016 | major | applied | `T01-build-rear.py` → rear-panels.json: the B outlet is a two-pole AC OUTLET 2P VJ775000 (mech ref 13), 100 W, with no British or earth claim (panel description, feature, summary `outletType`). |
| 017 | major | applied | rear-panels.json left table: FRONT EFFECT min 6Ω, resolved by the owner's manual (external, #page=22); the scan reading is kept in `asRead` / `scanUncertain` / `scanNote`. The site already showed 6Ω (`specs/Panels.tsx`). |
| 018 | major | applied | specs.json headphone beginner names IC804 NJM4556AL with R860/R861 on TONE CONTROL (derived). |
| 019 | major | applied | specs.json LPF beginner: 90 Hz cutoff with a 24 dB/oct roll-off; some output above 90 Hz is normal. |
| 020 | major | applied | specs.json SNR beginner: a measured figure, not a listening test; audible noise is kept only as a symptom. |
| 021 | major | applied | `T01-build.py` → set-menu.json 1D: SW / MAIN / BOTH explained separately (owner's manual #page=29). |
| 022 | minor | applied | set-menu.json item 4: `uncertain` removed, `operationalLabel` "DTS SET", note citing the owner's manual #page=36; 4A labelled. The site already labelled it (`specs/SetMenuPage.tsx`). |
| 023 | major | applied | overview.json leakage beginner / technician / safetyNote: 0.5 mA is the maximum measured value for this test, not "harmless". |
| 024 | major | applied | overview.json importantNotice[1] beginner: stored-energy warning; the schematic +47.7/−47.6 V and +27.2/−27.3 V figures are qualified as printed operating points. `T07-p3-nodes41.py` → block-diagram.json (2 strings). `T04-build-semis.py` (output-transistor plain). `data/notes/T01.md` (hand edit). Site: `specs/NoticesPage.tsx` (now shows the corrected beginner, and the check note is updated), `safety/SafetyPage.tsx` check note. |
| 025 | major | applied | `T04-build-display.py` → display.json: VP about −31.4 V relative to circuit common with the filament biased separately, no blanket "not dangerous"; rails as in 024. |
| 026 | major | applied | `T02-build-dis.py` → disassembly.json procedures 2, 4, 5, 6: `minimumPrerequisites.procedures` null, `status` "unknown", with the old basis / list kept as `observation` / `observationGuess`. Site: `disassembly/DisassemblyPage.tsx` falls back to the manual's order and says so; `boards/model.ts` type. |
| 027 | major | applied | `T19-final.py` → parts-d.json sizeFigure.plain and explain.beginner: a 5 mm pitch is shared by HF45 (¼ W) and HF85 (⅙ W), so the original rating is needed; an unknown is flagged as unresolved. |
| 028 | minor | applied | diag.json cpuInputs THM and menu 9 schematicVoltages: "about 1.3 V (final digit faint, could be 1.5 V)", the same reading as ics-a. Pass/fail stays the 6–40 % band. *The scan cannot settle the last digit; the uncertainty is recorded, not resolved.* |
| 029 | critical | applied | overview.json leakage step 6: reverse the supply polarity with an approved tester's switch or bench arrangement; never force or modify the polarized plug (derived, with the owner's-manual url for "match wide blade to wide slot"); bullet 3, beginner and safetyNote updated. Site: `specs/NoticesPage.tsx` (removed its own step 6 override, so the data text shows; title updated), `safety/SafetyPage.tsx` (step chip passes the url). |
| 030 | major | applied | `T01-build.py` → specs.json max-power items: `ownerManual` (6Ω, both channels driven, China/General); a group `discrepancy` keeping both; beginner updated. Site: `specs/SpecsPage.tsx` shows the owner's-manual value per line; `specs/Shared.tsx` CheckMark now reads object discrepancies. |
| 031 | major | applied | specs.json REC OUT / SW split / SW mono: `ownerManual` values (150 mV/1.5 kΩ; 1.2 V and 2 V at 1.2 kΩ, EFFECT OFF); group `discrepancy`; a beginner caution. Same site files as 030. |
| 032 | minor | applied | rear-panels.json PHONO: "about 60 times as sensitive (2.5 mV vs 150 mV)". |
| 033 | major | applied | overview.json importantNotice[3] beginner: record the fitted part and model, and resolve the disagreement with Yamaha / the distributor rather than trusting the installed part. |

## Validation

- Every touched JSON file parses: data/manual adjustments, parts-b, semiconductors, display, block-diagram, diag, ics-a, ics-b, overview, specs, set-menu, rear-panels, internal-view, disassembly, parts-d; data/synth/*; data/research/refurbishment.json.
- `syn_build.py` gave no warnings. The parts-b row count is unchanged (527).
- `site: npm run data` passed (search index 3655 docs). `npm run typecheck` exited 0 with **0 errors in the whole tree**. `npm run check` / `build` were not run, as instructed.

## Not done here / for others

- Changes needed in foundation-owned `lib/types.ts` (`testRefsPrinted`, procedure `id` / `title`, nullable `minimumPrerequisites.procedures`) are written up under "## verification fixes" in `site/NOTES.md`. The features carry local types, so nothing is broken in the meantime.
- troubleshoot / guides were not edited. A read-only grep found none of the corrected facts hard-coded. Their idling and menu 2 text comes from the rebuilt `synth/journeys.json`. One thing to check: guide progress for `j-idling-current` is keyed by `s<n>`, and those steps changed.
- Another agent changed `data/manual/pcb-a.json` and `schematic-p58/60/61.json` during this session (14:40–14:49). They were not touched here.
- Backup of everything before the edits: `/private/tmp/claude-1000895165/-Users-karan-vijayakumar-Downloads-dsp-a1/d76e0e77-3012-4630-a3cc-fcdf36eef7f0/scratchpad/bak/`.
