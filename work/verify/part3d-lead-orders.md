# 3D Part Preview Lead-Order Verification

Safety-critical verification of every semiconductor in `site/src/lib/three3d/parts/semisDb.ts` against:
1. Yamaha DSP-A1 Service Manual pin connection chart (`work/pages/full/p-53.png`, printed page E-64/J-62) and its transcription in `data/manual/semiconductors.json`.
2. Manufacturer datasheets recorded in `data/research/semiconductors.json`.

Every 3D preview states which face you are looking at (marked front face, flat marked face, or top view). Wherever the manual chart and the manufacturer datasheet disagree, or where the manual drawing is ambiguous or misplaced, the 3D preview shows BOTH readings explicitly with a "Check before fitting" caution rather than silently picking one.

## Summary of disagreements and safety cautions

1. **NJM79M05FA, NJM79M15FA (and NJM79M12FA), manual cell `ic-02` (SAFETY-CRITICAL, MIRRORED):**
   - Manual p.53 `ic-02` (front view, marked face toward you, leads down): draws numbers `3, 2, 1` left to right with legend `1:COMMON, 2:INPUT, 3:OUTPUT` (physically `OUT, IN, COMMON` left to right).
   - Maker datasheet (NJR `NJM79M00FA` TO-220F, front view, marked face toward you, leads down): `1 COMMON, 2 IN, 3 OUT` left to right.
   - Shown: Maker front-view order (`1 COMMON, 2 IN, 3 OUT`) with dual-reading lead labels and a prominent "Check before fitting" caution stating both the maker order and the mirrored manual drawing.
2. **NJM78M15FA (and NJM78M05FA, NJM78M12FA), manual cell `ic-03` (PIN NUMBERS SWAPPED):**
   - Manual p.53 `ic-03` (front view, marked face toward you, leads down): draws numbers `3, 2, 1` left to right with legend `1:OUTPUT, 2:COMMON, 3:INPUT` (physically `IN, COMMON, OUT` left to right, but pin 1 and pin 3 are swapped).
   - Maker datasheet (Nisshinbo/NJR `NJM78M00FA` TO-220F, front view, marked face toward you, leads down): `1 IN, 2 GND (COMMON), 3 OUT` left to right.
   - Shown: Physical front-view order (`IN, COMMON, OUT`) with both numbering conventions stated and a "Check before fitting" caution.
3. **ROHM SPT / small-signal group (`2SA933S`, `2SC1740S`, `2SC2603`, `2SD1915F`, `DTC114ES`, `DTC143XS`, `DTC144ES`), manual cell `tr-01` (ORIENTATION / ORDER DISAGREEMENT):**
   - Manual p.53 `tr-01`: perspective sketch lying on its side (rounded dome facing up), leads labelled `B, C, E` top to bottom (opposite outer leads to `tr-03` in the same pose).
   - Maker datasheets (ROHM SPT for `2SA933S`, `2SC1740S`, `DTC114ES`, `DTC143XS`, `DTC144ES`; Mitsubishi terminal-end view for `2SC2603`): `E, C, B` left to right looking at the flat marked face with leads down. (`2SD1915F`: composite datasheet does not establish single-part order.)
   - Shown: Flat marked face toward you, leads down: `E, C, B`, with BOTH orders stated clearly and a "Check before fitting" caution noting the `tr-01` sketch labels `B, C, E` from the rounded side.
4. **`DTA143ES`, manual cell `tr-02` vs parts list and ROHM datasheet (PACKAGE MISPLACEMENT):**
   - Manual p.53 `tr-02` lists `DTA143ES` under the 3-lead SOT-23 SMD sketch (`B` near-left, `E` near-right, `C` far).
   - Parts list (`TR.DGT DTA143ES`, pdf p.77 Q4) and ROHM databook specify leaded SPT through-hole (`1 E/common, 2 C/output, 3 B/input`, flat marked face toward you, leads down).
   - Shown: Moved from `semi-sot23` to `semi-to92` (SPT through-hole, `E, C, B` flat face toward you, leads down) with a "Check before fitting" caution citing the manual `tr-02` misplacement.
