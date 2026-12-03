#!/usr/bin/env python3
# T12 builder part A: sheet meta, summary, tables, notes, symbols, waveforms, connectors.
import json, os
P = 57; MP = "69"
def S(b=None, **kw):
    s = {"pdfPage": P, "manualPage": MP}
    if b: s["bbox"] = b
    s.update(kw); return s

A = {}
A["_doc"] = (
    "Structured reading of the FUNCTION board schematic (pdfPage 57, printed page E-69/J-67). Shape follows "
    "work/tasks/SCHEMATIC_SCHEMA.md: sheet, summary, regions[], ics[], transistors[], connectors[], trimmers[] "
    "(the motor-driven master volume VR101), crystals[], diodes[] (added: the handful of diodes/zeners that define "
    "how the reset, backup and protection inputs behave), waveforms[], tables[], notes[], symbols[], signalPaths[], "
    "crossSheet[]. Added beyond the schema: (1) cpuLines[] - one entry per named line on the main microcomputer "
    "IC1, joining the sheet (pin number, printed name, printed DC voltage, pin position) to the IC DATA table on "
    "pdfPages 25-26 (port, function) and to where the line goes on this sheet (component / connector pin) - this "
    "is the table a repairer uses to trace a protection shutdown back to its source; (2) busLabels[] - the control "
    "bus names printed on the long horizontal bus at the bottom of the sheet; (3) pathLabels[] - the grey outlined "
    "signal-path captions printed on the sheet ('MAIN (L ch)', 'CENTER', ...); (4) connectors[].cable (the '#n' "
    "wire number printed beside each connector), .mateSheetRef (printed page reference of the sheet that draws the "
    "mating connector), .mateGrid (printed grid location on that sheet), .series (printed connector series), "
    ".filledCircleAt (which end carries the filled-circle mark), .pins[].at (pin position), .pins[].net (derived note of where the "
    "pin goes); (5) sheet.gridRefs.colCentres/rowCentres (positions of the printed margin letters/numbers). "
    "All coordinates are pixels in work/pages/full/p-57.png. Everything marked kind:'derived' is my reading of the "
    "drawing (wire tracing or circuit reasoning), not text printed in the manual; 'uncertain': true marks doubtful readings."
)
A["_task"] = "T12"
A["_pages"] = [57]

A["sheet"] = {
    "pdfPage": 57, "manualPage": MP, "manualPagePrinted": "E-69/J-67",
    "title": "SCHEMATIC DIAGRAM (FUNCTION)",
    "titleBbox": [175, 215, 1180, 62],
    "model": "DSP-A1",
    "size": [8609, 6063],
    "boards": ["FUNCTION"],
    "boardPartNumbers": [
        {"markets": "U, C, R, T", "partNo": "VZ800900", "sheetPrints": "VZ80090", "src": S([4482, 546, 330, 24]),
         "note": "Sheet prints the 7-character code; the full number is from the electrical parts list (pdfPage 63)."},
        {"markets": "A, B, G", "partNo": "VZ801000", "sheetPrints": "VZ80100", "src": S([4482, 546, 330, 24])}
    ],
    "designatorSeries": "FUNCTION board: IC1-IC31 (no IC10), Q1-Q7 and Q105-Q109, D1-D13 and D101, CB1-CB13, "
                        "R1-R50 and R125-R313, C1-C28 and C107-C271, VR101, XL1, J3/J4 (market jumpers)",
    "gridRefs": {
        "cols": "A-N", "rows": "1-10",
        "colCentres": {"B": 890, "C": 1478, "D": 2071, "E": 2660, "F": 3258, "G": 3839, "H": 4431, "J": 5610,
                       "K": 6204, "L": 6793, "M": 7380, "N": 7966},
        "rowCentres": {"1": 293, "2": 883, "3": 1473, "4": 2064, "7": 3828, "9": 5008, "10": 5596},
        "colEdges": [0, 595, 1184, 1775, 2366, 2959, 3549, 4135, 4727, 5316, 5907, 6499, 7087, 7673, 8260],
        "rowEdges": [0, 588, 1178, 1768, 2358, 2948, 3535, 4123, 4713, 5302, 5890],
        "note": "Letters/numbers found in the margins by OCR (A, I and rows 5, 6, 8 were not picked up but the pitch is a "
                "constant ~590 px). colEdges/rowEdges are derived as midpoints between label centres, not printed tick marks.",
        "kind": "derived", "confidence": "medium"
    },
    "src": S([0, 0, 8609, 6063])
}

