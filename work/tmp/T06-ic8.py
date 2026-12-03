# IC8 : YM3436DK (P.C.B. DSP)  DIR ( Digital Format Interface Receiver ) -- pdfPage 38
import runpy, os
C = runpy.run_path(os.path.join(os.path.dirname(__file__), "T06-common.py"))
rows_from_lines, interp = C["rows_from_lines"], C["interp"]

L = [1777, 1826, 1876, 1926, 1975, 2024, 2074, 2125, 2175, 2225, 2275, 2324, 2425, 2475, 2525, 2576, 2626, 2676,
     2726, 2777, 2827, 2876, 2926, 2976, 3026, 3078]
R = [1778, 1829, 1879, 1929, 1978, 2028, 2077, 2128, 2228, 2328, 2378, 2478, 2528, 2579, 2629, 2679, 2780, 2879, 2979, 3081]
assert len(L) == 26 and len(R) == 20
ROW = {}
for p, b in rows_from_lines(L, 1, 262, 1284).items(): ROW[p] = [38] + b
for p, b in rows_from_lines(R, 26, 1284, 2309).items(): ROW[p] = [38] + b

T = [
    (1, "DAUX", "I", "Auxiliary input for audio data"),
    (2, "HDLT", "O", "Asynchronous buffer operation flag"),
    (3, "DOUT", "O", "Audio data output"),
    (4, "VFL", "O", "Parity flag output"),
    (5, "OPT", "O", "Fs x 1 Synchronous output signal for DAC"),
    (6, "SYNC", "O", "Fs x 1 Synchronous output signal for DSP"),
    (7, "MCC", "O", "Fs x 64Bit clock output"),
    (8, "WC", "O", "Fs x 1Word clock output"),
    (9, "MCB", "O", "Fs x 128Bit clock output"),
    (10, "MCA", "O", "Fs x 256Bit clock output"),
    (11, "SKSY", "I", "Clock synchronization control input"),
    (12, "XI", "I", "Crystal oscillator connection or external clock input"),
    (13, "XO", "O", "Crystal oscillator connection"),
    (14, "P256", "O", "VCO oscillating clock connection"),
    (15, "LOCK", "O", "PLL lock flag"),
    (16, "Vss", "", "Logic section power (GND)"),
    (17, "TC", "O", "PLL time constant switching output"),
    (18, "DIM1", "I", "Data input mode selection"),
    (19, "DIM0", "I", "Data input mode selection"),
    (20, "DOM1", "I", "Data output mode selection"),
    (21, "DOM0", "I", "Data output mode selection"),
    (22, "KM1", "I", "Clock mode switching input 1"),
    (23, "RSTN", "I", "System reset input"),
    (24, "Vdda", "", "VCO section power (+5V)"),
    (25, "CTLN", "I", "VCO control input N"),
    (26, "PCO", "O", "PLL phase comparison output"),
    (27, "(NC)", "", ""),
    (28, "CTLP", "I", "VCO control input P"),
    (29, "Vssa", "", "VCO section power (GND)"),
    (30, "TSTN", "I", "Test terminal. Open for normal use"),
    (31, "KM2", "I", "Clock mode switching input 2"),
    (32, "KM0", "I", "Clock mode switching input 0"),
    (33, "FS1", "O", "Channel status sampling frequency display output 1"),
    (34, "FS0", "O", "Channel status sampling frequency display output 0"),
    (35, "CSM", "I", "Channel status output method selection"),
    (36, "EXTW", "I", "External synchronous auxiliary input word clock"),
    (37, "DDIN", "I", "EIAJ (AES/EBU) data input"),
    (38, "LR", "O", "PLL word clock output"),
    (39, "Vdd", "", "Logic section power (+5V)"),
    (40, "ERR", "O", "Data error flag output"),
    (41, "EMP", "O", "Channel status emphasis control code output"),
    (42, "CD0", "O", "3-wire type microcomputer interface data output"),
    (43, "CCK", "I", "3-wire type microcomputer interface clock input"),
    (44, "CLD", "I", "3-wire type microcomputer interface load input"),
]
assert [t[0] for t in T] == list(range(1, 45))

DRAWING_NAME = {15: "LOCKN", 23: "RSIN", 24: "VDDa", 27: "(N.C.)", 39: "VDD", 42: "CDO"}
BLOCK_NAME = {3: "D OUT", 12: "X1", 13: "X0", 15: "LOCKN", 16: "VSS", 23: "RS IN", 24: "VDDA", 29: "VSSA", 32: "KMO", 37: "D DIN", 39: "VDD", 42: "CDO"}
SCHEM_NAME = {15: "LOCKN", 16: "GND", 17: "TST2", 22: "/KM1", 23: "/IC", 24: "VDDA", 27: "NC", 29: "GNDA", 7: "MCC (64)", 8: "WC (Fs)", 9: "MCB (128)", 10: "MCA (256)", 39: "VDD"}