5. **SOT-23 numbering differences (`2SC2412K`, `DTA144EK`, `2SA1037K`), manual cell `tr-02`:**
   - Manual p.53 `tr-02` top view (2 leads near, 1 lead far): near-left `B`, near-right `E`, far single lead `C`.
   - Maker datasheets: `2SC3326` (Toshiba 2-3F1A) matches (`1 B, 2 E, 3 C`). For `2SC2412K` (ROHM SMT3) and `DTA144EK` (ROHM SMT vs Philips/NXP `PDTA144EK`), ROHM uses different pin numbers (`1 E, 2 B, 3 C` / `1 E, 2 C, 3 B`) than JEDEC/Philips (`1 B, 2 E, 3 C`). `2SA1037K` datasheet in research is for the later A-suffix variant.
   - Shown: Top view (2 leads near, 1 lead far) `B` near-left, `E` near-right, `C` far single lead, with a "Check before fitting" caution on `2SC2412K`, `DTA144EK`, and `2SA1037K` warning about maker pin-number differences.
6. **Other notes:**
   - `2SC1145`: Manual `tr-03` prints `2SC1145 (O, Y)`, flagged as a probable misprint for `2SA1145 (O, Y)` (same TO-92MOD `E, C, B` flat face toward you, leads down).
   - `2SC535`: Hitachi datasheet draws rounded face forward (`3 B, 2 C, 1 E`), which equals `E, C, B` looking at the flat marked face with leads down.
   - `KV1851-TL`: Manual `di-03` prints no text labels; Anode (near-left) and Cathode (far single lead) are inferred from the varicap diode symbol.
   - `RBV1306`: Not listed on pdf p.53 `di-05`; Sanken RBV bridge caution added to confirm printed `+, ~, ~, -` marks on the body before fitting.

## Full Verification Table

### Transistors and FETs