A["summary"] = {
    "beginner": (
        "This sheet is the amplifier's control room. It does two jobs. First, it holds the main microcomputer "
        "(a small computer on a chip, IC1, drawn with the words MAIN CPU). That chip reads the front-panel keys, "
        "the remote control and the volume knob, switches the amplifier on and off through relays, and constantly "
        "watches several alarm lines: is a power supply voltage missing, is there a dangerous DC voltage at a "
        "speaker terminal, is an output transistor drawing too much current, are the heat sinks too hot. If an alarm "
        "line moves out of its normal range the chip drops the relays and the amplifier shuts itself down to protect "
        "itself and your speakers. Second, the sheet holds the low-level audio path that sits between the digital "
        "sound processor and the power amplifiers: electronic switches that choose between the plain analog signal "
        "(bypass), the processed signal from the DSP board, or the six-channel external decoder input; the big "
        "motor-driven master volume control (eight sections on one shaft, one per channel); small amplifier chips "
        "(op-amps) that bring the signal back up after the volume control; per-channel level trims done by "
        "electronic volume chips; bass-management filters that send low bass to the subwoofer outputs when the "
        "speakers are set to SMALL; and transistor switches that silence the outputs (muting) while relays operate. "
        "If this board misbehaves you typically notice: the set will not come out of standby or clicks off again, "
        "one channel is missing or noisy in every mode, the volume knob crackles or does not turn by remote, or the "
        "set forgets its settings when unplugged."
    ),
    "technician": (
        "P.C.B. FUNCTION (VZ800900 U/C/R/T, VZ801000 A/B/G). Main CPU IC1 HD64F3337YF16 (flash H8/3337, 8 MHz "
        "ceramic resonator XL1 EFO-FC8004A4), supplied from +5BU (IC2 AN78N05 fed from +MB 11.3 V at CB9; output "
        "lifted to 5.5 V by D8 in the COM leg, then D9 -> +5BU 4.8 V with C21 0.047 F/5.5 V memory capacitor, "
        "D10 -> +5M 4.9 V). Power-down detect Q1/D1/D2 gives PDT (pin 18) and, through C10/Q3 (DTC144ES), the "
        "/RES pulse. A-D inputs: PRV (pin 30, CB4 PRV1 + CB3 PRV2, D3 4.7 V clamp), PRD (pin 31, CB1 pin 20), KEY "
        "(pin 32, CB4), REC (pin 33, CB8), THM (pin 34, CB13 TH4 thermistor divider, D4/R14 clamp); digital PRI "
        "(pin 65, CB1 pin 16, D11 4.7 V clamp). Outputs PRY (pin 69 -> CB9), SRY (pin 68 -> CB1), /FMT (pin 66 -> "
        "CB1), /MLV (pin 67 -> Q7/Q6 PNP level shifter -> CB1 MLV), /HMT (pin 39 -> Q5/Q4 -> CB8 HMT), FAN DAC "
        "(pin 37 -> CB4). Three-wire serial bus SCK/SDT with chip enables CEL1 (IC6, IC7 + DSP/VIDEO boards), CEL2 "
        "(IC3, IC4, IC5, IC8, IC9 + DSP board), CET (CB5), CES (CB2); clocked link CLK/STM/MTS with strobes "
        "/MRQ, /SRQ and /SBR to the sub CPU on the DSP board via CB6. Audio: IC3 LC78211 selects EXT / DSP / "
        "BYPASS for L/R and EXT / DSP for C, LFE, RL, RR; voltage followers IC11-IC13 (µPC4570G2); 8-gang "
        "motorised 100 kΩ master volume VR101; make-up amplifiers IC14-IC17 (NJM2068MD: L/R +16.5 dB, C +16.5 dB, "
        "LFE +26.5 dB, FL/FR/RL/RR +31.5 dB); IC4/IC5 LC78213 switch the LARGE/SMALL 2nd-order high-pass filters "
        "(IC19-IC21), the bass-mix summing network and BASS OUT TO MAIN, FRONT MIX and CENTER NONE routing; "
        "bass-mix summers IC23/IC25 and low-pass filters IC24/IC26 feed the SWM/SWL/SWR outputs; LC7535 electronic "
        "volumes IC6 (C/SWM), IC7 (SWL/SWR), IC8 (FL/FR), IC9 (RL/RR) between µPC4574G2 buffers IC28-IC31 do the "
        "per-channel level trim; the tone-control board is inserted in the L/R/C path through CB11/CB12/CB8; "
        "Q105/Q106 shunt the centre fold-down branches, Q107/Q108 shunt the main L/R feed, and Q109 switches the centre feed to the bass mix. Analog rails ±15 V (about "
        "±14.1 V at the op-amp pins), logic 5.1 V for the LC75xx/LC782xx from D101."
    )
}

