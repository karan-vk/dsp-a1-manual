#!/usr/bin/env python3
# T10 builder for data/manual/schematic-p54.json  (DSP-5 = analog input / selector board)
import json, os
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
P = 54
MP = "66"
def src(b=None):
    s = {"pdfPage": P, "manualPage": MP}
    if b: s["bbox"] = b
    return s
def fm(symptom, suspects, why, check, conf="medium"):
    return {"symptom": symptom, "suspects": suspects, "why": why, "check": check, "kind": "derived", "confidence": conf}
def V(where, value, at, note=None):
    d = {"where": where, "value": value, "unit": "V", "at": at}
    if note: d["note"] = note
    return d
def K(ref, typ, role, at, market=None):
    d = {"ref": ref, "type": typ, "role": role, "at": at}
    if market: d["marketCode"] = market
    return d

doc = {
 "_doc": ("Schematic sheet 'SCHEMATIC DIAGRAM (DSP-5)' = the analog audio input board 'P.C.B. DSP (5)' of the Yamaha DSP-A1 (pdfPage 54, printed page E-66/J-64): PHONO MM equaliser, rear-panel audio jacks, "
          "input / record-out selector switches, buffers, and the cables to the TONE CON and FUNCTION boards. Shape follows work/tasks/SCHEMATIC_SCHEMA.md: sheet, summary, regions[], ics[], transistors[] (empty - the board has none), "
          "connectors[], jacks[], tables[], notes[], symbols[], signalPaths[], crossSheet[]. All coordinates are pixels in work/pages/full/p-54.png (7009x5042). "
          "Fields added beyond the schema: sheet.printedPage / modelLabel / boardOutline (the dash-dot P.C.B. outline drawn on the sheet) / gridRefs.note; regions[].gridRef; regions[].keyComponents[].marketCode (the small 's4xx' code printed beside a part whose value depends on the market - look it up in tables[0]); "
          "ics[].sections[] (for the three analog-switch ICs: each printed dashed block with its switches); ics[].pins[].voltage and .at; ics[].partNo / partsListName (parts list pdfPage 74); ics[].referenceFigure; "
          "connectors[].pins[].note/.at, connectors[].typeCode, connectors[].partNo, connectors[].mate, connectors[].pinOrderNote; jacks[].block (the PJ part the jack belongs to), .signal (net name on the sheet), .direction; "
          "netNames[] (glossary of every signal-name abbreviation used on the sheet); marketVariants[] (my summary of what the market table means for the circuit, kind=derived); figures[] (IC pin-out / block-diagram reference drawings printed on the sheet); "
          "diodes[], inductors[] (the only ones on the board). 'beginner' text is a plain-language rewrite; 'technician' is terse and exact. partsListDifferences[] records conflicts with the board-scoped electrical parts list."),
 "_task": "T10",
 "_pages": [54],
 "sheet": {
   "pdfPage": 54, "manualPage": MP, "printedPage": "E-66/J-64",
   "title": "SCHEMATIC DIAGRAM (DSP-5)", "titleBbox": [545, 215, 1260, 95], "modelLabel": "DSP-A1",
   "size": [7009, 5042],
   "boards": ["DSP (5)"],
   "boardNote": {"text": "The sheet is titled 'SCHEMATIC DIAGRAM (DSP-5)' and labels the board outline 'DSP[5]'. The board artwork calls it 'P.C.B. DSP (5)' (pdfPage 43). The heavy dash-dot rectangle is the board outline, with connectors drawn on its edge.",
                 "kind": "derived", "basis": "title here; 'P. C. B. DSP (5)' caption on pdfPage 43; 'DSP(5)' captions at the mating connectors on pdfPages 57 and 59", "confidence": "high"},
   "boardOutline": [1340, 602, 2683, 3993], "boardLabel": "DSP[5]", "boardLabelBbox": [3822, 4509, 171, 62],
   "designatorSeries": "401-476 (IC401-IC408, R401-R476, C401-C459, D401-D402, L401-L402, PJ401-PJ404, CB401-CB404)",
   "gridRefs": {"cols": "A-L", "rows": "1-8",
                "colEdges": [401, 921, 1510, 2095, 2680, 3264, 3851, 4444, 5027, 5612, 6200, 6790, 7009],
                "rowEdges": [93, 608, 1196, 1786, 2378, 2966, 3558, 4146, 4738],
                "note": "Edges are the long tick marks of the printed margin scale. Checked against the other sheets' pointers to this one: CB401 'D-8', CB403 'E-8', CB402 'E-1', CB404 'G-3' all fall in those squares. Column L is cut short by the edge of the scan."},
   "src": src([0, 0, 7009, 5042])
 },
 "summary": {
   "beginner": ("This sheet is the amplifier's analog 'front door': the board behind the rear-panel audio sockets. A record player, CD player, tuner and two tape decks plug in here, and so does an external 6-channel decoder. "
                "The board does four jobs. (1) It boosts and re-shapes the very weak signal from a turntable cartridge (the PHONO MM EQ AMP). (2) It filters radio interference off every input right at the socket. "
                "(3) It chooses which source you hear, and which source is sent to each recorder's REC OUT, using three electronic switch chips that the front-panel microprocessor controls over three wires - there are no mechanical "
                "switches or relays here. (4) It 'buffers' the chosen stereo signal and the six external-decoder channels - a buffer is a helper amplifier with a gain of one that lets the signal drive the cable to the next board without "
                "being weakened. The sound of the video sources (LD, TV, VCRs, front AUX) arrives from another board by flat cable and goes through the same switches. Everything here is low-voltage (±15 V supplies, signals of a volt or so) "
                "and nothing needs adjusting. Typical age-related faults are one input dead or crackling in one channel (dirty or cracked socket), hum or weak sound on PHONO, or - if a supply feed resistor opens - every analog source going silent at once."),
   "technician": ("P.C.B. DSP (5). PHONO MM: IC401 NJM2068LD, one half per channel, non-inverting RIAA stage - feedback R431 6.8 kΩ ∥ C426 0.011 µF in series with R430 82 kΩ ∥ C425 0.039 µF and R429 100 Ω, shunt leg R433 150 Ω + C427 220 µF/6.3 V "
                  "(L: R438/C430, R437/C429, R436, R434/C428); input load R403 120 kΩ ∥ (via C404 1 µF) R432 82 kΩ ≈ 48.7 kΩ, with a market-dependent RF network (table 'CIRCUIT CHANGES BY MARKET'). Outputs PHR/PHL via 10 µF + 100 Ω. "
                  "Line inputs: 470 Ω series / 47 kΩ shunt / 470 pF shunt per jack. Switching: IC403 (R) and IC405 (L) TC9273N-004 = 10-in/1-out INPUT SELECTOR (pins 2-11 -> 12) plus VCR1 RECOUT SELECTOR (pins 27-18 -> 17); "
                  "IC404 TC9162AN = TAPE2 MONITOR (S5/S6 -> COM3), TAPE1 RECOUT SELECTOR (S3/S4 -> COM2) and VCR2/3 RECOUT INHIBIT (S1/S2 -> COM1); serial control CET2 / SCK / SDT from FUNCTION via CB404; VDD/VSS ±14.1 V through R457/R458 100 Ω. "
                  "IC402 NJM2068LD: bootstrapped unity-gain buffers (R447 47 kΩ, C441 4.7 µF, R449 10 kΩ) driving R/L to CB404 and, through C445/R454 and C438/R446 (10 µF + 470 Ω), the SOCER/SOCEL record bus. "
                  "6CH DISCRETE INPUT: six identical networks (470 Ω, 47 kΩ, 220 pF, 4.7 µF, 330 kΩ) into µPC4570G2 followers IC406-IC408 -> XR, XL, XSW, XC, XSR, XSL on CB404. Supplies ±15 V from FUNCTION (printed 14.1 V at the board): "
                  "R443/R444 100 Ω to IC401 (±13.7 V), R476/R475 100 Ω to IC406-408 (+12.6/-12.5 V). Every signal pin is printed 0 V DC. No transistors, no relays, no trimmers."),
   "kind": "derived", "basis": "reading of the whole sheet", "confidence": "high"
 },
 "regions": [], "ics": [], "transistors": [], "connectors": [], "jacks": [], "relays": [], "fuses": [], "trimmers": [], "switches": [], "crystals": [],
 "diodes": [], "inductors": [], "waveforms": [], "figures": [], "tables": [], "notes": [], "symbols": [], "netNames": [], "marketVariants": [], "signalPaths": [], "crossSheet": []
}
R = doc["regions"]

# ------------------------------------------------------------------ PHONO
R.append({
 "id": "dsp5-phono-input-network", "name": "PHONO MM input sockets and interference filter", "bbox": [1100, 850, 640, 440], "board": "DSP (5)", "category": "connector-field", "gridRef": "B-2 to C-3",
 "beginner": ("The two PHONO sockets (right channel on top, left below) and the handful of small parts between them and the phono amplifier. A turntable cartridge gives only a few thousandths of a volt, so any radio or mobile-phone "
              "interference picked up by the turntable lead would be amplified along with the music. These parts short radio-frequency rubbish to ground while leaving the music alone. Which parts are actually fitted depends on where the "
              "amplifier was sold: European, British and Australian sets get a coil and extra protection; Japanese and North-American sets get a simpler filter (see the market table). The capacitors here also set part of the 'load' the cartridge sees, "
              "which slightly affects treble. A fault here shows as one phono channel missing, hum, or radio breakthrough on PHONO only."),
 "technician": ("PJ401 (PHONO R/L half of a 4-jack block). Per channel: shunt C405/C407 (s406) at the jack; series path either R455/R456 (s405, 47 Ω) or L401/L402 (s403, 220 µH) ∥ R401/R406 (s401, 2.2 kΩ) followed by R402/R405 (s402, 47 Ω); "
                "shunt C406/C408 (s407) and R403/R404 120 kΩ at the amplifier side. J and U,C,R,T: 47 Ω link + 100 pF + 220 pF. A,B,G: 220 µH ∥ 2.2 kΩ + 47 Ω, 390 pF, no jack capacitor. "
                "Jack shells go to signal ground; C401 0.1 µF/25 V couples signal ground to chassis at the jack."),
 "keyComponents": [
   K("PJ401", "4-jack block (part by market, s411)", "PHONO R / PHONO L (and CD R / CD L) sockets", [1340, 962], "s411"),
   K("C401", "0.1/25", "signal ground to chassis coupling at the phono jack", [1262, 1120]),
   K("C405", "100P/100 (J; U,C,R,T) / not used (A,B,G)", "RF shunt at the R jack", [1400, 1015], "s406"),
   K("C407", "100P/100 (J; U,C,R,T) / not used (A,B,G)", "RF shunt at the L jack", [1400, 1130], "s406"),
   K("L401", "220µH (A,B,G only)", "series RF choke, R channel", [1485, 962], "s403"),
   K("L402", "220µH (A,B,G only)", "series RF choke, L channel", [1505, 1182], "s403"),
   K("R401", "2.2K (A,B,G only)", "damping resistor across L401", [1515, 915], "s401"),
   K("R406", "2.2K (A,B,G only)", "damping resistor across L402", [1515, 1225], "s401"),
   K("R402", "47 (A,B,G only)", "series resistor after L401", [1595, 962], "s402"),
   K("R405", "47 (A,B,G only)", "series resistor after L402", [1595, 1182], "s402"),
   K("R455", "47 (J; U,C,R,T only)", "series link in place of the coil network, R channel", [1595, 882], "s405"),
   K("R456", "47 (J; U,C,R,T only)", "series link in place of the coil network, L channel", [1595, 1260], "s405"),
   K("C406", "220P/100 (J; U,C,R,T) / 390P/100 (A,B,G)", "RF shunt and cartridge load capacitance, R", [1653, 1015], "s407"),
   K("C408", "220P/100 (J; U,C,R,T) / 390P/100 (A,B,G)", "RF shunt and cartridge load capacitance, L", [1653, 1130], "s407"),
   K("R403", "120K", "cartridge load resistor, R (in parallel with R432 for audio)", [1720, 1020]),
   K("R404", "120K", "cartridge load resistor, L (in parallel with R435 for audio)", [1720, 1130])],
 "signalsIn": [{"name": "PHONO MM R / L (turntable cartridge)", "from": "PJ401"}],
 "signalsOut": [{"name": "filtered cartridge signal R / L", "to": "dsp5-phono-eq-amp"}],
 "supplies": [], "voltages": [], "adjustments": [],
 "failureModes": [
   fm("PHONO: one channel dead, intermittent or crackling when the plug is moved; other inputs fine.", ["PJ401", "L401/L402 (A,B,G)", "R455/R456 (J,U,C,R,T)", "R402/R405"],
      "The RCA socket's solder joints crack from years of plugging and cable weight; the tiny series coil or 47 Ω link is the only path for the signal, so one open part silences that channel.",
      "Mains unplugged: measure from the socket centre pin to C404 (R) / C409 (L): about 47 Ω (J,U,C,R,T) or a few tens of ohms through the coil plus 47 Ω (A,B,G). Reflow the socket joints."),
   fm("PHONO hums loudly on both channels although the turntable earth lead is connected.", ["PJ401 ground joints", "C401", "turntable lead"],
      "The cartridge signal is so small that any break in the ground return at the socket puts mains hum straight into the amplifier input.",
      "Continuity from the socket shell to the board ground (E); inspect the ground-lug connection. Short the PHONO sockets with shorting plugs: hum should vanish; if it does, the fault is outside the amplifier.", "medium"),
   fm("Treble on PHONO sounds dull or over-bright compared with the same record on another amplifier.", ["C405-C408"],
      "Total input capacitance (about 320 pF on J/U/C/R/T sets, 390 pF on A/B/G sets, plus the turntable cable) forms the load for a moving-magnet cartridge; a wrong or leaky capacitor shifts the top-octave response.",
      "Compare both channels; measure the capacitors out of circuit against the market table.", "low")],
 "src": src([1100, 850, 640, 440])
})
R.append({
 "id": "dsp5-phono-eq-amp", "name": "PHONO MM equaliser amplifier (IC401)", "printedLabel": "PHONO MM EQ AMP", "bbox": [1700, 620, 850, 850], "board": "DSP (5)", "category": "preamp", "gridRef": "C-2 to D-3",
 "beginner": ("Records are cut with the bass turned down and the treble turned up (the 'RIAA' curve) so the groove stays small and surface noise is masked. This amplifier undoes that: it boosts bass, cuts treble, and at the same time "
              "magnifies the cartridge's tiny signal roughly 60 times (at mid frequencies) up to the same level as a CD player or tuner. One chip, IC401, contains two identical amplifiers - the top one drawn on the sheet is the right channel, "
              "the bottom one the left. The exact tone correction is set by the resistors and two film capacitors per channel in the chip's feedback path (C425/C426 for the right channel, C429/C430 for the left); a separate large electrolytic capacitor per channel (C427, C428, 220 µF) completes the low-frequency return to ground. If this stage fails you get no sound, distortion, a loud hum or a 'thump' on PHONO only; "
              "every other source is unaffected."),
 "technician": ("IC401 NJM2068LD (single-in-line dual op-amp), supplies pin 8 +13.7 V / pin 4 -13.7 V via R443/R444 100 Ω (fire-proof type) from the ±15 V rails with C432/C435 100 µF/16 V local reservoirs. R channel = pins 5(+), 6(-), 7(out); L channel = pins 3(+), 2(-), 1(out). "
                "Input: C404/C409 1 µF/50 V coupling, R432/R435 82 kΩ bias return to ground. Non-inverting series-feedback RIAA: output -> R431 6.8 kΩ ∥ C426 0.011 µF -> R430 82 kΩ ∥ C425 0.039 µF -> R429 100 Ω -> (-) input; (-) input -> R433 150 Ω -> C427 220 µF/6.3 V -> ground "
                "(L: R438/C430, R437/C429, R436, R434, C428). Time constants 82 kΩ x 0.039 µF = 3.2 ms and 6.8 kΩ x 0.011 µF = 75 µs, mid zero (82 kΩ ∥ 6.8 kΩ)(0.039 + 0.011 µF) = 314 µs; low-frequency corner 150 Ω x 220 µF = 4.8 Hz. "
                "D401/D402 (s404, A,B,G only; 1SS133 or HSS104TD) across the op-amp inputs. Output: C424/C431 10 µF/25 V, R440/R441 47 kΩ to ground, R439/R442 100 Ω, C433/C434 1000 pF to ground -> PHR / PHL to the input selector. The signal pins are marked 0 V DC."),
 "keyComponents": [
   K("IC401", "NJM2068LD", "dual low-noise op-amp: R channel (pins 5,6,7) drawn on top, L channel (pins 3,2,1) below", [1910, 785]),
   K("C404", "1/50", "input coupling capacitor, R", [1730, 805]), K("C409", "1/50", "input coupling capacitor, L", [1730, 1335]),
   K("R432", "82K", "input bias resistor to ground, R", [1775, 890]), K("R435", "82K", "input bias resistor to ground, L", [1765, 1270]),
   K("D401", "1SS133 / HSS104TD (A,B,G only)", "protection diode between the two op-amp inputs, R", [1830, 780], "s404"),
   K("D402", "1SS133 / HSS104TD (A,B,G only)", "protection diode between the two op-amp inputs, L", [1830, 1355], "s404"),
   K("R429", "100", "feedback series resistor, R", [1872, 870]), K("R430", "82K", "RIAA feedback resistor (3180 µs with C425), R", [1950, 870]),
   K("C425", "0.039", "RIAA feedback capacitor (bass boost), R", [1955, 938]), K("R431", "6.8K", "RIAA feedback resistor (75 µs with C426), R", [2060, 870]),
   K("C426", "0.011", "RIAA feedback capacitor (treble cut), R", [2060, 938]),
   K("R433", "150", "gain-setting resistor to ground, R", [1830, 940]), K("C427", "220/6.3", "DC-blocking capacitor in the gain leg, R", [1835, 1025]),
   K("R436", "100", "feedback series resistor, L", [1875, 1270]), K("R437", "82K", "RIAA feedback resistor, L", [1950, 1270]),
   K("C429", "0.039", "RIAA feedback capacitor, L", [1960, 1210]), K("R438", "6.8K", "RIAA feedback resistor, L", [2060, 1270]),
   K("C430", "0.011", "RIAA feedback capacitor, L", [2060, 1210]),
   K("R434", "150", "gain-setting resistor to ground, L", [1830, 1195]), K("C428", "220/6.3", "DC-blocking capacitor in the gain leg, L", [1835, 1130]),
   K("C424", "10/25", "output coupling capacitor, R", [2145, 780]), K("R439", "100", "output series resistor, R", [2225, 780]),
   K("R440", "47K", "output bleed resistor to ground, R", [2188, 925]), K("C433", "1000P", "output RF shunt, R", [2320, 940]),
   K("C431", "10/25", "output coupling capacitor, L", [2145, 1360]), K("R442", "100", "output series resistor, L", [2230, 1360]),
   K("R441", "47K", "output bleed resistor to ground, L", [2188, 1230]), K("C434", "1000P", "output RF shunt, L", [2320, 1240]),
   K("C432", "100/16", "+13.7 V reservoir for IC401", [2422, 900]), K("C435", "100/16", "-13.7 V reservoir for IC401", [2422, 1240])],
 "signalsIn": [{"name": "cartridge signal R / L", "from": "dsp5-phono-input-network"}],
 "signalsOut": [{"name": "PHR / PHL (phono at line level)", "to": "dsp5-input-selector (IC403 pin 11, IC405 pin 11)"}],
 "supplies": ["+15 via R443 (13.7 V at pin 8)", "-15 via R444 (-13.7 V at pin 4)"],
 "voltages": [V("IC401 pin 8 (+V)", "13.7", [1922, 713]), V("IC401 pin 5 (+ input, R)", "0", [1860, 732]), V("IC401 pin 6 (- input, R)", "0", [1853, 782]), V("IC401 pin 7 (output, R)", "0", [1988, 763]),
              V("IC401 pin 2 (- input, L)", "0", [1857, 1312]), V("IC401 pin 3 (+ input, L)", "0", [1853, 1360]), V("IC401 pin 1 (output, L)", "0", [1986, 1340]), V("IC401 pin 4 (-V)", "-13.7", [1942, 1430])],
 "adjustments": [],
 "failureModes": [
   fm("No PHONO sound in either channel (or heavy distortion), all other inputs normal.", ["R443", "R444", "IC401"],
      "IC401 is fed through two 100 Ω fire-proof resistors on the supply rails. If either opens (or the chip fails and takes one out) the chip loses a supply rail and its outputs slam to the other rail or go dead.",
      "IC401 pin 8 = +13.7 V, pin 4 = -13.7 V, pins 1 and 7 = 0 V. A rail missing with ±14 V present on the far side of R443/R444 means the resistor is open - then suspect the chip too before fitting a new resistor.", "medium"),
   fm("PHONO has weak bass and a thin sound, or a low rumble/'motorboating', often in both channels.", ["C427", "C428"],
      "These 220 µF/6.3 V electrolytics sit in the gain-setting leg. As they dry out their value falls and their resistance rises, which raises the low-frequency roll-off point and reduces bass gain.",
      "Check C427/C428 for capacitance and ESR (should be near 220 µF, well under 1 Ω); compare the two channels with a 20 Hz-1 kHz sweep through an inverse-RIAA network if available.", "medium"),
   fm("A DC offset or loud thump on PHONO, or one channel's output sits at several volts.", ["IC401", "C404", "C409", "C424", "C431"],
      "A leaky input coupling capacitor or a damaged op-amp input shifts the stage's operating point; the DC gain is 1 because of C427/C428, so more than a few millivolts at pin 1 or 7 means a fault. Leaky output capacitors pass the offset on to the selector, causing clicks when switching sources.",
      "DC volts at IC401 pins 1 and 7 should read 0 V (printed). DC across R440/R441 should be 0 V.", "medium"),
   fm("PHONO channels differ in tone (one duller or brighter) or in level.", ["C425", "C426", "C429", "C430", "R430", "R431", "R437", "R438"],
      "The RIAA curve is set entirely by these parts; a drifted film capacitor or resistor changes the curve in that channel only.",
      "Measure the suspect channel's parts against the other channel: 82 kΩ, 6.8 kΩ, 0.039 µF, 0.011 µF.", "low")],
 "src": src([1700, 620, 850, 850])
})