EXPLAIN = {
    1: "A second, auxiliary audio data input that can be passed through the chip instead of the decoded digital input. The schematic shows it at 0 V, i.e. not used in this amplifier.",
    2: "Status flag from the chip's internal buffer: it signals when the buffer is working 'asynchronously', that is, when the timing of the incoming data and of the output clocks do not match and samples have to be held. Not normally needed for fault-finding.",
    3: "The recovered digital audio data leaving the receiver. A Dolby Digital or DTS bitstream travels through here in exactly the same way as ordinary PCM sound. On the schematic this is the net DIRD, which is combined with the analog-to-digital converter's data in gate IC36 and passed on to the decoders. No activity here with a digital source playing = the receiver is not delivering data.",
    4: "Error flag for individual samples: every sample arrives with a parity bit (a simple one-bit check), and this pin reports when the check fails.",
    5: "A timing pulse once per audio sample (Fs = the sampling frequency, e.g. 44.1 kHz for CD, 48 kHz for most DVD sound), intended for synchronising a D/A converter.",
    6: "A timing pulse once per audio sample, intended for synchronising the signal processors (the schematic net is /SYW, which runs to the DSP chips).",
    7: "Bit clock: 64 pulses per sample (64 x Fs; 2.8224 MHz at 44.1 kHz, 3.072 MHz at 48 kHz). It steps the serial audio data from chip to chip. Schematic net BCK.",
    8: "Word clock: one cycle per sample (44.1 kHz for CD, 48 kHz for DVD). It marks which data belongs to the left and which to the right channel. Schematic net WCK.",
    9: "Clock at 128 x the sampling frequency.",
    10: "Master clock at 256 x the sampling frequency (11.2896 MHz at 44.1 kHz, 12.288 MHz at 48 kHz). On the schematic this is the net MCLK that runs the rest of the digital audio section, so if it is missing nothing after this chip can work.",
    11: "Control input for clock synchronisation. The schematic shows it tied high (5.1 V).",
    12: "Input side of the crystal oscillator. The schematic fits a 12.288 MHz crystal (XL3 = 256 x 48 kHz); this fixed clock is what the chip runs from when there is no digital input to lock to (crystal mode, used for analog sources).",
    13: "Output side of the crystal oscillator (pair with pin 12). The schematic marks this pin as waveform check point 5.",
    14: "Connection for the clock made by the chip's VCO (voltage-controlled oscillator, the adjustable oscillator inside the PLL). By its name it runs at 256 x the sampling frequency of the incoming signal.",
    15: "Lock flag: shows whether the chip's PLL (phase-locked loop - the circuit that matches the chip's clock to the incoming data) has locked onto a digital input. The drawing, block diagram and schematic call it LOCKN, where the N normally means 'active low' (low = locked); the manual does not state the polarity. It should change when a digital source is connected and disconnected.",
    16: "Ground (0 V) for the logic part of the chip.",
    17: "Output that switches the PLL's loop filter between a fast setting (to catch a new signal quickly) and a slow setting (for a steady, low-jitter clock once locked).",
    18: "Mode-select input, part of a 2-bit code (DIM1, DIM0) that sets the data input format. Hard-wired: the schematic shows 5.1 V.",
    19: "Mode-select input, part of a 2-bit code (DIM1, DIM0) that sets the data input format. Hard-wired: the schematic shows 5.1 V.",
    20: "Mode-select input, part of a 2-bit code (DOM1, DOM0) that sets the format of the audio data output. Hard-wired: the schematic shows 0 V.",
    21: "Mode-select input, part of a 2-bit code (DOM1, DOM0) that sets the format of the audio data output. Hard-wired: the schematic shows 0 V.",
    22: "Clock-mode control. The schematic calls the net /KM1 and prints the note 'H: PLL AUTO, L: XTAL': high makes the chip lock its clocks to the incoming digital signal, low makes it run from its own 12.288 MHz crystal (used when an analog source is selected, so that the A/D converter and DSP still have clocks).",
    23: "Reset input (the N means active low): must be high for the chip to run. On the schematic it is the shared reset net /ICA (5.1 V), the same one that resets IC5 and IC6. The package drawing letters this pin 'RSIN' and the block diagram 'RS IN'.",
    24: "+5 V supply for the VCO (the analog oscillator part of the PLL). Noise or a missing supply here causes loss of lock or clicks.",
    25: "Control-voltage input of the VCO (N side). The filtered output of the phase comparator (PCO, pin 26) arrives here through a small resistor/capacitor filter; about 2.0 V DC on the schematic.",
    26: "Output of the PLL's phase comparator: correction pulses that say whether the chip's clock is early or late compared with the incoming data. An external filter smooths them into the control voltage on CTLN (pin 25).",
    27: "No connection.",
    28: "Control-voltage input of the VCO (P side). The schematic shows it at 0 V (tied to ground).",
    29: "Ground (0 V) for the VCO section.",
    30: "Factory test pin, left open.",
    31: "Clock-mode select input (with KM0 and KM1). The schematic shows 0 V.",
    32: "Clock-mode select input (with KM1 and KM2); in the block diagram it also steers the selector in front of the PLL. The schematic shows 0 V.",
    33: "With FS0, a 2-bit code that reports the sampling frequency the source declares in its 'channel status' (information bits sent along with the audio). The manual does not print the code table.",
    34: "With FS1, a 2-bit code that reports the sampling frequency declared by the source. The manual does not print the code table.",
    35: "Selects how the channel-status information is output. Hard-wired: the schematic shows 0 V.",
    36: "Word clock input used together with the auxiliary data input (external synchronisation). The schematic shows 0 V, i.e. unused.",
    37: "The digital audio input: the S/PDIF signal (the consumer coaxial/optical digital audio format, standardised by EIAJ and derived from the professional AES/EBU format) from whichever digital input is selected - or from the RF demodulator IC6. About 2.8 V average on the schematic. No signal here = the fault is before this chip (input jacks, optical receivers, input selector).",
    38: "Word clock recovered by the PLL (one cycle per sample).",
    39: "+5 V supply for the logic part of the chip (5.1 V on the schematic).",
    40: "Error flag: reports that the incoming digital signal cannot be read correctly (no signal, not locked, or corrupted data). The manual does not state the polarity; the schematic shows 0 V.",
    41: "Reports the 'emphasis' flag carried in the source's channel status: some older CDs are recorded with boosted treble (pre-emphasis) that must be cut again on playback.",
    42: "Data output of the three-wire control link to the microprocessor: the chip sends the channel-status information here (for example whether the stream is ordinary audio or a coded bitstream). Printed 'CD0' in the table and 'CDO' on the drawing and block diagram.",
    43: "Clock input of the three-wire link: the microprocessor pulses it to shift the status bits out on pin 42.",
    44: "Load input of the three-wire link: the microprocessor pulses it to latch a fresh set of status bits before reading them. About 5.1 V at rest on the schematic.",
}

