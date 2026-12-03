# astra-B — fixes applied

Review: `work/verify/astra-B-report.md` / `astra-B-findings.json` (31 findings: 10 critical, 19 major, 2 minor).
Each finding was checked again on the page image (`work/tools/view.py`) before it was applied. Fixes were made in the builder scripts, the builders were re-run, and the doubts sections in `data/notes/T07, T10, T11, T12, T13, T14, T15.md` were updated.

**Result: 30 applied, 1 partial (014), 0 rejected outright.** Within 014, two of the reviewer's specific claims were rejected on the image evidence; a different correction to the same circuit was applied instead.

Validation:
- Every regenerated JSON file loads.
- `npm run data` passed.
- `npm run typecheck` gave 0 errors, both overall and in schematics/signal/boards/how-it-works.
- check and build were not run, as instructed.

## Per finding

| id | sev | status | where / note |
|---|---|---|---|
| 001 | crit | applied | `T13-build58*.py` → p58. SW701 (VZ075500, safety) is the MAIN 4 Ω/8 Ω speaker-impedance selector (Canadian model only). It has two isolated poles: W701 and W702 go to CB701 (8 Ω, RE) in one position and to CB702 (4 Ω, BE) in the other. W701 and W702 must never be joined. The switch record now has `safety:true`. T13.md doubt resolved. |
| 002 | crit | applied | `T14-b2.py` → p60. R337/R348 are 18 kΩ, not 10 kΩ. The current detector senses across both outer ends of the dual 0.22 Ω (R336 → Q317 base, R340 → Q317 emitter); the centre terminal is the output. |
| 003 | crit | applied | `T15-b1/b2/b3.py` → p61. CB305 pins are now the MAIN-end numbers (MAIN pin = 22 − FUNCTION CB1 pin) and a `mateMap` field was added. PRI = CB305-6 / CB1-16 / CPU 65. PRD = CB305-2 / CB1-20 / CPU 31. |
| 004 | crit | applied | `T12-merge.py` → p57. CB3/CB5/CB6 `pin` = N+1−drawingPosition, and `drawingPosition` is kept. CB3: +10 = 1, PRV2 = 4, +5V = 10. CB5: E = 1, +15 = 15, −15 = 16, CET = 19. CB6: −5V = 1, CLK = 12. Discrepancy kept: the two sheets disagree about the far end of cable #6. |
| 005 | crit | applied | `T07-p1/p3/p5` → block-diagram. The `supplyLinks` are now ±B1 → main L/R, centre, rear L/R (+47.7/−47.6 V, p61) and ±B2 → front L/R only (+27.2/−27.3 V, p60), at high confidence with the schematic as source. The rail terminals got `serviceValue`/`feeds`. The rect-b and main-transformer safety text and the power-on path were rewritten. "±60–70 V" was already absent from the data. |
| 006 | crit | applied | `T14-finish.py` → p60. The 17 VIDEO safety transistors (Q104, Q301–Q309, Q310A/C, Q312, Q313, Q314A/C, Q316) now carry `safety`, `partNo`, `partsListDesc`, `allowedRanks`, `markets` and `safetySrc` (p77). The builder asserts the count is 17, and `_doc` describes the fields. |
| 007 | crit | applied | p61. The instruction to lift a DC-sense resistor and run is gone. The check now measures PRD (0.4 V) and the amplifier-side ends of R486/R466/R465/R531–R534. Any lifting is done unpowered and discharged, and the part is refitted. |
| 008 | crit | applied | p61. `PARTS_CLASS`: R111/R383/R384/R440/R480/R481 are R.CAR.FP (fire-proof); R382/R439/R441/R482 are R.FUS. The role and legend text were corrected. |
| 009 | maj | applied | block-diagram. IC30 section 2 (5/6/7 → SI1) = C/LFE (C/S in Pro Logic). Section 3 (11/10/9 → SI2) = SL/SR (Lt/Rt in Pro Logic). The centre paths now use sw-ic30-b and the rear paths sw-ic30-c; the Pro Logic surround branch uses sw-ic30-b (C/S). **Manual discrepancy recorded:** the YSS249 pin table (p33) labels SDO1/SDO2 the other way round. The p56 YSS214 table and the p55 DTSO arrows agree with each other, so they are followed. |
| 010 | maj | applied | block-diagram. FRONT/REAR LEVEL (IC8/IC9) are enabled by CEL2 (CPU pin 72) and CENTER/SUB (IC6/IC7) by CEL1. The IC3/4/5 link to CEL2 is now confirmed from the printed labels (high confidence). |
| 011 | maj | applied | p61. The fan readings are the printed OFF state (Q101 base/emitter 27.0 V, FAN+ 0 V, Q102 collector 26.9 V). |
| 012 | maj | applied | p61 + T15.md. BL (CB101) is the centre tap; R102/R103 form an averaging sense node, not a tap. |
| 013 | maj | applied | p60. +5M goes to FUNCTION CB4 pin 10, with `farEnd` DSP(3) CB901 pin 4. |
| 014 | maj | **partial** | p60. **Rejected:** R319/R330 (680 Ω R.FUS) are not a separate shunt from the negative supply; they are the lower leg of the Vbe-multiplier divider in series with VR301/VR302. **Rejected:** R305 does not feed the R306/R317 junction. **Applied instead:** the input-pair tail is fed through 12 kΩ from a 12 V zener node (R305 3.9 kΩ from +B2 into D301 MTZJ12C + C304); R317 330 kΩ goes to the output. The fusibleResistors role text for R319/R330 was corrected. |
| 015 | maj | applied | `T10-build-p55.py`. The DTS control link, reset and serial clock come from the DSP (1) sub CPU IC1 HD6473257P via CB7, not from the main microprocessor. All references were fixed. |
| 016 | maj | applied | `T13-build59b/c.py`. R838/R839 are HV453330 R.CAR.FP 3.3 Ω flame-proof series resistors, not fuses. R852/R859 were corrected the same way. |
| 017 | maj | applied | p57. The `SUPPLY_AT` anchors for the IC6–IC9 VCC/VDD/VEE pins were checked with an overlay. |
| 018 | maj | applied | p56. The CB8↔CB6 mate is matched by signal name and no permutation is claimed. The far-end conflict is noted (medium confidence). |
| 019 | crit | applied | block-diagram. `line-filter-1/2` → `ac-outlet-switched` / `ac-outlet-unswitched` (TE101, J/U/C/R/T models, p60). The real interference capacitor, C104 0.01 µF/275 V across RY101, is described. The power-on text now says the unswitched outlet is live in standby. The site's `signal/model.ts` got display names for these blocks. |
| 020 | maj | applied | block-diagram. '+10' is marked unregulated (about 9.0 V). '+5D' maps to the service names +5D1 (IC206, 5.2 V) and +5D2 (IC205, 5.0 V). '−5D' maps to '−5V' (IC204), and the notes say there is no −5D test point. Block-diagram labels are kept as transcription. |
| 021 | maj | applied | block-diagram. The `center-none-phantom` path has a new technician text and a `servicePath`: IC19-7/C231 → R276/R283 → C240/C241 → R286/R293 → IC5 5→6 and 26→25 → IC22 pins 2/6. The beginner text says a fault in the IC5 branch can lose the phantom centre while the centre output stays normal. |
| 022 | min | applied | p54. The feedback has two film capacitors per channel plus C427/C428 220 µF. |
| 023 | maj | applied | p55. The boot sequence is now marked as inference (confidence low). The permanent "ROM off" claim was removed; the static ROM_CS/RAM_CS readings are kept as printed. |
| 024 | min | applied | p56. IC32–IC35 anchor on the upper section, with both halves listed in `sections`. R244 was moved to [3780,2150]. |
| 025 | maj | applied | p59. IC801/803 are SIP-8 (single-row inset). The reviewer's p54 evidence crop showed a table, but the p59 inset alone supports the finding. |
| 026 | maj | applied | p60. R206–R209 are R.MTL.FLM safety parts (VP939700/VP939500), not designed to burn open like a fuse. |
| 027 | crit | applied | p61. The instruction to apply external 12 V to the fan was replaced by signal-only checks. The motor is tested only with the set off, unplugged and discharged, CB108 disconnected, and on the motor side only. |
| 028 | maj | applied | p61. The factory hint (p11) is quoted on its own. The text now says the manual gives no unplug sequence and no 47.1 V criterion, that the detectors must be monitored during the event, and that W311 is changed only unpowered. Confidence: medium. |
| 029 | maj | applied | p56. IC9 4/5/24/25 ↔ IC16 1/14/8/7 via R108/R106/R111/R109. |
| 030 | maj | applied | p54. The failure modes were rewritten: R476/R475 are fire-proof parts, and the outputs are AC-coupled at FUNCTION C112–C117, so no static DC can reach a speaker. |
| 031 | maj | applied | p56. IC22 is now fully recorded; pin 5 is printed 7.6 V and kept as printed. IC23 is partial (pins 4/5 missing). IC24 pins were added. |

