# DSP-A1 service-manual verification · astra-A

**33 findings across 19 files. 9 critical, 21 major and 3 minor.** The incorrect default bias references, regulator pinouts and MAIN fuse specifications can change what someone probes or installs. The leakage and DIAG instructions add hazards even where the underlying service-page text was copied accurately.

## Critical findings

- **astra-A-001 · adjustments.json** — Two default bias test points identify unrelated components. Set the operational testRefs to R445 (CENTER, MAIN VR305) and R511 (REAR L, MAIN VR301). Preserve R455/R551 and the original testPoint wording in explicitly printed-only fields. Name the corrected references in both procedures and use one outer lead and the common center of each dual resistor.
- **astra-A-002 · adjustments.json** — Bias instructions postpone fault checks until after adjustment. Separate the warm acceptance condition from initial monitoring. For a qualified bench check, attach insulated clips with the unit unplugged and stored voltage verified discharged. Monitor bias from power-up. Stop and isolate on zero, rapid rise or a gross abnormality and check the setup or repair before trimming. Re-isolate and verify discharge before each clip move. Identify these precautions as added bench guidance.
- **astra-A-003 · parts-b.json** — U.S./Canada MAIN fuse voltage is stored as 125 amperes. Store current 4 A and voltage 125 V in the usable fields. Keep the 125A typo in printed data, cite page 61 as confirmation and retain the listed Yamaha part VU079100. Keep the VIDEO fuse records board-qualified.
- **astra-A-004 · parts-b.json** — Five markets lack the time-delay specification for the MAIN fuses. Add the market-table marking and fuse characteristics to both records. Preserve both part codes with their respective sources and flag replacement identity for Yamaha service-part confirmation. Do not present an arbitrary 4 A/250 V fuse as a verified replacement.
- **astra-A-005 · semiconductors.json** — Negative regulators have mirrored physical leads in the front-view description. Supply a separate physical front-view pin map with leads down, left to right 1 COMMON, 2 INPUT, 3 OUTPUT. Preserve the page 53 numbers, positions and drawing only as the printed artwork. Remove the unsupported explanation of how the discrepancy arose.
- **astra-A-006 · semiconductors.json** — Positive regulator pin numbers 1 and 3 are interchanged. Publish front view, leads down, left to right 1 INPUT, 2 COMMON/GND, 3 OUTPUT. Retain the printed numbering in a separate facsimile field. Mark the discrepancy wherever pin numbers are presented for testing or installation.
- **astra-A-007 · diag.json** — Menu 2 invites listening across tests that can output undecoded noise or elevated levels. Place the warning in the summary before the first test. Specify an appropriate analog or PCM signal for CDSP DIRECT and qualified bench measurements at PRE OUT for high-gain tests with loudspeakers disconnected. A failed route identifies a section to investigate. Verify power, clock, signals and connections before condemning an IC.
- **astra-A-008 · overview.json** — Safety-part substitution is reduced to matching a rating and approval. Require the specified Yamaha part or a replacement verified to meet all safety-critical specifications of the original. Keep board and market restrictions. Remove the shorter substitution criterion.
- **astra-A-029 · overview.json** — Leakage procedure tells the reader to reverse a polarized wall plug. Retain both test polarities. Specify a qualified service bench and an approved leakage tester or test arrangement that provides polarity reversal as designed. Do not reverse, force or modify the polarized plug or defeat its protective features.

## Major findings