CONNECTS = {
    3: "Net DIRD -> gate IC36 (TC74HC00AF, switches between DIR data and A/D data ADD) -> DSIG (schematic pdfPage 56); block diagram pdfPage 40: DIR -> IC36 -> YSS249 pin 84 / DTS decoder",
    6: "Net /SYW (schematic pdfPage 56)",
    7: "Net BCK (schematic pdfPage 56)",
    8: "Net WCK (schematic pdfPage 56)",
    10: "Net MCLK (schematic pdfPage 56)",
    12: "Crystal XL3 12.288MHz with XO; C66 39P (schematic pdfPage 56)",
    13: "Crystal XL3 12.288MHz via R75 1K; R76 1M across; C67 33P (schematic pdfPage 56)",
    22: "Net /KM1 (schematic pdfPage 56; 'H: PLL AUTO  L: XTAL')",
    23: "Reset net /ICA (schematic pdfPage 56) - shared with IC5 pin 62 and IC6 pin 3",
    25: "PCO (pin 26) through loop filter R66 3.3K, R65 100, C55 4700P (schematic pdfPage 56)",
    26: "CTLN (pin 25) through loop filter R66 3.3K, R65 100, C55 4700P (schematic pdfPage 56)",
    37: "Output of the digital INPUT SELECTOR IC24,25,27 (block diagram pdfPage 40)",
    42: "Microprocessor 3-wire bus, net CDO (schematic pdfPage 56)",
    43: "Microprocessor 3-wire bus, net CCK (schematic pdfPage 56)",
    44: "Microprocessor 3-wire bus, net CLD (schematic pdfPage 56)",
}

GROUP = {}
for p in (5, 6, 7, 8, 9, 10): GROUP[p] = "Clock / timing outputs"
for p in (12, 13): GROUP[p] = "Crystal oscillator"
for p in (14, 15, 17, 24, 25, 26, 28, 29, 38): GROUP[p] = "PLL / VCO"
for p in (18, 19): GROUP[p] = "Data input mode selection (DIM1, DIM0)"
for p in (20, 21): GROUP[p] = "Data output mode selection (DOM1, DOM0)"
for p in (22, 31, 32): GROUP[p] = "Clock mode switching (KM0-KM2)"
for p in (33, 34, 35, 40, 41): GROUP[p] = "Channel status / error flags"
for p in (42, 43, 44): GROUP[p] = "3-wire type microcomputer interface"

