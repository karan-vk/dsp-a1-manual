# DSP-A1 manual extraction verification · astra-B

The Canadian transformer selector has two electrically separate outputs. The extracted description joins them. The MAIN protection connector is also numbered from the wrong end, and the block diagram assigns both amplifier rail pairs to every channel. Correct these records before using the extraction for wiring, probe locations or replacement parts.

The review produced **31 grouped findings across nine files, with 10 critical, 19 major and 2 minor**. The FUNCTION sheet’s CEL2 connection and its C21 record both withstand the source check.

## Critical findings

- **astra-B-001 · p58** — SW701 has two isolated moving contacts. The upper common runs to W701, the lower to W702. The dashed line between them is mechanical. The board artwork shows two distinct white leads to MAIN(3). Joining the two wires would short opposite ends of the selected secondary.
- **astra-B-002 · p60** — Both base–emitter resistors read 18K. The two 5.6K sense resistors take signals from opposite outer ends of the dual emitter resistor. The centre terminal is the loudspeaker output. The reported value would change protection sensitivity.
- **astra-B-003 · p61** — The MAIN end has +5M at the double-circle end. Cable #1 on p57 numbers that end 1 on MAIN and 21 on FUNCTION. From +5M the sequence is PRD, P/N, SRY, /FMT, PRI. CB305-16/20 would select audio rather than either alarm.
- **astra-B-004 · p57** — The adjacent cable numerals on the FUNCTION-facing ends of #3 and #6 put 1 at +10 and −5V respectively. For #3, PRV2 is physical contact 4, or seventh from top. For #6, using the drawing index as a physical pin could put a supply on a logic line. On #5, both the local cable numeral 1 and the marked contact lie at E on the right. CET is at the opposite end, contact 19.
- **astra-B-005 · block-diagram** — The five MAIN outputs have +47.7/−47.6 V collectors. The two front effects on VIDEO(5) have +27.2/−27.3 V collectors. Their detector collectors are on a different sense circuit. Both pairs feeding each amp would be a dangerous service assumption.
- **astra-B-006 · p60** — The safety triangles are present on the FRONT amplifier and VIDEO(8) drawings and in the VIDEO parts list. Several identically numbered MAIN parts have different requirements.
- **astra-B-007 · p61** — These are the seven sampling paths upstream of the speaker relays. Lifting the suspect channel’s resistor hides that output’s DC fault from PRD. The drawing and DIAG text give no such live isolation procedure.
- **astra-B-008 · p61** — The half-filled square denotes fire-proof carbon film. R111 is safety-marked HV455100, 100 Ω ¼ W. R383/R384 are HV454470, 47 Ω ¼ W. R382 on the preceding parts-list row is separately identified R.FUS.
- **astra-B-019 · block-diagram** — These represent the rear AC receptacles. The separate TE101 drawing shows one outlet on unswitched AC2, two on switched AC4 and shared AC1 for J/U/C/R/T. The actual safety capacitor C104, 0.01 µF/275 V, spans the RY101 contacts. It is a different connection. The unswitched outlet remains live with the unit plugged in.
- **astra-B-027 · p61** — CB108 FAN+ is directly connected to Q101 and the feedback/protection network. FAN− is circuit return. Nothing on the schematic specifies an external source applied to the assembled board; applying one there can energize board circuitry. The printed off state is 0 V on the fan output.

## Major findings