- **astra-A-009 · diag.json** — The protected bridge rectifier is identified as the temperature sensor. Page 11 describes the monitored heat sink at the diode bridge on J/U/C. The U/C parts entry identifies D101 as a safety-marked RBV1306 bridge rectifier. Page 60 separately depicts TH601, a thermistor on VIDEO (9), wired toward FUNCTION. The scan alone does not establish its precise mounting on every market variant.
- **astra-A-010 · diag.json** — A stored overcurrent message is treated as proof of a present internal fault. The I PROTECTION example is history-only. The page 11 box explicitly describes displaying an old event during service even when no abnormality exists. The evidence of a new trip is a fresh immediate shutdown, not seeing the same saved text.
- **astra-A-011 · ics-a.json** — A THM reading above 40% is presented as a sensor failure. Menu 9 gives THM normal 6–40%, shutdown below 5%, and says only that a detection-system abnormality is possible above 40%. Responding to a single high reading by replacing a sensor is unwarranted.
- **astra-A-012 · ics-b.json** — A DC reading on the PLL loop filter is treated as proof of lock. Page 33 identifies pin 19 as the filtered PLL input connected to CPO. It provides no lock-detect criterion there. An average control voltage cannot demonstrate the clock is locked to the reference.
- **astra-A-013 · internal-view.json** — Six external-decoder input jacks are called outputs. The page 8 key gives the board identity. The rear-panel drawing groups the six sockets under EXTERNAL DECODER INPUT. These are the receiver’s inputs for the external decoder’s outputs.
- **astra-A-014 · internal-view.json** — Three four-pin regulators are described as three-terminal devices. Page 60 numbers four actual pins on IC203, IC205 and IC206. The page 77 parts table identifies all three as PQ05RF1, and page 53 gives its fourth lead as VC.
- **astra-A-015 · internal-view.json** — The entire VIDEO (6) board is described as being at mains voltage. VIDEO (6) also includes the isolated standby-transformer secondary, marked 11.3 VAC, its rectifier and the low-voltage relay control. The mains primary and switched power paths are on this same board.
- **astra-A-016 · rear-panels.json** — The B-model convenience outlet is identified as a British three-pin receptacle. The stylized panel outline does not establish a third electrical contact or compatibility with a British mains plug. Mechanical ref 13 lists VJ775000 for B as AC OUTLET 2P. The B-panel rated output is 100 W maximum.
- **astra-A-017 · rear-panels.json** — The left-position front-effect minimum is unresolved in the repair data. The service-panel lettering is tiny. Yamaha’s DSP-A1 owner’s manual, printed page 20, explicitly gives 6 Ω minimum per front-effect speaker for the left position, and 8 Ω for the right position.
- **astra-A-018 · specs.json** — Headphone fault tracing starts at the wrong amplifier. Page 5 specifies 0.2 V into 8 Ω and 100 Ω output impedance. Page 59 shows a dedicated headphone amplifier, IC804 NJM4556AL, feeding HL and HR via the two 100 Ω resistors R860/R861.
- **astra-A-019 · specs.json** — The subwoofer filter is described as removing every frequency above 90 Hz. Page 5 gives a 90 Hz cutoff and a 24 dB/octave slope. Output above the cutoff is expected and progressively attenuated.
- **astra-A-020 · specs.json** — Audible noise is used as a pass/fail SNR test. Page 5 specifies IHF-A weighting, a shorted input and separate reference conditions and limits. Listening conditions, gain and transducer sensitivity are uncontrolled in the proposed test.
- **astra-A-021 · set-menu.json** — BOTH is described as duplicating the LFE channel to the main speakers. Page 7 lists SW, MAIN and BOTH without spelling out the routing. Yamaha’s owner’s manual specifies that SW and BOTH send LFE and redirected bass to the subwoofer. With LARGE mains, BOTH additionally duplicates low bass originating in the main channels to the subwoofer.
- **astra-A-023 · overview.json** — The leakage-current acceptance limit is described as harmless. Page 3 sets a maximum leakage-test result for the specified 120 V models and measuring network, with both plug polarities. It gives no general harmless contact-current threshold.
- **astra-A-024 · overview.json** — A generic ±60–70 V figure is presented as the amplifier’s operating rails. The warning on page 2 gives no rail voltages. The power-stage schematics show examples near +47.7/−47.6 V on the main channels and +27.2/−27.3 V on front effects. These are schematic operating points, not universal maxima for all selector positions.
- **astra-A-025 · display.json** — The VFD safety paragraph declares a voltage harmless and gives unsupported power-amp rails. Pages 23–24 describe tube geometry and connections. The display schematic gives VP near −31.4 V relative to circuit common and a separately biased filament. The main and front-effect schematics show different power-stage readings. The numeric readings do not establish a blanket contact-safety judgment.
- **astra-A-026 · disassembly.json** — Structured shortcuts override the manual’s numbered removal sequence. Page 8 explicitly specifies numbered order. Page 9 illustrates intermediate disassembly, including an already-removed front panel. These drawings do not establish the physical minimum for separate access operations.
- **astra-A-027 · parts-d.json** — Lead spacing is offered as a way to choose resistor wattage. Page 90 places both the HF45 ¼ W and HF85 ⅙ W families above the same 5 mm lead-pitch drawing. A 5 mm pitch does not resolve the wattage column.
- **astra-A-030 · specs.json** — Yamaha documents two different loads for the same R/T maximum-power figures. Service page 5 prints 8 Ω for all four entries. The owner’s manual explicitly identifies the China and General models and prints 6 Ω for the same power and distortion figures, with both channels driven. Which figure Yamaha intended as the acceptance load is unresolved.
- **astra-A-031 · specs.json** — Recorder impedance and subwoofer reference levels differ across Yamaha manuals. Service page 5 prints those values. The owner’s manual specifies 150 mV/1.5 kΩ for REC OUT and, with EFFECT OFF, 1.2 V split and 2 V mono, both at 1.2 kΩ. The service table omits an effect condition for these rows.
- **astra-A-033 · overview.json** — An installed part is treated as authoritative when it disagrees with the manual. Yamaha acknowledges production changes and directs service personnel to its distributor’s Service Division if a discrepancy appears. An installed part could also be a prior incorrect replacement, including at a marked position.