# ------------------------------------------------------------------ line inputs / rec outs
def line_in(idx, rid, name, label, sig, y0, h, jackR, jackL, parts, grid, block, extra_beg=""):
    R.append({
     "id": rid, "name": name, "printedLabel": label, "bbox": [1100, y0, 600, h], "board": "DSP (5)", "category": "connector-field", "gridRef": grid,
     "beginner": ("The pair of rear-panel sockets marked %s (right channel on top, left below) with their small input filter. Each channel passes through a 470 Ω resistor and has a 470 pF capacitor to ground - together they stop radio interference "
                  "from getting in - and a 47 kΩ resistor to ground that gives the source a steady load and stops a 'pop' when you plug in. From here the signal goes straight to the electronic input selector. %sIf one channel of this input is dead or crackly "
                  "while other inputs are fine, the socket's solder joints are the first suspect.") % (label, extra_beg),
     "technician": ("%s jacks of %s. Per channel: series 470 Ω, shunt 47 kΩ and 470 pF/100 V to ground -> %s. Jack shells commoned to signal ground. Unity-gain passive; first-order RF low-pass at about 720 kHz (470 Ω x 470 pF).") % (label, block, sig),
     "keyComponents": parts,
     "signalsIn": [{"name": label + " R / L", "from": block}], "signalsOut": [{"name": sig, "to": "dsp5-input-selector"}],
     "supplies": [], "voltages": [], "adjustments": [],
     "failureModes": [
       fm("%s input: one channel silent, intermittent or crackling; fine on other inputs." % label, [block] + [p["ref"] for p in parts if p["ref"].startswith("R4") and p["type"] == "470"],
          "Cracked solder at the RCA socket block, a tarnished socket contact, or (rarely) an open 470 Ω series resistor. The parts are passive and otherwise very reliable.",
          "Mains unplugged: about 470 Ω from the socket centre pin to the matching selector pin and about 47 kΩ from the centre pin to ground. Wiggle the socket while measuring.")],
     "src": src([1100, y0, 600, h])})
line_in(1, "dsp5-input-cd", "CD input sockets and filter", "CD", "CDR / CDL", 1295, 320, None, None,
  [K("PJ401", "4-jack block (shared with PHONO)", "CD R / CD L sockets", [1340, 1327], "s411"), K("R407", "470", "series resistor, R", [1512, 1327]), K("R408", "47K", "load resistor to ground, R", [1428, 1385]),
   K("C410", "470P/100", "RF shunt, R", [1585, 1380]), K("R410", "470", "series resistor, L", [1512, 1547]), K("R409", "47K", "load resistor to ground, L", [1428, 1495]), K("C411", "470P/100", "RF shunt, L", [1585, 1495])],
  "B-3", "PJ401", "CD is also wired directly to the TAPE 1 record-out switch. ")
line_in(2, "dsp5-input-tuner", "TUNER input sockets and filter", "TUNER", "TUR / TUL", 1625, 340, None, None,
  [K("PJ402", "6-jack block (part by market, s412)", "TUNER R / L sockets (block also carries TAPE1/MD PB and REC)", [1340, 1690], "s412"), K("R411", "470", "series resistor, R", [1512, 1690]), K("R412", "47K", "load resistor to ground, R", [1428, 1740]),
   K("C412", "470P/100", "RF shunt, R", [1585, 1740]), K("R414", "470", "series resistor, L", [1512, 1910]), K("R413", "47K", "load resistor to ground, L", [1428, 1860]), K("C413", "470P/100", "RF shunt, L", [1585, 1855])],
  "B-3 to B-4", "PJ402")
line_in(3, "dsp5-input-tape1-pb", "TAPE 1/MD playback input sockets and filter", "TAPE1/MD PB", "T1R / T1L", 1990, 350, None, None,
  [K("PJ402", "6-jack block", "TAPE1/MD PB R / L sockets", [1340, 2055], "s412"), K("R415", "470", "series resistor, R", [1512, 2055]), K("R416", "47K", "load resistor to ground, R", [1428, 2110]),
   K("C414", "470P/100", "RF shunt, R", [1585, 2110]), K("R418", "470", "series resistor, L", [1512, 2277]), K("R417", "47K", "load resistor to ground, L", [1428, 2225]), K("C415", "470P/100", "RF shunt, L", [1585, 2225]),
   K("C402", "0.1", "signal ground to chassis coupling at this jack block", [1262, 2210])],
  "B-4", "PJ402", "PB means 'playback': this is where the tape or MiniDisc deck's output plugs in. ")
line_in(4, "dsp5-input-tape2-pb", "TAPE 2 playback input sockets and filter", "TAPE2 PB", "T2R / T2L", 2720, 350, None, None,
  [K("PJ403", "4-jack block (part by market, s413)", "TAPE2 PB R / L sockets (block also carries TAPE2 REC)", [1340, 2787], "s413"), K("R421", "470", "series resistor, R", [1512, 2787]), K("R422", "47K", "load resistor to ground, R", [1428, 2840]),
   K("C418", "470P/100", "RF shunt, R", [1585, 2845]), K("R424", "470", "series resistor, L", [1512, 3008]), K("R423", "47K", "load resistor to ground, L", [1428, 2955]), K("C419", "470P/100", "RF shunt, L", [1585, 2955]),
   K("C403", "0.1", "signal ground to chassis coupling at this jack block", [1270, 2940])],
  "B-5 to B-6", "PJ403", "TAPE 2 is the 'monitor' deck: its playback does not go through the main input selector but through a separate tape-monitor switch after it. ")
R[-1]["signalsOut"] = [{"name": "T2R / T2L", "to": "dsp5-tape2-monitor (IC404 pins 20 and 9)"}]

def rec_out(rid, name, label, sig, y0, h, parts, grid, block, frm):
    R.append({
     "id": rid, "name": name, "printedLabel": label, "bbox": [1100, y0, 600, h], "board": "DSP (5)", "category": "connector-field", "gridRef": grid,
     "beginner": ("The pair of sockets marked %s: they send a copy of the source to a recorder. The signal comes from the electronic record-out switches, through a 470 Ω resistor that protects "
                  "the switch chip if the socket is shorted, with a 470 pF capacitor to ground to keep radio interference out. Nothing here is affected by the volume control. If the recorder gets no signal on one channel, suspect the socket joints, "
                  "then the switch chip that feeds it.") % label,
     "technician": "%s jacks of %s. %s -> series 470 Ω -> jack, 470 pF/100 V shunt to ground on the switch side of the 470 Ω series resistor. Source: %s." % (label, block, sig, frm),
     "keyComponents": parts,
     "signalsIn": [{"name": sig, "from": frm}], "signalsOut": [{"name": label + " R / L", "to": block}],
     "supplies": [], "voltages": [], "adjustments": [],
     "failureModes": [
       fm("Nothing (or one channel only) reaches the recorder from %s, but the source plays normally through the speakers." % label, [block] + [p["ref"] for p in parts if p["type"] == "470"] + ["IC403/IC404/IC405 (whichever feeds it)"],
          "Record outputs are a separate path from the listening path. An open 470 Ω resistor, a cracked socket joint, or a failed switch section in the analog-switch chip breaks only the recording feed.",
          "Play a source, then measure the audio with a scope or AC millivoltmeter on both sides of the 470 Ω resistor. Present before but not after = resistor or socket; absent before = follow the net back to the switch chip.")],
     "src": src([1100, y0, 600, h])})
rec_out("dsp5-output-tape1-rec", "TAPE 1/MD record output sockets", "TAPE1/MD REC", "T1RR / T1RL", 2370, 340,
  [K("PJ402", "6-jack block", "TAPE1/MD REC R / L sockets", [1340, 2423], "s412"), K("R419", "470", "series output resistor, R", [1512, 2423]), K("C416", "470P/100", "RF shunt, R", [1585, 2480]),
   K("R420", "470", "series output resistor, L", [1512, 2643]), K("C417", "470P/100", "RF shunt, L", [1585, 2590])], "B-5", "PJ402", "dsp5-tape1-recout-selector (IC404 pins 22 and 7)")
rec_out("dsp5-output-tape2-rec", "TAPE 2 record output sockets", "TAPE2 REC", "T2RR / T2RL", 3080, 370,
  [K("PJ403", "4-jack block", "TAPE2 REC R / L sockets", [1340, 3153], "s413"), K("R425", "470", "series output resistor, R", [1512, 3153]), K("C420", "470P/100", "RF shunt, R", [1585, 3215]),
   K("R426", "470", "series output resistor, L", [1512, 3375]), K("C421", "470P/100", "RF shunt, L", [1585, 3320])], "B-6", "PJ403", "dsp5-input-selector (IC403 pin 12 / IC405 pin 12, the selected source before the tape monitor)")
# keep regions in top-to-bottom order
order = ["dsp5-phono-input-network", "dsp5-phono-eq-amp", "dsp5-input-cd", "dsp5-input-tuner", "dsp5-input-tape1-pb", "dsp5-output-tape1-rec", "dsp5-input-tape2-pb", "dsp5-output-tape2-rec"]
R.sort(key=lambda r: order.index(r["id"]))

# ------------------------------------------------------------------ 6ch
ch6 = [("MAIN R", "6R", 3518, "R427", "R428", "C423", "C422", "R469", [1512,3518],[1428,3575],[1585,3580],[1650,3518],[1713,3580]),
       ("MAIN L", "6L", 3740, "R460", "R459", "C448", "C449", "R470", [1512,3740],[1428,3690],[1585,3680],[1650,3740],[1713,3685]),
       ("SUB WOOFER", "6SW", 3885, "R461", "R462", "C451", "C450", "R471", [1512,3885],[1428,3940],[1585,3940],[1650,3885],[1713,3940]),
       ("CENTER", "6C", 4107, "R464", "R463", "C452", "C453", "R472", [1512,4107],[1428,4050],[1585,4050],[1650,4107],[1713,4050]),
       ("SURROUND R", "6SR", 4248, "R465", "R466", "C455", "C454", "R473", [1512,4248],[1428,4305],[1585,4305],[1650,4248],[1713,4305]),
       ("SURROUND L", "6SL", 4470, "R468", "R467", "C456", "C457", "R474", [1512,4470],[1428,4418],[1585,4415],[1650,4470],[1713,4418])]
kc = [K("PJ404", "6-jack block (part by market, s414)", "6CH DISCRETE INPUT sockets", [1340, 3518], "s414")]
for nm, sig, y, rs, rp, cp, cc, rb, a1, a2, a3, a4, a5 in ch6:
    kc += [K(rs, "470", "series resistor, " + nm, a1), K(rp, "47K", "load resistor to ground, " + nm, a2), K(cp, "220P/100", "RF shunt, " + nm, a3),
           K(cc, "4.7/50", "coupling capacitor, " + nm + " -> " + sig, a4), K(rb, "330K", "bias resistor to XE ground at the buffer input, " + nm, a5)]
R.append({
 "id": "dsp5-6ch-input", "name": "6-channel discrete input sockets and filters (external decoder input)", "printedLabel": "6CH DISCRETE INPUT / EXTERNAL DECODER", "bbox": [1040, 3455, 810, 1090], "board": "DSP (5)", "category": "connector-field", "gridRef": "B-6 to C-8",
 "beginner": ("Six sockets for an outboard surround decoder (or, today, a multichannel disc player): front MAIN right and left, SUB WOOFER, CENTER, and SURROUND right and left. When you pick the external-decoder input, "
              "these six signals bypass all of the amplifier's own digital processing and go, one wire per channel, to the volume control. Each socket has the same little network: a 470 Ω series resistor and 220 pF capacitor against radio "
              "interference, a 47 kΩ load, then a 4.7 µF capacitor that blocks any DC from the source, and a 330 kΩ resistor that holds the buffer input at zero volts. A single dead channel on this input only (say, no centre) points at that "
              "channel's socket, capacitor or buffer."),
 "technician": ("PJ404 six-jack block. Per channel: series 470 Ω, shunt 47 kΩ, shunt 220 pF/100 V, series 4.7 µF/50 V (positive plate toward the buffer), 330 kΩ to XE -> nets 6R, 6L, 6SW, 6C, 6SR, 6SL to the µPC4570G2 followers. "
                "The jack shells and all shunt parts return to XE, the 6-channel ground, which goes to CB404 on its own pins (separate from E). High-pass corner 4.7 µF x 330 kΩ = 0.1 Hz."),
 "keyComponents": kc,
 "signalsIn": [{"name": "MAIN R/L, SUB WOOFER, CENTER, SURROUND R/L from an external decoder", "from": "PJ404"}],
 "signalsOut": [{"name": "6R, 6L, 6SW, 6C, 6SR, 6SL", "to": "dsp5-6ch-buffer"}],
 "supplies": [], "voltages": [], "adjustments": [],
 "failureModes": [
   fm("External-decoder (6CH) input: one channel missing or crackling; the same speaker works on other sources.", ["PJ404", "C422/C449/C450/C453/C454/C457 (that channel's 4.7 µF)", "that channel's 470 Ω resistor"],
      "Each channel has exactly one series resistor and one series electrolytic; a cracked socket joint or an open/dried capacitor removes only that channel.",
      "Feed a tone into the dead socket and follow it: socket pin -> after 470 Ω -> after the 4.7 µF capacitor (net 6x) -> buffer output (net Xx)."),
   fm("A thump or DC shift in one channel when the 6CH input is selected.", ["C422", "C449", "C450", "C453", "C454", "C457"],
      "A leaky coupling capacitor lets DC from the source (or its own leakage current through 330 kΩ) reach the buffer, which passes it on at unity gain.",
      "The buffer inputs and outputs (IC406-IC408 pins 3/5 and 1/7) should all read 0 V DC.", "low")],
 "src": src([1040, 3455, 810, 1090])
})