# ---------------------------------------------------------------- tables
A["tables"] = [
    {"title": "LAST NO. / UNLISTED NO. (reference-number index for this board)", "bbox": [3243, 242, 390, 320],
     "columns": ["Ref. type", "LAST NO.", "UNLISTED NO."],
     "rows": [["C", "271", "29~106, 108~111, 139, 265~269, 224, 225, 250, 251, 258, 259"],
              ["R", "313", "7, 18, 20, 51~124, 126, 127"],
              ["Q", "109", "8~104"],
              ["D", "101", "14~100"],
              ["IC", "31", "10"],
              ["CB", "13", ""]],
     "explains": "For each kind of part, the highest reference number used on the FUNCTION board and the numbers that "
                 "were skipped. Use it to check whether a reference you are looking for exists at all (there is no IC10, "
                 "no Q8-Q104, no D14-D100).",
     "uncertain": True,
     "note": "Printed very small; separators read as '~' (range) and ',' (list). Digits checked at 2x zoom, but single "
             "digits in the UNLISTED column could be misread.",
     "src": S([3243, 242, 390, 320])},
    {"title": "Interchangeable Parts at Manufacture-Stage", "bbox": [3875, 225, 450, 335],
     "columns": ["Mark", "Reference Parts Number", "Parts Name"],
     "rows": [["※1", "", ""], ["※2", "", ""],
              ["※3", "Q1, 4~7", "2SA933S[Q/R] / 2SA1115[E/F] / 2SA1309A[Q/R/S]"],
              ["※4", "Q2", "2SC1740S[R/S] / 2SC2603[E/F] / 2SC3311A[Q/R/S]"]],
     "explains": "Transistors marked ※3 or ※4 on the sheet may have been fitted at the factory with any of the listed "
                 "equivalent types; any of them is an acceptable replacement. Rows ※1 and ※2 are blank in this table "
                 "(the same marks are re-used beside jumpers J3 and J4, where they refer to rows 1 and 2 of the "
                 "CIRCUIT CHANGES BY MARKET table).",
     "src": S([3875, 225, 450, 335])},
    {"title": "CIRCUIT CHANGES BY MARKET.", "bbox": [4482, 200, 450, 425],
     "columns": ["※", "Circuit No.", "J, U, C, R, T", "A, B, G"],
     "rows": [["1", "J3", "RD25000", "X"],
              ["2", "J4", "X", "RD25000"],
              ["", "PWB", "XU335", "XU335"],
              ["", "PCB", "VZ80090", "VZ80100"]],
     "legend": "X : NOT USED",
     "explains": "The only market difference on this board is one jumper. J3 (fitted for J/U/C/R/T) ties CPU pin 63 "
                 "(INP/N, 'SPI: PAL/NTSC') to ground; J4 (fitted for A/B/G) ties it to the +5 V line instead. That tells "
                 "the microcomputer whether the set is an NTSC or a PAL market model. RD25000 is the part code of a "
                 "0 Ω jumper (parts list pdfPage 78 lists RD250000). Nine further rows of the table are blank.",
     "uncertain": True,
     "note": "The PWB code is printed very small and reads 'XU335' (possibly XU395).",
     "src": S([4482, 200, 450, 425])},
    {"title": "NOTICE (model)", "bbox": [5075, 345, 240, 230],
     "columns": ["Code", "Market"],
     "rows": [["(J)", "JAPANESE"], ["(U)", "U.S.A"], ["(C)", "CANADIAN"], ["(R)", "GENERAL"], ["(A)", "AUSTRALIAN"],
              ["(B)", "BRITISH"], ["(G)", "EUROPEAN"], ["(T)", "CHINA"], ["(L)", "SINGAPORE"]],
     "explains": "Key to the market letters used in the tables on this sheet.",
     "src": S([5075, 345, 240, 230])},
    {"title": "RESISTOR (symbol legend)", "bbox": [6945, 235, 470, 275],
     "columns": ["REMARKS", "PARTS NAME"],
     "rows": [["NO MARK", "CARBON FILM RESISTOR (P=5)"],
              ["square with diagonal", "CARBON FILM RESISTOR (P=10)"],
              ["open triangle", "METAL OXIDE FILM RESISTOR"],
              ["solid triangle", "METAL FILM RESISTOR"],
              ["crossed square", "METAL PLATE RESISTOR"],
              ["half-filled square", "FIRE PROOF CARBON FILM RESISTOR"],
              ["open square", "CEMENT MOLDED RESISTOR"],
              ["slashed circle", "SEMI VARIABLE RESISTOR"],
              ["solid square", "CHIP RESISTOR"]],
     "explains": "The small mark printed beside each resistor tells you its construction. On this sheet most resistors "
                 "carry the solid triangle mark and a few the solid square (chip) mark. The REMARKS column is a drawn "
                 "symbol; it is described here in words.",
     "src": S([6945, 235, 470, 275])},
    {"title": "CAPACITOR (symbol legend)", "bbox": [7600, 235, 560, 330],
     "columns": ["REMARKS", "PARTS NAME"],
     "rows": [["NO MARK (polarised symbol)", "ELECTROLYTIC CAPACITOR"],
              ["crossed circle (polarised symbol)", "TANTALUM CAPACITOR"],
              ["NO MARK", "CERAMIC CAPACITOR"],
              ["ringed dot", "CERAMIC TUBULAR CAPACITOR"],
              ["circle with mark", "POLYESTER FILM CAPACITOR"],
              ["open circle", "POLYSTYRENE FILM CAPACITOR"],
              ["circle with vertical bar", "MICA CAPACITOR"],
              ["circle with mark", "POLYPROPYLENE FILM CAPACITOR"],
              ["solid circle", "SEMICONDUCTIVE CERAMIC CAPACITOR"],
              ["circle with S", "POLYPHENYLENE SULFIDE FILM CAPACITOR"]],
     "explains": "The small mark printed beside each capacitor tells you its dielectric type.",
     "uncertain": True,
     "note": "The individual circle marks are only a few pixels wide in the scan; the part names are exact, the "
             "descriptions of the marks are approximate.",
     "src": S([7600, 235, 560, 330])}
]

A["notes"] = [
    {"text": "* All voltages are measured with a 10MΩ/DC electric volt meter.",
     "plain": "Every DC voltage printed on this sheet was measured with a meter that has a 10 MΩ input resistance (a "
              "normal digital multimeter). A much lower-resistance analog meter will read low on high-resistance points.",
     "bbox": [5320, 5700, 1080, 45], "src": S([5320, 5700, 1080, 45])},
    {"text": "* Components having special characteristics are marked ⚠ and must be replaced with parts having "
             "specifications equal to those originally installed.",
     "plain": "Parts marked with the warning triangle are safety-critical. Replace them only with the exact type the "
              "parts list gives.",
     "bbox": [5320, 5745, 1080, 105], "src": S([5320, 5745, 1080, 105])},
    {"text": "* Schematic diagram is subject to change without notice.",
     "plain": "The circuit may differ slightly between production runs.",
     "bbox": [5320, 5850, 1080, 45], "src": S([5320, 5850, 1080, 45])},
    {"text": "X : NOT USED", "plain": "In the market table an X means the part is not fitted for those markets.",
     "bbox": [4615, 590, 200, 38], "src": S([4615, 590, 200, 38])},
    {"text": "NON-CONECTED", "plain": "Printed (with this spelling) beside CB10: nothing is plugged into this connector "
              "in a finished set. It carries TXD, RXD, /RES, +5M, FVPP and MD1 - the lines used to write the program "
              "into the flash microcomputer at the factory.",
     "bbox": [362, 2385, 34, 190], "src": S([362, 2385, 34, 190])},
    {"text": "(This waveform is not available by pushing the power switch ON and OFF.)",
     "plain": "You cannot see the reset waveform (Point ⑦) by just pressing the POWER button, because the "
              "microcomputer's supply stays alive in standby. You have to pull the mains plug and put it back.",
     "bbox": [1200, 5360, 950, 45], "src": S([1200, 5360, 950, 45])},
    {"text": "With the POWER ON, disconnect the A/C power cord. Reconnect the A/C power cord and the above waveforms will start.",
     "plain": "To capture Point ⑦: switch the set on, pull the mains plug, then plug it back in while the oscilloscope is "
              "armed. The traces start at the moment mains returns (first arrow under the figure).",
     "bbox": [1220, 5810, 390, 160], "src": S([1220, 5810, 390, 160])},
    {"text": "Disconnect the power cord from the AC outlet.",
     "plain": "The second arrow under the Point ⑦ figure marks the moment the mains plug is pulled out again.",
     "bbox": [1650, 5810, 345, 70], "src": S([1650, 5810, 345, 70])}
]

