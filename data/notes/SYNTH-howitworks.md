# DSP-A1 theory of operation and glossary

## Coverage

- [How it works](../synth/how-it-works.json) contains 16 chapters with beginner and technician text, 33 sourced explanation blocks, 39 diagram crops, 75 board-scoped part links, 22 symptom links, the four protection messages, and a 27-board map. The reading order follows the audio from the jacks to the speakers, with power, controls and servicing context alongside it.
- [Glossary](../synth/glossary.json) contains 334 entries, including all 110 parts-table abbreviations. Each abbreviation retains the printed expansion and its own page-62 crop. Related terms use the site’s glossary IDs.
- The two block-diagram sheets were read in the 300-dpi PNGs using the page grid. The source boxes use 300-dpi page pixels. PDF pages 40 and 41 are indexed as manual spreads 38–39 and 40–41. The scanned edges print E-39/J-37 and E-40/J-38. [Block diagram extraction](../manual/block-diagram.json)
- Chapter text is synthesized from the service manual. Each explanation block carries its primary source and any additional source crops, and marks deductions as derived. The protection entries preserve the printed cause and shutdown wording alongside the explanations. Safety context on standby and stored charge is general bench practice.
- Numbered PCB names follow the board artwork. Part links use the parts-list family and designator, with a separate physical PCB name. Existing troubleshooter entry IDs cover digital sound, AC-3, Pro Logic, effects and shutdown. Other symptoms link to the app’s general entry and keep a readable symptom label. [PCB artwork A](../manual/pcb-a.json) · [PCB artwork B](../manual/pcb-b.json)

## Schematic dependencies

| PDF page | Claims checked against the sheet | Details to keep qualified |
| --- | --- | --- |
| 56 | DIR, PM4007A and local RAM, #6 CPU interconnect, YSS249, YSS214 and three SRAMs, AK5391 and the four AK4324 channel pairs, common DAC mute and voltage feeds | IC pin names can differ between package, table and schematic. The chapter avoids assigning a polarity to DIR LOCKN or a driving direction to the disputed CDSP reset line. |
| 59 | Tone amplifier and controls, volume motor driver, headphone path, REC OUT and front AUX boards | LC78213 belongs to FUNCTION on PDF 57. TONE CON carries the tone controls and associated discrete analog stages. |
| 60 | Standby transformer and relay, +SUB/+MB branch, IC201–IC206 supplies, VIDEO (5) front-effect channels, video/OSD circuits and VIDEO (9) temperature sensor | The VIDEO (8) inset is labeled R MODEL. The corresponding component rows specify R/T. The unit’s market and fitted wiring determine which path applies. |
| 61 | ±B1 to five MAIN (1) stages, ±B2 to VIDEO (5), speaker relay and protection paths, the fan driver and VP supply on MAIN (3) | The rail voltages are the annotated schematic readings. The scan and extraction do not establish the fan’s temperature-to-speed schedule or the exact operating condition of the voltage snapshot. |

The four sheets were still being extracted when drafting started. Their JSON arrived during the work and was cross-checked against the claims above. [DSP (1) schematic](../manual/schematic-p56.json) · [TONE CON schematic](../manual/schematic-p59.json) · [VIDEO schematic](../manual/schematic-p60.json) · [MAIN schematic](../manual/schematic-p61.json)

## Open doubts and handoff

- The THM voltage on PDF page 57 may read **1.3 V or 1.5 V**. The theory uses the published DIAG 9 ranges. PDF page 11 describes different mounting locations by market. PDF page 60 identifies TH601 on VIDEO (9), but gives no complete market-to-sensor implementation table. A slow or stationary fan under one load condition is inconclusive. [DIAG notes](T03.md) · [CPU notes](T05.md)
- The MAIN sheet’s VP regulator base voltage looks transposed. The theory cites the approximately −32 V output and leaves the base voltage to the schematic record. The printed voltage annotations throughout are reference readings. [MAIN extraction notes](T15.md)
- The RF receiver, Dolby decoder and DIR share reset-related wiring, but source tables disagree on several signal names and leave some polarities unspecified. The two block-diagram trace ambiguities involving optical record selection and VCR1 recording are outside the chapter-level routes. [IC notes](T05.md) · [Digital IC notes](T06.md) · [Block-diagram notes](T07.md)
- C21 explains unplugged retention. Actual retention varies with leakage and operating conditions. No timed pass/fail threshold or single-part diagnosis was inferred from its capacitance. [FUNCTION schematic](../manual/schematic-p57.json)
- General bench terms such as ESR, reflow and dim-bulb tester use general provenance. Manual-specific terms have Yamaha scan anchors. The glossary explains these tools without giving an improvised mains test procedure.
