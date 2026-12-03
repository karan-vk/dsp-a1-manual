# SYNTH-diagnosis: diagnosis wizard, repair journeys, symptom map

Outputs (all built by `work/tmp/syn_build.py` from `syn_common.py`, `syn_tree.py` and `syn_journeys.py`, then validated):

| File | Contents |
|---|---|
| `data/synth/troubleshooting.json` | 21 entry points, 144 nodes (80 questions, 64 outcomes), 40 causes, 5 tiers |
| `data/synth/journeys.json` | 25 guided journeys, 190 steps |
| `data/synth/symptoms.json` | 6 existing symptom ids mapped, 17 new ids proposed |

## Validation (done in the build)

- Every `answers[].next`, outcome `journey`, `alsoSee` and `ifNotFixed`, every journey `ifNotFixed`, `wizardEntry`, and symptom `node`/`journeys` resolves.
- Every cause named in `raises`/`lowers` exists.
- Every node is reachable from an entry point, and every journey is reached from at least one wizard outcome.
- Each question has 2–4 real answers plus "Not sure". The one exception is `q-off-history`, marked `readingList: true`: it lists the five possible display readings plus "could not read it", matching the Troubleshoot artboard.
- Provenance rules:
  - Every node, cause and step has a provenance kind.
  - `derived` and `general` records carry a basis and confidence.
  - `external` records carry a URL with `&t=`.
  - `manual` records carry a src.
- No `null` values. All three files load with `json.load`, use a 2-space indent and real Ω/µ/± characters.

## Coverage