A["symbols"] = [
    {"symbol": "⚠", "meaning": "Component with special (safety) characteristics; replace only with the specified part.",
     "src": S([5320, 5745, 1080, 105])},
    {"symbol": "※3 / ※4 beside a transistor", "meaning": "See 'Interchangeable Parts at Manufacture-Stage': the transistor "
     "may be any of the listed equivalent types.", "src": S([3875, 225, 450, 335])},
    {"symbol": "※1 / ※2 beside jumper J3 / J4", "meaning": "See 'CIRCUIT CHANGES BY MARKET': the jumper is fitted only for "
     "the markets listed.", "src": S([4482, 200, 450, 425])},
    {"symbol": "#n beside a connector (e.g. #1, #5, #100)", "meaning": "Wire/cable number of the harness plugged into that "
     "connector. The same number appears at the other end of the cable on the mating board's sheet.",
     "kind": "derived", "confidence": "high", "src": S()},
    {"symbol": "boxed code such as A-4, G-3, L-4, I-5 beside a mating-connector drawing", "meaning": "Grid location of "
     "the mating connector on the sheet named beside it (e.g. 'DSP(5)  P-E66/J64  G-3' = DSP sheet, manual page 66, "
     "grid square G-3).", "kind": "derived", "confidence": "high", "src": S()},
    {"symbol": "52045 / 52044 / PHL beside a connector", "meaning": "Connector series (Molex 52045 / 52044 flat-cable "
     "sockets; PH-type wire-to-board header).", "kind": "derived", "confidence": "medium", "src": S()},
    {"symbol": "filled circle at one end of a connector", "meaning": "Pin 1 of that connector.",
     "kind": "derived", "confidence": "high", "src": S()},
    {"symbol": "circled number ⑥ / ⑦ with a leader line", "meaning": "Oscilloscope test point; the matching waveform "
     "photograph is at the lower left of the sheet.", "src": S([430, 5150, 1730, 830])},
    {"symbol": "small number printed beside a pin or node (e.g. 4.8, -14.0, 0)", "meaning": "DC voltage in volts measured "
     "at that point with the set switched on and no signal.", "src": S([5320, 5700, 1080, 45])},
    {"symbol": "grey outlined caption with a grey band along a wire and an arrow", "meaning": "Signal-flow guide: the "
     "band follows one channel (MAIN L, CENTER, FRONT L, REAR L) through the sheet in the direction of the arrow.",
     "kind": "derived", "confidence": "high", "src": S()},
    {"symbol": "dash-dot line", "meaning": "Edge of the printed circuit board; connectors sit on it and the drawing "
     "outside it is the mating connector on another board.", "kind": "derived", "confidence": "high", "src": S()},
    {"symbol": "leading slash in a signal name (/RES, /FMT, /HPI)", "meaning": "Active-low signal: the named action "
     "happens when the line is at 0 V.", "kind": "general", "confidence": "high", "src": S()},
    {"symbol": "E and G", "meaning": "Two ground nets: E is the audio (analog) ground, G the logic/microcomputer ground. "
     "They are linked on this board through the anti-parallel diode pair D12/D13.",
     "kind": "derived", "confidence": "medium", "src": S([2860, 3050, 180, 110])}
]

A["waveforms"] = [
    {"id": "Point ⑥", "where": "Pin2 of IC1", "at": [1594, 3537], "markerAt": [2050, 3290],
     "settings": {"V": "0.2V/div", "H": "50 nsec/div", "probe": "1 : 1", "coupling": "DC range"},
     "titleBbox": [430, 5280, 460, 125], "figureBbox": [438, 5430, 652, 332],
     "screenText": "0.2V   SAMPLE   50ns",
     "description": "The 8 MHz clock of the main microcomputer at its XTAL pin: a rounded, clipped sine wave of roughly "
                    "0.5 V peak-to-peak whose troughs sit on the 0 V marker; one cycle every 2.5 divisions (125 ns = 8 MHz), "
                    "a little under four cycles across the screen.",
     "beginner": "This is the heartbeat of the control computer. If this wave is missing the computer is not running "
                 "at all and nothing on the front panel will respond. Use a x10 probe if you have one - a 1:1 probe "
                 "loads the oscillator and can stop it.",
     "kind": "manual", "src": S([430, 5280, 660, 490])},
    {"id": "Point ⑦", "where": "CH1 : IN of IC2 ; CH2 : Collector of Q3", "at": [1105, 4428], "at2": [1012, 4475],
     "markerAt": [825, 4292],
     "settings": {"V": "0.5V/div (CH1), 2V/div (CH2)", "H": "0.5 sec/div", "probe": "1 : 1", "coupling": "DC range"},
     "titleBbox": [1200, 5150, 950, 255], "figureBbox": [1292, 5425, 656, 335],
     "screenText": "0.5V   2V   SAMPLE   0.5s",
     "description": "Mains-return reset sequence. CH1 (the unregulated +MB supply at the input of the 5 V regulator IC2) "
                    "steps up from its 0 V marker about 1.3 s into the sweep, overshoots slightly, stays flat for about "
                    "1.7 s, then drops sharply when the mains plug is pulled and decays slowly. CH2 (collector of reset "
                    "transistor Q3 = the microcomputer's /RES line) sits high and shows one narrow negative-going pulse "
                    "down to its 0 V marker, about 0.1 s wide, at the moment the supply comes up; it stays high when the "
                    "supply is removed.",
     "beginner": "When mains power returns, the reset transistor must pull the computer's reset line low for a moment "
                 "and then let go. That short dip is what starts the computer's program cleanly. No dip (line stays "
                 "high) or a line stuck low both leave the set dead in standby.",
     "note": "The vertical scale printed for CH1 (0.5 V/div) does not agree with the 11.3 V DC printed at IC2 IN on the "
             "schematic unless a divider probe was actually used; treat the figure as showing timing, not level.",
     "kind": "manual", "src": S([1200, 5150, 950, 830])}
]