# ------------------------------------------------------------------ selectors
in_names = [(2, "AX", "VIDEO AUX (front-panel AUX sockets, via TONE CON (6) and CB402)"), (3, "LD", "LD player audio (via TONE CON (5))"), (4, "TV", "TV/DBS audio (via TONE CON (5))"),
            (5, "V1", "VCR 1 playback audio (via TONE CON (5))"), (6, "V2", "VCR 2 playback audio (via TONE CON (5))"), (7, "V3", "VCR 3 playback audio (via TONE CON (5))"),
            (8, "T1", "TAPE 1/MD playback"), (9, "TU", "TUNER"), (10, "CD", "CD"), (11, "PH", "PHONO (output of the EQ amp)")]
yR = [1603, 1636, 1669, 1702, 1735, 1768, 1801, 1834, 1867, 1900]
yL = [1998, 2032, 2066, 2100, 2133, 2166, 2200, 2233, 2266, 2300]
volt_sel = []
for (p, n, d), y in zip(in_names, yR): volt_sel.append(V("IC403 pin %d (%sR)" % (p, n), "0", [2457, y - 17]))
volt_sel.append(V("IC403 pin 12 (common = SR / T2RR)", "0", [2605, 1881]))
for (p, n, d), y in zip(in_names, yL): volt_sel.append(V("IC405 pin %d (%sL)" % (p, n), "0", [2457, y - 17]))
volt_sel.append(V("IC405 pin 12 (common = SL / T2RL)", "0", [2603, 2282]))
R.append({
 "id": "dsp5-input-selector", "name": "Input selector (IC403 right channel, IC405 left channel - pins 2 to 12)", "printedLabel": "INPUT SELECTOR", "bbox": [2398, 1570, 295, 810], "board": "DSP (5)", "category": "input-select", "gridRef": "D-3 to E-4",
 "beginner": ("This is the source selector. Each of the two chips (IC403 for the right channel, IC405 for the left) contains a row of ten electronic on/off switches - drawn as bow-tie shapes - whose far ends are all joined together. "
              "The microprocessor closes just one of the ten, so only the chosen source (AUX, LD, TV, VCR 1-3, TAPE 1, TUNER, CD or PHONO) reaches the common output wire. There is no moving contact to wear or get dirty, which is why a "
              "25-year-old DSP-A1 rarely has a noisy selector - but a switch inside the chip can fail, leaving one source dead, or stuck on so that it leaks into everything. The common output goes two places: on to the tape-monitor switch "
              "(towards the speakers) and directly to the TAPE 2 REC sockets."),
 "technician": ("TC9273N-004 analog function switch, used as two independent 10:1 banks; this block is the bank on pins 2-11 (S1-S10) with common pin 12. Inputs (R on IC403 / L on IC405): 2 AX, 3 LD, 4 TV, 5 V1, 6 V2, 7 V3, 8 T1, 9 TU, 10 CD, 11 PH. "
                "Common pin 12 = net SR / SL to IC404 pin 21 / pin 8 (TAPE2 MONITOR), and the same node is T2RR / T2RL to the TAPE2 REC jacks through R425/R426 470 Ω. All switch pins printed 0 V DC; the switches pass ground-referenced audio "
                "between VDD +14.1 V and VSS -14.1 V. Selection is latched from the 3-wire serial bus (see dsp5-selector-control)."),
 "keyComponents": [K("IC403", "TC9273N-004", "right-channel switch bank, pins 2-11 -> 12", [2520, 1750]), K("IC405", "TC9273N-004", "left-channel switch bank, pins 2-11 -> 12", [2520, 2150])],
 "signalsIn": [{"name": "AXR/AXL", "from": "CB402"}, {"name": "LDR/LDL, TVR/TVL, V1R/V1L, V2R/V2L, V3R/V3L", "from": "CB403 / CB401"}, {"name": "T1R/T1L", "from": "dsp5-input-tape1-pb"}, {"name": "TUR/TUL", "from": "dsp5-input-tuner"},
               {"name": "CDR/CDL", "from": "dsp5-input-cd"}, {"name": "PHR/PHL", "from": "dsp5-phono-eq-amp"}],
 "signalsOut": [{"name": "SR / SL (selected source)", "to": "dsp5-tape2-monitor"}, {"name": "T2RR / T2RL", "to": "dsp5-output-tape2-rec"}],
 "supplies": ["VDD +14.1 V", "VSS -14.1 V", "GND"], "voltages": volt_sel, "adjustments": [],
 "failureModes": [
   fm("One source is dead in one channel (right or left) on every listening mode, although its socket and filter test good.", ["IC403 (right)", "IC405 (left)"],
      "One switch element inside the chip has failed open. Because right and left use separate chips, the fault is in one channel only.",
      "Select the source; scope the input pin and pin 12 of the chip for that channel: the same signal should appear on both. Signal on the input pin but not on pin 12 (while other sources do come through) = failed switch."),
   fm("A faint copy of one source is heard behind whatever is selected ('crosstalk'), or a source cannot be switched off.", ["IC403", "IC405", "CET2/SCK/SDT lines"],
      "A switch element stuck closed, or the chip not receiving its latch pulse so it keeps an old selection.",
      "Check the three control lines pulse when the input knob is turned (dsp5-selector-control). If they do and a switch stays on, replace the chip.", "low"),
   fm("Loud click or thump every time the input is changed.", ["source DC offset", "phono output coupling capacitors C424/C431", "IC403", "IC405"],
      "The switches are meant to join points that are all at 0 V DC. If any input carries a DC offset (leaky capacitor upstream, or a source with DC on its output) the step is heard as a click.",
      "Every switch pin should read 0 V DC, as printed. Find the pin that does not.", "medium")],
 "src": src([2398, 1570, 295, 810])
})
R.append({
 "id": "dsp5-tape2-monitor", "name": "TAPE 2 monitor switch (IC404 pins 19-21 and 8-10)", "printedLabel": "TAPE2 MONITOR", "bbox": [2700, 1885, 190, 520], "board": "DSP (5)", "category": "input-select", "gridRef": "E-4 to E-5",
 "beginner": ("A two-way switch per channel that decides what goes on to the rest of the amplifier: either the source picked by the input selector, or the playback from the TAPE 2 deck. That is the classic 'tape monitor' function - "
              "while recording on TAPE 2 from the selected source you can flip to TAPE 2 and hear what is actually on the tape. Because TAPE 2 enters after the main selector, the TAPE 2 record sockets still receive the selected source. The SOCE feed to the other record-out switches branches off after the monitor."),
 "technician": ("IC404 TC9162AN. Right: R-S5 pin 21 = SR (selector output), R-S6 pin 20 = T2R (TAPE2 PB), R-COM3 pin 19 = net R -> C439 -> IC402. Left: L-S5 pin 8 = SL, L-S6 pin 9 = T2L, L-COM3 pin 10 = net L -> C444 -> IC402. The signal pins are marked 0 V DC."),
 "keyComponents": [K("IC404", "TC9162AN", "tape-monitor section: S5/S6 -> COM3, both channels", [2765, 2150])],
 "signalsIn": [{"name": "SR / SL", "from": "dsp5-input-selector"}, {"name": "T2R / T2L", "from": "dsp5-input-tape2-pb"}],
 "signalsOut": [{"name": "R / L", "to": "dsp5-main-buffer"}],
 "supplies": ["VDD +14.1 V", "VSS -14.1 V"],
 "voltages": [V("IC404 pin 21 (SR)", "0", [2745, 1904]), V("IC404 pin 20 (T2R)", "0", [2738, 1979]), V("IC404 pin 19 (R, common)", "0", [2842, 1950]),
              V("IC404 pin 8 (SL)", "0", [2645, 2316]), V("IC404 pin 9 (T2L)", "0", [2645, 2349]), V("IC404 pin 10 (L, common)", "0", [2842, 2349])],
 "adjustments": [],
 "failureModes": [
   fm("No analog source reaches the speakers in one channel (or both), yet the TAPE 2 REC and other record outputs still carry signal.", ["IC404", "C439", "C444", "IC402"],
      "Everything you listen to from the analog inputs funnels through this one switch pair and the buffer after it; the record outputs for TAPE 2 branch off before it.",
      "Scope IC404 pin 21 / pin 8 (signal in) and pin 19 / pin 10 (signal out) with a source playing and TAPE 2 monitor off."),
   fm("TAPE 2 monitor cannot be selected, or cannot be cancelled.", ["IC404", "control lines"], "Switch section or its latch not responding.", "As for the input selector: verify the serial control pulses, then the chip.", "low")],
 "src": src([2700, 1885, 190, 520])
})
yR2 = [2434, 2467, 2500, 2534, 2567, 2600, 2633, 2667, 2700, 2734]
yL2 = [2799, 2832, 2865, 2898, 2931, 2965, 2998, 3031, 3065, 3098]
rec_names = [(27, "AX"), (26, "LD"), (25, "TV"), (24, None), (23, "V2"), (22, "V3"), (21, None), (20, None), (19, "SOCE"), (18, None)]
volt_v1 = []
for (p, n), y in zip(rec_names, yR2):
    volt_v1.append(V("IC403 pin %d (%s)" % (p, (n + "R") if n else "unused input, tied to ground"), "0", [2447 if n != "SOCE" else 2382, y - 17]))
volt_v1.append(V("IC403 pin 17 (common = V1RR)", "0", [2605, 2717]))
for (p, n), y in zip(rec_names, yL2):
    volt_v1.append(V("IC405 pin %d (%s)" % (p, (n + "L") if n else "unused input, tied to ground"), "0", [2447 if n != "SOCE" else 2378, y - 17]))