- **astra-B-009 · block-diagram** — The DSP-1 input table explicitly assigns SI1=C/LFE and SI2=SL/SR for AC-3 and DTS. In Prologic SI1=C/S and SI2=Lt/Rt. The top (SI0) L/R branch is correct.
- **astra-B-010 · block-diagram** — FUNCTION labels IC6/7 CEL1 and IC8/9 CEL2 at their pin 14. IC3/4/5 are labelled CEL2 at pin 13. On DSP(3), R926 leads from CEL2 to lower driver IC901’s CELB.
- **astra-B-011 · p61** — The printed collector/FAN+ is 0 V, base and emitter 27.0 V. Q102 base and emitter are 0, collector is 26.9 V. The fan switch is off under the printed condition. CB108 FAN− is the return.
- **astra-B-012 · p61** — CB104 carries just the two VI taps. P60 shows both VI taps on the same winding as BL and the outer B1 taps. BL enters on CB101 and establishes the supply common for both capacitor pairs. The resistor junction is a sensing node.
- **astra-B-013 · p60** — The FUNCTION side of the #4 cable numbers CEL1 as 1, making contact 4 SDT and contact 10 +5M. DSP(3) CB901 has the opposite numbering and +5M on 4. The marked circle on the FUNCTION connector symbol is at FAN, so use the numbered cable-end drawing when explaining this mapping.
- **astra-B-014 · p60** — R305 feeds the R306/R317 junction. R317 returns to the output-derived node. R319/R330 (680 Ω) run from the negative supply to the lower end of the spreader/driver node. The VR wiper/track and R316/R327 connect to the bias transistor base.
- **astra-B-015 · p55** — The cable goes to DSP(1) CB7. TXD0/RXD0/SCK0, /DRST, /HREQ and /RSEL are on DSP(1) IC1 HD6473257P, the sub CPU. FUNCTION IC1 is a different CPU.
- **astra-B-016 · p59** — The drawing identifies ordinary fire-proof carbon film series drops, with separate part classification from fusible resistors. The parts list specifies HV453330 3.3 Ω ¼ W on both rails.
- **astra-B-017 · p57** — For example, IC8 VCC [4680,3350] highlights the lower left at pin 2. Actual VCC is pin 15 above the opposite bank. IC9 is similarly misplaced. The printed supplies are VCC 5.1, VDD 14.1, VEE −14.0 V.
- **astra-B-018 · p56** — In its own drawing-order convention, 13−4 is 9. The schematic shows the two +5D1 contacts joined on both ends. The #6 end numerals on p56/p57 are internally inconsistent if taken as a universal reversal.
- **astra-B-020 · block-diagram** — The block diagram prints +10, +5D and −5D. The service schematic shows +10 taken from the positive rectified feed, with about 8.9–9.0 V printed there; IC205 supplies +5D2 at 5.0 V and IC206 supplies +5D1 at 5.2 V. IC204 supplies −5V. There is no −5D-labeled output on this sheet.
- **astra-B-021 · block-diagram** — P40 is a simplified −3 dB branch. P57 explicitly ties the centre fold-down branches R276/R283 to the C231/R264 node after IC19 pin 7. The two feeds go through C240/C241, R286/R293 and IC5 contacts 5/26. IC5 commons 6/25 feed IC22 pins 2/6. FRONT MIX uses the other contacts in the same two changeovers. An open IC5 branch can lose phantom centre with normal centre output.
- **astra-B-023 · p55** — ROM_CS and RAM_CS are distinct lines. The drawing gives static voltmeter readings at its stated condition. It provides no time trace showing the boot sequence or proving that ROM never gets selected again.
- **astra-B-025 · p59** — The inset labels NJM2068L and NJM4556AL and draws contacts 1–8 in one straight row. The same NJM2068LD part on p54 also has a single-in-line drawing. A DIP-8 package has a different footprint.
- **astra-B-026 · p60** — These are four safety-marked metal-film resistors. R206/207 are 4.7 Ω 1 W and R208/209 are 1 Ω 1 W. The same parts page distinguishes R.FUS. No specified fusing action is given for these four.
- **astra-B-028 · p61** — W311 carries both supply rails, the inputs and returns for FRONT L/R, and their shared detector line. Disconnecting it removes those two channels from the operating measurement altogether. P11 says I PROTECTION switches off instantly and recommends checking the channel detector transistors; it gives no unplug-and-measure sequence or universal 47.1 V criterion.
- **astra-B-029 · p56** — IC9 pin 5 AINL− goes up and right to the R106/diode node → IC16 pin 14. IC9 pin 4 AINL+ goes straight right to R108 → IC16 pin 1. IC9 pin 25 AINR+ runs to R109 → IC16 pin 7, and pin 24 AINR− steps down to R111 → IC16 pin 8.
- **astra-B-030 · p54** — C458 and C459 also load the shared supply feeds, so the symptom cannot identify which component is shorted. DC coupling ends at later stages. For example the main-path FUNCTION buffers drive the volume control through C123/C124. A source offset can make a transient or cause clipping, but this circuit does not pass a static source offset all the way to a speaker.
- **astra-B-031 · p56** — All three split NAND devices show their pin 7 return. For IC22, the CD pair alone also shows input pins 12/13, output 11 and inputs 4/5 feeding the recorded output 6. IC23 and IC24 show ground on their other drawn gate sections.

## Minor findings