| Device(s) | Package (3D) | Manual order (pdf p.53) | Datasheet order (`research/semiconductors.json`) | Shown order (3D + text) | Verdict |
| --- | --- | --- | --- | --- | --- |
| 2SC5200, 2SA1943 | TO-3P(L) (`semi-to3pl`) | `tr-09` front face toward you, leads down: B, C, E (metal back = C) | Toshiba 2-21F1A front face toward you, leads down: 1 B, 2 C (metal back), 3 E | Marked front face toward you, leads down: B, C (metal back), E | **MATCH** |
| TTC5200, TTA1943 | TO-3P(L) (`semi-to3pl`) | Not on p.53 (Toshiba successor to 2SC5200/2SA1943) | Toshiba 2-21F1A front face toward you, leads down: 1 B, 2 C (metal back), 3 E | Marked front face toward you, leads down: B, C (metal back), E | **MATCH (successor)** |
| 2SC4467, 2SA1694 | TO-3P (`semi-to3p`) | `tr-08` front face toward you, leads down: B, C, E | Sanken MT-100 / TO-3P front face toward you, leads down: B, C (metal back), E | Marked front face toward you, leads down: B, C (metal back), E | **MATCH** |
| 2SC2922, 2SA1216, 2SC3264, 2SA1295, 2SC3858, 2SA1494 | MT-200 (`semi-mt200`) | Not in DSP-A1 (generic package family) | Sanken MT-200 front face toward you, leads down: B, C (metal back), E | Marked front face toward you, leads down: B, C (metal back), E | **MATCH (reference package)** |
| 2SC4793, 2SA1837, 2SB1375, 2SD2396 | TO-220F (`semi-to220f`) | `tr-07` front face toward you, leads down: B, C, E (insulated) | Toshiba 2-10R1A / ROHM TO-220FN front face toward you, leads down: B, C, E | Marked front face toward you, leads down: B, C, E (insulated tab) | **MATCH** |
| 2SC1846 | TO-126 (`semi-to126`) | `tr-06` front face toward you, leads down: E, C, B | Panasonic TO-126B-A1 front face toward you, leads down: 1 E, 2 C, 3 B | Marked front face toward you, leads down: E, C, B | **MATCH** |
| 2SA1708, 2SC4488 | SC-71 / NMP (`semi-sc71`) | `tr-05` front face toward you, leads down: E, C, B | Sanyo NMP / SC-71 marked face toward you, leads down: 1 E, 2 C, 3 B | Marked front face toward you, leads down: E, C, B | **MATCH** |
| 2SC2705, 2SA1145, 2SC1145 | TO-92MOD (`semi-to92-mod`) | `tr-03` lying on side: E, C, B (prints `2SC1145`, probable misprint for `2SA1145`) | Toshiba 2-5J1A flat marked face toward you, leads down: 1 E, 2 C, 3 B | Flat marked face toward you, leads down: E, C, B (note on `2SC1145` misprint) | **MATCH (view clarified)** |
| 2SA970, 2SA1015, 2SC1815, 2SC2240, 2SC2878 | TO-92 (`semi-to92`) | `tr-03` lying on side: E, C, B | Toshiba 2-5F1B flat marked face toward you, leads down: 1 E, 2 C, 3 B | Flat marked face toward you, leads down: E, C, B | **MATCH (view clarified)** |
| 2SC535 | TO-92 (`semi-to92`) | `tr-03` lying on side: E, C, B | Hitachi TO-92 rounded side forward, leads down: 3 B, 2 C, 1 E (= flat face E, C, B) | Flat marked face toward you, leads down: E, C, B | **MATCH (view clarified)** |
| 2SA933S, 2SC1740S, 2SC2603, DTC114ES, DTC143XS, DTC144ES | TO-92 / SPT (`semi-to92`) | `tr-01` lying on side (rounded side up): B, C, E | ROHM SPT / Mitsubishi 2SC2603 flat marked face toward you, leads down: 1 E, 2 C, 3 B | Flat marked face toward you, leads down: E, C, B + BOTH orders in caution | **DISAGREEMENT (both shown + caution)** |
| 2SD1915F | TO-92 (`semi-to92`) | `tr-01` lying on side (rounded side up): B, C, E | Composite Panasonic datasheet does not establish single-part order | Flat marked face toward you: E, C, B + manual `tr-01` B, C, E in caution | **UNVERIFIED / DISAGREEMENT (both shown + caution)** |
| DTA143ES | TO-92 / SPT (`semi-to92`) | `tr-02` mistakenly lists under SOT-23 SMD (`B, E` near; `C` far) | ROHM SPT through-hole flat marked face toward you, leads down: 1 E, 2 C, 3 B | Moved to SPT/TO-92 flat marked face: E, C, B + manual `tr-02` misplacement caution | **DISAGREEMENT / FIXED PACKAGE (both shown + caution)** |
| 2SK246 | TO-92 (`semi-to92`) | `tr-04` upright, flat face toward you, leads down: S, G, D | Toshiba 2-5F1C upright, flat face toward you, leads down: 1 S, 2 G, 3 D | Flat marked face toward you, leads down: S, G, D | **MATCH** |
| 2SC3326 | SOT-23 (`semi-sot23`) | `tr-02` top view (2 near, 1 far): B near-left, E near-right, C far | Toshiba 2-3F1A top view: 1 B, 2 E, 3 C (single lead) | Top view (2 leads near, 1 far): B near-left, E near-right, C far | **MATCH** |
| 2SC2412K, 2SA1037K | SOT-23 (`semi-sot23`) | `tr-02` top view (2 near, 1 far): B near-left, E near-right, C far | ROHM SMT3 `2SC2412K` top-view figure numbers 1 E, 2 B, 3 C (single lead); `2SA1037K` A-suffix only | Top view (2 leads near, 1 far): B near-left, E near-right, C far + caution on ROHM numbering | **NUMBERING CAUTION (both shown + caution)** |
| DTA144EK | SOT-23 (`semi-sot23`) | `tr-02` top view (2 near, 1 far): B near-left, E near-right, C far | ROHM Fig. 5: 1 E (common), 2 C (out), 3 B (in); NXP PDTA144EK: 1 B, 2 E, 3 C | Top view (2 leads near, 1 far): B near-left, E near-right, C far + ROHM vs NXP numbering caution | **NUMBERING CAUTION (both shown + caution)** |