AT = {}
for i, y in enumerate(interp(11, 795, 1219)): AT[1 + i] = [472, y]
for i, x in enumerate(interp(11, 560, 984)): AT[12 + i] = [x, 1310]
for i, y in enumerate(interp(11, 1222, 798)): AT[23 + i] = [1073, y]
for i, x in enumerate(interp(11, 987, 564)): AT[34 + i] = [x, 707]

NOTE = {
    15: "Table prints 'LOCK'; the package drawing, the block diagram and the schematic all print 'LOCKN'.",
    23: "Table prints 'RSTN'; the package drawing prints 'RSIN' and the block diagram 'RS IN' (the schematic labels the pin /IC).",
    27: "The name cell reads '(NC)' and the I/O and Function cells are empty; the drawing prints '(N.C.)'.",
    42: "The last character in the table is a narrow glyph like the zero of DIM0/KM0/FS0 ('CD0'); on the package drawing and the block diagram it is a wide letter O ('CDO', which fits 'control data output' alongside CCK and CLD). The table reading is kept; the intended name is most likely CDO.",
    12: "The function text is printed on two lines in the table ('Crystal oscillator connection or external / clock input').",
    17: "The schematic letters this pin 'TST2' (read by T06, medium confidence); the IC table, drawing and block diagram say TC.",
    41: "The function text is hyphenated across two lines in the table ('code out-put').",
}

pins = []
for (p, name, io, fn) in T:
    d = {"pin": p, "name": name, "activeLow": name in ("RSTN", "TSTN")}
    d["io"] = io
    d["function"] = fn
    d["explain"] = EXPLAIN[p]
    if p in CONNECTS: d["connectsTo"] = CONNECTS[p]
    if p in GROUP: d["group"] = GROUP[p]
    if p in DRAWING_NAME: d["nameOnDrawing"] = DRAWING_NAME[p]
    if p in BLOCK_NAME: d["nameOnBlockDiagram"] = BLOCK_NAME[p]
    if p in SCHEM_NAME: d["nameOnSchematic"] = SCHEM_NAME[p]
    if p in NOTE: d["note"] = NOTE[p]
    if p == 42: d["uncertain"] = True
    d["drawingAt"] = AT[p]
    d["src"] = ROW[p]
    pins.append(d)
assert len(pins) == 44