- **astra-B-022 · p54** — The frequency-dependent feedback arms use C425/C426 on the right and C429/C430 on the left. C427/C428 are polarized 220 µF low-frequency return capacitors, one per channel. The technician text already lists the correct parts.
- **astra-B-024 · p56** — The existing points put the op-amp targets on the interstage wiring and give no way to locate the other channel. R244 is below its feed arrow, near [3780,2155]. Both actual amplifier symbols and their rail pins are legible.

## Coverage and observed error rates

Each failed targeted check below is one grouped finding. Each passing check is named under the table so the denominator can be reproduced. The rate is the fraction of those targeted checks that found an error. Safety and suspected contradictions were deliberately oversampled. A defect repeated across seven channels can count once. These rates measure this audit and should not be extrapolated to every field in the file.

| File | Critical | Major | Minor | Failed / targeted checks | Coordinate overlays / distinct anchors | Random component records / eligible records |
|---|---:|---:|---:|---:|---:|---:|
| block-diagram.json | 2 | 4 | 0 | 6/13 (46%) | 38/335 | — |
| schematic-p54.json | 0 | 1 | 1 | 2/8 (25%) | 52/467 | 4/36 |
| schematic-p55.json | 0 | 2 | 0 | 2/8 (25%) | 26/236 | 6/48 |
| schematic-p56.json | 0 | 3 | 1 | 4/11 (36%) | 32/284 | 9/74 |
| schematic-p57.json | 1 | 1 | 0 | 2/11 (18%) | 83/747 | 8/72 |
| schematic-p58.json | 1 | 0 | 0 | 1/7 (14%) | 22/197 | 9/74 |
| schematic-p59.json | 0 | 2 | 0 | 2/8 (25%) | 25/224 | 5/39 |
| schematic-p60.json | 2 | 3 | 0 | 5/15 (33%) | 54/488 | 17/149 |
| schematic-p61.json | 4 | 3 | 0 | 7/16 (44%) | 101/918 | 21/188 |

Passing targeted checks used in the denominator, with each item delimited by a bullet dot:

- **block-diagram** — all 17 ordered paths and their branches resolve to declared directed links · the optical PCM main branch uses SI0 · the analogue bypass reaches the MAIN pre-out/main-in link · TAPE2 REC taps the source ahead of TAPE2 monitor · the headphones branch uses IC804 · the main power-on relay command is CPU PRY · the front effects use RY303 and the rears use RY304.
- **schematic-p54** — IC401 right/left section assignment · IC401 supply readings · IC402 follower feedback · IC406–408 local supply readings · selector control supply and clock pins · CB404’s stated destination and the disclosed routing-order conflict.
- **schematic-p55** — CB301/CB7 carries three decoded pairs in the indicated order · CB301 pins 13/14 supply and return · IC301 reset and host pins · IC302 supply and ground pins · IC303 supply and ground pins · the inverter at IC304 9→8.
- **schematic-p56** — the SI1/SI2 truth-table transcription · the DTS #9 mate signals · the AK4324 rail and reference pins · the four DAC pin 5 power-down connections · IC1 sub-CPU host signals and reset · the three SRAM power and ground pairs · the DAC post-filter output pins 1/7.
- **schematic-p57** — IC5 30-pin package assignment · IC5 CE/DI/CL run to CPU 72/75/74 · IC5 address-select discrepancy is disclosed · the C21 capacitance and voltage rating · C21’s positive and negative connections · the four CPU protection pin numbers · the three printed analogue protection input levels · the sharing of CEL2 with the lower display · the board distinction for standby regulator IC2.
- **schematic-p58** — IC901 lower and IC902 upper assignment · display CE/clock/data pins 62/63/64 · CB901 separates CEL1 from CEL2 · R925/R926 select different drivers · U901 power/output/ground connections · the Canadian-only switch population.
- **schematic-p59** — the left/right IC801 signal-pin assignments · the two IC803 centre stages · IC802 pins 1/9 and 5 supply assignments · the IC804 rail readings · the IC302 supply and motor pins · CB302 PRV2 reaches the motor-board connector.
- **schematic-p60** — four main amplifier rail readings · the ±15 regulator output readings · the ±5V readings · the two regulated digital-rail readings · the raw +10 tap · the primary F101 and F102 market variants · standby rectification at D101 · the Canadian tap selection drawing · the two front bias resistor/trimmer pairs · the PRV2 resistor inputs.
- **schematic-p61** — the five MAIN bias resistor/trimmer pairs · the secondary F101/F102 market ratings · the four power-amplifier rail readings · the VP output at −31.7 V · speaker relay driver-pair topology · the relay coil supply and energized-side readings · pre-relay DC sampling on all seven channels · the four alarm names and CPU pin numbers · the THM market-dependent sensor location.