volt_v1.append(V("IC405 pin 17 (common = V1RL)", "0", [2598, 3082]))
R.append({
 "id": "dsp5-vcr1-recout-selector", "name": "VCR 1 record-out selector (IC403 / IC405 - pins 17 to 27)", "printedLabel": "VCR1 RECOUT SELECTOR", "bbox": [2398, 2400, 295, 745], "board": "DSP (5)", "category": "input-select", "gridRef": "D-5 to E-6",
 "beginner": ("The second row of ten switches in the same two chips. It chooses what is sent to the audio REC OUT sockets of VCR 1. It can pick the sound of another video source directly (AUX, LD, TV, VCR 2 or VCR 3) or the 'SOCE' line, "
              "which is a copy of whatever stereo source the amplifier is currently playing. VCR 1's own playback is deliberately not on the list - feeding a recorder its own output would make a howling loop. Four of the ten switch inputs are not used and are tied to ground."),
 "technician": ("Second bank of each TC9273N-004 (pins 27-18 = S1-S10, common pin 17). Inputs R (IC403) / L (IC405): 27 AX, 26 LD, 25 TV, 24 grounded, 23 V2, 22 V3, 21 grounded, 20 grounded, 19 SOCER / SOCEL (buffered selected source via C445/R454, C438/R446), 18 grounded. "
                "Common pin 17 = V1RR / V1RL -> CB403 pin 8 / CB401 pin 9 -> TONE CON (5) -> VCR 1 audio REC OUT jacks. All pins printed 0 V."),
 "keyComponents": [K("IC403", "TC9273N-004", "right-channel bank, pins 27-18 -> 17", [2520, 2585]), K("IC405", "TC9273N-004", "left-channel bank, pins 27-18 -> 17", [2520, 2950])],
 "signalsIn": [{"name": "AXR/AXL, LDR/LDL, TVR/TVL, V2R/V2L, V3R/V3L", "from": "CB402, CB403, CB401"}, {"name": "SOCER / SOCEL", "from": "dsp5-recout-feed"}],
 "signalsOut": [{"name": "V1RR / V1RL", "to": "CB403 pin 8 / CB401 pin 9"}],
 "supplies": ["VDD +14.1 V", "VSS -14.1 V"], "voltages": volt_v1, "adjustments": [],
 "failureModes": [
   fm("VCR 1 records picture but no sound (or one channel) from a particular source, while that source plays normally through the speakers.", ["IC403 (right)", "IC405 (left)", "CB401/CB403 and their cables"],
      "The record path uses different switch elements from the listening path, so it can fail on its own; the signal then has to cross the flat cables to the TONE CON board before reaching the VCR 1 sockets.",
      "With the source playing, look for audio on IC403/IC405 pin 17 and on CB403 pin 8 (V1RR) / CB401 pin 9 (V1RL).")],
 "src": src([2398, 2400, 295, 745])
})
R.append({
 "id": "dsp5-tape1-recout-selector", "name": "TAPE 1 record-out selector (IC404 pins 22-24 and 5-7)", "printedLabel": "TAPE1 RECOUT SELECTOR", "bbox": [2398, 3250, 345, 205], "board": "DSP (5)", "category": "input-select", "gridRef": "D-6 to E-6",
 "beginner": ("A two-way switch per channel feeding the TAPE 1/MD REC sockets. One position sends the 'SOCE' line (a copy of the stereo listening signal). The other sends CD directly. Opening both switches cuts the feed to the recorder."),
 "technician": ("IC404 TC9162AN. Right: R-S4 pin 23 = SOCER, R-S3 pin 24 = CDR, R-COM2 pin 22 = T1RR -> R419 470 Ω -> TAPE1/MD REC R. Left: L-S4 pin 6 = SOCEL, L-S3 pin 5 = CDL, L-COM2 pin 7 = T1RL -> R420 -> TAPE1/MD REC L. All pins 0 V."),
 "keyComponents": [K("IC404", "TC9162AN", "TAPE 1 record-out section: S3/S4 -> COM2", [2520, 3293])],
 "signalsIn": [{"name": "SOCER / SOCEL", "from": "dsp5-recout-feed"}, {"name": "CDR / CDL", "from": "dsp5-input-cd"}],
 "signalsOut": [{"name": "T1RR / T1RL", "to": "dsp5-output-tape1-rec"}],
 "supplies": ["VDD +14.1 V", "VSS -14.1 V"],
 "voltages": [V("IC404 pin 23 (SOCER)", "0", [2447, 3263], "printed with a stray bar over the 0"), V("IC404 pin 24 (CDR)", "0", [2455, 3296]), V("IC404 pin 22 (T1RR, common)", "0", [2582, 3296]),
              V("IC404 pin 6 (SOCEL)", "0", [2447, 3358]), V("IC404 pin 5 (CDL)", "0", [2449, 3396]), V("IC404 pin 7 (T1RL, common)", "0", [2575, 3390])],
 "adjustments": [],
 "failureModes": [
   fm("TAPE 1/MD deck gets no signal to record (one or both channels) although the source is heard normally.", ["IC404", "R419", "R420", "C438", "C445", "R446", "R454"],
      "Either the switch section is open or the SOCE feed (10 µF + 470 Ω from the buffer) that supplies it has failed.",
      "Audio on IC404 pin 23 / pin 6 (SOCER/SOCEL)? If yes but not on pin 22 / pin 7, the chip; if no, go back to C445/C438 and IC402.", "medium")],
 "src": src([2398, 3250, 345, 205])
})
R.append({
 "id": "dsp5-vcr23-recout-inhibit", "name": "VCR 2 / VCR 3 record-out inhibit switches (IC404 pins 25-27 and 2-4)", "printedLabel": "VCR2/3 RECOUT INHIBIT", "bbox": [2398, 3460, 345, 220], "board": "DSP (5)", "category": "input-select", "gridRef": "D-6 to E-7",
 "beginner": ("VCR 2 and VCR 3 each have an on/off switch per audio channel to their record sockets. The switches pass or cut SOCE, the copy of the stereo listening signal. Cutting that feed can keep a recorder from receiving its own playback signal and creating feedback."),
 "technician": ("IC404 TC9162AN. Right: R-S1 pin 27 = V2RR, R-S2 pin 26 = V3RR, R-COM1 pin 25 = SOCER. Left: L-S1 pin 2 = V2RL, L-S2 pin 3 = V3RL, L-COM1 pin 4 = SOCEL. The signal flows from the common to the S pins. "
                "V2RR/V3RR leave on CB403 pins 3/2, V2RL/V3RL on CB401 pins 3/2. All pins 0 V."),
 "keyComponents": [K("IC404", "TC9162AN", "VCR 2/3 record-out inhibit section: COM1 -> S1/S2", [2520, 3575])],
 "signalsIn": [{"name": "SOCER / SOCEL", "from": "dsp5-recout-feed"}],
 "signalsOut": [{"name": "V2RR, V3RR", "to": "CB403 pins 3, 2"}, {"name": "V2RL, V3RL", "to": "CB401 pins 3, 2"}],
 "supplies": ["VDD +14.1 V", "VSS -14.1 V"],
 "voltages": [V("IC404 pin 27 (V2RR)", "0", [2383, 3496]), V("IC404 pin 26 (V3RR)", "0", [2383, 3526]), V("IC404 pin 25 (SOCER, common)", "0", [2573, 3506]),
              V("IC404 pin 2 (V2RL)", "0", [2383, 3591]), V("IC404 pin 3 (V3RL)", "0", [2383, 3627]), V("IC404 pin 4 (SOCEL, common)", "0", [2561, 3615])],
 "adjustments": [],
 "failureModes": [
   fm("VCR 2 or VCR 3 records no sound (or one channel) from any source.", ["IC404", "CB401/CB403 and cables", "TONE CON (5) board"],
      "One switch element open, or a break on the way to the VCR sockets, which are on another board.",
      "Audio on IC404 pin 25 / pin 4 (SOCE) and on pins 27/26/2/3 with a different source selected.", "low"),
   fm("Howl or echo when a VCR set to pass its input through is selected as the source.", ["IC404", "control data"],
      "If the inhibit switch fails closed, the recorder's own output is returned to its input, forming a loop.",
      "With VCR 2 selected, pin 27 and pin 2 should carry no signal; with VCR 3 selected, pins 26 and 3.", "low")],
 "src": src([2398, 3460, 345, 220])
})
R.append({
 "id": "dsp5-selector-control", "name": "Switch-chip supply and serial control (IC403, IC404, IC405 - VDD, VSS, CK, DATA, STB)", "bbox": [2940, 690, 1010, 520], "board": "DSP (5)", "category": "digital-io", "gridRef": "E-2 to G-3",
 "beginner": ("Each switch chip is drawn twice on the sheet: its switches down in the selector blocks, and here its 'housekeeping' pins. The chips need a positive and a negative supply (about +14 V and -14 V) so they can pass audio that swings both "
              "sides of zero. They are told which switches to close by three wires from the front-panel microprocessor: DATA carries the bits, CK (clock) steps them in one at a time, and STB (strobe) says 'now use the new setting'. "
              "All three chips share the same three wires. If these wires or the supplies are missing, the selector freezes on its power-up state or passes nothing - every analog input is affected at once."),
 "technician": ("IC405 (L-Ch), IC404, IC403 (R-Ch): pin 1 VSS = -14.1 V via R458 100 Ω (fire-proof) from -15, C447 0.22 µF/25 V to GND; pin 28 VDD = +14.1 V via R457 100 Ω (fire-proof) from +15, C446 0.22 µF/25 V to GND. "
                "TC9273N: pin 13 GND, 14 CK, 15 DATA, 16 STB. TC9162AN: pin 13 ST, 14 GND, 15 CK, 16 DATA. Bus: CK <- SCK (CB404), DATA <- SDT, STB/ST <- CET2. Printed idle levels: CK 0.1 V, DATA 0.1 V, STB/ST 0 V."),
 "keyComponents": [K("IC405", "TC9273N-004", "left-channel switch chip (supply/control pins)", [3165, 920]), K("IC404", "TC9162AN", "monitor / record-out switch chip (supply/control pins)", [3435, 920]),
                   K("IC403", "TC9273N-004", "right-channel switch chip (supply/control pins)", [3700, 920]),
                   K("R457", "100 (fire-proof)", "feed resistor +15 -> VDD of the three switch chips", [3890, 718]), K("R458", "100 (fire-proof)", "feed resistor -15 -> VSS of the three switch chips", [3000, 757]),
                   K("C446", "0.22/25", "VDD decoupling", [3310, 895]), K("C447", "0.22/25", "VSS decoupling", [3033, 895])],
 "signalsIn": [{"name": "CET2 (strobe), SCK (clock), SDT (data)", "from": "CB404 pins as drawn 9, 10, 11 (FUNCTION board microprocessor)"}], "signalsOut": [],
 "supplies": ["+15 via R457 (VDD 14.1 V)", "-15 via R458 (VSS -14.1 V)", "GND"],
 "voltages": [V("IC405 pin 1 (VSS)", "-14.1", [3105, 783]), V("IC405 pin 28 (VDD)", "14.1", [3290, 807]), V("IC405 pin 13 (GND)", "0", [3057, 960]), V("IC405 pin 14 (CK)", "0.1", [3075, 995]), V("IC405 pin 16 (STB)", "0", [3272, 960]), V("IC405 pin 15 (DATA)", "0.1", [3262, 1022]),
              V("IC404 pin 1 (VSS)", "-14.1", [3373, 780]), V("IC404 pin 28 (VDD)", "14.1", [3550, 807]), V("IC404 pin 13 (ST)", "0", [3349, 960]), V("IC404 pin 14 (GND)", "0", [3337, 997]), V("IC404 pin 16 (DATA)", "0.1", [3550, 962]), V("IC404 pin 15 (CK)", "0.1", [3530, 998]),
              V("IC403 pin 1 (VSS)", "-14.1", [3642, 780]), V("IC403 pin 28 (VDD)", "14.1", [3818, 808]), V("IC403 pin 13 (GND)", "0", [3602, 962]), V("IC403 pin 14 (CK)", "0.1", [3600, 997]), V("IC403 pin 16 (STB)", "0", [3807, 962]), V("IC403 pin 15 (DATA)", "0.1", [3820, 998])],
 "adjustments": [],
 "failureModes": [
   fm("All analog inputs (CD, tuner, tape, phono, video-source audio) silent or badly distorted at once; digital inputs and the 6CH input still work.", ["R457", "R458", "C446", "C447", "CB404 / cable #5"],
      "The three switch chips share one +14 V and one -14 V feed, each through a single 100 Ω fire-proof resistor. If one opens, the chips lose a rail: the switches then clip one half of the audio or block it completely.",
      "VDD (pin 28) = +14.1 V and VSS (pin 1) = -14.1 V on all three chips. If a rail is missing, measure both ends of R457/R458; if the resistor is open look for a shorted 0.22 µF capacitor or chip before replacing it with the same fire-proof type."),
   fm("Input selector does not respond: display changes but the sound stays on one source (or stays silent).", ["CB404 / cable #5", "CET2, SCK, SDT wiring", "FUNCTION board microprocessor port"],
      "The chips only change state when clocked data followed by a strobe arrives; a broken conductor in the flat cable or a dead port leaves them latched.",
      "Scope CK, DATA and STB/ST while turning the INPUT selector: bursts of 0-5 V pulses should appear on all three. Idle levels are printed as 0.1 V, 0.1 V and 0 V.", "medium")],
 "src": src([2940, 690, 1010, 520])
})
# ------------------------------------------------------------------ buffers
R.append({
 "id": "dsp5-main-buffer", "name": "Stereo buffer amplifier (IC402)", "printedLabel": "BUFFER", "bbox": [2900, 1790, 690, 680], "board": "DSP (5)", "category": "preamp", "gridRef": "E-4 to F-5",
 "beginner": ("After the switches, the chosen stereo signal passes through IC402, a 'buffer'. It does not make the signal bigger; it makes it stronger - able to drive the cable to the FUNCTION board and the record outputs without the switches "
              "having to supply any current (electronic switches distort if they are asked to drive a load). The top amplifier drawn is the right channel, the bottom one the left. Its outputs are the wires labelled R and L on connector CB404. "
              "If this chip or its coupling capacitors fail, every analog source goes quiet or distorted in one or both channels."),
 "technician": ("IC402 NJM2068LD, both halves as voltage followers ((-) tied to output). Supplies pin 8 +14.1 V / pin 4 -14.1 V straight from the ±15 V lines. Per channel: IC404 common -> R448/R451 1 MΩ to ground (discharges the switch side) -> C439/C444 4.7 µF/50 V -> (+) input, "
                "with C440/C443 (s410: 100 pF, or 220 pF on A,B,G) to ground and a bootstrapped bias network: R447/R452 47 kΩ from (+) to a node that is driven from the output through C441/C442 4.7 µF/50 V and returned to ground by R449/R450 10 kΩ. "
                "Bootstrapping makes the 47 kΩ look many times larger at audio frequencies, so the CMOS switches see a very light load. Right = pins 3, 2, 1; left = pins 5, 6, 7. Outputs: R -> CB404 'R', L -> CB404 'L', and to the record-out feed (C445, C438). The signal pins are marked 0 V DC."),
 "keyComponents": [K("IC402", "NJM2068LD", "dual op-amp, unity-gain buffers: R (pins 3,2,1) on top, L (pins 5,6,7) below", [3390, 1990]),
                   K("C439", "4.7/50", "input coupling capacitor, R", [3015, 1967]), K("C444", "4.7/50", "input coupling capacitor, L", [3015, 2367]),
                   K("R448", "1M", "bleed resistor to ground on the switch side, R", [2955, 2080]), K("R451", "1M", "bleed resistor to ground on the switch side, L", [2950, 2260]),
                   K("C440", "100P/100 (J; U,C,R,T) / 220P/100 (A,B,G)", "RF shunt at the buffer input, R", [3122, 2080], "s410"), K("C443", "100P/100 (J; U,C,R,T) / 220P/100 (A,B,G)", "RF shunt at the buffer input, L", [3122, 2265], "s410"),
                   K("R447", "47K", "bias resistor (bootstrapped), R", [3233, 2010]), K("R452", "47K", "bias resistor (bootstrapped), L", [3233, 2310]),
                   K("C441", "4.7/50", "bootstrap capacitor from the output, R", [3305, 2073]), K("C442", "4.7/50", "bootstrap capacitor from the output, L", [3305, 2262]),
                   K("R449", "10K", "bootstrap node resistor to ground, R", [3233, 2120]), K("R450", "10K", "bootstrap node resistor to ground, L", [3233, 2205])],
 "signalsIn": [{"name": "R / L", "from": "dsp5-tape2-monitor (IC404 pins 19, 10)"}],
 "signalsOut": [{"name": "R, L (selected analog stereo source)", "to": "CB404 (FUNCTION board)"}, {"name": "buffered R / L", "to": "dsp5-recout-feed"}],
 "supplies": ["+15 (14.1 V at pin 8)", "-15 (-14.1 V at pin 4)"],
 "voltages": [V("IC402 pin 8 (+V)", "14.1", [3430, 1917]), V("IC402 pin 3 (+ input, R)", "0", [3318, 1952]), V("IC402 pin 2 (- input, R)", "0", [3330, 2008]), V("IC402 pin 1 (output, R)", "0", [3498, 1964]),
              V("IC402 pin 6 (- input, L)", "0", [3355, 2298]), V("IC402 pin 5 (+ input, L)", "0", [3323, 2350]), V("IC402 pin 7 (output, L)", "0", [3475, 2328]), V("IC402 pin 4 (-V)", "-14.1", [3430, 2420])],
 "adjustments": [],
 "failureModes": [
   fm("Every analog source is missing, weak in the bass or distorted in one channel; digital sources are fine.", ["C439", "C444", "IC402", "C441", "C442"],
      "The 4.7 µF coupling capacitors are small electrolytics that lose capacitance with age (thin, bass-light sound) or go open (no sound). A failed op-amp half sticks its output at a supply rail.",
      "IC402 pins 1 and 7 = 0 V DC. Compare the audio on IC404 pin 19 / pin 10 with IC402 pin 1 / pin 7: they should be identical."),
   fm("Low-frequency instability ('motorboating') or a slow thump after switching inputs.", ["C441", "C442", "R449", "R450"],
      "The bootstrap network feeds the output back to the input bias point; if the capacitor leaks or the 10 kΩ resistor opens, the input loses its DC reference to ground.",
      "DC at pins 3 and 5 must be 0 V and stay there.", "low")],
 "src": src([2900, 1790, 690, 680])
})
R.append({
 "id": "dsp5-recout-feed", "name": "Record-out feed network (SOCER / SOCEL source bus)", "bbox": [2780, 2860, 260, 300], "board": "DSP (5)", "category": "other", "gridRef": "E-5 to E-6",
 "beginner": ("A copy of the buffered stereo signal is tapped off here for the recorders. Each channel goes through a 10 µF capacitor and a 470 Ω resistor onto a shared line the sheet calls SOCER (right) and SOCEL (left) - short for 'source'. "
              "The record-out switches for TAPE 1, VCR 1, VCR 2 and VCR 3 all draw from this line. The 470 Ω resistor means a shorted recorder lead cannot drag down the sound you are listening to."),
 "technician": ("IC402 pin 1 (R) -> C445 10 µF/25 V -> R453 100 kΩ to ground, R454 470 Ω -> SOCER (IC403 pin 19, IC404 pins 23 and 25). IC402 pin 7 (L) -> C438 10 µF/25 V -> R445 100 kΩ to ground, R446 470 Ω -> SOCEL (IC405 pin 19, IC404 pins 6 and 4)."),
 "keyComponents": [K("C445", "10/25", "coupling capacitor, R record feed", [2990, 2915]), K("R453", "100K", "bleed resistor to ground, R", [2955, 2977]), K("R454", "470", "series resistor to SOCER", [2990, 3095]),
                   K("C438", "10/25", "coupling capacitor, L record feed", [2815, 2905]), K("R445", "100K", "bleed resistor to ground, L", [2860, 2977]), K("R446", "470", "series resistor to SOCEL", [2815, 3095])],
 "signalsIn": [{"name": "buffered R / L", "from": "dsp5-main-buffer"}],
 "signalsOut": [{"name": "SOCER / SOCEL", "to": "dsp5-vcr1-recout-selector, dsp5-tape1-recout-selector, dsp5-vcr23-recout-inhibit"}],
 "supplies": [], "voltages": [], "adjustments": [],
 "failureModes": [
   fm("No recorder (TAPE 1, VCR 1-3) gets the selected analog source in one channel, although TAPE 2 REC and the speakers are fine.", ["C445 (right)", "C438 (left)", "R454", "R446"],
      "All those record outputs share this one feed per channel; TAPE 2 REC is taken from before the buffer and is not affected.",
      "Audio present at IC402 pin 1 / pin 7 but not on the SOCER / SOCEL side of R454 / R446.", "medium")],
 "src": src([2780, 2860, 260, 300])
})
buf6 = [("IC406", "6R", "XR", 3, 2, 1, [3410, 2910]), ("IC406", "6L", "XL", 5, 6, 7, [3410, 3112]), ("IC407", "6SW", "XSW", 3, 2, 1, [3410, 3290]),
        ("IC407", "6C", "XC", 5, 6, 7, [3410, 3545]), ("IC408", "6SR", "XSR", 3, 2, 1, [3410, 3720]), ("IC408", "6SL", "XSL", 5, 6, 7, [3410, 3922])]