## Minor findings

- **astra-A-022 · set-menu.json** — Yamaha confirms that the repeated Dolby heading denotes DTS SET. Keep the wording printed in the service manual and give DTS SET and 4A LFE LEVEL as the confirmed operational labels. Remove the residual uncertainty about the decoder.
- **astra-A-028 · diag.json** — Two linked records give different primary THM operating-point readings. Use the same qualified schematic annotation in both files, about 1.3 V, final digit faint, or omit the exact value from normal-limit fields. Preserve the documented 6–40% normal band and its 5 V reference.
- **astra-A-032 · rear-panels.json** — The phono-to-line sensitivity ratio is overstated. Use about 60 times as sensitive as an ordinary 150 mV line input, or quote both specified input sensitivities directly.

## File coverage and observed error rates

Each rate counts affected units in the specific audit named in its row. A printed-value check counts a mismatch only when the extraction differs from the service image. An operational check also counts a misleading default, even if it faithfully reproduces a printing error. The severity columns include findings from prose and other cross-checks beyond the stated denominator. Samples were deliberately enriched for safety-related records, so the rates do not estimate the error prevalence of the complete manual.

| File | Critical | Major | Minor | Affected / checked | Audit unit | Coordinate overlays / available |
|---|---:|---:|---:|---:|---|---:|
| overview.json | 2 | 3 | 0 | 0/7 (0.0%) | seven market summaries for mains supply, consumption and outlet limits | 13/95 |
| rear-panels.json | 0 | 2 | 1 | 1/10 (10.0%) | ten minimum speaker impedances across both switch positions, checked against Yamaha’s operating instructions | 33/312 |
| specs.json | 0 | 5 | 0 | 0/75 (0.0%) | printed item values or conditions on service page 5 | 11/110 |
| set-menu.json | 0 | 1 | 1 | 0/28 (0.0%) | printed menu rows including headings, settings and presets | 7/54 |
| dsp-programs.json | 0 | 0 | 0 | 0/30 (0.0%) | printed DSP programs and their populated preset cells | 10/100 |
| internal-view.json | 0 | 3 | 0 | 0/12 (0.0%) | numbered callout identities in the printed key | 5/44 |
| disassembly.json | 0 | 1 | 0 | 0/6 (0.0%) | numbered printed removal procedures / screw groups | 10/83 |
| adjustments.json | 2 | 0 | 0 | 2/7 (28.6%) | operational bias-channel rows, including default references, trimmer, board and limits | 8/60 |
| diag.json | 1 | 2 | 1 | 0/15 (0.0%) | 11 printed main-menu identities and four protection message/timing records | 42/316 |
| display.json | 0 | 1 | 0 | 0/138 (0.0%) | V901 pin number to connection assignments in the printed table | 40/367 |
| ics-a.json | 0 | 1 | 0 | 0/86 (0.0%) | sampled printed pin rows, including additional power and reset rows | 70/582 |
| ics-b.json | 0 | 1 | 0 | 0/99 (0.0%) | sampled printed pin rows, including additional power and reset rows | 62/555 |
| semiconductors.json | 2 | 0 | 0 | 2/4 (50.0%) | regulator package cells checked for usable physical functions and pin numbers | 7/55 |
| parts-a.json | 0 | 0 | 0 | 0/55 (0.0%) | sampled parts or abbreviation rows compared to the scan | 59/572 |
| parts-b.json | 2 | 0 | 0 | 0/165 (0.0%) | sampled printed parts rows including all safety marks | 64/573 |
| parts-c.json | 0 | 0 | 0 | 0/116 (0.0%) | sampled printed parts rows including all safety marks | 66/631 |
| parts-d.json | 0 | 1 | 0 | 0/29 (0.0%) | sampled printed TONE CONTROL / chip / carbon lookup rows | 33/306 |
| mechanical.json | 0 | 0 | 0 | 0/40 (0.0%) | sampled printed mechanical parts rows including all safety marks | 80/772 |
| remote.json | 0 | 0 | 0 | 0/93 (0.0%) | printed parts rows plus all four ICs’ numbered pins and indicated functions | 60/549 |