# ---------------------------------------------------------------- connectors
def hpins(names, x0, step, y, nets=None):
    out = []
    for i, n in enumerate(names):
        p = {"pin": i + 1, "signal": n, "at": [round(x0 + i * step), y]}
        if nets and nets.get(i + 1): p["net"] = nets[i + 1]
        out.append(p)
    return out
def vpins(names, x, y0, step, nets=None):
    out = []
    for i, n in enumerate(names):
        p = {"pin": i + 1, "signal": n, "at": [x, round(y0 + i * step)]}
        if nets and nets.get(i + 1): p["net"] = nets[i + 1]
        out.append(p)
    return out
PINNOTE = ("Pin numbers here are positions counted along the drawn connector from the end listed first; the sheet "
           "prints only the pin-1 dot, not individual pin numbers.")

C = []
names = ["L", "R", "C", "SWL", "SWM", "SWR", "FL", "FR", "RL", "RR", "E", "E", "E", "E", "MLV", "PRI", "/FMT", "SRY", "P/N", "PRD", "+5M"]
C.append({"ref": "CB1", "at": [7564, 2500], "bbox": [7551, 2258, 26, 484], "pinCount": 21,
    "label": "CB1  #1  52045  /  MAIN(1)  P-E73/J71  [A-4]", "toBoard": "MAIN (1)", "cable": "#1", "series": "52045",
    "mateSheetRef": "P-E73/J71", "mateGrid": "A-4", "pin1": "top", "orientation": "vertical, listed top to bottom",
    "pins": vpins(names, 7564, 2270, 23.0, {
        1: "Main L line output from IC22 pin 1", 2: "Main R line output from IC22 pin 7", 3: "Centre output (IC19 pin 7 stage)",
        4: "Subwoofer L output, IC29 pin 7", 5: "Subwoofer mono output, IC28 pin 8", 6: "Subwoofer R output, IC29 pin 8",
        7: "Front effect L output from IC30 pin 7; IC27 pin 1 separately buffers the FRONT MIX tap", 8: "Front effect R output from IC30 pin 8; IC27 pin 7 separately buffers the FRONT MIX tap", 9: "Rear L output, IC31 stage",
        10: "Rear R output, IC31 stage", 15: "Main-level 0 dB/-10 dB control from Q7/Q6 (driven by IC1 pin 67 /MLV)",
        16: "Power-amplifier excess-current detect INTO IC1 pin 65 (PRI); R49 100 kΩ pull-down, D11 4.7 V clamp",
        17: "Full mute from IC1 pin 66 (/FMT); R45 100 kΩ pull-down", 18: "Speaker relay drive from IC1 pin 68 (SRY)",
        19: "PAL/NTSC switch sense INTO IC1 pin 64 (RP/N); R50 100 kΩ pull-up to +5M",
        20: "Power-amplifier output DC detect INTO IC1 pin 31 (PRD); R10 100 kΩ pull-up to +5M",
        21: "+5M supply rail (4.9 V) shared with the MAIN board"}),
    "pinNote": PINNOTE,
    "beginner": "The 21-way ribbon to the power-amplifier (MAIN) board. The top ten wires carry the ten finished line-level "
                "audio channels to the power amplifiers and subwoofer outputs. The bottom seven are control and alarm "
                "wires: relay and mute commands going out, and the DC-fault (PRD) and over-current (PRI) alarms coming back.",
    "src": S([7440, 2240, 420, 520])})

names = ["VSY", "E/I", "CES", "SCK", "SDT", "CEL1"]
C.append({"ref": "CB2", "at": [450, 2128], "bbox": [438, 2058, 26, 142], "pinCount": 6,
    "label": "CB2  #10  PHL  /  VIDEO(1)  P-E72/J70  [F-6]", "toBoard": "VIDEO (1)", "cable": "#10", "series": "PHL",
    "mateSheetRef": "P-E72/J70", "mateGrid": "F-6", "pin1": "bottom (CEL1 end)", "orientation": "vertical, listed top to bottom as drawn",
    "pins": vpins(names, 450, 2070, 23.4, {
        1: "V-sync detect INTO IC1 pin 80 (VSY)", 2: "Video sync External/Internal select from IC1 pin 77 (E/I)",
        3: "Chip enable for the on-screen-display IC (M35013) from IC1 pin 76 (CES)", 4: "Serial clock, IC1 pin 74",
        5: "Serial data, IC1 pin 75", 6: "Chip enable CEL1, IC1 pin 71"}),
    "pinNote": "Listed top to bottom as drawn; the pin-1 dot is at the bottom (CEL1), so connector pin numbers run the other way.",
    "beginner": "Six-wire lead to the VIDEO board: the serial control bus for the video switching and on-screen display, "
                "plus the vertical-sync pulse coming back so the computer knows a picture is present.",
    "src": S([150, 1960, 500, 260])})