R.append({
 "id": "dsp5-6ch-buffer", "name": "6-channel input buffers (IC406, IC407, IC408)", "printedLabel": "BUFFER", "bbox": [3180, 2520, 640, 1620], "board": "DSP (5)", "category": "preamp", "gridRef": "E-5 to F-7",
 "beginner": ("Six identical helper amplifiers, two in each of three chips, one for each channel of the external-decoder input (front right and left, subwoofer, centre, surround right and left). Each simply copies its input to its output with "
              "enough strength to drive the long ribbon cable to the FUNCTION board, where the electronic volume control is. Gain is exactly one, so these stages do not change loudness or tone. A failed half-chip takes out one channel of the 6CH input only."),
 "technician": ("IC406-IC408 µPC4570G2 (printed 'UPC4570G2'), each half a voltage follower: (+) input from the 6x net, (-) tied to the output. IC406: pins 3/2/1 = 6R -> XR, pins 5/6/7 = 6L -> XL. IC407: 3/2/1 = 6SW -> XSW, 5/6/7 = 6C -> XC. "
                "IC408: 3/2/1 = 6SR -> XSR, 5/6/7 = 6SL -> XSL. Supplies: pin 8 +12.6 V via R476 100 Ω (fire-proof) from +15, pin 4 -12.5 V via R475 100 Ω (fire-proof) from -15, with C458/C459 10 µF/25 V to XE. "
                "The 1.5 V drop across each feed resistor corresponds to about 15 mA for the three chips. Outputs go directly (no series resistor or capacitor) to CB404. All inputs and outputs 0 V DC."),
 "keyComponents": [K(ic, "UPC4570G2", "follower: %s -> %s (pins %d, %d, %d)" % (i, o, a, b, c), at) for ic, i, o, a, b, c, at in buf6] +
                  [K("R476", "100 (fire-proof)", "feed resistor +15 -> pin 8 of IC406-IC408", [3633, 2685]), K("R475", "100 (fire-proof)", "feed resistor -15 -> pin 4 of IC406-IC408", [3667, 2590]),
                   K("C458", "10/25", "+12.6 V decoupling to XE", [3580, 3340]), K("C459", "10/25", "-12.5 V decoupling to XE", [3580, 3490])],
 "signalsIn": [{"name": "6R, 6L, 6SW, 6C, 6SR, 6SL", "from": "dsp5-6ch-input"}],
 "signalsOut": [{"name": "XR, XL, XSW, XC, XSR, XSL", "to": "CB404 (FUNCTION board)"}],
 "supplies": ["+15 via R476 (12.6 V)", "-15 via R475 (-12.5 V)", "XE (6-channel ground)"],
 "voltages": [V("IC406 pin 8 (+V)", "12.6", [3378, 2833]), V("IC406 pin 3 (+ input, 6R)", "0", [3325, 2875]), V("IC406 pin 2 (- input)", "0", [3330, 2928]), V("IC406 pin 1 (output, XR)", "0", [3505, 2892]),
              V("IC406 pin 6 (- input)", "0", [3362, 3068]), V("IC406 pin 5 (+ input, 6L)", "0", [3317, 3115]), V("IC406 pin 7 (output, XL)", "0", [3537, 3093]), V("IC406 pin 4 (-V)", "-12.5", [3373, 3173]),
              V("IC407 pin 8 (+V)", "12.6", [3378, 3222]), V("IC407 pin 3 (+ input, 6SW)", "0", [3320, 3247]), V("IC407 pin 2 (- input)", "0", [3337, 3312]), V("IC407 pin 1 (output, XSW)", "0", [3510, 3270]),
              V("IC407 pin 6 (- input)", "0", [3340, 3508]), V("IC407 pin 5 (+ input, 6C)", "0", [3325, 3547]), V("IC407 pin 7 (output, XC)", "0", [3532, 3523]), V("IC407 pin 4 (-V)", "-12.5", [3372, 3604]),
              V("IC408 pin 8 (+V)", "12.6", [3381, 3648]), V("IC408 pin 3 (+ input, 6SR)", "0", [3318, 3682]), V("IC408 pin 2 (- input)", "0", [3333, 3748]), V("IC408 pin 1 (output, XSR)", "0", [3507, 3702]),
              V("IC408 pin 6 (- input)", "0", [3340, 3885]), V("IC408 pin 5 (+ input, 6SL)", "0", [3310, 3926]), V("IC408 pin 7 (output, XSL)", "0", [3493, 3906]), V("IC408 pin 4 (-V)", "-12.5", [3370, 3986])],
 "adjustments": [],
 "failureModes": [
   fm("6CH / external-decoder input: all six channels dead or grossly distorted; other sources fine.", ["R476", "R475", "C458", "C459", "IC406", "IC407", "IC408"],
      "The three chips share one +12.6 V and one -12.5 V feed, each through a single 100 Ω fire-proof carbon resistor (R476/R475, HV455100). A short on that rail - in any of the three chips or in the bypass capacitor C458/C459 - can overload the resistor until it opens, and then all six followers lose that rail.",
      "Pin 8 = +12.6 V and pin 4 = -12.5 V on each chip. A rail near 0 V with 14 V on the other end of R476/R475 = open resistor. A rail that is low while the resistor runs hot means a load on that rail, but the symptom alone does not say which part: with the unit off and unplugged, check the bypass capacitor and each of the three chips separately (lifting supply pins only with the power off) before replacing anything."),
   fm("One channel of the 6CH input dead or sitting at a DC voltage on this board.", ["the op-amp half for that channel (IC406, IC407 or IC408)"],
      "A failed follower can sit at or near a supply rail. These follower outputs are DC-coupled only as far as the cable: on FUNCTION each X input enters through a coupling capacitor (C112-C117, pdfPage 57), so a static offset here cannot reach a loudspeaker. At most it causes a click or thump when the source is switched, or clipping/distortion on that channel; a persistent DC fault at a speaker output points to the power amplifier, not to this board.",
      "Outputs (pins 1 and 7 of each chip) should read 0 V DC; compare with the other channels.", "medium")],
 "src": src([3180, 2520, 640, 1620])
})
# ------------------------------------------------------------------ supply
R.append({
 "id": "dsp5-supply-distribution", "name": "±15 V supply entry and decoupling", "bbox": [2560, 650, 330, 830], "board": "DSP (5)", "category": "power-supply", "gridRef": "D-2 to E-3",
 "beginner": ("The board makes no power of its own. A positive and a negative supply of about 15 V arrive from the FUNCTION board on two pins of connector CB404. Here they are smoothed by capacitors and then shared out through small 100 Ω "
              "'feed' resistors: one pair for the phono amplifier, one pair for the switch chips, one pair for the six-channel buffers. The resistors stop noise travelling between stages along the supply wires and, being a flame-proof type, "
              "can go open if a chip shorts. The sheet prints the voltage found after each resistor, so a meter quickly shows which branch is in trouble."),
 "technician": ("+15 / -15 enter on CB404 (drawn positions 13 / 12), measured 14.1 V at the board (IC402 is connected directly and reads ±14.1 V). C436 / C437 10 µF/25 V from each rail to ground. Branches: R443 / R444 100 Ω -> IC401 (±13.7 V, about 4 mA) with C432 / C435 100 µF/16 V; "
                "R457 / R458 100 Ω -> switch chips VDD / VSS (±14.1 V, negligible drop) with C446 / C447 0.22 µF; R476 / R475 100 Ω -> IC406-408 (+12.6 / -12.5 V, about 15 mA) with C458 / C459 10 µF/25 V. "
                "The six 100 Ω resistors carry the half-filled-square mark = FIRE PROOF CARBON FILM RESISTOR in the sheet's legend."),
 "keyComponents": [K("R443", "100 (fire-proof)", "feed resistor +15 -> IC401 pin 8", [2593, 690]), K("R444", "100 (fire-proof)", "feed resistor -15 -> IC401 pin 4", [2648, 1447]),
                   K("C436", "10/25", "+15 rail decoupling to ground", [2855, 900]), K("C437", "10/25", "-15 rail decoupling to ground", [2855, 1240])],
 "signalsIn": [{"name": "+15, -15, E (ground)", "from": "CB404 (FUNCTION board)"}], "signalsOut": [],
 "supplies": ["+15 (printed 14.1 V)", "-15 (printed -14.1 V)", "E"],
 "voltages": [V("+15 rail at the board (IC402 pin 8, fed directly)", "14.1", [3430, 1917]), V("-15 rail at the board (IC402 pin 4, fed directly)", "-14.1", [3430, 2420]),
              V("after R443 (IC401 pin 8)", "13.7", [1922, 713]), V("after R444 (IC401 pin 4)", "-13.7", [1942, 1430]),
              V("after R457 (switch-chip VDD)", "14.1", [3290, 807]), V("after R458 (switch-chip VSS)", "-14.1", [3105, 783]),
              V("after R476 (IC406-408 pin 8)", "12.6", [3378, 2833]), V("after R475 (IC406-408 pin 4)", "-12.5", [3373, 3173])],
 "adjustments": [],
 "failureModes": [
   fm("Whole board dead: no analog source and no 6CH input, in both channels.", ["CB404 / cable #5", "FUNCTION board ±15 V regulators"],
      "Both rails come in through one flat cable; a cable fault or a failed regulator upstream removes them for every stage here.",
      "Measure +14 V and -14 V between the +15 / -15 contacts of CB404 and E. If absent here, the fault is on the FUNCTION / power-supply side, not on this board."),
   fm("Hum or buzz on all analog inputs that is absent on digital inputs.", ["C436", "C437", "C432", "C435", "ground (E) contacts of CB404"],
      "Dried-out decoupling electrolytics let supply ripple reach the op-amps, and a poor ground contact in the cable makes the board 'float' on the hum currents.",
      "AC ripple on the ±14 V rails should be only a few millivolts; check continuity of every E contact.", "low")],
 "src": src([2560, 650, 330, 830])
})
# ------------------------------------------------------------------ connectors as regions
R.append({
 "id": "dsp5-connector-cb404", "name": "Connector CB404 - to the FUNCTION board (cable #5)", "bbox": [3890, 1460, 500, 700], "board": "DSP (5)", "category": "connector-field", "gridRef": "G-3 to G-4",
 "beginner": ("The board's main link, a 19-way flat cable to the FUNCTION board. It carries out the chosen stereo signal (R and L) and the six external-decoder channels (XL, XR, XC, XSW, XSL, XSR), each kept apart by ground wires (E and XE) to "
              "stop them leaking into one another, and brings in the ±15 V supplies and the three control wires for the switch chips. Almost every fault symptom on this board can also be caused by this one connector, so reseat it (mains unplugged) before suspecting chips."),
 "technician": ("CB404, 19-pin, type 52044, cable '#5' to FUNCTION, sheet P-E69/J67 square B-2. As drawn top to bottom: XE, XSW, XC, XR, XL, XSR, XSL, XE, CET2, SCK, SDT, -15, +15, E, R, E, E, L, E. "
                "NOTE: the board artwork (pdfPage 43) and the FUNCTION sheet (pdfPage 57) both order the contacts CET2, SCK, SDT, -15, +15, XE, XSW, XC, XR, XL, XSR, XSL, XE, E, R, E, E, L, E - the drawing here has moved the X group to the top, so do not count pins from this drawing."),
 "keyComponents": [K("CB404", "19-pin connector (52044)", "signals, control and power to/from the FUNCTION board", [4023, 1805])],
 "signalsIn": [{"name": "+15, -15, CET2, SCK, SDT", "from": "FUNCTION board"}], "signalsOut": [{"name": "R, L, XR, XL, XC, XSW, XSR, XSL", "to": "FUNCTION board"}],
 "supplies": ["+15", "-15", "E", "XE"], "voltages": [], "adjustments": [],
 "failureModes": [
   fm("Intermittent loss of all analog inputs, or crackles when the chassis is tapped.", ["CB404", "flat cable #5"],
      "A single aged connector carries the supplies, the control bus and all audio outputs of this board.", "Reseat and inspect with the mains unplugged; check solder joints at the board edge.", "medium")],
 "src": src([3890, 1460, 500, 700])
})
R.append({
 "id": "dsp5-connector-cb402", "name": "Connector CB402 - front AUX audio from TONE CON (6) (cable #83)", "bbox": [2610, 270, 350, 390], "board": "DSP (5)", "category": "connector-field", "gridRef": "E-1",
 "beginner": "A small three-wire lead bringing the sound from the front-panel VIDEO AUX sockets: right (AXR), ground (AXE) and left (AXL). It goes to input 2 of the selector and to the VCR 1 record-out selector.",
 "technician": "CB402, 3-pin: 1 AXR, 2 AXE, 3 AXL. Cable '#83' from TONE CON (6) W803 (pdfPage 59, type PH7002SRE), sheet P-E71/J69 square J-2. AXR -> IC403 pins 2 and 27; AXL -> IC405 pins 2 and 27; AXE joins board ground.",
 "keyComponents": [K("CB402", "3-pin connector", "AUX R / ground / L in", [2765, 602])],
 "signalsIn": [{"name": "AXR, AXE, AXL", "from": "TONE CON (6) W803"}], "signalsOut": [{"name": "AXR / AXL", "to": "dsp5-input-selector, dsp5-vcr1-recout-selector"}],
 "supplies": [], "voltages": [], "adjustments": [],
 "failureModes": [fm("Front VIDEO AUX audio missing or humming; rear inputs fine.", ["CB402", "cable #83", "TONE CON (6) board"], "The only path for the front AUX audio; an open ground wire (AXE) gives hum, an open signal wire gives silence in one channel.",
                     "Continuity of the three wires end to end; audio on IC403/IC405 pin 2 with AUX selected.", "low")],
 "src": src([2610, 270, 350, 390])
})
R.append({
 "id": "dsp5-connectors-cb401-cb403", "name": "Connectors CB401 (left) and CB403 (right) - video-source audio to/from TONE CON (5)", "bbox": [2140, 4480, 960, 370], "board": "DSP (5)", "category": "connector-field", "gridRef": "D-8 to E-8",
 "beginner": ("Two ten-way board-to-board connectors, one for all the left-channel wires and one for the right. The audio sockets for LD, TV and the three VCRs are on a different board (TONE CON (5)); their playback sound comes in here to the "
              "selector, and the record-out sound for VCR 1, 2 and 3 goes back out the same way. If the sound of every video source is missing in one channel, the connector for that channel is the first thing to check."),
 "technician": ("CB401 (10-pin, type 53290) = left: E, V3RL, V2RL, V3L, V2L, V1L, LDL, TVL, V1RL, E -> TONE CON (5) CB504 (type 52418), sheet P-E71/J69 square G-2. "
                "CB403 (10-pin, 53290) = right: E, V3RR, V2RR, V3R, V2R, V1R, LDR, V1RR, TVR, E -> TONE CON (5) CB501, square H-2. Note that pins 8 and 9 are in a different order on the two connectors (TVL, V1RL versus V1RR, TVR)."),
 "keyComponents": [K("CB401", "10-pin connector (53290)", "left-channel video-source audio in / VCR rec out", [2359, 4595]), K("CB403", "10-pin connector (53290)", "right-channel video-source audio in / VCR rec out", [2896, 4595])],
 "signalsIn": [{"name": "LDL, TVL, V1L, V2L, V3L / LDR, TVR, V1R, V2R, V3R", "from": "TONE CON (5) CB504 / CB501"}],
 "signalsOut": [{"name": "V1RL, V2RL, V3RL / V1RR, V2RR, V3RR", "to": "TONE CON (5) CB504 / CB501"}],
 "supplies": ["E"], "voltages": [], "adjustments": [],
 "failureModes": [fm("All video-source audio (LD, TV, VCR 1-3) missing or noisy in the left channel only (CB401) or the right channel only (CB403); CD, tuner and tape are fine.", ["CB401", "CB403", "mating connectors CB504 / CB501 on TONE CON (5)"],
                     "Each connector carries one whole channel of every video source, so a poor connector shows up as a one-channel fault across all those sources.",
                     "Reseat the boards; measure contact-to-contact resistance; look for cracked solder where the connectors meet the board.", "medium")],
 "src": src([2140, 4480, 960, 370])
})

# ------------------------------------------------------------------ ICs
def sw_pins(ref, side, ys1, ys2):
    out = []
    for (p, n, d), y in zip(in_names, ys1):
        out.append({"pin": p, "label": n + side, "net": d + (", right" if side == "R" else ", left"), "voltage": "0", "at": [2520, y]})
    out.append({"pin": 12, "label": "(common)", "net": ("SR -> IC404 pin 21, and T2RR -> TAPE2 REC R" if side == "R" else "SL -> IC404 pin 8, and T2RL -> TAPE2 REC L"), "voltage": "0", "at": [2565 if side == "R" else 2575, ys1[-1] + 16]})
    for (p, n), y in zip(rec_names, ys2):
        if n is None: lab, net = "(no name)", "unused switch input, tied to ground"
        elif n == "SOCE": lab, net = "SOCE" + side, "buffered selected-source bus from IC402 via " + ("C445/R454" if side == "R" else "C438/R446")
        else: lab, net = n + side, n + side + " (same net as the input-selector pin)"
        out.append({"pin": p, "label": lab, "net": net, "voltage": "0", "at": [2520, y]})
    out.append({"pin": 17, "label": "(common)", "net": "V1R" + side + " -> " + ("CB403 pin 8" if side == "R" else "CB401 pin 9") + " (VCR 1 REC OUT)", "voltage": "0", "at": [2570, ys2[-1] + 15]})
    return sorted(out, key=lambda d: d["pin"])
def ctl_9273(x, vs):
    return [{"pin": 1, "label": "VSS", "net": "-15 via R458", "voltage": "-14.1", "at": [x - 25, 825]}, {"pin": 13, "label": "GND", "net": "GND", "voltage": "0", "at": [x - 25, 968]},
            {"pin": 14, "label": "CK", "net": "SCK (CB404)", "voltage": "0.1", "at": [x - 25, 1003]}, {"pin": 15, "label": "DATA", "net": "SDT (CB404)", "voltage": "0.1", "at": [x + 37, 1003]},
            {"pin": 16, "label": "STB", "net": "CET2 (CB404)", "voltage": "0", "at": [x + 37, 968]}, {"pin": 28, "label": "VDD", "net": "+15 via R457", "voltage": "14.1", "at": [x + 37, 825]}]