## Safety and repair checks

**Idling current.** Page 10 specifies no signal, ten minutes after power-on, and 2.5–6 mV DC on every channel. On the two MAIN L/R channels, measure across either entire single resistor. On the five dual resistors, the inset specifies the middle and one outer terminal. Schematic pages 60–61 resolve which physical stages and components are involved. Each half is 0.22 Ω, giving approximately 11.4–27.3 mA through the measured resistance.

| Channel | Measurement reference | Adjustment | Board |
|---|---|---|---|
| Main L | R333 or R394 | VR304 | MAIN (1) |
| Main R | R334 or R393 | VR303 | MAIN (1) |
| Center | R445 | VR305 | MAIN (1) |
| Rear L | R511 | VR301 | MAIN (1) |
| Rear R | R517 | VR302 | MAIN (1) |
| Front L | R339 | VR301 | VIDEO (5) |
| Front R | R350 | VR302 | VIDEO (5) |

**DIAG.** Page 11 confirms holding SET MENU + and NEXT on the unit while pressing STANDBY/ON. Pages 12–23 were checked against the menu tree, including PRESET INHIBIT, deferred initialization under RESERVED, the display test, test routing and EXIT. The four protection timing records match the scan. The front-panel opening message can show a retained trip in a unit that now stays on.

| Protection | FUNCTION IC1 | Printed behavior | Menu 9 reference |
|---|---|---|---|
| I PROTECTION | 65 PRI | Immediate shutdown. History-only indication. | Digital input. No percentage. |
| PS PRT | 30 PRV | Shutdown after 2 s. A lost display supply can prevent an indication. | 3–20% normal |
| DC PRT | 31 PRD | Shutdown after about 3 s | 1–13% normal |
| TMP PRT | 34 THM | Shutdown on overtemperature. No delay specified. | 6–40% normal, shutdown below 5%, investigate above 40% |

Menu 9 uses 5 V as 100%. The displayed 2%, 0% and 5% on page 11 are example trip readouts. The manual does not establish the exact trip boundary at 5% or give precise PRV/PRD trip and release thresholds beyond its normal ranges. The FUNCTION schematic shows PRV about 0.5 V and PRD about 0.4 V. THM appears near 1.3 V. All three readings depend on operating conditions.

**Mains fuses and safety marks.** The MAIN and VIDEO boards each have F101 and F102. Page 61 gives 4 A/125 V on MAIN for J,U,C and T4.0AL250 for R,T,A,B,G. The conflicting MAIN part-number codes are recorded in finding 004. VIDEO is different. Page 60 shows F101 fitted as T5AL250V on R,T and T2.5AH250V on G. F102 is 12 A/125 V on J, 12 A/250 V on U,C,R,T and T5AL250V on A,B,G. Page 76’s export-market rows and the notes in parts-c agree. The Japanese F102 entry is schematic-only in this parts-list edition.