IC = {
    "id": "dsp-ic8",
    "ref": "IC8", "board": "DSP",
    "partNumber": "YM3436DK",
    "title": "DIR ( Digital Format Interface Receiver )",
    "heading": "IC8 : YM3436DK (P.C.B. DSP) / DIR ( Digital Format Interface Receiver )",
    "headingSrc": {"pdfPage": 38, "manualPage": 36, "bbox": [270, 400, 800, 105]},
    "pages": [38],
    "manualPages": [36],
    "role": {
        "beginner": ("This chip is the 'front door' for digital sound. A CD, DVD or LaserDisc player sends digital audio down a coaxial cable or an optical fibre as one "
                     "continuous stream of pulses in which the sound data and its timing are woven together (the S/PDIF format). The receiver chip locks onto that stream, "
                     "works out its exact speed, and separates it into the audio data plus a set of clock signals that keep every later chip in step. It also reads the "
                     "extra information the player sends along: the sampling rate, whether the data is ordinary sound or a coded surround bitstream, and whether an error "
                     "has occurred. The chip matters even for analog sources: when nothing digital is selected it runs from its own crystal and still supplies the "
                     "clocks for the amplifier's digital processing. If it fails you get no sound from the digital inputs (the amplifier behaves as if no digital signal "
                     "is present), and clock problems here can silence everything that passes through the digital section."),
        "technician": ("Yamaha YM3436DK digital audio interface receiver (EIAJ CP-1201 / AES/EBU), 44-pin QFP, +5 V logic (Vdd 39 / Vss 16) and separate VCO supply "
                       "(Vdda 24 / Vssa 29). Bi-phase input on DDIN (37) -> PLL (PCO 26 -> external loop filter -> CTLN 25; CTLP 28; TC 17 time-constant switching; "
                       "P256 14 VCO clock; lock flag pin 15) -> decoder -> S/P -> buffer -> P/S -> DOUT (3). Clock outputs MCA 256fs (10), MCB 128fs (9), MCC 64fs (7), "
                       "WC fs (8), SYNC (6), OPT (5); LR (38) = PLL word clock. Crystal XI/XO (12/13; 12.288 MHz XL3 on the schematic) for crystal clock mode; "
                       "clock mode set by KM0-KM2 (32, 22, 31), KM1 driven by the control logic (schematic: H = PLL AUTO, L = XTAL). Strap inputs DIM1/DIM0 (18/19), "
                       "DOM1/DOM0 (20/21), CSM (35), SKSY (11). Status: ERR (40), EMP (41), FS1/FS0 (33/34), VFL (4), HDLT (2); channel status read by the microprocessor "
                       "over the 3-wire port CLD/CCK/CD0 (44/43/42). Reset RSTN (23) active low."),
        "kind": "derived",
        "basis": "Pin table and block diagram pdfPage 38; overall block diagram pdfPage 40 (INPUT SELECTOR -> DIR YM3436 IC8 with XL3 -> IC36 -> decoders); DSP schematic pdfPage 56; DIAG signal-flow diagrams pdfPage 14-19 (OPT(COAX) -> DIR2 YM3436).",
        "confidence": "high"
    },
    "package": {
        "type": "QFP", "pinCount": 44, "pinsPerSide": [11, 11, 11, 11],
        "pin1": "top of the left side; the top-left corner of the outline is chamfered (cut off) to mark pin 1",
        "numbering": "counter-clockwise",
        "sides": {"left": [1, 11], "bottom": [12, 22], "right": [23, 33], "top": [34, 44]},
        "sideOrder": {"left": "top to bottom", "bottom": "left to right", "right": "bottom to top", "top": "right to left"},
        "drawingBbox": [345, 580, 850, 880], "pdfPage": 38,
        "note": "Pin numbers are printed in boxes on each lead. No direction arrows on the package drawing."
    },
    "pinColumns": ["Pin No.", "Pin Name", "I/O", "Function"],
    "pinTableLayout": "Two side-by-side column sets: pins 1-25 on the left, pins 26-44 on the right.",
    "pins": pins,
    "ioLegend": [
        {"code": "I", "meaning": "Input", "kind": "derived", "basis": "No legend is printed for this table; standard abbreviations", "confidence": "high"},
        {"code": "O", "meaning": "Output", "kind": "derived", "basis": "No legend is printed for this table; standard abbreviations", "confidence": "high"}
    ],
    "blockDiagram": {
        "pdfPage": 38, "bbox": [1285, 620, 1000, 835],
        "pinNumbersOnDiagram": True,
        "blocks": ["SEL", "PLL", "SYSTEM CLOCK TIMING GENERATOR", "EIAJ (AES/EBU) DIGITAL AUDIO INTERFACE DECODER", "DATA CLOCK CONTROLLER",
                   "S/P", "BUFFER", "P/S", "SERIAL INTERFACE"],
        "otherLabels": ["(inverter symbol between X1 and X0 - the crystal oscillator amplifier)"],
        "externalSignals": {
            "top": ["KMO (32)", "VSSA (29)", "VDDA (24)", "PCO (26)", "CTLP (28)", "CTLN (25)", "TC (17)", "LR (38)", "LOCKN (15)", "P256 (14)", "X0 (13)", "X1 (12)",
                    "KM2 (31)", "KM1 (22)", "SKSY (11)", "RS IN (23)"],
            "left": ["EXTW (36)", "D DIN (37)", "ERR (40)", "CSM (35)", "EMP (41)", "FS1 (33)", "FS0 (34)"],
            "right": ["MCA (10)", "MCB (9)", "WC (8)", "MCC (7)", "SYNC (6)", "OPT (5)", "VFL (4)", "D OUT (3)", "DOM1 (20)", "DOM0 (21)"],
            "bottom": ["CLD (44)", "CCK (43)", "CDO (42)", "DAUX (1)", "DIM1 (18)", "DIM0 (19)", "HDLT (2)", "VSS (16)", "VDD (39)", "TSTN (30)"]
        },
        "description": ("Clock recovery (top left): EXTW (36) and D DIN (37) both enter the selector SEL, which is switched by KM0 (32); the selected signal goes to the PLL. "
                        "The PLL connects to the external loop-filter pins: PCO (26) and TC (17) are outputs, CTLP (28) and CTLN (25) are drawn with double-headed arrows; "
                        "VSSA (29) and VDDA (24) are its supply. One PLL output goes straight up to pin LR (38). Two further PLL outputs run right to the "
                        "SYSTEM CLOCK TIMING GENERATOR; the upper of these lines is also tapped to pin LOCKN (15) and down to the decoder, the lower is tapped to pin "
                        "P256 (14), down to the decoder and to the DATA CLOCK CONTROLLER. Crystal oscillator (top centre): an inverter is drawn from X1 (12) to X0 (13), "
                        "and X1 also feeds the SYSTEM CLOCK TIMING GENERATOR. KM1 (22) and SKSY (11) enter the timing generator from above; RS IN (23) is an input with no "
                        "block drawn. The SYSTEM CLOCK TIMING GENERATOR drives the outputs MCA (10), MCB (9), WC (8), MCC (7), SYNC (6) and OPT (5), and sends a timing "
                        "line down to the DATA CLOCK CONTROLLER and to the P/S block. KM2 (31) enters the DATA CLOCK CONTROLLER, which in turn clocks the S/P block. "
                        "Data path (bottom): D DIN (37) enters the EIAJ (AES/EBU) DIGITAL AUDIO INTERFACE DECODER, whose data output goes to S/P (serial-to-parallel "
                        "converter); DAUX (1), DIM1 (18) and DIM0 (19) also enter S/P. S/P feeds the BUFFER (two arrows), the BUFFER feeds P/S (parallel-to-serial "
                        "converter) and P/S drives D OUT (3); DOM1 (20) and DOM0 (21) enter P/S. The BUFFER also outputs VFL (4) and HDLT (2). "
                        "Status (left and bottom left): the decoder outputs ERR (40), EMP (41), FS1 (33) and FS0 (34) and receives CSM (35); it passes data down to the "
                        "SERIAL INTERFACE, which receives CLD (44) and CCK (43) and outputs CDO (42). VSS (16), VDD (39) and TSTN (30) are shown at the bottom right "
                        "without connections to a block."),
        "connections": [
            {"from": "EXTW (36), D DIN (37)", "to": "SEL"},
            {"from": "KM0 (32)", "to": "SEL"},
            {"from": "SEL", "to": "PLL"},
            {"from": "PLL", "to": "PCO (26), TC (17), LR (38)"},
            {"from": "PLL", "to": "CTLP (28), CTLN (25)", "bidirectional": True},
            {"from": "PLL", "to": "SYSTEM CLOCK TIMING GENERATOR", "via": "two lines; upper tapped to LOCKN (15) and the decoder, lower tapped to P256 (14), the decoder and DATA CLOCK CONTROLLER"},
            {"from": "X1 (12)", "to": "X0 (13)", "via": "inverter (oscillator amplifier)"},
            {"from": "X1 (12), KM1 (22), SKSY (11)", "to": "SYSTEM CLOCK TIMING GENERATOR"},
            {"from": "SYSTEM CLOCK TIMING GENERATOR", "to": "MCA (10), MCB (9), WC (8), MCC (7), SYNC (6), OPT (5)"},
            {"from": "SYSTEM CLOCK TIMING GENERATOR", "to": "DATA CLOCK CONTROLLER, P/S"},
            {"from": "KM2 (31)", "to": "DATA CLOCK CONTROLLER"},
            {"from": "DATA CLOCK CONTROLLER", "to": "S/P"},
            {"from": "D DIN (37)", "to": "EIAJ (AES/EBU) DIGITAL AUDIO INTERFACE DECODER"},
            {"from": "EIAJ (AES/EBU) DIGITAL AUDIO INTERFACE DECODER", "to": "S/P"},
            {"from": "DAUX (1), DIM1 (18), DIM0 (19)", "to": "S/P"},
            {"from": "S/P", "to": "BUFFER"},
            {"from": "BUFFER", "to": "P/S"},
            {"from": "BUFFER", "to": "VFL (4), HDLT (2)"},
            {"from": "DOM1 (20), DOM0 (21)", "to": "P/S"},
            {"from": "P/S", "to": "D OUT (3)"},
            {"from": "EIAJ (AES/EBU) DIGITAL AUDIO INTERFACE DECODER", "to": "ERR (40), EMP (41), FS1 (33), FS0 (34)"},
            {"from": "CSM (35)", "to": "EIAJ (AES/EBU) DIGITAL AUDIO INTERFACE DECODER"},
            {"from": "EIAJ (AES/EBU) DIGITAL AUDIO INTERFACE DECODER", "to": "SERIAL INTERFACE"},
            {"from": "CLD (44), CCK (43)", "to": "SERIAL INTERFACE"},
            {"from": "SERIAL INTERFACE", "to": "CDO (42)"}
        ],
        "plain": ("In everyday terms: one part of the chip (the PLL) listens to the rhythm of the incoming digital signal and builds a matching clock. A timing generator "
                  "turns that clock - or the chip's own crystal clock - into the set of clocks the rest of the amplifier needs. A decoder untangles the incoming stream into "
                  "audio data, which passes through a small buffer and out again in the format the next chips expect. Alongside, the decoder picks out the status "
                  "information sent by the player and hands it to the microprocessor over a three-wire link."),
        "readingKind": "derived", "readingConfidence": "medium",
        "readingNote": "The exact tap points of the two PLL output lines (which one reaches LOCKN and which one P256) were read from a 2x enlargement; the lines run close together."
    },
    "schematicCrossRef": {
        "kind": "derived", "confidence": "medium",
        "basis": "Read by T06 from the DSP schematic sheet, pdfPage 56 (IC8 'DIR' YM3436DK, body about x 2190-2555, y 2765-3120). The schematic task is the authority for these values.",
        "pdfPage": 56, "bbox": [1990, 2560, 950, 720],
        "dcVoltagesPrinted": {"1": "0", "3": "1.2", "6": "4.9", "7": "2.5", "8": "2.5", "10": "2.4", "11": "5.1", "12": "2.4", "13": "2.5", "15": "0", "16": "0",
                              "18": "5.1", "19": "5.1", "20": "0", "21": "0", "22": "5.1", "23": "5.1", "24": "5.1", "25": "2.0", "26": "2.0", "28": "0", "29": "0",
                              "31": "0", "32": "0", "35": "0", "36": "0", "37": "2.8", "39": "5.1", "40": "0", "42": "0", "43": "0", "44": "5.1"},
        "facts": [
            "Crystal XL3 12.288MHz between XI (12) and XO (13) with R75 1K, R76 1M, C66 39P, C67 33P; waveform reference point 5 is drawn at pin 13.",
            "The note '/KM1  H: PLL AUTO  L: XTAL' is printed beside pin 22.",
            "PLL loop filter: PCO (26) - R66 3.3K - CTLN (25), with R65 100 and C55 4700P; CTLP (28), KM0 (32), KM2 (31) and GNDA (29) are tied to ground; VDDA (24) is fed through R74 (1 ohm) with C53/C54 decoupling.",
            "Nets on the clock outputs: SYNC (6) -> /SYW, MCC (7, lettered '64') -> BCK, WC (8, lettered 'Fs') -> WCK, MCA (10, lettered '256') -> MCLK; MCB (9) is lettered '128'.",
            "DOUT (3) is the net DIRD, gated with the A/D converter data ADD by IC36 (TC74HC00AF) under /KM1 to form DSIG.",
            "Pin 23 is lettered /IC and sits on the reset net /ICA; pin 17 is lettered TST2; pin 16 GND; pin 29 GNDA; pin 15 LOCKN."
        ]
    },
    "diagnostics": [
        {"what": "Supply: Vdd (pin 39) and the separate VCO supply Vdda (pin 24) should both be about +5 V; Vss (16) and Vssa (29) 0 V. Vdda is fed through its own small series resistor and decoupling capacitors - if that resistor is open the PLL cannot lock even though the logic supply is fine.",
         "pins": [39, 24, 16, 29], "expect": "About 5 V on 39 and 24 (schematic prints 5.1 V); 0 V on 16 and 29",
         "symptoms": ["no digital sound"],
         "kind": "derived", "basis": "Pin table pdfPage 38; schematic pdfPage 56", "confidence": "medium"},
        {"what": "Reset: RSTN (pin 23) must be high. It is on the reset net shared with IC5 and IC6.",
         "pins": [23], "expect": "High (schematic prints 5.1 V)", "symptoms": ["no digital sound"],
         "kind": "derived", "basis": "Pin table ('System reset input'; N suffix = active low); schematic pdfPage 56 (/IC, net /ICA)", "confidence": "medium"},
        {"what": "Crystal: check for oscillation on XO / XI (pins 13 / 12). The schematic fits a 12.288 MHz crystal (XL3) and marks pin 13 as a waveform check point. This clock is used when no digital signal is being followed (analog sources), so a dead crystal can kill sound from analog inputs that go through the digital section.",
         "pins": [12, 13], "expect": "12.288 MHz oscillation; about 2.4-2.5 V DC average",
         "symptoms": ["no digital sound", "no sound through DSP section"],
         "kind": "derived", "basis": "Pin table pdfPage 38; schematic pdfPage 56 (XL3; '/KM1 H: PLL AUTO L: XTAL')", "confidence": "medium"},
        {"what": "Signal arriving: with a digital source selected and playing, DDIN (pin 37) must carry the S/PDIF signal (a fast pulse train; a DC meter reads an average of roughly half the supply). Nothing here means the fault is before the chip: source, cable, input jack or optical receiver module, or the input selector ICs.",
         "pins": [37], "expect": "Pulse train; schematic prints 2.8 V average",
         "symptoms": ["no digital sound"],
         "kind": "derived", "basis": "Pin table ('EIAJ (AES/EBU) data input'); block diagram pdfPage 40; schematic pdfPage 56", "confidence": "medium"},
        {"what": "Lock and error flags: the lock flag (pin 15, LOCK / LOCKN) and ERR (pin 40) should change state when the digital signal is connected and removed. Signal present on DDIN but the flags never change = the PLL is not locking: check the loop-filter parts between PCO (26) and CTLN (25), the Vdda supply, and KM1 (22, must be high for 'PLL AUTO').",
         "pins": [15, 40, 22, 25, 26], "expect": "Flags toggle with signal present / absent (polarity not given in the manual); PCO and CTLN about 2.0 V DC on the schematic",
         "symptoms": ["no digital sound", "digital sound drops out", "clicks on digital sources"],
         "kind": "derived", "basis": "Pin table pdfPage 38; block diagram pdfPage 38; schematic pdfPage 56", "confidence": "medium"},
        {"what": "Clocks leaving: MCA (pin 10, 256 x Fs), MCC (pin 7, 64 x Fs), WC (pin 8, Fs) and SYNC (pin 6) must all be running - they are the master, bit and word clocks for the decoders, the sound-field processor and the converters. With a 44.1 kHz source expect 11.2896 MHz / 2.8224 MHz / 44.1 kHz; with 48 kHz, 12.288 MHz / 3.072 MHz / 48 kHz. If these are missing, nothing downstream can produce sound.",
         "pins": [10, 9, 7, 8, 6, 5], "expect": "Square waves; a DC meter reads about half supply (2.4-2.5 V on the schematic)",
         "symptoms": ["no digital sound", "no sound through DSP section", "wrong pitch / garbled digital sound"],
         "kind": "derived", "basis": "Pin table pdfPage 38 (Fs x 256 / 128 / 64 / 1); schematic nets MCLK, BCK, WCK, /SYW (pdfPage 56); frequencies are arithmetic", "confidence": "medium"},
        {"what": "Data leaving: DOUT (pin 3) should show data whenever a digital source is playing. Clocks and input present but no data on DOUT points at this chip.",
         "pins": [3], "expect": "Data activity (about 1.2 V average on the schematic)",
         "symptoms": ["no digital sound", "no AC-3"],
         "kind": "derived", "basis": "Pin table; schematic pdfPage 56 (net DIRD)", "confidence": "medium"},
        {"what": "Status link to the microprocessor: CLD (44) and CCK (43) should pulse regularly and CD0 (42) should return data. This is how the amplifier learns the sampling rate and whether the stream is a coded bitstream (needed before it will switch on Dolby Digital decoding). The self-diagnosis shows what was read: DIAG menu No.10 displays the digital information.",
         "pins": [42, 43, 44, 33, 34, 41], "expect": "Regular bursts on 43/44 with data on 42",
         "symptoms": ["no AC-3", "amplifier does not recognise digital signal"],
         "kind": "derived", "basis": "Pin table pdfPage 38; DIAG trouble table pdfPage 13 ('Malfunction of digital input, DIR (YM3436): Check the digital information by using Menu No.10. Refer to page 20 for the details.')", "confidence": "medium"}
    ],
    "notes": [
        {"text": "Lettering differences between the pin table, the package drawing and the block diagram on the same page: pin 15 LOCK (table) / LOCKN (drawing, block diagram); pin 23 RSTN (table) / RSIN (drawing) / RS IN (block diagram); pin 42 CD0 (table) / CDO (drawing, block diagram); pin 27 (NC) (table) / (N.C.) (drawing); block diagram writes X1 / X0 for XI / XO, D DIN and D OUT for DDIN and DOUT, KMO for KM0.",
         "kind": "derived", "basis": "Comparison of the three figures on pdfPage 38", "confidence": "high", "src": [38, 262, 580, 2050, 2500]},
        {"text": "The manual gives no code tables for the mode pins (DIM1/DIM0, DOM1/DOM0, KM0-KM2, CSM) or for the FS1/FS0 sampling-frequency code.",
         "kind": "derived", "basis": "pdfPage 38", "confidence": "high"},
        {"text": "Elsewhere in the manual this chip is called 'DIR2' (self-diagnosis signal-flow diagrams, pdfPage 14-19) and 'YM3436' without the DK suffix.",
         "kind": "derived", "basis": "pdfPage 13-19, 40", "confidence": "high"}
    ]
}