### Other doubts recorded (not raised by the reviewer)

- p56 / T11: CB7↔CB10 (cable #7) is still recorded as pin n ↔ 13−n. It has not been checked independently and is flagged as unverified in T11.md.
- The FUNCTION CB4 double-circle (pin-1) marker sits at FAN, which contradicts the cable-end numbering. The cable-end numbering is followed (the 013 `farEnd` note).
- IC22 (p56) pin 5 is printed 7.6 V on a 5 V logic input. It is kept as printed.

## Needed elsewhere (files I was not allowed to edit)

1. **Fan test safety** (`site/src/features/troubleshoot`, `guides`, `diag`; `data/synth/journeys.json`, `troubleshooting.json` via `work/tmp/syn_build.py`). Any fan or motor check must say: *"Measure only the signals (FAN DAC at FUNCTION CB4/CB901, FAN+/FAN− at CB108) with the set running. Never apply an external voltage to the fan while it is connected to MAIN (3). To test the motor itself: switch off, unplug, discharge, disconnect CB108, and test the motor side only."* The schematic's printed fan readings are the OFF state (Q101 27.0 V, FAN+ 0 V). `journeys.json:7472` ("Measure the voltage at the fan plug … when warm") is fine; add the CB108-disconnect rule wherever a motor test appears.
2. **DC-sense resistor warning** (troubleshoot, guides, diag, safety). Wording: *"Do not lift a DC-sense resistor and power the amplifier to find a channel. Measure PRD (0.4 V printed) and the amplifier-side ends of R486/R466/R465/R531–R534 instead. If a part must be lifted, do it unpowered and discharged, and refit it before power is applied again."*
3. **SW701 / W701 / W702** (safety, parts, specs, tools/BenchTools impedance text, guides). *"SW701 (VZ075500, safety part) is the MAIN-amplifier 4 Ω/8 Ω speaker-impedance selector (Canadian model). It has two isolated poles. W701 and W702 are separate leads, switched between CB701 (8 Ω, red) and CB702 (4 Ω, blue). They must never be joined."* Not a mains tap switch.
4. **17 VIDEO safety transistors** (`parts`, `safety`). Q104 (RT only), Q301–Q309, Q310A/C, Q312, Q313, Q314A/C and Q316 are safety-marked in the p77 parts list. Replace only with the listed part number and rank. `schematic-p60.json` transistors now carry `safety`, `partNo`, `allowedRanks`, `markets` and `safetySrc`.
5. **Resistor classes** (parts, safety). On MAIN, R111/R383/R384/R440/R480/R481 are **R.CAR.FP fire-proof carbon film**, not fusible; R382/R439/R441/R482 are R.FUS. On VIDEO, R206–R209 are **R.MTL.FLM metal film** (VP939700 4.7 Ω 1 W, VP939500 1 Ω 1 W) safety parts, and do not "burn open like a fuse". R838/R839 (TONE CON) are R.CAR.FP 3.3 Ω, not fuses. R476/R475 (p54) are HV455100 fire-proof.
6. **CB305 pins** (diag, troubleshoot, `data/synth/journeys.json:2816`, `:3845`). `journeys.json:2816` says "PRI … (MAIN CB1 pin 16)". Should read: *"PRI (FUNCTION IC1 pin 65) arrives on FUNCTION CB1 pin 16 = MAIN CB305 pin 6."* Line 3845: *"PRD (IC1 pin 31) from MAIN CB305 pin 2 → FUNCTION CB1 pin 20."* General rule: MAIN CB305 pin = 22 − FUNCTION CB1 pin.
7. **B1/B2 rail assignment** (safety, specs, how-it-works synth). The existing texts in `safety/SafetyPage.tsx:382`, `specs/NoticesPage.tsx:61` and `journeys.json:2673` are already correct (±47.7 V MAIN amps, ±27.2 V front effect). Keep them as they are. Anything that says both rails feed every amplifier is wrong.
8. **AC outlets** (safety, specs, troubleshoot). The block-diagram "line filter" capacitors were really the rear AC outlets (TE101; one unswitched on AC2, two switched on AC4; J/U/C/R/T models). *"The unswitched AC outlet is live whenever the amplifier is plugged in, including standby."* The mains interference capacitor is C104 0.01 µF/275 V across the RY101 contacts. `parts/model.ts:534` already names C104 correctly.
9. **Low-voltage rail names** (diag, troubleshoot, adjustments). Use the service-sheet names for measurements: +5D1 (IC206, 5.2 V), +5D2 (IC205, 5.0 V), −5V (IC204, −4.8 V), +5V (IC203, 4.8 V). '+10' is unregulated, about 9.0 V. There is no −5D test point.
10. **IC30 / YSS249 / YSS214 channel labels** (`site/src/features/ics`, `data/manual/ics-b.json` YSS249 pins 45/46, `data/synth/how-it-works.json`). The YSS249 pin table (p33) prints SDO1 = LS/RS (Lt/Rt), SDO2 = C/LFE (C/S), but the board wiring plus the YSS214 input table (p56) give SI1 = C/LFE (C/S), SI2 = SL/SR (Lt/Rt). Keep the IC-data text as printed and add a discrepancy note pointing to p56. Troubleshooting for "no centre in AC-3" should look at YSS249 pin 46 → IC30 pin 5 → 7 → YSS214 pin 36.
11. **CEL2 fan-out** (`data/synth`). Already correct: IC3/IC4/IC5/IC8/IC9 and IC901 CELB. Nothing to change.
12. **DTS control source** (ics, diag, synth). The DTS decoder is controlled, reset and clocked by the DSP (1) sub CPU IC1 HD6473257P (pins 22–27, 43–45, via CB7/CB301), not by the FUNCTION main CPU.
13. **CENTER NONE / phantom centre** (troubleshoot, guides). *"Phantom centre lost but a connected centre speaker plays normally"* → check IC5 (LC78213) pins 5→6 / 26→25, R286/R293 and C240/C241. The fold-down is taken after the centre level control, so the centre level setting also changes the phantom centre.
14. **W311 test** (troubleshoot, diag). There is no manual-backed "unplug W311 and look for 47.1 V" procedure. W311 carries ±B2, FLI/FRI, FL/FR and PRI; unplug it only with the set off and discharged. Watch the detectors during the fault event; a post-trip static reading proves nothing.