names = ["+5V", "VDO", "VUO", "VDN", "VUP", "G", "PRV2", "IPA", "IPB", "+10"]
C.append({"ref": "CB3", "at": [452, 2821], "bbox": [440, 2705, 24, 232], "pinCount": 10,
    "label": "CB3  #3  52044  /  TONECON(4)  P-E71/J69  [I-6]", "toBoard": "TONE CON (4)", "cable": "#3", "series": "52044",
    "mateSheetRef": "P-E71/J69", "mateGrid": "I-6", "pin1": "bottom (+10 end)", "orientation": "vertical, listed top to bottom as drawn",
    "pins": vpins(names, 452, 2717, 23.1, {
        1: "+5 V line: feeds Q2 collector (volume LED driver) and runs on to CB13 TH1 (thermistor supply)",
        2: "Volume motor drive (down) - passes across the board to the motor of VR101",
        3: "Volume motor drive (up) - passes across the board to the motor of VR101",
        4: "Volume-down command from IC1 pin 25 (VDN)", 5: "Volume-up command from IC1 pin 24 (VUP)",
        7: "Power-supply error detect, second source; joins CB4 PRV1 and goes to IC1 pin 30 (PRV)",
        8: "INPUT SELECTOR rotary encoder phase A INTO IC1 pin 21 (R12 47 kΩ pull-up, C5 1000 pF)",
        9: "INPUT SELECTOR rotary encoder phase B INTO IC1 pin 22 (R9 47 kΩ pull-up, C8 1000 pF)",
        10: "+10 V; through R5 180 Ω it becomes +FL on CB4"}),
    "pinNote": "Listed top to bottom as drawn; the pin-1 dot is at the bottom (+10).",
    "beginner": "Ten-way ribbon to the tone-control / front-panel board. It carries the input-selector knob's two encoder "
                "signals, the up/down commands for the motor that turns the volume knob, and one of the two "
                "'a supply voltage is missing' alarm wires (PRV2).",
    "src": S([150, 2690, 520, 270])})

names = ["CEL1", "SCK", "CEL2", "SDT", "/FLR", "PSW", "REM", "PRV1", "KEY", "+5M", "G", "+FL", "FAN"]
C.append({"ref": "CB4", "at": [452, 3319], "bbox": [440, 3168, 24, 302], "pinCount": 13,
    "label": "CB4  #4  52045  /  DSP(3)  P-E70/J68  [I-5]", "toBoard": "DSP (3)", "cable": "#4", "series": "52045",
    "mateSheetRef": "P-E70/J68", "mateGrid": "I-5", "pin1": "bottom (FAN end)", "orientation": "vertical, listed top to bottom as drawn",
    "pins": vpins(names, 452, 3180, 23.2, {
        1: "Chip enable CEL1, IC1 pin 71", 2: "Serial clock, IC1 pin 74", 3: "Chip enable CEL2, IC1 pin 72", 4: "Serial data, IC1 pin 75",
        5: "FL display driver reset from IC1 pin 16 (/FLR)", 6: "POWER switch sense INTO IC1 pin 17 (PSW); R6 100 kΩ pull-down",
        7: "Remote-control receiver output INTO IC1 pin 19 (REM) through R19 470 Ω",
        8: "Power-supply error detect, first source; joins CB3 PRV2 and goes to IC1 pin 30 (PRV); C6 0.1 µF, D3 4.7 V clamp",
        9: "Front-panel key ladder voltage INTO IC1 pin 32 (KEY); R11 10 kΩ pull-up to +5M, C4 0.1 µF",
        10: "+5M supply rail", 12: "+FL = CB3 +10 through R5 180 Ω", 13: "Fan drive level from IC1 pin 37 (FAN DAC) through R13 4.7 kΩ, C1/C2 filter"}),
    "pinNote": "Listed top to bottom as drawn; the pin-1 dot is at the bottom (FAN).",
    "beginner": "Thirteen-way ribbon to the DSP board section that carries the display and front-panel electronics. "
                "Through it the computer receives the keys, the remote-control signal, the power-switch state and the "
                "first power-supply alarm (PRV1), and sends the display reset and the fan-speed voltage.",
    "src": S([150, 3140, 520, 360])})

names = ["CET", "SCK", "SDT", "-15", "+15", "XE", "XSW", "XC", "XR", "XL", "XSR", "XSL", "XE", "E", "R", "E", "E", "L", "E"]
C.append({"ref": "CB5", "at": [845, 727], "bbox": [622, 714, 446, 26], "pinCount": 19,
    "label": "CB5  #5  52045  /  DSP(5)  P-E66/J64  [G-3]", "toBoard": "DSP (5)", "cable": "#5", "series": "52045",
    "mateSheetRef": "P-E66/J64", "mateGrid": "G-3", "pin1": "right (E end)", "orientation": "horizontal, listed left to right as drawn",
    "pins": hpins(names, 635, 23.3, 727, {
        1: "Chip enable CET (TC9273N / TC9162AN input-selector switch ICs) from IC1 pin 70", 2: "Serial clock", 3: "Serial data",
        4: "-15 V rail", 5: "+15 V rail", 7: "External decoder SUBWOOFER input -> C115, R140/R139 pad -> IC3 pin 7",
        8: "External decoder CENTER input -> C114 -> IC3 pin 24", 9: "External decoder MAIN R input -> C113 -> IC3 pin 4",
        10: "External decoder MAIN L input -> C112 -> IC3 pin 27", 11: "External decoder SURROUND R input -> C117 -> IC3 (RR)",
        12: "External decoder SURROUND L input -> C116 -> IC3 pin 21",
        15: "Selected analog source, right -> ADR (CB7) and C119 -> IC3 pin 2 (bypass path)",
        18: "Selected analog source, left -> ADL (CB7) and C118 -> IC3 pin 29 (bypass path)"}),
    "pinNote": "Listed left to right as drawn; the pin-1 dot is at the right-hand end.",
    "beginner": "Nineteen-way ribbon from the input board. It brings in the stereo signal of whichever source is selected "
                "(L and R) and the six signals of the 6CH EXTERNAL DECODER INPUT sockets (XL, XR, XC, XSW, XSL, XSR), "
                "and carries the serial control bus out to the input-selector chips.",
    "src": S([560, 480, 560, 330])})