ic403_pins = sorted(sw_pins("IC403", "R", yR, yR2) + ctl_9273(3700, None), key=lambda d: d["pin"])
ic405_pins = sorted(sw_pins("IC405", "L", yL, yL2) + ctl_9273(3165, None), key=lambda d: d["pin"])
ic404_pins = [
 {"pin": 1, "label": "VSS", "net": "-15 via R458", "voltage": "-14.1", "at": [3408, 825]},
 {"pin": 2, "label": "V2RL", "net": "L-S1: VCR 2 REC OUT L -> CB401 pin 3", "voltage": "0", "at": [2520, 3609]}, {"pin": 3, "label": "V3RL", "net": "L-S2: VCR 3 REC OUT L -> CB401 pin 2", "voltage": "0", "at": [2520, 3641]},
 {"pin": 4, "label": "(common)", "net": "L-COM1: SOCEL", "voltage": "0", "at": [2575, 3630]},
 {"pin": 5, "label": "CDL", "net": "L-S3: CD L", "voltage": "0", "at": [2520, 3410]}, {"pin": 6, "label": "(no name)", "net": "L-S4: SOCEL", "voltage": "0", "at": [2520, 3376]},
 {"pin": 7, "label": "(common)", "net": "L-COM2: T1RL -> R420 -> TAPE1/MD REC L", "voltage": "0", "at": [2563, 3425]},
 {"pin": 8, "label": "SL", "net": "L-S5: selected source L from IC405 pin 12", "voltage": "0", "at": [2765, 2333]}, {"pin": 9, "label": "T2L", "net": "L-S6: TAPE 2 PB L", "voltage": "0", "at": [2765, 2367]},
 {"pin": 10, "label": "L", "net": "L-COM3: net L -> C444 -> IC402 pin 5", "voltage": "0", "at": [2808, 2350]},
 {"pin": 13, "label": "ST", "net": "CET2 (CB404)", "voltage": "0", "at": [3408, 968]}, {"pin": 14, "label": "GND", "net": "GND", "voltage": "0", "at": [3408, 1003]},
 {"pin": 15, "label": "CK", "net": "SCK (CB404)", "voltage": "0.1", "at": [3470, 1003]}, {"pin": 16, "label": "DATA", "net": "SDT (CB404)", "voltage": "0.1", "at": [3470, 968]},
 {"pin": 19, "label": "R", "net": "R-COM3: net R -> C439 -> IC402 pin 3", "voltage": "0", "at": [2808, 1950]},
 {"pin": 20, "label": "T2R", "net": "R-S6: TAPE 2 PB R", "voltage": "0", "at": [2765, 1966]}, {"pin": 21, "label": "SR", "net": "R-S5: selected source R from IC403 pin 12", "voltage": "0", "at": [2765, 1933]},
 {"pin": 22, "label": "(common)", "net": "R-COM2: T1RR -> R419 -> TAPE1/MD REC R", "voltage": "0", "at": [2563, 3325]},
 {"pin": 23, "label": "(no name)", "net": "R-S4: SOCER", "voltage": "0", "at": [2520, 3276]}, {"pin": 24, "label": "CDR", "net": "R-S3: CD R", "voltage": "0", "at": [2520, 3310]},
 {"pin": 25, "label": "(common)", "net": "R-COM1: SOCER", "voltage": "0", "at": [2575, 3530]},
 {"pin": 26, "label": "V3RR", "net": "R-S2: VCR 3 REC OUT R -> CB403 pin 2", "voltage": "0", "at": [2520, 3542]}, {"pin": 27, "label": "V2RR", "net": "R-S1: VCR 2 REC OUT R -> CB403 pin 3", "voltage": "0", "at": [2520, 3509]},
 {"pin": 28, "label": "VDD", "net": "+15 via R457", "voltage": "14.1", "at": [3470, 825]}]
doc["ics"] = [
 {"ref": "IC401", "type": "NJM2068LD", "typeNote": "schematic prints 'NJM2068LD'; the pin-out figure caption prints 'NJM2068L-D'", "function": "Dual OP-Amp - PHONO MM equaliser amplifier (R = pins 5,6,7; L = pins 3,2,1)", "package": "8-pin single in-line (pins in one row, as drawn in the figure)",
  "partsListName": "NJM2068LD", "partNo": "XM356A00", "bbox": [1855, 735, 120, 100], "bboxes": [[1855, 735, 120, 100], [1855, 1310, 120, 100]], "region": "dsp5-phono-eq-amp", "referenceFigure": ["fig-ic401-402"],
  "pins": [{"pin": 1, "label": "(OUT1)", "net": "L output -> C431, feedback R438/C430", "voltage": "0"}, {"pin": 2, "label": "(-IN1)", "net": "L feedback node (R436, R434, D402)", "voltage": "0"}, {"pin": 3, "label": "(+IN1)", "net": "L input (C409, R435, D402)", "voltage": "0"},
           {"pin": 4, "label": "(-Vcc)", "net": "-15 via R444", "voltage": "-13.7"}, {"pin": 5, "label": "(+IN2)", "net": "R input (C404, R432, D401)", "voltage": "0"}, {"pin": 6, "label": "(-IN2)", "net": "R feedback node (R429, R433, D401)", "voltage": "0"},
           {"pin": 7, "label": "(OUT2)", "net": "R output -> C424, feedback R431/C426", "voltage": "0"}, {"pin": 8, "label": "(+Vcc)", "net": "+15 via R443", "voltage": "13.7"}],
  "pinsNote": "The schematic prints only pin numbers; the names in brackets come from the pin-out figure on this sheet.", "src": src([1700, 620, 850, 850])},
 {"ref": "IC402", "type": "NJM2068LD", "function": "Dual OP-Amp - stereo unity-gain buffer after the tape-monitor switch (R = pins 3,2,1; L = pins 5,6,7)", "package": "8-pin single in-line",
  "partsListName": "NJM2068LD", "partNo": "XM356A00", "bbox": [3360, 1950, 120, 90], "bboxes": [[3360, 1950, 120, 90], [3360, 2305, 120, 90]], "region": "dsp5-main-buffer", "referenceFigure": ["fig-ic401-402"],
  "pins": [{"pin": 1, "label": "(OUT1)", "net": "R output -> CB404 'R', C441, C445", "voltage": "0"}, {"pin": 2, "label": "(-IN1)", "net": "tied to pin 1", "voltage": "0"}, {"pin": 3, "label": "(+IN1)", "net": "R input from C439", "voltage": "0"},
           {"pin": 4, "label": "(-Vcc)", "net": "-15", "voltage": "-14.1"}, {"pin": 5, "label": "(+IN2)", "net": "L input from C444", "voltage": "0"}, {"pin": 6, "label": "(-IN2)", "net": "tied to pin 7", "voltage": "0"},
           {"pin": 7, "label": "(OUT2)", "net": "L output -> CB404 'L', C442, C438", "voltage": "0"}, {"pin": 8, "label": "(+Vcc)", "net": "+15", "voltage": "14.1"}], "src": src([2900, 1790, 690, 680])},
 {"ref": "IC403", "type": "TC9273N-004", "function": "Analog Function Switch - right channel ('R-Ch' printed on the symbol): INPUT SELECTOR (pins 2-11 -> 12) and VCR1 RECOUT SELECTOR (pins 27-18 -> 17)", "package": "28-pin DIP",
  "partsListName": "TC9273N-004", "partNo": "XP580A00", "bbox": [3655, 800, 90, 240], "bboxes": [[3655, 800, 90, 240], [2398, 1570, 233, 385], [2398, 2400, 233, 365]], "region": "dsp5-input-selector", "referenceFigure": ["fig-ic403-405"],
  "sections": [{"printedLabel": "INPUT SELECTOR", "region": "dsp5-input-selector", "pins": "2-11 inputs, 12 common"}, {"printedLabel": "VCR1 RECOUT SELECTOR", "region": "dsp5-vcr1-recout-selector", "pins": "27-18 inputs, 17 common"},
               {"printedLabel": "(supply / control)", "region": "dsp5-selector-control", "pins": "1, 13-16, 28"}],
  "pins": ic403_pins, "src": src([2398, 1570, 295, 1575])},
 {"ref": "IC404", "type": "TC9162AN", "function": "Analog Function Switch - TAPE2 MONITOR (S5/S6 -> COM3), TAPE1 RECOUT SELECTOR (S3/S4 -> COM2), VCR2/3 RECOUT INHIBIT (S1/S2 -> COM1), both channels", "package": "28-pin DIP",
  "partsListName": "TC9162AN", "partNo": "XR027A00", "bbox": [3390, 800, 90, 240], "bboxes": [[3390, 800, 90, 240], [2709, 1890, 123, 510], [2398, 3250, 233, 205], [2398, 3460, 233, 220]], "region": "dsp5-tape2-monitor", "referenceFigure": ["fig-ic404"],
  "sections": [{"printedLabel": "TAPE2 MONITOR", "region": "dsp5-tape2-monitor", "pins": "21, 20 -> 19 (R); 8, 9 -> 10 (L)"}, {"printedLabel": "TAPE1 RECOUT SELECTOR", "region": "dsp5-tape1-recout-selector", "pins": "23, 24 -> 22 (R); 6, 5 -> 7 (L)"},
               {"printedLabel": "VCR2/3 RECOUT INHIBIT", "region": "dsp5-vcr23-recout-inhibit", "pins": "25 -> 27, 26 (R); 4 -> 2, 3 (L)"}, {"printedLabel": "(supply / control)", "region": "dsp5-selector-control", "pins": "1, 13-16, 28"}],
  "pins": sorted(ic404_pins + [
      {"pin": n, "label": label, "onSchematic": False, "src": src([5590, 2700, 540, 630])}
      for n, label in [(11, "L-S7"), (12, "L-COM4"), (17, "R-COM4"), (18, "R-S7")]
  ], key=lambda p: p["pin"]),
  "pinsNote": "Pins 11, 12, 17 and 18 appear only in the reference block diagram. The circuit drawing gives no connections or voltages for them.", "src": src([2398, 1885, 492, 1795])},
 {"ref": "IC405", "type": "TC9273N-004", "function": "Analog Function Switch - left channel ('L-Ch' printed on the symbol): INPUT SELECTOR (pins 2-11 -> 12) and VCR1 RECOUT SELECTOR (pins 27-18 -> 17)", "package": "28-pin DIP",
  "partsListName": "TC9273N-004", "partNo": "XP580A00", "bbox": [3120, 800, 90, 240], "bboxes": [[3120, 800, 90, 240], [2398, 1965, 233, 415], [2398, 2765, 233, 380]], "region": "dsp5-input-selector", "referenceFigure": ["fig-ic403-405"],
  "sections": [{"printedLabel": "INPUT SELECTOR", "region": "dsp5-input-selector", "pins": "2-11 inputs, 12 common"}, {"printedLabel": "VCR1 RECOUT SELECTOR", "region": "dsp5-vcr1-recout-selector", "pins": "27-18 inputs, 17 common"},
               {"printedLabel": "(supply / control)", "region": "dsp5-selector-control", "pins": "1, 13-16, 28"}],
  "pins": ic405_pins, "src": src([2398, 1965, 295, 1180])},
]
for ic, (a, b) in (("IC406", (("6R", "XR"), ("6L", "XL"))), ("IC407", (("6SW", "XSW"), ("6C", "XC"))), ("IC408", (("6SR", "XSR"), ("6SL", "XSL")))):
    ats = [x[6] for x in buf6 if x[0] == ic]
    doc["ics"].append({"ref": ic, "type": "UPC4570G2", "fullType": "µPC4570G2", "typeNote": "schematic prints 'UPC4570G2'; the figure caption prints 'µPC4570G2'; parts list 'uPC4570G2'",
      "function": "Dual OP-Amp - unity-gain buffers for the 6CH input: %s -> %s (pins 3,2,1) and %s -> %s (pins 5,6,7)" % (a[0], a[1], b[0], b[1]), "package": "8-pin (drawn as a dual-in-line outline in the figure)",
      "partsListName": "uPC4570G2", "partNo": "XF291A00", "bbox": [ats[0][0] - 50, ats[0][1] - 45, 120, 90], "bboxes": [[ats[0][0] - 50, ats[0][1] - 45, 120, 90], [ats[1][0] - 50, ats[1][1] - 45, 120, 90]], "region": "dsp5-6ch-buffer", "referenceFigure": ["fig-ic406-408"],
      "pins": [{"pin": 1, "label": "(OUT1)", "net": a[1] + " -> CB404", "voltage": "0"}, {"pin": 2, "label": "(-IN1)", "net": "tied to pin 1", "voltage": "0"}, {"pin": 3, "label": "(+IN1)", "net": a[0], "voltage": "0"},
               {"pin": 4, "label": "(-Vcc)", "net": "-15 via R475", "voltage": "-12.5"}, {"pin": 5, "label": "(+IN2)", "net": b[0], "voltage": "0"}, {"pin": 6, "label": "(-IN2)", "net": "tied to pin 7", "voltage": "0"},
               {"pin": 7, "label": "(OUT2)", "net": b[1] + " -> CB404", "voltage": "0"}, {"pin": 8, "label": "(+Vcc)", "net": "+15 via R476", "voltage": "12.6"}], "src": src([3180, 2520, 640, 1620])})
doc["ics"].sort(key=lambda d: d["ref"])

# ------------------------------------------------------------------ connectors
cb404 = ["XE", "XSW", "XC", "XR", "XL", "XSR", "XSL", "XE", "CET2", "SCK", "SDT", "-15", "+15", "E", "R", "E", "E", "L", "E"]
cb404_note = {"XE": "6-channel signal ground", "XSW": "external-decoder SUB WOOFER, buffered (IC407 pin 1)", "XC": "external-decoder CENTER, buffered (IC407 pin 7)", "XR": "external-decoder MAIN R, buffered (IC406 pin 1)",
              "XL": "external-decoder MAIN L, buffered (IC406 pin 7)", "XSR": "external-decoder SURROUND R, buffered (IC408 pin 1)", "XSL": "external-decoder SURROUND L, buffered (IC408 pin 7)",
              "CET2": "strobe / chip-enable for the switch chips (STB of IC403, IC405; ST of IC404)", "SCK": "serial clock for the switch chips", "SDT": "serial data for the switch chips",
              "-15": "negative supply in (printed -14.1 V on the board)", "+15": "positive supply in (printed 14.1 V on the board)", "E": "ground", "R": "selected analog source, right, from IC402 pin 1", "L": "selected analog source, left, from IC402 pin 7"}
physical = ["CET2", "SCK", "SDT", "-15", "+15", "XE", "XSW", "XC", "XR", "XL", "XSR", "XSL", "XE", "E", "R", "E", "E", "L", "E"]
doc["connectors"] = [
 {"ref": "CB401", "at": [2359, 4595], "bbox": [2193, 4570, 335, 50], "pinCount": 10, "typeCode": "53290", "partNo": "VQ963100", "label": "TONECON[5]  P-E71/J69  G-2", "toBoard": "TONE CON (5)", "toRef": "CB504",
  "mate": {"ref": "CB504", "typeCode": "52418", "sheet": "SCHEMATIC DIAGRAM (TONE CON), pdfPage 59, captioned 'DSP(5) P-E66/J64 D-8'", "kind": "derived", "basis": "pdfPage 59 around (3950-4250, 600-800): CB504 with the identical ten names", "confidence": "high"},
  "pins": [{"pin": i + 1, "signal": s, "at": [2208 + round(i * 33.5), 4595]} for i, s in enumerate(["E", "V3RL", "V2RL", "V3L", "V2L", "V1L", "LDL", "TVL", "V1RL", "E"])], "src": src([2140, 4480, 420, 370])},
 {"ref": "CB402", "at": [2765, 602], "bbox": [2713, 585, 105, 36], "pinCount": 3, "partNo": "VB858200", "label": "#83  TONECON[6]  P-E71/J69  J-2", "toBoard": "TONE CON (6)", "toRef": "W803",
  "mate": {"ref": "W803", "typeCode": "PH7002SRE", "sheet": "SCHEMATIC DIAGRAM (TONE CON), pdfPage 59, captioned '#83 DSP[5] P-E66/J64 E-1'", "kind": "derived", "basis": "pdfPage 59 around (5600-5800, 930-1010): W803 AXR / AXE / AXL", "confidence": "high"},
  "pins": [{"pin": 1, "signal": "AXR", "at": [2732, 602]}, {"pin": 2, "signal": "AXE", "at": [2765, 602]}, {"pin": 3, "signal": "AXL", "at": [2798, 602]}], "src": src([2610, 270, 350, 390])},
 {"ref": "CB403", "at": [2896, 4595], "bbox": [2728, 4570, 335, 50], "pinCount": 10, "typeCode": "53290", "partNo": "VQ963100", "label": "TONECON[5]  P-E71/J69  H-2", "toBoard": "TONE CON (5)", "toRef": "CB501",
  "mate": {"ref": "CB501", "typeCode": "52418", "sheet": "SCHEMATIC DIAGRAM (TONE CON), pdfPage 59, captioned 'DSP(5) P-E66/J64 E-8'", "kind": "derived", "basis": "pdfPage 59 around (4370-4700, 600-800): CB501 with the identical ten names", "confidence": "high"},
  "pins": [{"pin": i + 1, "signal": s, "at": [2745 + round(i * 33.5), 4595]} for i, s in enumerate(["E", "V3RR", "V2RR", "V3R", "V2R", "V1R", "LDR", "V1RR", "TVR", "E"])], "src": src([2680, 4480, 420, 370])},
 {"ref": "CB404", "at": [4023, 1805], "bbox": [4005, 1488, 38, 634], "pinCount": 19, "typeCode": "52044", "partNo": "VQ044900", "label": "#5  FUNCTION  P-E69/J67  B-2", "toBoard": "FUNCTION", "toRef": "CB5",
  "mate": {"ref": "CB5", "sheet": "SCHEMATIC DIAGRAM (FUNCTION), pdfPage 57, captioned '#5 DSP(5) P-E66/J64 G-3'", "typeCode": "52045", "strobeLabel": "CET", "kind": "derived", "basis": "Cable #5 and the destination grid on pdfPage 57 identify FUNCTION CB5. The FUNCTION parts list on pdfPage 63 gives CB5 as a 19-pin connector.", "confidence": "high"},
  "pinOrderNote": {"text": "The pin field counts contacts in the DSP-5 schematic from the double-circle at the top. The PCB drawing and the FUNCTION schematic show a different sequence when read left to right: CET2, SCK, SDT, -15, +15, XE, XSW, XC, XR, XL, XSR, XSL, XE, E, R, E, E, L, E. The physicalPosition field is the left-to-right index in that sequence, starting at the CET2 end. It describes drawing order only. The FUNCTION sheet calls the strobe CET. Confirm a connector contact by its signal name.",
                   "kind": "derived", "basis": "comparison of this sheet with pdfPage 43 (P.C.B. DSP (5) artwork) and pdfPage 57", "confidence": "high"},
  "uncertain": True, "note": "Pin numbering of CB404 on this sheet conflicts with the artwork and the FUNCTION sheet; signal names are certain, pin numbers are not.",
  "pins": [], "src": src([3890, 1460, 500, 700])}
]
used = {}
for i, s in enumerate(cb404):
    # Match each signal to its left-to-right position in the PCB artwork.
    k = used.get(s, 0); used[s] = k + 1
    occ = [j for j, n in enumerate(physical) if n == s]
    # E group and XE group keep their relative order
    phys = occ[k] + 1
    doc["connectors"][3]["pins"].append({"pin": i + 1, "signal": s, "note": cb404_note[s], "physicalPosition": phys, "at": [4023, 1506 + round(i * 33.2)]})