**Entry points (owner's words)**
- **Power:**
  - won't turn on;
  - turns on then off;
  - I PROTECTION, PS PRT, DC PRT, TMP PRT;
  - smells or smokes (urgent: goes straight to a stop outcome).
- **Sound:**
  - no sound from some or all speakers;
  - main L/R silent;
  - one channel or pair silent;
  - distortion or hum;
  - digital / Dolby Digital / DTS / AC-3 RF;
  - DSP effects wrong;
  - noise or crackle on controls.
- **Front panel:**
  - display flicker / blank line / dim / garbled;
  - forgets settings;
  - buttons or remote dead.
- **Other:**
  - video or on-screen menus;
  - after refurbishment;
  - stored for years;
  - not sure (triage).

**Order of checks.** Each branch starts with look-and-listen and settings checks (MUTE, TAPE 2 MON, headphones, SET MENU 1A/1D/1E/1F/9/12). It then goes to DIAG: opening message and protection history, menus 1, 2, 3, 6, 7, 9, 10 and 11. Next come the MAIN IN coupler swap and the PRE OUT listen. Meter and technician checks come last. `tier` on each question says which of these levels it needs.

**Journeys**
- **The three video repairs**, each cross-checked against the manual data:
  - `j-display-flicker`: DSP (3) · V901 joints;
  - `j-settings-forgotten`: FUNCTION · C21;
  - `j-main-lr-silent`: FUNCTION · IC5 LC78213;
  - plus `j-display-second-line` (CEL2 → CELB of DSP (3) · IC901).
- **Protection:** `j-protect-i`, `-ps`, `-dc`, `-tmp`.
- **Procedures:**
  - `j-idling-current` (with the R445/R511 erratum);
  - `j-first-power-up`;
  - `j-opening-unit`;
  - `j-clean-controls`;
  - `j-speaker-relays`;
  - `j-no-digital`;
  - `j-fan`;
  - `j-fuses`;
  - `j-diag-mode` (every menu).
- **Branch endings:**
  - `j-wont-turn-on`;
  - `j-one-channel-silent`;
  - `j-hum`;
  - `j-buttons-remote`;
  - `j-display-dark-dim`;
  - `j-effects-wrong`;
  - `j-video-osd`;
  - `j-after-refurb`.

**Symptom ids**
- Existing ids, from `site/src/lib/symptoms.ts`, which was not edited:

  | Id | Starts at |
  |---|---|
  | `shuts-off` | `q-off-1` |
  | `no-digital` | `q-dig-1` |
  | `no-ac3` | `q-dig-ac3` |
  | `no-pro-logic` | `o-pl` |
  | `no-effect` | `q-fx-1` |
  | `other` | `q-triage` |

- New ids proposed in `symptoms.json → new`. The site owner decides whether to add them to `symptoms.ts`:
  - `wont-turn-on`, `i-protection`, `ps-prt`, `dc-prt`, `tmp-prt`;
  - `no-sound`, `main-lr-silent`, `one-channel`, `distortion-hum`;
  - `display`, `forgets-settings`, `controls`, `noise-controls`;
  - `video`, `smoke`, `stored-unit`, `after-refurb`.

  The four protection ids carry `protection` set to the diag.json display id.

## Reasoning choices

- **Time and cost are words, never figures.** Examples: "An afternoon", "Low: one capacitor". The only money figures come from the video: about US$12 in total, and about US$5 per LC78213, both from 2014. They carry `kind: external` with a timestamp. Time bands are `general`, low confidence.
- **Capacitor discharge: measure, don't wait.** The manual prints no discharge time, and the MAIN sheet extraction warns about the 27000 µF reservoirs. So the safety block says to measure the +B1/–B1 rails to near 0 V rather than wait a set time.
- **Video claims kept only after cross-checking:**
  - FUNCTION · C21 = VU545000, 47000 µF 5.5 V (parts p63). It sits on +5BU at IC1 pin 8.
  - FUNCTION · IC5 = XP896A00 LC78213 (parts p64). Its jobs: main L/R mute (Q105–Q108), the MAIN LARGE/SMALL high-pass filter, FRONT MIX, and CE = CEL2.
  - C21 and IC5 are adjacent on the FUNCTION board drawing (p45).
  - CEL2 also enables DSP (3) · IC901, the lower display row, via CB4 → CB901 → R926 → CELB.
  - 138 display pins (display.json) and 27 boards (PCB drawings) both check out.
  - DSP · IC5 is a different chip (the YSS249). Every mention is board-scoped.
- **The video stays the only source for:**
  - the order of disassembly;
  - the extra screws (one front-panel screw, two under the controls cover, one into DSP (3));
  - the cable ties;
  - the FUNCTION ribbon cable that should not be unplugged at its far end.

  These appear as step tips with `kind: external`, never as manual fact.
- **Speaker relay mapping:** RY301 main L/R, RY302 centre, RY303 front L/R, RY304 rear L/R. The block diagram's relay column and the MAIN sheet's `relays[]` agree. The MAIN extraction marks the coil-to-contact links as derived, medium confidence (read from dashed mechanical-link lines). I carry that confidence.
- **I PROTECTION.** The channel detectors (Q340, Q339, Q355, Q375, Q376 → Q356 → PRI; front on VIDEO (5) via W311) come from `schematic-p61.json protection.PRI`. The CPU sees one OR'd line, so the journey says it cannot tell which channel tripped.
- **PS PRT.** The PRV1 network uses the B2 mid-point (R102/R103) after F101/F102, plus VP. The PRV2 network on the VIDEO sheet sums ±15, ±5 V, +5D1, +5D2 and the YE mid-point. "A single blown MAIN F101/F102 gives PS PRT" is the MAIN extraction's own derived reasoning (medium). The journey therefore checks those two fuses early.

## Dependence on sheets that were still being extracted when this task started

When I started, pdfPages 56, 59, 60 and 61 and the T07 block diagram were still being extracted. I worked from my own crops of `work/pages/full/p-60.png` and `p-61.png` (in `work/tmp/SYN-p6*.png`). Before building, `schematic-p56/p59/p60/p61.json` and `block-diagram.json` appeared, so I re-checked every claim against them.

**Results of the re-check**

| Claim | Result |
|---|---|
| ±B1 = +47.7 / –47.6 V; D101 D15XB20 (RBV1306 U/C); C111/C112 27000 µF 71 V | Confirmed (`supply-b1`) |
| ±B2 = ±27.2 V from CB104 VI winding → F101/F102 → D102 D3SBA20; C113/C114 4700 µF 45 V | Confirmed (`supply-b2`). B2 also feeds the relays, the fan and the –15 V muting supply. |
| Fan: IC1 pin 37 FAN → CB4 13 → DSP (3) CB901 → W901 → MAIN (3) CB109 → Q102/Q101 → CB108 | Confirmed (`fan-control`) |
| –VP: Q103 2SB1375 from –B1, about –31.7 V; filament AC 6.9 V via R112 | Confirmed (`vp-regulator`, `fl-filament-and-cb109`) |
| DC detect: D321/D322/D323 clamp, C385, per-channel resistors to a common bus | Confirmed (`protection.PRD`); resistor list added to `j-protect-dc` |
| Speaker relays: RY301–RY304 mapping, driven by SRY → Q361 → Q362/Q363 | Confirmed (`relays[]`, `speaker-relay-drive`) |
| MAIN F101/F102 ratings | Corrected to 4 A 125 V for J/U/C and T4.0 A 250 V for the rest. The parts list's "125A" is a misprint. |
| VIDEO F102 / F101 ratings | Corrected from `schematic-p60.json fuses[]`: F102 12 A 250 V (U/C/R/T), 12 A 125 V (J), T5 A (A/B/G); F101 T5 A (R/T), T2.5 A (G), not fitted on J/U/C/A/B |
| Standby chain T101 → D101 → C101 → +MB; PRY → Q101/Q102 → RY101 | Confirmed (`standby-supply`). R/T route +SUB via VIDEO (8). |
| TH601 PTH9M04BE471 on the heat sink → W601/#61 → FUNCTION CB13 | Confirmed (`heatsink-sensor`); the extraction calls it a PTC thermistor |
| Low-voltage regulators IC201–IC206 and the PRV2 network | Confirmed (`ps-*` regions) |
| OSD IC12 M35013, waveform point ⑧ at pin 16 | Confirmed (`osd-superimpose`) |

**References re-pointed.** The `sch-main-*` and `sch-video*` references now use the extracted region bboxes. Their provenance changed from derived to manual where the claim is a transcription.

**Still mine, so re-check if those files change:**
- the `blk-*` bboxes, which are my own crops of pdfPages 40–41, not node bboxes from `block-diagram.json` (see doubt 9);
- the open-lead TH601 inference (doubt 1);
- the dim-bulb PS PRT caution (doubt 4).

**Parts on pages beyond 77.** Parts read from pdfPage 78 (TONE CONTROL) and from mechanical p82 carry pdfPage + bbox. Only p82 gets a manualPage (96, from the extraction); p78 gets none, because the +12 offset is only confirmed for p62–77.

## Open doubts

1. **TMP PRT and an open sensor.** TH601 is a PTC fed from +5 V (TH1) into THM, with 100 kΩ to ground on FUNCTION. By that circuit, an open sensor or lead pulls THM low, reads as "hot" and trips TMP PRT. diag.json transcribes the DIAG text as "above 40 % = detection system suspect". That would fit a shorted sensor, not an open one. Both readings are shown in `o-tmp-sensor` (technician text) and `j-protect-tmp`. Medium confidence; a measurement on a real unit would settle it.
2. **Where the temperature is sensed.** The DIAG text says the D101 heat sink on MAIN (3) for J/U/C models and the power-amp heat sink for R/T/A/B/G. No sensor is drawn next to D101 on the MAIN sheet; only TH601 on the VIDEO sheet exists. Unresolved.
3. **Video disassembly vs the manual.** The video takes the bottom panel off first, cuts three cable ties, and finds four screws the manual does not list. The manual's procedures 1–3 are kept as the main steps, with the video's tips attached.
4. **Dim-bulb first power-up.** A series lamp may lower the supply voltages enough to cause a false PS PRT. This is my inference from the PRV window, not printed in the manual. The journey says to treat a PS PRT seen only on the lamp as unproven.
5. **One blown B2 fuse → PS PRT.** This is derived (MAIN extraction, medium). If wrong, `j-protect-ps` still lists the fuses among the checks, just not first.
6. **Relay coil-to-contact assignment.** Medium confidence: read from dashed lines on both the MAIN sheet and the block diagram.
7. **Line 2 of the display.** Besides FUNCTION · IC5, the other CEL2 chips (IC3, IC4, IC8, IC9) could cause the same symptom. That is reasoning from the schematic, not a reported case.
8. **Thin evidence:**
   - `j-speaker-relays` and `j-hum` rest on general practice. The manual does not report relay ageing or hum for this model.
   - No `data/research/known-faults*.json` or `refurbishment.json` existed, so the only first-hand external source is the one video. Each video repair is labelled "moderate".
9. **Block-diagram crops.** The `blk-*` references were cropped by me from the page images before T07 finished. They should be re-pointed to `block-diagram.json` node ids or bboxes when the site links into the block-diagram viewer.
10. **C21 retention time.** The manual does not specify it. The journey's test ("survives several days unplugged") comes from the video.
11. **Fan behaviour.** When the CPU raises fan speed is not documented. The printed 27.0 V at Q101 may be at full drive or fan off; the sheet does not say.
12. **MAIN IN exists only for main L/R and centre.** For front and rear, the split test is "listen at PRE OUT" with another amplifier, which is less convenient for beginners.