### Artwork, parts and pin tables

The page-pixel images were the authority, with the foil-side drawings, the adjustments, self-diagnosis, CPU data and the board-specific parts lists used for cross-checks. Evidence boxes in the findings are original-page pixels in x, y, width, height order.

- Visually reviewed 433 of 3,896 distinct coordinate anchors (11.1%). The block samples were 20/179 on p40 and 18/156 on p41. A separate seeded draw of 79 of 680 locatable component and connector records (11.6%) covered every schematic. Those samples test whether a named part or feature appears in the indicated area. Individual part types and values were compared wherever legible. Passive parts recorded only in region prose are outside the 680-record denominator.
- Reviewed the 180 extracted safety-marked electrical parts rows on pp67–69 and 74–77 against the image, including market variants. This exposed the missing VIDEO transistor flags and the replacement-class errors. SW701’s row on p74 is safety-marked VZ075500. The printed C104 on VIDEO(6) is a safety-marked 0.01 µF, 275 V component. No parts-list file is a deliverable in this scope.
- Examined the symbol artwork for 111 IC/module records (8, 4, 37, 30, 3, 5 and 24 on pp54–60 respectively). P61 contains discrete circuits. The pin review used a seeded sample sized at 16% of listed pins plus targeted rails, returns, reset and protection pins, with separate views of split sections and the priority IC5 complete pinout. The denominator for partial tables is the pins the extraction actually lists. Some power connections are drawn on another gate or op-amp section, some reference figures describe a package without identifying each board connection, and a few tightly spaced DC annotations could not be independently resolved. A passing device-level check does not certify every pin value.
- Read the beginner and technician explanations for the 198 schematic regions and compared the service-significant claims to the detailed artwork. All 17 curated graph paths and every step of their listed branches were checked for graph continuity. All pairs have an edge. Five paths take the wrong digital-audio branch; the phantom-centre path omits a service-relevant switch and the power-on path misdescribes standby/live outlets. Thus 7/17 curated path records have a reported correction. The remaining graph pass was targeted by topology and hazard, without an independent line-by-line trace of all 380 edges.

## Power, protection and idling current

The p60 low-voltage drawing shows GY/GY at 31.5 V AC feeding D201, YE/BR/YE at 15.7 V AC across the outer legs feeding D202, and BR as the common reference. P61 shows 74.4 V AC across the high-power winding connection and 42.7 V AC across the two VI taps. The OR/OR display winding is 6.9 V AC end-to-end. The standby transformer T101 precedes the main relay contact. Its secondary and the rectified standby node each happen to be annotated 11.3, one in AC volts and one in DC volts.

| Node | Printed reading or condition |
|---|---|
| +B1 / −B1 | +47.7 / −47.6 V on MAIN L/R, CENTER and REAR L/R |
| +B2 / −B2 | +27.2 / −27.3 V on VIDEO FRONT L/R, also used by MAIN auxiliary circuitry |
| +15 / −15 | +14.7 / −14.5 V at IC201/202 outputs, before R208/R209 |
| +5V / −5V | +4.8 / −4.8 V at the labeled circuits |
| +5D1 / +5D2 | +5.2 V from IC206 / +5.0 V from IC205 |
| +10 | Approximately +8.9 V on the raw positive feed under the printed condition |
| VP | −31.7 V at the MAIN regulator output; the display end has its own local readings |
| +5M / +5BU | +4.9 / +4.8 V at the FUNCTION diode-fed nodes |

**Fuse identification depends on the board and market.** VIDEO(6) F102 is 12 A/125 V for J, 12 A/250 V for U/C/R/T, and T5AL250 for A/B/G. Its F101 options are T5AL250 for R/T and T2.5AH250 for G. The separate MAIN(3) F101 and F102 each protect a B2 leg and read 4 A/125 V for J/U/C or T4.0AL250 for R/T/A/B/G. Copy the actual schematic rating, including the breaking-capacity letter where printed.