# ------------------------------------------------------------------ jacks
J = doc["jacks"]
def jack(block, label, ch, sig, direction, at):
    J.append({"ref": block, "block": block, "label": (label + " " + ch).strip(), "signal": sig, "direction": direction, "at": at, "src": src([at[0] - 45, at[1] - 45, 90, 90])})
jack("PJ401", "PHONO MM", "R", "to IC401 pin 5 via input network", "in", [1340, 962]); jack("PJ401", "PHONO MM", "L", "to IC401 pin 3 via input network", "in", [1340, 1182])
jack("PJ401", "CD", "R", "CDR", "in", [1340, 1327]); jack("PJ401", "CD", "L", "CDL", "in", [1340, 1547])
jack("PJ402", "TUNER", "R", "TUR", "in", [1340, 1690]); jack("PJ402", "TUNER", "L", "TUL", "in", [1340, 1910])
jack("PJ402", "TAPE1/MD PB", "R", "T1R", "in", [1340, 2055]); jack("PJ402", "TAPE1/MD PB", "L", "T1L", "in", [1340, 2277])
jack("PJ402", "TAPE1/MD REC", "R", "T1RR", "out", [1340, 2423]); jack("PJ402", "TAPE1/MD REC", "L", "T1RL", "out", [1340, 2643])
jack("PJ403", "TAPE2 PB", "R", "T2R", "in", [1340, 2787]); jack("PJ403", "TAPE2 PB", "L", "T2L", "in", [1340, 3008])
jack("PJ403", "TAPE2 REC", "R", "T2RR", "out", [1340, 3153]); jack("PJ403", "TAPE2 REC", "L", "T2RL", "out", [1340, 3375])
jack("PJ404", "6CH DISCRETE INPUT (EXTERNAL DECODER) MAIN", "R", "6R", "in", [1340, 3518]); jack("PJ404", "6CH DISCRETE INPUT (EXTERNAL DECODER) MAIN", "L", "6L", "in", [1340, 3740])
jack("PJ404", "6CH DISCRETE INPUT (EXTERNAL DECODER) SUB WOOFER", "", "6SW", "in", [1340, 3885]); jack("PJ404", "6CH DISCRETE INPUT (EXTERNAL DECODER) CENTER", "", "6C", "in", [1340, 4107])
jack("PJ404", "6CH DISCRETE INPUT (EXTERNAL DECODER) SURROUND", "R", "6SR", "in", [1340, 4248]); jack("PJ404", "6CH DISCRETE INPUT (EXTERNAL DECODER) SURROUND", "L", "6SL", "in", [1340, 4470])
doc["jackBlocks"] = [
 {"ref": "PJ401", "marketCode": "s411", "jacks": 4, "carries": "PHONO MM R/L, CD R/L", "bbox": [1300, 925, 80, 660], "partByMarket": {"J": "VK42170", "U,C,R,T": "VK42160", "A,B,G": "VK42160"}},
 {"ref": "PJ402", "marketCode": "s412", "jacks": 6, "carries": "TUNER R/L, TAPE1/MD PB R/L, TAPE1/MD REC R/L", "bbox": [1300, 1650, 80, 1030], "partByMarket": {"J": "VU14470", "U,C,R,T": "VM75060", "A,B,G": "VM75060"}},
 {"ref": "PJ403", "marketCode": "s413", "jacks": 4, "carries": "TAPE2 PB R/L, TAPE2 REC R/L", "bbox": [1300, 2750, 80, 665], "partByMarket": {"J": "VK17740", "U,C,R,T": "VJ69630", "A,B,G": "VJ69630"}},
 {"ref": "PJ404", "marketCode": "s414", "jacks": 6, "carries": "6CH DISCRETE INPUT: MAIN R/L, SUB WOOFER, CENTER, SURROUND R/L", "bbox": [1300, 3480, 80, 1030], "partByMarket": {"J": "VZ72610", "U,C,R,T": "VV57780", "A,B,G": "VV57780"}}]

doc["diodes"] = [{"ref": "D401", "type": "1SS133, HSS104TD (A,B,G only; not used on J and U,C,R,T)", "marketCode": "s404", "purpose": "clamp between the two inputs of the R-channel phono op-amp (pins 5 and 6): protects the input stage from large static or plug-in transients", "at": [1830, 780], "region": "dsp5-phono-eq-amp"},
                 {"ref": "D402", "type": "1SS133, HSS104TD (A,B,G only; not used on J and U,C,R,T)", "marketCode": "s404", "purpose": "clamp between the two inputs of the L-channel phono op-amp (pins 2 and 3)", "at": [1830, 1355], "region": "dsp5-phono-eq-amp"}]
doc["inductors"] = [{"ref": "L401", "value": "220µH (A,B,G only)", "marketCode": "s403", "purpose": "series RF choke in the PHONO R input, damped by R401 2.2K", "at": [1485, 962], "region": "dsp5-phono-input-network"},
                    {"ref": "L402", "value": "220µH (A,B,G only)", "marketCode": "s403", "purpose": "series RF choke in the PHONO L input, damped by R406 2.2K", "at": [1505, 1182], "region": "dsp5-phono-input-network"}]

# ------------------------------------------------------------------ tables
X = "X"
doc["tables"] = [
 {"id": "circuit-changes-by-market", "title": "CIRCUIT CHANGES BY MARKET.", "legend": "X : NOT USED", "bbox": [4625, 655, 1445, 1500],
  "columns": ["s", "Parts Number", "J", "U, C, R, T", "A, B, G", "(blank)", "(blank)"],
  "rows": [["401", "R401, 406", X, X, "2.2K", "", ""], ["402", "R402, 405", X, X, "47", "", ""], ["403", "L401, 402", X, X, "220µH", "", ""], ["404", "D401, 402", X, X, "1SS133, HSS104TD", "", ""],
           ["405", "R455, 456", "47", "47", X, "", ""], ["406", "C405, 407", "100P/100 UP65210", "100P/100 UP65210", X, "", ""], ["407", "C406, 408", "220P/100 UP65222", "220P/100 UP65222", "390P/100 UP65239", "", ""],
           ["408", "", "", "", "", "", ""], ["409", "", "", "", "", "", ""], ["410", "C440, 443", "100P/100", "100P/100", "220P/100", "", ""],
           ["411", "PJ401", "VK42170", "VK42160", "VK42160", "", ""], ["412", "PJ402", "VU14470", "VM75060", "VM75060", "", ""], ["413", "PJ403", "VK17740", "VJ69630", "VJ69630", "", ""], ["414", "PJ404", "VZ72610", "VV57780", "VV57780", "", ""],
           ["415", "", "", "", "", "", ""], ["416", "", "", "", "", "", ""], ["417", "", "", "", "", "", ""], ["418", "", "", "", "", "", ""], ["419", "", "", "", "", "", ""], ["420", "", "", "", "", "", ""], ["421", "", "", "", "", "", ""],
           ["", "", "", "", "", "", ""], ["", "", "", "", "", "", ""], ["", "PWB", "XU338", "XU338", "XU338", "", ""], ["", "PCB", "VZ80160", "VZ80170", "VZ80180", "", ""]],
  "explains": ("Parts whose value or presence depends on where the amplifier was sold. On the schematic such a part carries a small code 's401'...'s414' instead of (or beside) its value; look the code up in column 's'. 'X' means the part is not fitted. "
               "J = Japan, U = U.S.A., C = Canada, R = General, T = China, A = Australia, B = British, G = European. The entries 'UP65210' etc. under the capacitor values are Yamaha part numbers; the PJ rows give the jack-block part numbers; "
               "PWB is the bare board and PCB the complete assembled board for each market group. Rows 408, 409 and 415-421 and the last two columns are printed empty."),
  "src": src([4625, 655, 1445, 1500])},
 {"id": "resistor-legend", "title": "RESISTOR", "bbox": [4380, 2360, 675, 375], "columns": ["REMARKS", "PARTS NAME"],
  "rows": [["NO MARK", "CARBON FILM RESISTOR (P=5)"], ["square with a diagonal line", "CARBON FILM RESISTOR (P=10)"], ["open triangle", "METAL OXIDE FILM RESISTOR"], ["striped triangle", "METAL FILM RESISTOR"],
           ["square with a cross", "METAL PLATE RESISTOR"], ["square with a diagonal, lower half filled", "FIRE PROOF CARBON FILM RESISTOR"], ["open square", "CEMENT MOLDED RESISTOR"], ["circle with diagonal strokes", "SEMI VARIABLE RESISTOR"], ["filled square", "CHIP RESISTOR"]],
  "explains": "Key to the small mark printed beside each resistor symbol: it tells you what kind of resistor to fit. The marks are drawings, described here in words. P=5 / P=10 is the lead pitch in mm.", "src": src([4380, 2360, 675, 375])},
 {"id": "capacitor-legend", "title": "CAPACITOR", "bbox": [4380, 2852, 755, 440], "columns": ["REMARKS", "PARTS NAME", "symbol group"],
  "rows": [["NO MARK", "ELECTROLYTIC CAPACITOR", "polarised symbol"], ["circle with a cross", "TANTALUM CAPACITOR", "polarised symbol"], ["NO MARK", "CERAMIC CAPACITOR", "plain two-plate symbol"], ["circle with a filled centre", "CERAMIC TUBULAR CAPACITOR", "plain two-plate symbol"],
           ["double circle", "POLYESTER FILM CAPACITOR", "plain two-plate symbol"], ["open circle", "POLYSTYRENE FILM CAPACITOR", "plain two-plate symbol"], ["circle with a vertical bar", "MICA CAPACITOR", "plain two-plate symbol"],
           ["circled P", "POLYPROPYLENE FILM CAPACITOR", "plain two-plate symbol"], ["hatched filled circle", "SEMICONDUCTIVE CERAMIC CAPACITOR", "plain two-plate symbol"], ["circled S", "POLYPHENYLENE SULFIDE FILM CAPACITOR", "plain two-plate symbol"]],
  "explains": "Key to the small mark printed beside each capacitor symbol. Electrolytic and tantalum types use the polarised symbol (hatched plate, + sign); all the others use the plain symbol.", "src": src([4380, 2852, 755, 440])},
 {"id": "notice-model", "title": "NOTICE (model)", "bbox": [4380, 3335, 400, 345], "columns": ["code", "model"],
  "rows": [["(J)", "JAPANESE"], ["(U)", "U.S.A"], ["(C)", "CANADIAN"], ["(R)", "GENERAL"], ["(A)", "AUSTRALIAN"], ["(B)", "BRITISH"], ["(G)", "EUROPEAN"], ["(T)", "CHINA"], ["(L)", "SINGAPORE"]],
  "explains": "Market (destination) codes used in the 'CIRCUIT CHANGES BY MARKET' table and in the parts lists.", "src": src([4380, 3335, 400, 345])}
]
doc["marketVariants"] = [
 {"markets": "J and U, C, R, T", "what": "PHONO input: jack -> 100 pF shunt (C405/C407) -> 47 Ω series link (R455/R456) -> 220 pF shunt (C406/C408). No coil, no clamp diodes. Buffer input shunt C440/C443 = 100 pF.",
  "kind": "derived", "basis": "table 'CIRCUIT CHANGES BY MARKET' applied to the s-codes on the schematic", "confidence": "high"},
 {"markets": "A, B, G", "what": "PHONO input: jack -> 220 µH coil (L401/L402) with 2.2 kΩ across it (R401/R406) -> 47 Ω (R402/R405) -> 390 pF shunt (C406/C408); clamp diodes D401/D402 fitted across the op-amp inputs; no capacitor at the jack. Buffer input shunt C440/C443 = 220 pF. These markets get the heavier radio-interference suppression.",
  "kind": "derived", "basis": "table 'CIRCUIT CHANGES BY MARKET' applied to the s-codes on the schematic; the board artwork on pdfPage 43 also marks D401, D402, L401, L402 'A, B, G only'", "confidence": "high"},
 {"markets": "L (Singapore)", "what": "Listed in the model-code key but has no column in the market table, so this sheet does not say which variant a Singapore set uses.", "kind": "derived", "basis": "absence from the table", "confidence": "high"}]