**Regulators.** With the marked TO-220F face toward the reader and leads down, the negative NJM79M05FA/15FA read left to right as 1 common, 2 input, 3 output. The positive NJM78M15FA reads 1 input, 2 common, 3 output. The other page 53 regulators agree with their manufacturers’ pin functions, including the four-terminal Sharp PQ05RF1. [New Japan Radio NJM79M00 drawing](https://pccomponents.com/datasheets/NJRC-79M05A.pdf#page=1) · [Nisshinbo NJM78M00 drawing](https://www.nisshinbo-microdevices.co.jp/en/pdf/datasheet/NJM78M00_E.pdf#page=1) · [Panasonic AN78N00 drawing](https://www.alldatasheet.com/html-pdf/13501/PANASONIC/AN78N05/406/1/AN78N05.html) · [Sharp PQ05RF1 drawing](https://www.alldatasheet.com/html-pdf/43419/SHARP/PQ05RF1/912/7/PQ05RF1.html)

## Sampling and traceability

Compared the submitted JSON and task notes T01–T06 and T16–T21 against the original 300 dpi page images. PDF pages and rectangles in the JSON use the project’s top-left x, y, width, height convention. Printed table data, service-schematic corroboration, manufacturer data and inferred bench precautions are identified separately in each finding. The comparison examined the extracted safety, beginner and technician guidance alongside the original tables and drawings. Additional independent Yamaha references cover the polarized Canadian plug, speaker impedance, bass routing, group-4 decoder name and specification conflicts. [Yamaha owner’s manual](https://data.yamaha.com/files/download/other_assets/6/313916/DSP-A1.pdf)

**Parts.** A reproducible per-page random sample used seed 5310 and rounded 10% up before adding all marked rows and fuses. Counts by PDF page follow. Page 62 has the abbreviation table. Page 78 includes both the board table and chip lookup. Page 90 contains the carbon lookup.

| File | Pages and rows compared |
|---|---|
| parts-a | 62–66 each 11 |
| parts-b | 67 → 20, 68 → 55, 69 → 68, 70 → 11, 71 → 11 |
| parts-c | 72 → 11, 73 → 11, 74 → 12, 75 → 12, 76 → 15, 77 → 55 |
| parts-d | 78 → 19, 90 → 10 |
| mechanical | 81 → 10, 82 → 20, 83 → 6, 84 → 4. Exploded geometry was also inspected on 79–80. |
| remote | One random page-89 row, expanded to all eight parts records. Circuit, key/code tables, operating illustrations and exploded view were reviewed on 85–89. |

All **200 safety-marked records** were included. Of these, 121 are in parts-b, 59 in parts-c and 20 in mechanical. A second pass matched the actual printed triangle shape in the mark columns along all 1,871 electrical and mechanical board/list rows. At the selected threshold it found all 200 marked rows and one additional candidate on page 70. Visual inspection showed that candidate to be ink around the unmarked C4 row. This tests flags on represented rows and cannot rule out an entirely missing row.

**ICs and coordinates.** Initial pin sampling selected at least 15% per device, plus all identified supplies, grounds, resets and protection rows. An additional pass included initial-clear aliases, mode supply straps, standby and reference pins. The unique counted rows below exclude repeat inspections. The remote schematic’s four ICs and both VFD driver diagrams were checked separately.

| Page range | Device | Unique pin rows checked / total |
|---|---|---:|
| 25–26 | FUNCTION IC1 · HD64F3337YF16 | 29/80 |
| 27–28 | DSP IC1 · HD6473257P10 | 20/64 |
| 29–31 | DSP IC2 · YSS214 | 37/128 |
| 32–34 | DSP IC5 · YSS249 | 29/100 |
| 35–37 | DSP IC6 · PM4007A | 49/100 |
| 38–38 | DSP IC8 · YM3436DK | 11/44 |
| 39–39 | VIDEO IC12 · M35013-076SP | 10/20 |

Coordinate overlays sampled **680 of 6136 distinct source boxes and points (11.1%)** using seed 719, rounded up within file, page and geometry type. Inspection compared the marked image area with the label, including rotated page 6 and the mechanical foldout. No definite misplaced locator was established in these samples. Fine endpoint accuracy on dense linework and all unselected coordinates remain outside that result.

**Patterns.** The service errata become risky when a structured default still carries the misprint and the correct value lives in a note. Several beginner passages also turn a diagnostic clue into a component verdict. Each finding specifies which field, condition or source attribution must change.

**Limits.** This was a document review. No DSP-A1 was energized or measured. The service scans alone cannot establish the equivalence of the two MAIN fuse part codes, the exact sensor mounting for every destination, or which of Yamaha’s conflicting maximum-power and output specifications applies to a particular unit. The normal running voltage of FUNCTION IC1 /RES cannot be certified from its conflicting schematic labels. Faint licensing text, the meaning of VFD “Fd”, every net continuity path, and every non-safety parts row were not independently resolved. The counts above describe the records actually compared.