| CPU input | Trace and printed state |
|---|---|
| PRI · 65 | Five MAIN detector collectors and two VIDEO front detectors contribute to the combined sense network. Q356 and R464 drive PRI, which idles at 0 V at the CPU. I PROTECTION switches off immediately. |
| PRD · 31 | Seven pre-relay output taps sum through separate resistors, with C385 and diode clamps on MAIN and a pull-up on FUNCTION. Printed 0.4 V. DIAG normal 1–13% of 5 V. DC PRT switches off after about 3 s. |
| PRV · 30 | MAIN PRV1 carries the fused VI winding and VP contributions through the DSP display board. VIDEO PRV2 carries the YE winding and monitored regulated rails via TONE CON(4). They join at FUNCTION. Printed 0.5 V, normal 3–20%. PS PRT switches off after 2 s. |
| THM · 34 | VIDEO(9) sensor via FUNCTION CB13 and R1. Printed 1.3 V, normal 6–40%. Below 5% trips; above 40% can indicate a sensing fault. The manual specifies D101’s heat sink for J/U/C and the amplifier heat sink for R/T/A/B/G. |

FUNCTION CPU **69 PRY** controls the standby-board power relay RY101 via VIDEO Q101/Q102. CPU **68 SRY** controls the speaker relays via MAIN Q361 and Q362/Q363. The drawing gives 21.1 V at the tops of the energized coil pairs and 0.1 V at the switched bottoms. RY301 serves MAIN, RY302 CENTER, RY303 FRONT and RY304 REAR. The fuse numbers, Q101/Q102 and VR301/302 likewise recur on different boards and must be board-qualified.

All seven idle-voltage checks specify **2.5–6 mV DC after 10 minutes powered with no input signal**. These are drops across a single 0.22 Ω element.

| Channel | Board / trimmer | Across |
|---|---|---|
| MAIN L | MAIN VR304 | Both ends of R333 or both ends of R394 |
| MAIN R | MAIN VR303 | Both ends of R334 or both ends of R393 |
| CENTER | MAIN VR305 | Centre and one end of R445 |
| REAR L | MAIN VR301 | Centre and one end of R511 |
| REAR R | MAIN VR302 | Centre and one end of R517 |
| FRONT L | VIDEO VR301 | Centre and one end of R339 |
| FRONT R | VIDEO VR302 | Centre and one end of R350 |

The p10 table misprints R455 and R551. Its own placement figure and the p61 circuit identify R445 and R511. R455 is in the MAIN R current-sense network; R551 is a 2.2 Ω part on MAIN(2) at the loudspeaker terminals. Neither is the centre or rear-left bias element.

## FUNCTION serial bus and C21

The shared CEL2 line is real. FUNCTION IC1 pin 72 drives R41 (470 Ω) to CE on IC3/4/5 pin 13, IC8/9 pin 14 and the display cable. On DSP(3), CB901 contact 11 reaches R926 (470 Ω) and lower-row IC901 CELB pin 62. Upper-row IC902 instead uses CEL1 through R925. FUNCTION IC1 pin 74 sends SCK through R42 to IC5 CL pin 15. Pin 75 sends SDT through R39 to IC5 DI pin 14. The display drivers receive clock/data on pins 63/64. A CEL2 fault can affect both functions; a lower display fault by itself does not identify the fault as upstream.

For IC5, the inset shows left groups 1/2→3, 4/5→6, 7/8→9 and 10→11. On the right, 30/29→28, 27/26→25, 24/23→22 and 21→20. Pins 12/16/19 are VEE/VSS/VDD, 13/14/15 are CE/DI/CL, 17 is S and 18 is reset. The circuit drawing ties pin 17 high and captions it S:Hi, while printing 0 beside it. The installed address behaviour cannot be resolved from that voltage annotation alone. IC5 and IC4 share the LC78213 package and have different address straps.

C21 is **47,000 µF (0.047 F), 5.5 V, VU545000**. Its positive end is the D9 cathode / +5BU node supplying CPU VCC pins 8 and 47. Its negative end goes through R31, 220 Ω, to ground. The p63 parts-list row and p57 circuit agree.

## Cross-sheet limits

The #9 DTS cable and the #4 display serial lines agree by signal when both ends are named. The #1 MAIN/FUNCTION audio and protection cable also agrees by signal but has board-specific contact numbers. The FUNCTION #3 and #5 drawings identify their local numbered ends. On #6, both source sheets place their local pin 1 next to −5V while their little cable diagrams number the remote ends in reverse. That conflict is **unresolvable from scan** as a universal installed pin permutation. For #5 the DSP(5) circuit reorders the control/supply and external-decoder groups relative to the board layout. The order of the nets, the end-numbered cable drawings and a board-facing physical reference have to be stored separately.

All measurements above are readings printed by Yamaha for its illustrated condition. Installed harness continuity, firmware timing, the electrical state behind contradictory printed DC annotations and behaviour on a particular market variant were outside this image-based examination.