# ------------------------------------------------------------------ figures
doc["figures"] = [
 {"id": "fig-ic401-402", "title": "IC401, 402 : NJM2068L-D  Dual OP-Amp", "bbox": [5190, 2275, 480, 320], "kind": "pin-out (single in-line, pins 1-8 left to right)",
  "labels": {"pins 1-8": ["OUT1", "-IN1", "+IN1", "-Vcc", "+IN2", "-IN2", "OUT2", "+Vcc"]}, "src": src([5190, 2275, 480, 320])},
 {"id": "fig-ic406-408", "title": "IC406~408 : µPC4570G2  Dual OP-Amp", "bbox": [5755, 2275, 330, 310], "kind": "pin-out (8-pin, top view)",
  "labels": {"pins 1-4 (left side, top to bottom)": ["OUT1", "-IN1", "+IN1", "-Vcc"], "pins 8-5 (right side, top to bottom)": ["+Vcc", "OUT2", "-IN2", "+IN2"]}, "src": src([5755, 2275, 330, 310])},
 {"id": "fig-ic403-405", "title": "IC403, 405 : TC9273N-004  Analog Function Switch", "bbox": [5200, 2700, 310, 660], "kind": "pin-out with internal switches (28-pin)",
  "labels": {"left side pins 1-14": ["VSS", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10", "(common of S1-S10)", "GND", "CK"],
             "right side pins 28-15": ["VDD", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10", "(common of S1-S10)", "STB", "DATA"]},
  "note": "Two independent banks of ten switches: pins 2-11 share common pin 12; pins 27-18 share common pin 17.", "src": src([5200, 2700, 310, 660])},
 {"id": "fig-ic404", "title": "IC404 : TC9162AN  Analog Function Switch", "bbox": [5590, 2700, 540, 630], "kind": "block diagram with pin numbers (28-pin)",
  "labels": {"top": ["1 VSS", "14 GND", "28 VDD"],
             "left": ["2 L-S1", "3 L-S2", "4 L-COM1", "5 L-S3", "6 L-S4", "7 L-COM2", "8 L-S5", "9 L-S6", "10 L-COM3", "11 L-S7", "12 L-COM4", "13 ST"],
             "right": ["27 R-S1", "26 R-S2", "25 R-COM1", "24 R-S3", "23 R-S4", "22 R-COM2", "21 R-S5", "20 R-S6", "19 R-COM3", "18 R-S7", "17 R-COM4", "16 DATA", "15 CK"],
             "blocks": ["LEVEL SHIFTER", "LATCH", "LATCH", "LEVEL SHIFTER", "SHIFT REGISTOR"]},
  "note": "'SHIFT REGISTOR' is printed like that (sic). The figure shows how the chip works: serial DATA is clocked into a shift register by CK, copied into latches by ST, level-shifted and used to turn the analog switches on and off.", "src": src([5590, 2700, 540, 630])}
]

# ------------------------------------------------------------------ notes / symbols / nets
doc["notes"] = [
 {"text": "* All voltages are measured with a 10MΩ/DC electric volt meter.", "plain": "Every voltage printed on the diagram was measured with a DC voltmeter that has a 10 MΩ input - an ordinary digital multimeter.", "bbox": [5710, 4175, 1000, 45], "src": src([5710, 4175, 1000, 45])},
 {"text": "* Components having special characteristics are marked ⚠ and must be replaced with parts having specifications equal to those originally installed.",
  "plain": "Parts marked with the warning triangle are safety-critical: replace them only with the exact part Yamaha specifies. (No part on this sheet carries the triangle, but the six 100 Ω fire-proof supply resistors must still be replaced with fire-proof types.)",
  "bbox": [5710, 4215, 1080, 125], "src": src([5710, 4215, 1080, 125])},
 {"text": "* Schematic diagram is subject to change without notice.", "plain": "Yamaha may have changed the circuit during production, so a real board can differ slightly from this drawing.", "bbox": [5710, 4335, 880, 45], "src": src([5710, 4335, 880, 45])},
 {"text": "X : NOT USED", "plain": "In the market table an X means that part is not fitted in that market's version.", "bbox": [5880, 660, 185, 40], "src": src([5880, 660, 185, 40])}
]
doc["notesJapaneseBbox"] = [5720, 4590, 1080, 190]
doc["symbols"] = [
 {"symbol": "s401 ... s414 (small 's' + number beside a part)", "meaning": "the part's value or presence depends on the market; look the number up in the 'CIRCUIT CHANGES BY MARKET' table", "kind": "derived", "basis": "column 's' of the table and the codes beside R401, L401, D401, C405, C440, PJ401 etc.", "confidence": "high"},
 {"symbol": "small number beside an IC pin (0, 0.1, 13.7, 14.1, 12.6, -12.5 ...)", "meaning": "DC voltage in volts measured there with a 10 MΩ meter", "kind": "derived", "basis": "note printed on the sheet", "confidence": "high"},
 {"symbol": "bow-tie (two triangles tip to tip) on a line inside a dashed box", "meaning": "one electronic analog switch inside IC403, IC404 or IC405; the number beside it is the chip's pin", "kind": "derived", "basis": "pin numbers match the TC9273N / TC9162AN pin-out figures on the sheet", "confidence": "high"},
 {"symbol": "thin dashed rectangle with a caption (INPUT SELECTOR, TAPE2 MONITOR, VCR1 RECOUT SELECTOR, TAPE1 RECOUT SELECTOR, VCR2/3 RECOUT INHIBIT)", "meaning": "one functional section of a switch chip", "kind": "derived", "basis": "captions and IC references printed in each box", "confidence": "high"},
 {"symbol": "heavy dash-dot line", "meaning": "outline of the printed circuit board DSP (5); connectors are drawn on it", "kind": "derived", "basis": "CB401-CB404 sit on the line and everything inside belongs to one board", "confidence": "high"},
 {"symbol": "thick line with rounded corners that many thin lines run into", "meaning": "a bundle ('bus') of separate wires drawn as one to save space; a wire keeps the name written on it where it enters and leaves", "kind": "general", "confidence": "high"},
 {"symbol": "filled triangle beside a resistor", "meaning": "most likely the 'METAL FILM RESISTOR' mark (a striped triangle in the legend, which prints solid at this size); the legend's open triangle would be METAL OXIDE FILM", "kind": "derived", "basis": "legend table RESISTOR; magnified view of the mark at R429", "confidence": "medium"},
 {"symbol": "square with a diagonal and one half filled, beside R443, R444, R457, R458, R475, R476", "meaning": "FIRE PROOF CARBON FILM RESISTOR", "kind": "derived", "basis": "legend table RESISTOR; magnified view of the marks", "confidence": "medium"},
 {"symbol": "circled S, circled P, double circle beside a capacitor", "meaning": "capacitor type per the CAPACITOR legend: polyphenylene sulfide film, polypropylene film, polyester film", "kind": "derived", "basis": "legend table CAPACITOR", "confidence": "high"},
 {"symbol": "double circle on a connector contact", "meaning": "the contact drawn as pin 1 (for CB404 see the warning about pin order)", "kind": "derived", "basis": "cable symbol numbering beside CB404", "confidence": "medium"},
 {"symbol": "#5, #83", "meaning": "cable / connector numbers used in the wiring and troubleshooting sections", "kind": "derived", "basis": "same numbers at the mating connectors on pdfPages 57 and 59", "confidence": "high"},
 {"symbol": "'P-E69/J67' with a boxed 'B-2' beside a connector", "meaning": "where the other end is drawn: schematic page E-69 (English manual) / J-67 (Japanese manual), grid square B-2", "kind": "derived", "basis": "the squares named for this sheet on other sheets match its margin grid", "confidence": "high"}
]
doc["netNames"] = [
 {"name": "PHR / PHL", "meaning": "PHONO after the equaliser amplifier, right / left"}, {"name": "CDR / CDL", "meaning": "CD input"}, {"name": "TUR / TUL", "meaning": "TUNER input"},
 {"name": "T1R / T1L", "meaning": "TAPE 1/MD playback input"}, {"name": "T2R / T2L", "meaning": "TAPE 2 playback input"}, {"name": "AXR / AXL / AXE", "meaning": "front VIDEO AUX audio right / left / its ground (from TONE CON (6))"},
 {"name": "LDR / LDL", "meaning": "LD audio (from TONE CON (5))"}, {"name": "TVR / TVL", "meaning": "TV/DBS audio (from TONE CON (5))"}, {"name": "V1R / V1L, V2R / V2L, V3R / V3L", "meaning": "VCR 1, VCR 2, VCR 3 playback audio (from TONE CON (5))"},
 {"name": "SR / SL", "meaning": "output of the input selector (selected source), also the TAPE 2 record feed"}, {"name": "R / L", "meaning": "after the TAPE 2 monitor switch; after IC402 the same names are used for the buffered output to the FUNCTION board"},
 {"name": "SOCER / SOCEL", "meaning": "'source' record bus: buffered copy of R / L after the tape-monitor switch, through 10 µF + 470 Ω, feeding the TAPE 1, VCR 1, VCR 2 and VCR 3 record-out switches"},
 {"name": "T1RR / T1RL", "meaning": "TAPE 1/MD REC output"}, {"name": "T2RR / T2RL", "meaning": "TAPE 2 REC output"}, {"name": "V1RR / V1RL, V2RR / V2RL, V3RR / V3RL", "meaning": "VCR 1, 2, 3 audio REC outputs (to TONE CON (5))"},
 {"name": "6R, 6L, 6SW, 6C, 6SR, 6SL", "meaning": "6CH DISCRETE INPUT channels after their input networks: main right, main left, subwoofer, centre, surround right, surround left"},
 {"name": "XR, XL, XSW, XC, XSR, XSL", "meaning": "the same six channels after the buffers, on their way to the FUNCTION board"}, {"name": "XE", "meaning": "ground of the 6-channel section"}, {"name": "E", "meaning": "ground"},
 {"name": "CET2, SCK, SDT", "meaning": "chip-enable/strobe, serial clock and serial data for the three switch chips"}, {"name": "+15 / -15", "meaning": "supply rails from the FUNCTION board (14.1 V measured on this board)"}]
for n in doc["netNames"]:
    n["kind"] = "derived"; n["basis"] = "net labels on the sheet, the jack captions and the printed block captions"; n["confidence"] = "high"

# ------------------------------------------------------------------ signal paths
doc["signalPaths"] = [
 {"id": "phono-to-function", "name": "Record player (PHONO) to the FUNCTION board",
  "beginner": "The cartridge's tiny signal is filtered, boosted and tone-corrected by the phono amplifier, picked by the input selector, passed by the tape-monitor switch, strengthened by the buffer and sent down the ribbon cable to the board with the volume control.",
  "steps": [{"region": "dsp5-phono-input-network", "what": "PHONO sockets and RF filter (parts depend on market).", "refs": ["PJ401", "L401", "R455", "C406", "R403"]},
            {"region": "dsp5-phono-eq-amp", "what": "RIAA equalisation and about 36 dB of gain at 1 kHz; output PHR / PHL.", "refs": ["IC401", "R430", "C425", "R431", "C426"]},
            {"region": "dsp5-input-selector", "what": "Switch on pin 11 closed -> common pin 12 (SR / SL).", "refs": ["IC403", "IC405"]},
            {"region": "dsp5-tape2-monitor", "what": "SR / SL passed to R / L unless TAPE 2 monitor is on.", "refs": ["IC404"]},
            {"region": "dsp5-main-buffer", "what": "Unity-gain buffer.", "refs": ["C439", "C444", "IC402"]},
            {"region": "dsp5-connector-cb404", "what": "R and L leave for the FUNCTION board.", "refs": ["CB404"]}],
  "kind": "derived", "basis": "traced on the sheet; gain figure calculated from the printed values (1 + feedback impedance divided by the gain-leg impedance, including the printed capacitor values)", "confidence": "medium"},
 {"id": "line-to-function", "name": "CD / TUNER / TAPE 1 (any line input) to the FUNCTION board",
  "beginner": "A line-level source needs no boosting: it goes through its small interference filter straight to the input selector, then follows the same route as PHONO.",
  "steps": [{"region": "dsp5-input-cd", "what": "Socket, 470 Ω, 47 kΩ, 470 pF (same for TUNER and TAPE 1/MD PB).", "refs": ["PJ401", "R407", "R410"]},
            {"region": "dsp5-input-selector", "what": "Pin 10 (CD), 9 (TUNER) or 8 (TAPE 1) -> pin 12.", "refs": ["IC403", "IC405"]},
            {"region": "dsp5-tape2-monitor", "what": "Tape-monitor switch.", "refs": ["IC404"]}, {"region": "dsp5-main-buffer", "what": "Buffer.", "refs": ["IC402"]}, {"region": "dsp5-connector-cb404", "what": "R / L out.", "refs": ["CB404"]}],
  "kind": "derived", "basis": "traced on the sheet", "confidence": "high"},
 {"id": "video-audio-to-function", "name": "Sound of a video source (LD, TV, VCR 1-3, AUX) to the FUNCTION board",
  "beginner": "The sockets for these sources are on another board. Their sound arrives by connector, then goes through the same input selector as the audio-only sources.",
  "steps": [{"region": "dsp5-connectors-cb401-cb403", "what": "LD, TV, V1, V2, V3 arrive on CB403 (right) and CB401 (left); AUX arrives on CB402.", "refs": ["CB401", "CB403", "CB402"]},
            {"region": "dsp5-input-selector", "what": "Pins 2-7 -> pin 12.", "refs": ["IC403", "IC405"]}, {"region": "dsp5-tape2-monitor", "what": "Tape-monitor switch.", "refs": ["IC404"]},
            {"region": "dsp5-main-buffer", "what": "Buffer.", "refs": ["IC402"]}, {"region": "dsp5-connector-cb404", "what": "R / L out.", "refs": ["CB404"]}],
  "kind": "derived", "basis": "traced on the sheet", "confidence": "high"},
 {"id": "tape2-monitor", "name": "TAPE 2 playback (tape monitor)",
  "beginner": "TAPE 2 skips the main selector and joins at the tape-monitor switch, so you can listen to the tape while the selected source is still being recorded.",
  "steps": [{"region": "dsp5-input-tape2-pb", "what": "TAPE2 PB sockets and filter -> T2R / T2L.", "refs": ["PJ403", "R421", "R424"]}, {"region": "dsp5-tape2-monitor", "what": "IC404 pins 20 / 9 -> 19 / 10.", "refs": ["IC404"]},
            {"region": "dsp5-main-buffer", "what": "Buffer.", "refs": ["IC402"]}, {"region": "dsp5-connector-cb404", "what": "R / L out.", "refs": ["CB404"]}],
  "kind": "derived", "basis": "traced on the sheet", "confidence": "high"},
 {"id": "record-outs", "name": "Record outputs (what each recorder is sent)",
  "beginner": "TAPE 2 gets the selected source straight from the input selector. The other recorders get a buffered copy of the listening signal called SOCE through their own switches: TAPE 1 can take SOCE or CD; VCR 1 can take SOCE or another video source's sound; VCR 2 and VCR 3 each have a switch that can cut their SOCE feed.",
  "steps": [{"region": "dsp5-input-selector", "what": "Pin 12 (SR / SL) is also T2RR / T2RL.", "refs": ["IC403", "IC405"]}, {"region": "dsp5-output-tape2-rec", "what": "470 Ω to the TAPE2 REC sockets.", "refs": ["R425", "R426", "PJ403"]},
            {"region": "dsp5-recout-feed", "what": "IC402 outputs -> 10 µF -> 470 Ω -> SOCER / SOCEL.", "refs": ["C445", "R454", "C438", "R446"]},
            {"region": "dsp5-tape1-recout-selector", "what": "SOCE or CD -> T1RR / T1RL -> TAPE1/MD REC sockets.", "refs": ["IC404", "R419", "R420"]},
            {"region": "dsp5-vcr1-recout-selector", "what": "SOCE, AX, LD, TV, V2 or V3 -> V1RR / V1RL -> CB403 / CB401.", "refs": ["IC403", "IC405"]},
            {"region": "dsp5-vcr23-recout-inhibit", "what": "SOCE -> V2RR / V2RL and V3RR / V3RL -> CB403 / CB401.", "refs": ["IC404"]}],
  "kind": "derived", "basis": "traced on the sheet. Which switch the microprocessor closes for each front-panel setting is not shown on this sheet.", "confidence": "medium"},
 {"id": "six-channel-input", "name": "External decoder (6CH DISCRETE INPUT) to the FUNCTION board",
  "beginner": "Six sockets, six filters, six buffers, six wires out. Nothing is switched or mixed on this board; the FUNCTION board decides when these six replace the amplifier's own decoded channels.",
  "steps": [{"region": "dsp5-6ch-input", "what": "Sockets and input networks -> 6R, 6L, 6SW, 6C, 6SR, 6SL.", "refs": ["PJ404", "C422", "C449", "C450", "C453", "C454", "C457"]},
            {"region": "dsp5-6ch-buffer", "what": "Unity-gain followers -> XR, XL, XSW, XC, XSR, XSL.", "refs": ["IC406", "IC407", "IC408"]},
            {"region": "dsp5-connector-cb404", "what": "Out to the FUNCTION board with XE ground.", "refs": ["CB404"]}],
  "kind": "derived", "basis": "traced on the sheet", "confidence": "high"},
 {"id": "switch-control", "name": "How the microprocessor operates the switches",
  "beginner": "Three wires from the FUNCTION board - data, clock and strobe - go to all three switch chips in parallel. The microprocessor shifts in a pattern of bits and then pulses the strobe; each chip then opens and closes its switches to match.",
  "steps": [{"region": "dsp5-connector-cb404", "what": "CET2, SCK, SDT arrive.", "refs": ["CB404"]}, {"region": "dsp5-selector-control", "what": "SDT -> DATA, SCK -> CK, CET2 -> STB (IC403, IC405) / ST (IC404).", "refs": ["IC403", "IC404", "IC405"]}],
  "kind": "derived", "basis": "wiring on the sheet and the TC9162AN block diagram printed on it (shift register, latch, level shifter)", "confidence": "high"}
]

# ------------------------------------------------------------------ cross sheet
cs = doc["crossSheet"]
for s in ["R", "L", "XR", "XL", "XC", "XSW", "XSR", "XSL"]:
    cs.append({"signal": s, "leavesVia": "CB404", "goesTo": "FUNCTION sheet (pdfPage 57), CB5, cable #5, square B-2", "direction": "out"})
for s in ["+15", "-15", "CET2", "SCK", "SDT"]:
    cs.append({"signal": s, "leavesVia": "CB404", "goesTo": "FUNCTION sheet (pdfPage 57), CB5, cable #5, square B-2", "direction": "in"})
cs.append({"signal": "E, XE (grounds)", "leavesVia": "CB404", "goesTo": "FUNCTION sheet (pdfPage 57), CB5, cable #5", "direction": "ground"})
for s in ["LDL", "TVL", "V1L", "V2L", "V3L"]: cs.append({"signal": s, "leavesVia": "CB401", "goesTo": "TONE CON sheet (pdfPage 59), CB504 on TONE CON (5), square G-2", "direction": "in"})
for s in ["V1RL", "V2RL", "V3RL"]: cs.append({"signal": s, "leavesVia": "CB401", "goesTo": "TONE CON sheet (pdfPage 59), CB504 on TONE CON (5), square G-2", "direction": "out"})
for s in ["LDR", "TVR", "V1R", "V2R", "V3R"]: cs.append({"signal": s, "leavesVia": "CB403", "goesTo": "TONE CON sheet (pdfPage 59), CB501 on TONE CON (5), square H-2", "direction": "in"})
for s in ["V1RR", "V2RR", "V3RR"]: cs.append({"signal": s, "leavesVia": "CB403", "goesTo": "TONE CON sheet (pdfPage 59), CB501 on TONE CON (5), square H-2", "direction": "out"})
for s in ["AXR", "AXL", "AXE"]: cs.append({"signal": s, "leavesVia": "CB402", "goesTo": "TONE CON sheet (pdfPage 59), W803 on TONE CON (6), cable #83, square J-2", "direction": "in"})
next(c for c in cs if c["signal"] == "CET2")["nameOnOtherSheet"] = "CET"
doc["crossSheetNote"] = {"text": "The printed pointers use the manual's own page numbers: P-E66/J64 = this sheet (pdfPage 54), P-E69/J67 = FUNCTION (pdfPage 57), P-E71/J69 = TONE CON (pdfPage 59). The board's copper artwork is on pdfPage 43 ('P. C. B. DSP (5)').",
                         "kind": "derived", "basis": "page numbers printed in the corners of pdfPages 54, 57 and 59", "confidence": "high"}

doc["partsListDifferences"] = [
    {"ref": "C460", "board": "DSP (5)", "partsList": "UB245100, 0.1 µF 25 V (A,B,G)",
     "uncertain": True, "note": "Listed under P.C.B. DSP. No C460 symbol was identified on this sheet, so its circuit location is unknown.",
     "kind": "derived", "basis": "electrical parts list, C460 row, compared with the drawn C401-C459 series", "confidence": "high",
     "src": {"pdfPage": 73, "bbox": [226, 1575, 896, 39]}},
    {"refs": ["C424", "C431", "C436", "C437", "C438", "C445", "C458", "C459"],
     "board": "DSP (5)", "schematic": "10/25", "partsList": "10 µF 63 V",
     "discrepancy": "The board parts list gives a 63 V rating for these eight positions. The schematic prints 25 V.",
     "kind": "derived", "basis": "electrical parts list, pdfPages 72–73, compared with the ratings printed beside the capacitor symbols",
     "confidence": "high", "src": src()}
]
for region in R:
    for component in region["keyComponents"]:
        component.setdefault("src", src())
    for voltage in region["voltages"]:
        voltage.setdefault("src", src())

out = os.path.join(ROOT, 'data/manual/schematic-p54.json')
json.dump(doc, open(out, 'w'), ensure_ascii=False, indent=2)
print('wrote', out, 'regions', len(doc['regions']), 'ics', len(doc['ics']), 'connectors', len(doc['connectors']), 'jacks', len(doc['jacks']), 'tables', len(doc['tables']))