### Voltage Regulators (listed under ICs in the manual)

| Device(s) | Package (3D) | Manual order (pdf p.53) | Datasheet order (`research/semiconductors.json`) | Shown order (3D + text) | Verdict |
| --- | --- | --- | --- | --- | --- |
| AN78N05 | TO-126 (`semi-to126`) | `ic-01` front face toward you, leads down: 1 INPUT, 2 COMMON, 3 OUTPUT | Panasonic AN78N05 front face toward you, leads down: 1 IN, 2 COMMON, 3 OUT | Marked front face toward you, leads down: 1 IN, 2 GND, 3 OUT | **MATCH** |
| NJM79M05FA, NJM79M15FA (and NJM79M12FA) | TO-220F (`semi-to220f`) | `ic-02` front face toward you, leads down: drawn `3, 2, 1` left to right with `1:COMMON, 2:INPUT, 3:OUTPUT` (physically OUT, IN, COMMON) | NJR NJM79M00FA TO-220F front face toward you, leads down: 1 COMMON, 2 IN, 3 OUT | Marked front face toward you, leads down: 1 COMMON, 2 IN, 3 OUT + BOTH orders in safety caution | **SAFETY DISAGREEMENT: MIRRORED (both shown + caution)** |
| NJM78M15FA (and NJM78M05FA, NJM78M12FA) | TO-220F (`semi-to220f`) | `ic-03` front face toward you, leads down: drawn `3, 2, 1` left to right with `1:OUTPUT, 2:COMMON, 3:INPUT` (physically IN, COMMON, OUT, numbers swapped) | Nisshinbo/NJR NJM78M00FA TO-220F front face toward you, leads down: 1 IN, 2 GND, 3 OUT | Marked front face toward you, leads down: 1 IN, 2 GND, 3 OUT + BOTH pin numberings in caution | **DISAGREEMENT: PIN NUMBERS SWAPPED (both shown + caution)** |
| PQ05RF1 | TO-220F-4 (`semi-to220f-4`) | `ic-04` front face toward you, leads down: 1 VIN, 2 VO, 3 GND, 4 VC | Sharp PQ05RF1 front face toward you, leads down: 1 VIN, 2 VOUT, 3 GND, 4 VC | Marked front face toward you, leads down: 1 VIN, 2 VO, 3 GND, 4 VC | **MATCH** |

### Diodes and Bridge Rectifiers

| Device(s) | Package (3D) | Manual order (pdf p.53) | Datasheet order (`research/semiconductors.json`) | Shown order (3D + text) | Verdict |
| --- | --- | --- | --- | --- | --- |
| 1SS133, 1SS270A, MA185, MTZJ* | DO-35 (`diode-do35`) | `di-01` axial body: banded end = Cathode, plain end = Anode | Body band marks Cathode | Banded end = Cathode (K), plain end = Anode (A) | **MATCH** |
| 1SR139-400, AK04, RB441Q-40 | DO-41 (`diode-do41`) | `di-01` axial body: banded end = Cathode, plain end = Anode | Body band marks Cathode | Banded end = Cathode (K), plain end = Anode (A) | **MATCH** |
| 1SS355, UDZ*, UDZS* | SOD-323 (`diode-sod323`) | `di-02` SMD body: banded end = Cathode, plain end = Anode | ROHM UMD2 / SOD-323 band marks Cathode | Banded end = Cathode (K), plain end = Anode (A) | **MATCH** |
| KV1851-TL | SOT-23 (`semi-sot23`) | `di-03` top view (2 near, 1 far): symbol shows A near-left, NC near-right, K far | Research notes E/K datasheets only; no TL outline | Top view (2 leads near, 1 far): A near-left, NC near-right, K far + symbol-inferred note | **MATCH (inferred from symbol + caution)** |
| S1NB20 | DIP-4 (`diode-bridge-dip4`) | `di-04` top/front view, bevelled end left: near-left `~`, near-right `+`, far-right `-`, far-left `~` | Shindengen S1NB20: verify printed `+, -, ~` markings on body and board | Top/front view (bevelled end on left): left `~`, near-right `+`, far-right `-` + check markings note | **MATCH (verify body markings)** |
| D3SBA20, D15XB20, RBA-406B | SIP-4 (`diode-bridge-sip4`) | `di-05` front face toward you, leads down, top-left chamfer: `+`, `~`, `~`, `-` | Shindengen / Sanken SIP-4: verify printed `+, ~, ~, -` markings on body | Marked front face toward you, leads down (top-left chamfer): `+`, `~`, `~`, `-` | **MATCH** |
| RBV1306 | SIP-4 (`diode-bridge-sip4`) | Not on p.53 (parts list / research only) | Sanken RBV bridge: verify printed `+, -, ~` markings against datasheet and board | Marked front face toward you, leads down: `+`, `~`, `~`, `-` + check body markings caution | **CAUTION (not on p.53; verify body markings)** |