names = ["CLK", "STM", "MTS", "/MRQ", "/SBR", "/SRQ", "+15", "-15", "+5D1", "+5D1", "+5D2", "-5V"]
C.append({"ref": "CB6", "at": [2538, 5057], "bbox": [2398, 5044, 282, 26], "pinCount": 12,
    "label": "CB6  #6  52045  /  DSP(1)  P-E68/J66  [L-2]", "toBoard": "DSP (1)", "cable": "#6", "series": "52045",
    "mateSheetRef": "P-E68/J66", "mateGrid": "L-2", "pin1": "right (-5V end)", "orientation": "horizontal, listed left to right as drawn",
    "pins": hpins(names, 2410, 23.2, 5057, {
        1: "Serial clock to/from the sub CPU, IC1 pin 9 through R30 470 Ω", 2: "Data sub -> main, IC1 pin 10 (RxD0) through R26 470 Ω",
        3: "Data main -> sub, IC1 pin 11 (TxD0) through R29 470 Ω", 4: "Strobe main -> sub, IC1 pin 13 through R28 470 Ω",
        5: "Sub CPU reset from IC1 pin 15 through R27 470 Ω", 6: "Strobe (service request) sub -> main, IC1 pin 20",
        7: "+15 V rail", 8: "-15 V rail", 9: "+5D1 (passes straight through to CB8)", 10: "+5D1", 11: "+5D2 (passes through to CB8)",
        12: "-5V (passes through to CB8)"}),
    "pinNote": "Listed left to right as drawn; the pin-1 dot is at the right-hand end. Which 470 Ω resistor sits on "
               "which serial line is read from their positions above the CPU pins.",
    "beginner": "Twelve-way ribbon to the digital (DSP) board. Half of it is the private data link between the main "
                "microcomputer here and the second ('sub') microcomputer that runs the sound processors; the other half "
                "passes supply voltages between boards.",
    "src": S([2250, 4840, 520, 520])})

names = ["ADL", "ADR", "RR", "RL", "FR", "FL", "E", "E", "LFE", "C", "DAR", "DAL"]
C.append({"ref": "CB7", "at": [2284, 722], "bbox": [2143, 709, 282, 26], "pinCount": 12,
    "label": "CB7  #7  52045  /  DSP(1)  P-E68/J66  [L-4]", "toBoard": "DSP (1)", "cable": "#7", "series": "52045",
    "mateSheetRef": "P-E68/J66", "mateGrid": "L-4", "pin1": "left (ADL end)", "orientation": "horizontal, listed left to right",
    "pins": hpins(names, 2155, 23.3, 722, {
        1: "Analog L sent TO the A-D converter on the DSP board (same net as CB5 L)", 2: "Analog R sent to the A-D converter (same net as CB5 R)",
        3: "Rear R from the DSP board D-A converter -> IC3 (RR EXT/DSP switch)", 4: "Rear L from the DSP board -> IC3 pin 22",
        5: "Front effect R from the DSP board -> VR101 FR section (no switch, no buffer)", 6: "Front effect L from the DSP board -> VR101 FL section",
        9: "LFE / subwoofer from the DSP board -> IC3 pin 6", 10: "Centre from the DSP board -> IC3 pin 25",
        11: "Main R from the DSP board D-A converter -> IC3 pin 3", 12: "Main L from the DSP board D-A converter -> IC3 pin 28"}),
    "pinNote": "Pin 1 (dot) is at the left end, so these are true pin numbers.",
    "beginner": "Twelve-way audio ribbon to the DSP board. Two wires send the analog stereo signal over to be digitised; "
                "the others bring back the eight processed channels (main L/R, centre, LFE, front effect L/R, rear L/R).",
    "src": S([2100, 480, 520, 320])})

names = ["+15", "-15", "+5D1", "+5D2", "-5V", "E", "TIL", "TIR", "TIC", "E", "TOL", "TOR", "TOC", "E", "AMT", "G", "HMT", "/HPI", "REC"]
C.append({"ref": "CB8", "at": [6272, 720], "bbox": [6050, 707, 444, 26], "pinCount": 19,
    "label": "CB8  #8  52045  /  TONECON(1)  P-E71/J69  [A-4]", "toBoard": "TONE CON (1)", "cable": "#8", "series": "52045",
    "mateSheetRef": "P-E71/J69", "mateGrid": "A-4", "pin1": "left (+15 end)", "orientation": "horizontal, listed left to right",
    "pins": hpins(names, 6063, 23.2, 720, {
        1: "+15 V rail", 2: "-15 V rail", 3: "+5D1 (through to CB6)", 4: "+5D2 (through to CB6)", 5: "-5V (through to CB6)",
        7: "Tone-control send, main L (via CB12 pin 2)", 8: "Tone-control send, main R (via CB12 pin 3)", 9: "Tone-control send, centre (via CB12 pin 4)",
        11: "Tone-control return, main L (via CB12 pin 8)", 12: "Tone-control return, main R (via CB12 pin 9)", 13: "Tone-control return, centre (via CB12 pin 10)",
        15: "Audio mute control for the tone board, from switch IC5 pins 21/20 (R246 1 kΩ, 5.0 V printed)",
        16: "Logic ground", 17: "Headphone mute drive from Q4/Q5 (driven by IC1 pin 39 /HMT)",
        18: "Headphone-plug detect INTO IC1 pin 40 (/HPI); R21 100 kΩ pull-up, C9 0.1 µF",
        19: "REC OUT selector position voltage INTO IC1 pin 33 (REC); R8 10 kΩ pull-up, C7 0.1 µF"}),
    "pinNote": "Pin 1 (dot) is at the left end, so these are true pin numbers.",
    "beginner": "Nineteen-way ribbon to the tone-control board. The main left, right and centre signals leave on the TI "
                "(tone in) wires, go through the BASS/TREBLE circuits on that board and come back on the TO (tone out) "
                "wires. The same ribbon tells the computer whether headphones are plugged in and where the REC OUT "
                "selector knob is set.",
    "src": S([6030, 470, 520, 330])})