### SIP, DIP, SOP, and QFP ICs

| Cell(s) | Device(s) | Package (3D) | Manual pin 1 & count (pdf p.53) | Datasheet (`research/semiconductors.json`) | Shown in 3D | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| `ic-05` | NJM2068L-D, NJM4556AL | SIP-8 (`ic-sip`, dot) | Front face, leads down, dot at left: 1..8 left to right | Front view, leads down: 1..8 left to right | Front face, leads down, left dot: 1..8 | **MATCH** |
| `ic-06` | µPC4570HA | SIP-9 (`ic-sip`, chamfer) | Front face, leads down, top-left chamfer: 1..9 left to right | NEC HA face view, leads down: 1..9 left to right | Front face, leads down, top-left chamfer: 1..9 | **MATCH** |
| `ic-07` | LB1641 | SIP-10 (`ic-sip`, notch) | Front face, leads down, left notch: 1..10 left to right | Front view: 1..10 left to right | Front face, leads down, left notch: 1..10 | **MATCH** |
| `ic-08`..`ic-15` | MC14576CP, MC14577CP, TC74HCU04AP, LC7824, µPD4051BC, µPD4053BC, M35013-076SP, LC7535, TC9162AN, TC9273N-004, LC78211, LC78213, HD6473257P10 | DIP-8/14/16/22 & SDIP-20/28/30/64 (`ic-dip`) | Top view, notch left, dot beside pin 1: anticlockwise 1..N | Top view, notch up/left: anticlockwise 1..N | Top view, notch left, pin 1 bottom-left, anticlockwise 1..N | **MATCH** |
| `ic-16`, `ic-19`..`ic-21`, `ic-24`, `ic-25` | NJM2068MD-T1, NJM2904M-T1, NJM2904G-T1, µPC4570G2, TC74HC00AF, TC74HC02AF-TP1, TC74HCU04AF-TP1, µPC4574G2, TC4052BF, TC74HC151AF, TC74HC153AF, TC74HC157AF, AK4324-VF, AK5391-VS, UM61256FS-15Q, M5M51008BFP-55, MSM27C131ZB | SOP-8/14/16/28/32 & VSOP-24 (`ic-sop`) | Top view, bevel or notch at pin-1 end: anticlockwise 1..N | Top view from pin-1 mark: anticlockwise 1..N | Top view, bevel/notch at pin-1 end, anticlockwise 1..N | **MATCH** |
| `ic-17`, `ic-18`, `ic-22`, `ic-23`, `ic-26` | YM3436DK (44), LC75710NE (64), HD64F3337YF16 (80), DSPI56009FJ81 (80), PM4007A (100, 30x20), YSS249 (100, 30x20), YSS214 (128) | QFP-44/64/80/100/128 (`ic-qfp`) | Top view, dot at bottom-left corner: anticlockwise 1..N | Top view from pin-1 corner: anticlockwise 1..N | Top view, pin-1 corner dot, anticlockwise 1..N | **MATCH** |