C.append({"ref": "CB9", "at": [455, 4221], "bbox": [442, 4185, 26, 72], "pinCount": 3,
    "label": "CB9  #11  PHL", "toBoard": "VIDEO (6)", "cable": "#11", "series": "PHL", "mateSheetRef": "P-E72/J70", "mateGrid": "K-6",
    "pin1": "bottom (MG end)", "orientation": "vertical, listed top to bottom as drawn",
    "pins": vpins(["PRY", "+MB", "MG"], 455, 4198, 23.0, {
        1: "Power relay drive from IC1 pin 69 (PRY)",
        2: "Unregulated standby supply, 11.3 V printed: feeds IC2 (5 V regulator) and the power-down detector Q1",
        3: "Ground return of the standby supply (joins the board ground bus)"}),
    "pinNote": "Listed top to bottom as drawn; the pin-1 dot is at the bottom (MG).",
    "beginner": "Three-wire lead from the standby power supply. +MB is the always-on low voltage that keeps the "
                "microcomputer alive whenever the mains plug is in; PRY is the wire the microcomputer uses to pull in the "
                "main power relay.",
    "src": S([340, 4130, 250, 180])})

names = ["G", "TXD", "RXD", "/RES", "+5M", "FVPP", "MD1", "G"]
C.append({"ref": "CB10", "at": [450, 2476], "bbox": [438, 2383, 26, 186], "pinCount": 8,
    "label": "CB10  PHL  NON-CONECTED", "toBoard": "(none - factory flash-programming port)", "series": "PHL",
    "pin1": "top (G end)", "orientation": "vertical, listed top to bottom",
    "pins": vpins(names, 450, 2395, 23.2, {
        2: "IC1 pin 78 (TxD1, 'Programboot data transfer'); R34 12 kΩ pull-up", 3: "IC1 pin 79 (RxD1, 'Programboot data receive'); R33 12 kΩ pull-up",
        4: "IC1 pin 1 /RES (same node as Q3 collector)", 5: "+5M rail", 6: "IC1 pin 7 FVPP (flash programming voltage input); isolated from +5BU by D7, R25 12 kΩ, C17/C16",
        7: "IC1 pin 4 MD1 (mode pin); isolated from +5BU by D6, R35 12 kΩ, C25/C24"}),
    "pinNote": "Pin 1 (dot) is at the top.",
    "beginner": "An eight-pin header with nothing plugged in. The factory used it to load the program into the "
                "microcomputer. It is also a convenient place to put a meter on +5M and on the reset line.",
    "src": S([350, 2360, 420, 230])})

C.append({"ref": "CB11", "at": [5785, 1022], "bbox": [5773, 895, 26, 255], "pinCount": 11,
    "label": "CB11  #100  52045", "toBoard": "FUNCTION (jumper cable #100 to CB12)", "toRef": "CB12", "cable": "#100", "series": "52045",
    "pin1": "bottom", "orientation": "vertical",
    "pins": vpins(["E", "TIL", "TIR", "TIC", "E", "E", "E", "TOL", "TOR", "TOC", "E"], 5785, 907, 23.1),
    "pinNote": "Signals traced horizontally through cable #100 to CB12 and then to CB8. The two outlined connector symbols have their filled circles at opposite ends.",
    "beginner": "One end of a short 11-way jumper ribbon that stays on this board. Together with CB12 it forms the "
                "bridge through which main L, main R and centre go out to the tone-control board and come back.",
    "src": S([5760, 860, 110, 330])})

C.append({"ref": "CB12", "at": [5972, 1022], "bbox": [5960, 895, 26, 255], "pinCount": 11,
    "label": "CB12  #100  52045", "toBoard": "FUNCTION (jumper cable #100 to CB11)", "toRef": "CB11", "cable": "#100", "series": "52045",
    "pin1": "top", "orientation": "vertical, listed top to bottom",
    "pins": vpins(["E", "TIL", "TIR", "TIC", "E", "E", "E", "TOL", "TOR", "TOC", "E"], 5972, 907, 23.1),
    "pinNote": "The signal names are NOT printed at CB12; they are derived by following each wire to the named pins of "
               "CB8 (kind: derived, confidence: medium).",
    "kind": "derived", "confidence": "medium",
    "src": S([5880, 860, 180, 330])})

C.append({"ref": "CB13", "at": [455, 3840], "bbox": [442, 3815, 26, 50], "pinCount": 2,
    "label": "CB13  #61  PHL", "toBoard": "VIDEO (9)", "cable": "#61", "series": "PHL", "mateSheetRef": "P-E72/J70", "mateGrid": "L-8",
    "orientation": "vertical, listed top to bottom",
    "pins": vpins(["TH1", "TH4"], 455, 3828, 23.0, {
        1: "Supply side of the temperature sensor: tied to the +5V line of CB3",
        2: "Sensor return through R1 470 Ω to IC1 pin 34 (THM, reading 1.3 V); C11 shunts the connector side and C3 shunts the CPU side to ground. Clamp R14 100 Ω + D4 (0.7 V) with R2 100 kΩ to ground"}),
    "beginner": "Two-wire plug for the temperature sensors on the heat sinks. The voltage that comes back on TH4 falls as "
                "the heat sinks get hotter; the microcomputer reads it on its THM input and uses it to run the fan and, if "
                "it gets too hot, to shut the amplifier down.",
    "note": "The lead is labelled VIDEO (9) on this sheet. For which heat sink is monitored on a given market version, see DIAG TMP PRT (PDF page 11).",
    "src": S([340, 3780, 250, 110])})
A["connectors"] = C

json.dump(A, open(os.path.join(os.path.dirname(__file__), 'T12-part-a.json'), 'w'), ensure_ascii=False, indent=1)
print('part A ok', len(C), 'connectors')
