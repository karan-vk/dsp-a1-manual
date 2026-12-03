# IC5 : YSS249 (P.C.B. DSP) AC3PLav  -- pdfPage 32 (drawing + block diagram), 33-34 (pin table)
import runpy, os
C = runpy.run_path(os.path.join(os.path.dirname(__file__), "T06-common.py"))
rows_from_lines, interp = C["rows_from_lines"], C["interp"]

P33 = [600, 650, 699, 749, 799, 850, 900, 950, 1000, 1050, 1100, 1150, 1200, 1250, 1300, 1350, 1400, 1451,
       1501, 1551, 1601, 1651, 1701, 1750, 1800, 1850, 1899, 1949, 1999, 2049, 2099, 2150, 2200, 2250, 2300,
       2350, 2400, 2450, 2500, 2550, 2600, 2650, 2700, 2750, 2800, 2850, 2900, 2951, 3001, 3051, 3101, 3151, 3201]
P34 = [604, 654, 703, 753, 803, 853, 903, 953, 1003, 1054, 1103, 1153, 1203, 1253, 1303, 1353, 1403, 1453,
       1503, 1553, 1603, 1653, 1703, 1753, 1804, 1854, 1904, 1954, 2004, 2053, 2103, 2152, 2202, 2252, 2302,
       2353, 2403, 2454, 2504, 2554, 2604, 2654, 2704, 2754, 2805, 2855, 2905, 2955, 3006]
assert len(P33) == 53 and len(P34) == 49
ROW = {}
for p, b in rows_from_lines(P33, 1, 222, 2244).items():
    ROW[p] = [33] + b
for p, b in rows_from_lines(P34, 53, 274, 2297).items():
    ROW[p] = [34] + b

TEST = "Test terminal (normally unconnected)"
VDD = "+5V power supply"
VSS = "Ground terminal"
GPO = "General purpose output terminal"
GPI = "General purpose input terminal"

# (pin, name, io, function)  -- exactly as printed in the table on pdfPage 33-34
T = [
    (1, "VDD", "", VDD),
    (2, "TESTCKO", "O", TEST),
    (3, "TESTI00", "Itp", TEST),
    (4, "TESTI01", "Itp", TEST),
    (5, "TESTI02", "Itp", TEST),
    (6, "TESTI03", "Itp", TEST),
    (7, "TESTI04", "Itp", TEST),
    (8, "XI", "Ic", "Crystal oscillator connecting terminal (5.0MHz ~ 40.0MHz)"),
    (9, "XO", "O", "Crystal oscillator connecting terminal"),
    (10, "VSS", "", VSS),
    (11, "CPO", "AO", "PLL output terminal (connected to VIN through external analog filter circuit)"),
    (12, "TESTI05", "Itp", TEST),
    (13, "TESTR1", "Itp", TEST),
    (14, "TESTR2", "Itp", TEST),
    (15, "TESTI06", "Itp", TEST),
    (16, "TESTI07", "Itp", TEST),
    (17, "TESTI08", "Itp", TEST),
    (18, "TESTI09", "Itp", TEST),
    (19, "VIN", "AI", "PLL input terminal (connected to CPO through external analog filter circuit)"),
    (20, "VREF", "AI", "PLL input terminal (connected to VDD through external analog filter circuit)"),
    (21, "VDD", "", VDD),
    (22, "TESTI10", "Itp", TEST),
    (23, "TESTI11", "Itp", TEST),
    (24, "TESTI12", "Itp", TEST),
    (25, "TESTI13", "Itp", TEST),
    (26, "TESTI14", "Itp", TEST),
    (27, "TESTI15", "Itp", TEST),
    (28, "TESTI16", "Itp", TEST),
    (29, "TESTI17", "Itp", TEST),
    (30, "VSS", "", VSS),
    (31, "VDD", "", VDD),
    (32, "OPORT0", "O", GPO),
    (33, "OPORT1", "O", GPO),
    (34, "OPORT2", "O", GPO),
    (35, "OPORT3", "O", GPO),
    (36, "OPORT4", "O", GPO),
    (37, "OPORT5", "O", GPO),
    (38, "OPORT6", "O", GPO),
    (39, "OPORT7", "O", GPO),
    (40, "VSS", "", VSS),
    (41, "VDD", "", VDD),
    (42, "TESTI18", "Itp", TEST),
    (43, "TESTI19", "Itp", TEST),
    (44, "TESTI20", "Itp", TEST),
    (45, "SDO2", "O", "PCM output terminal (C/LFE output at AC-3, C/S output at Pro Logic)"),
    (46, "SDO1", "O", "PCM output terminal (LS/RS output at AC-3, Lt/Rt output at Pro Logic)"),
    (47, "SDO0", "O", "PCM output terminal (L/R output both at AC-3 and at Pro Logic)"),
    (48, "SDOBCK", "Itp", "Bit clock input terminal for SDO output signal"),
    (49, "SDOWCK", "Itp", "Word clock input terminal for SDO output signal"),
    (50, "VSS", "", VSS),
    (51, "VDD", "", VDD),
    (52, "AC3DATA", "O", "AC-3 data detect terminal"),
    (53, "CRC", "O", "CRC error detect terminal"),
    (54, "MUTE", "O", "Auto mute detect terminal"),
    (55, "KARAOKE", "O", "AC-3 KARAOKE data detect terminal"),
    (56, "SURENC", "O", "AC-3 2/0 mode Dolby surround encode input detect terminal"),
    (57, "2/0MODE", "O", "AC-3 2/0 mode input detect terminal"),
    (58, "TESTI21", "Itp", TEST),
    (59, "TESTI22", "Itp", TEST),
    (60, "VSS", "", VSS),
    (61, "TESTI23", "Itp", TEST),
    (62, "/IC", "Ics", "Initial clear terminal;"),
    (63, "TESTBRK", "Itp", TEST),
    (64, "ITESTI24", "Itp", TEST),
    (65, "ITESTI25", "Itp", TEST),
    (66, "/CS", "Its", "Microprocessor interface chip select input terminal"),
    (67, "SO", "O*", "Microprocessor interface data output terminal"),
    (68, "SI", "Its", "Microprocessor interface data input terminal"),
    (69, "SCK", "Its", "Microprocessor interface clock input terminal"),
    (70, "TESTI26", "Itp", TEST),
    (71, "VDD", "", VDD),
    (72, "STREAM0", "O", "STREAM0 detect terminal"),
    (73, "STREAM1", "O", "STREAM1 detect terminal"),
    (74, "STREAM2", "O", "STREAM2 detect terminal"),
    (75, "STREAM3", "O", "STREAM3 detect terminal"),
    (76, "STREAM4", "O", "STREAM4 detect terminal"),
    (77, "STREAM5", "O", "STREAM5 detect terminal"),
    (78, "STREAM6", "O", "STREAM6 detect terminal"),
    (79, "STREAM7", "O", "STREAM7 detect terminal"),
    (80, "VSS", "", VSS),
    (81, "VDD", "", VDD),
    (82, "SDIWCK", "It", "Word clock input terminal for SDI input signal"),
    (83, "SDIBCK", "It", "Bit clock input terminal for SDI input signal"),
    (84, "SDI0", "It", "AC-3 bit stream (or PCM) data input terminal"),
    (85, "SDI1", "It", "AC-3 bit stream (or PCM) data input terminal"),
    (86, "TESTI27", "Itp", TEST),
    (87, "TESTI28", "Itp", TEST),
    (88, "TESTI29", "Itp", TEST),
    (89, "TESTI30", "Itp", TEST),
    (90, "VSS", "", VSS),
    (91, "VDD", "", VDD),
    (92, "IPORT7", "Itp", GPI),
    (93, "IPORT6", "Itp", GPI),
    (94, "IPORT5", "Itp", GPI),
    (95, "IPORT4", "Itp", GPI),
    (96, "IPORT3", "Itp", GPI),
    (97, "IPORT2", "Itp", GPI),
    (98, "IPORT1", "Itp", GPI),
    (99, "IPORT0", "Itp", GPI),
    (100, "VSS", "", VSS),
]
assert [t[0] for t in T] == list(range(1, 101))

# names as lettered on the package drawing (pdfPage 32) where they differ from the table
DRAWING_NAME = {57: "2/0 MODE", 52: "AC3 DATA", 64: "TESTI24", 65: "TESTI25"}
# labels on the DSP schematic (pdfPage 56) where they differ from the table (read by T06, medium confidence)
SCHEM_NAME = {54: "AC3MT", 62: "/ICA", 66: "/CE", 68: "TXD0", 69: "SCK0", 64: "TESTI24", 65: "TESTI25"}

EXPL_VDD = "One of the chip's eight +5 V supply pins. Every VDD pin should measure about 5 V; a missing supply here stops the decoder completely."
EXPL_VSS = "Ground (0 V) connection for the chip. Use it as the reference point when measuring the other pins."
EXPL_TEST = "Factory test pin. It plays no part in normal operation, so there is nothing useful to measure here."

EXPLAIN = {
    8: "Input side of the chip's clock crystal. The schematic shows a 10 MHz crystal (XL2) between XI and XO; without this oscillation the decoder does nothing.",
    9: "Output side of the clock crystal oscillator (pair with pin 8). A scope here should show the crystal frequency (10 MHz on the schematic); it is marked as a waveform check point on the schematic.",
    11: "Output of the internal clock multiplier (PLL = phase-locked loop). A small resistor/capacitor filter outside the chip feeds it back into VIN (pin 19); together they produce the 20 MHz internal operating clock shown in the block diagram.",
    19: "Control-voltage input of the clock multiplier (PLL), fed from CPO (pin 11) through the external filter. The schematic prints about 3.5 V here; that is an operating-point observation, not a lock indicator. A plausible DC level does not prove the PLL is locked: check the reference and generated clock frequencies (or an independently documented lock indication) before concluding that it is.",
    20: "Reference voltage for the clock multiplier (PLL), taken from the +5 V supply through an external filter.",
    45: "Third digital audio output. With a Dolby Digital (AC-3) source it carries the centre and low-bass (LFE) channels; in Pro Logic it carries centre and surround. It goes on to the sound-field processor (CDSP YSS214).",
    46: "Second digital audio output. With a Dolby Digital (AC-3) source it carries the left and right surround channels; in Pro Logic it carries the undecoded stereo pair (Lt/Rt).",
    47: "First digital audio output: the front left and right channels, in both Dolby Digital and Pro Logic modes. If this pin shows no data activity the decoder is not producing sound.",
    48: "Bit clock for the three audio outputs: one clock pulse per data bit. Supplied to the chip from outside; without it the SDO outputs cannot shift data out.",
    49: "Word clock for the three audio outputs: it marks left/right sample boundaries (one cycle per sample). Supplied to the chip from outside.",
    52: "Status flag: tells the microprocessor that the incoming data has been recognised as a Dolby Digital (AC-3) bitstream rather than ordinary PCM audio. The manual does not state the polarity.",
    53: "Status flag: reports that a received AC-3 data frame failed its checksum (CRC = cyclic redundancy check), i.e. the incoming data is corrupted. Frequent activity here points to a bad source, cable or receiver stage rather than to this chip.",
    54: "Status flag: shows that the decoder has muted its own output automatically (for example because the data is invalid). The schematic calls this net AC3MT.",
    55: "Status flag: shows that the AC-3 bitstream is a karaoke-type programme.",
    56: "Status flag: shows that a two-channel (2/0) AC-3 programme is marked as Dolby Surround encoded, so Pro Logic decoding is appropriate.",
    57: "Status flag: shows that the AC-3 programme is two-channel stereo (2/0 mode = two front channels, no surround channels).",
    62: "Reset input, active low ('initial clear'). It must be high (about 5 V) for the chip to run; held low, the decoder stays reset and silent. The schematic names the net /ICA and shares it with IC6 and IC8. The table text ends with a semicolon, as if a remark was cut off.",
    66: "Chip-select line of the control link from the microprocessor: pulled low while the microprocessor is talking to this chip. The schematic labels it /CE.",
    67: "Data from this chip back to the microprocessor (status read-back). Tri-state: it only drives the line while the chip is selected.",
    68: "Control data from the microprocessor into this chip (mode settings such as AC-3 / Pro Logic / PCM). The schematic labels the net TXD0.",
    69: "Clock for the control link from the microprocessor; each pulse shifts one data bit. The schematic labels the net SCK0.",
    82: "Word clock that accompanies the incoming serial audio data (marks the sample boundaries).",
    83: "Bit clock that accompanies the incoming serial audio data (one pulse per bit).",
    84: "Serial data input: the Dolby Digital (AC-3) bitstream or ordinary PCM audio to be decoded. The block diagram of the amplifier (pdfPage 40) shows the selected digital source arriving on this pin.",
    85: "Second serial data input; an internal switch (SDISEL in the block diagram) chooses between SDI0 and SDI1.",
}
for p in (72, 73, 74, 75, 76, 77, 78, 79):
    EXPLAIN[p] = ("One of eight status outputs (STREAM0-7). In the block diagram they leave the same block as the CRC / AC-3 "
                  "detect flags; the manual does not say what each line signals.")
OPORT_NET = {32: "ISL0", 33: "ISL1", 34: "ISL2", 35: "RSL0", 36: "RSL1", 37: "DTSL"}
for p in range(32, 40):
    n = p - 32
    if p in OPORT_NET:
        EXPLAIN[p] = ("General-purpose output that the microprocessor sets through the chip's control register. On the DSP schematic "
                      "this line is the control net %s, one of the lines that steer the digital signal selectors, so a dead decoder chip can also upset input selection." % OPORT_NET[p])
    else:
        EXPLAIN[p] = "General-purpose output that the microprocessor can set through the chip's control register. No net name is shown on it on the DSP schematic."
for p in range(92, 100):
    EXPLAIN[p] = "General-purpose input that the microprocessor can read back through the chip's control register (has an internal pull-up resistor)."

CONNECTS = {
    8: "Crystal XL2 (10MHz) with XO; schematic pdfPage 56",
    9: "Crystal XL2 (10MHz) with XI via R42 (1K); schematic pdfPage 56",
    11: "VIN (pin 19) through external RC loop filter (R53, C35, R56, C44 on schematic pdfPage 56)",
    19: "CPO (pin 11) through the external loop filter",
    20: "VDD through R54 (schematic pdfPage 56)",
    62: "Reset net /ICA (schematic pdfPage 56) - also IC6 pin 3 (RESET) and IC8 pin 23 (/IC)",
    66: "Net /CE (schematic pdfPage 56)",
    68: "Net TXD0 (schematic pdfPage 56)",
    69: "Net SCK0 (schematic pdfPage 56)",
    54: "Net AC3MT (schematic pdfPage 56)",
    84: "Digital source from DIR IC8 (YM3436) / A-D converter via IC36 - block diagram pdfPage 40 (line drawn to pin 84)",
    47: "Towards CDSP YSS214 (L/R) through the AC-3/DTS selector - block diagram pdfPage 40 (pin 47)",
    46: "Towards CDSP YSS214 through the AC-3/DTS selector - block diagram pdfPage 40 (pin 46)",
    45: "Towards CDSP YSS214 through the AC-3/DTS selector - block diagram pdfPage 40 (pin 45)",
}
for p, n in OPORT_NET.items():
    CONNECTS[p] = "Net %s (schematic pdfPage 56)" % n

GROUP = {}
for p in range(32, 40): GROUP[p] = "OPORT0~7 (general purpose output port)"
for p in range(92, 100): GROUP[p] = "IPORT0~7 (general purpose input port)"
for p in range(72, 80): GROUP[p] = "STREAM0~7"
for p in (66, 67, 68, 69): GROUP[p] = "Microprocessor interface"
for p in (45, 46, 47, 48, 49): GROUP[p] = "Serial data output (SDO)"
for p in (82, 83, 84, 85): GROUP[p] = "Serial data input (SDI)"
for p in (8, 9, 11, 19, 20): GROUP[p] = "Clock oscillator / PLL"
for p in (52, 53, 54, 55, 56, 57): GROUP[p] = "Status detect flags"

# pad centres on the package drawing (pdfPage 32): bottom 1-30 L->R, right 31-50 B->T, top 51-80 R->L, left 81-100 T->B
AT = {}
for i, x in enumerate(interp(30, 726, 1737)): AT[1 + i] = [x, 1510]
for i, y in enumerate(interp(20, 1447, 786)): AT[31 + i] = [1811, y]
for i, x in enumerate(interp(30, 1738, 732)): AT[51 + i] = [x, 722]
for i, y in enumerate(interp(20, 785, 1447)): AT[81 + i] = [665, y]

pins = []
for (p, name, io, fn) in T:
    d = {"pin": p, "name": name, "activeLow": name.startswith("/")}
    d["io"] = io
    d["function"] = fn
    if name == "VDD": d["explain"] = EXPL_VDD
    elif name == "VSS": d["explain"] = EXPL_VSS
    elif "TEST" in name: d["explain"] = EXPL_TEST
    else: d["explain"] = EXPLAIN[p]
    if p in CONNECTS: d["connectsTo"] = CONNECTS[p]
    if p in GROUP: d["group"] = GROUP[p]
    if p in DRAWING_NAME: d["nameOnDrawing"] = DRAWING_NAME[p]
    if p in SCHEM_NAME: d["nameOnSchematic"] = SCHEM_NAME[p]
    if p in (64, 65):
        d["note"] = ("The table prints a leading 'I' (" + name + "); the package drawing on pdfPage 32 and the schematic print " + name[1:] +
                     ", which fits the TESTI00-TESTI30 series. The leading 'I' is almost certainly a typesetting slip.")
    if p == 62:
        d["note"] = "Function text is printed as 'Initial clear terminal;' - it ends with a semicolon (text apparently truncated in the manual)."
    d["drawingAt"] = AT[p]
    d["src"] = ROW[p]
    pins.append(d)

IC = {
    "id": "dsp-ic5",
    "ref": "IC5", "board": "DSP",
    "partNumber": "YSS249",
    "title": "AC3PLav",
    "heading": "IC5 : YSS249 (P.C.B. DSP) / AC3PLav",
    "headingSrc": {"pdfPage": 32, "manualPage": 30, "bbox": [265, 405, 540, 100]},
    "pages": [32, 33, 34],
    "manualPages": [30, 31, 32],
    "role": {
        "beginner": ("This is the surround-sound decoder. A DVD or LaserDisc player sends Dolby Digital sound (the manual calls it AC-3) as one "
                     "compressed stream of digital data. This chip unpacks that stream into the separate channels: front left and right, centre, "
                     "the two surround (rear) channels and the low-bass (LFE) channel. With an ordinary two-channel source it can instead do "
                     "Dolby Pro Logic decoding, which works out centre and surround signals from a specially mixed stereo signal, or simply pass "
                     "plain digital audio (PCM) through. Its three digital outputs go on to Yamaha's sound-field processor (the 'CDSP', YSS214) and "
                     "from there to the digital-to-analog converters. If this chip, its crystal or its reset line fails you typically get no sound "
                     "from digital sources, or no Dolby Digital / Pro Logic decoding."),
        "technician": ("Yamaha YSS249 'AC3PLav' Dolby Digital (AC-3) / Pro Logic decoder, 100-pin QFP, single +5 V (VDD x8, VSS x8). Serial input "
                       "SDI0 (84) or SDI1 (85) selected internally (SDISEL), clocked by SDIBCK/SDIWCK (83/82). Three 2-channel PCM outputs: SDO0 (47) L/R, "
                       "SDO1 (46) LS/RS (AC-3) or Lt/Rt (Pro Logic), SDO2 (45) C/LFE (AC-3) or C/S (Pro Logic), clocked by SDOBCK/SDOWCK (48/49) "
                       "or by the input clocks (internal SDOCKSEL). Clocked serial microprocessor port /CS, SO (tri-state), SI, SCK (66-69); reset /IC (62). "
                       "Status outputs AC3DATA, CRC, MUTE, KARAOKE, SURENC, 2/0MODE (52-57) and STREAM0-7 (72-79). Crystal on XI/XO (8/9, 5-40 MHz allowed; "
                       "10 MHz XL2 on the schematic) with internal PLL (CPO 11 -> external filter -> VIN 19, VREF 20) giving the 20 MHz operating clock. "
                       "8-bit general-purpose input and output ports (IPORT 92-99, OPORT 32-39). Internally: input buffer -> bitstream decipher processor "
                       "-> 24-bit DSP with delay RAM -> serial output interface. 35 test pins (TESTxx) are normally left unconnected."),
        "kind": "derived",
        "basis": "Pin table and internal block diagram on pdfPage 32-34; self-diagnosis signal-flow diagrams (pdfPage 14: ANALOG/OPT(COAX)/RF -> AC3PLav YSS249 -> CDSP YSS214 -> D/A AK4324); overall block diagram pdfPage 40; DSP schematic pdfPage 56.",
        "confidence": "high"
    },
    "package": {
        "type": "QFP", "pinCount": 100, "pinsPerSide": [30, 20, 30, 20],
        "pin1": "bottom-left corner: pin 1 is the left-most pin of the bottom side as drawn",
        "numbering": "counter-clockwise",
        "sides": {"bottom": [1, 30], "right": [31, 50], "top": [51, 80], "left": [81, 100]},
        "sideOrder": {"bottom": "left to right", "right": "bottom to top", "top": "right to left", "left": "top to bottom"},
        "drawingBbox": [505, 550, 1490, 1140], "pdfPage": 32,
        "note": "No pin-1 dot or chamfer is drawn; the pin numbers are printed inside the outline. The drawing labels each pin with its name only (no direction arrows)."
    },
    "pinColumns": ["No.", "Name", "I/O", "Function"],
    "pins": pins,
    "ioLegend": [
        {"code": "Ic", "meaning": "CMOS level input terminal", "src": [34, 262, 3092, 560, 48]},
        {"code": "It", "meaning": "TTL level input terminal", "src": [34, 1078, 3092, 520, 48]},
        {"code": "Is", "meaning": "Schmidt trigger input terminal", "src": [34, 262, 3143, 620, 48]},
        {"code": "Ip", "meaning": "Input terminal with pull-up resistor", "src": [34, 1078, 3143, 700, 48]},
        {"code": "O", "meaning": "Digital output terminal", "src": [34, 262, 3192, 500, 48]},
        {"code": "O*", "meaning": "Tri-state digital output terminal", "src": [34, 1078, 3192, 660, 48]},
        {"code": "AI", "meaning": "Analog input terminal", "src": [34, 262, 3243, 480, 48]},
        {"code": "AO", "meaning": "Analog output terminal", "src": [34, 1078, 3243, 520, 48]},
        {"code": "Itp", "meaning": "TTL level input terminal with pull-up resistor", "kind": "derived",
         "basis": "Combination of the printed codes It + Ip (the legend lists the letters separately; the table combines them)", "confidence": "high"},
        {"code": "Its", "meaning": "TTL level Schmitt trigger input terminal", "kind": "derived",
         "basis": "Combination of the printed codes It + Is", "confidence": "high"},
        {"code": "Ics", "meaning": "CMOS level Schmitt trigger input terminal", "kind": "derived",
         "basis": "Combination of the printed codes Ic + Is", "confidence": "high"}
    ],
    "ioLegendNote": {
        "text": "Note) Listed below are symbols in the I/O column and their meanings.",
        "plain": "The letters in the I/O column are codes; the list under the table says what each one means. The table combines them (for example 'Itp' = It + Ip).",
        "src": [34, 262, 3020, 1200, 48]
    },
    "ioLegendExplain": {
        "text": ("Plain meanings: 'TTL level' and 'CMOS level' say how high the voltage must be for the pin to read a 1 (TTL: above about 2 V; CMOS: above "
                 "roughly 70 % of the supply). A 'Schmitt trigger' (the manual spells it 'Schmidt') input has built-in hysteresis so slow or noisy edges "
                 "are read cleanly. A 'pull-up resistor' holds an unconnected input at +5 V. 'Tri-state' means the output can switch itself off (float) "
                 "so that other chips can share the same wire."),
        "kind": "general", "confidence": "high"
    },
    "blockDiagram": {
        "pdfPage": 32, "bbox": [455, 1790, 1740, 1410],
        "blocks": ["MICROPROCESSOR INTERFACE", "CONTROL REGISTER", "SERIAL DATA INPUT INTERFACE", "INPUT BUFFER",
                   "BITSTREAM DECIPHER PROCESSOR", "24BIT DSP", "DELAY RAM", "SERIAL DATA OUTPUT INTERFACE", "CRC", "PLL"],
        "otherLabels": ["CONTROL SIGNALS", "CONTROL SIGNALS", "SDISEL", "SDOCKSEL", "OPERATING CLOCK (20MHz)"],
        "externalSignals": {
            "top": ["IPORT0~7", "/CS", "SCK", "SI", "SO", "OPORT0~7"],
            "left": ["SDIBCK", "SDIWCK", "SDI1", "SDI0", "2/0 MODE", "SURENC", "KARAOKE", "MUTE", "CRC", "AC3 DATA"],
            "right": ["SDOBCK", "SDOWCK", "SDO0", "SDO1", "SDO2"],
            "bottom": ["STREAM0~7", "XI", "XO", "VREF", "VIN", "CPO"]
        },
        "description": ("Control path (top): /CS, SCK and SI enter the MICROPROCESSOR INTERFACE; SO leaves it through a tri-state buffer that is enabled by /CS. "
                        "The microprocessor interface exchanges data with the CONTROL REGISTER. IPORT0~7 feed into the control register and OPORT0~7 come out of it, "
                        "so both ports are read and written by the microprocessor. Broad arrows labelled CONTROL SIGNALS leave the control register to the left and right "
                        "(to all the other blocks). Audio path (middle, left to right): SDI1 and SDI0 go to a selector switch (SDISEL) whose output enters the "
                        "SERIAL DATA INPUT INTERFACE, clocked by SDIBCK and SDIWCK; then INPUT BUFFER -> BITSTREAM DECIPHER PROCESSOR -> 24BIT DSP -> "
                        "SERIAL DATA OUTPUT INTERFACE -> SDO0, SDO1, SDO2. The 24BIT DSP has a two-way connection to the DELAY RAM below it. The output interface is "
                        "clocked through two switches (SDOCKSEL) that choose either the external SDOBCK / SDOWCK pins or the input clocks SDIBCK / SDIWCK. "
                        "Status path (lower left): the serial data input interface also feeds a block labelled CRC, which drives the flag outputs 2/0 MODE, SURENC, "
                        "KARAOKE, MUTE, CRC and AC3 DATA on the left and STREAM0~7 at the bottom. Clock (bottom centre): the PLL block connects to XI (in), XO (out), "
                        "VREF (in), VIN (in) and CPO (out) and produces the OPERATING CLOCK (20MHz)."),
        "connections": [
            {"from": "/CS, SCK, SI", "to": "MICROPROCESSOR INTERFACE"},
            {"from": "MICROPROCESSOR INTERFACE", "to": "SO", "via": "tri-state buffer enabled by /CS"},
            {"from": "MICROPROCESSOR INTERFACE", "to": "CONTROL REGISTER", "bidirectional": True},
            {"from": "IPORT0~7", "to": "CONTROL REGISTER"},
            {"from": "CONTROL REGISTER", "to": "OPORT0~7"},
            {"from": "CONTROL REGISTER", "to": "CONTROL SIGNALS (all blocks; includes SDISEL and SDOCKSEL)"},
            {"from": "SDI1 / SDI0", "to": "SERIAL DATA INPUT INTERFACE", "via": "selector SDISEL"},
            {"from": "SDIBCK, SDIWCK", "to": "SERIAL DATA INPUT INTERFACE"},
            {"from": "SERIAL DATA INPUT INTERFACE", "to": "INPUT BUFFER"},
            {"from": "INPUT BUFFER", "to": "BITSTREAM DECIPHER PROCESSOR"},
            {"from": "BITSTREAM DECIPHER PROCESSOR", "to": "24BIT DSP"},
            {"from": "24BIT DSP", "to": "DELAY RAM", "bidirectional": True},
            {"from": "24BIT DSP", "to": "SERIAL DATA OUTPUT INTERFACE"},
            {"from": "SERIAL DATA OUTPUT INTERFACE", "to": "SDO0, SDO1, SDO2"},
            {"from": "SDOBCK, SDOWCK or SDIBCK, SDIWCK", "to": "SERIAL DATA OUTPUT INTERFACE", "via": "clock selector SDOCKSEL"},
            {"from": "SERIAL DATA INPUT INTERFACE", "to": "CRC"},
            {"from": "CRC", "to": "2/0 MODE, SURENC, KARAOKE, MUTE, CRC, AC3 DATA, STREAM0~7"},
            {"from": "XI, VREF, VIN", "to": "PLL"},
            {"from": "PLL", "to": "XO, CPO"},
            {"from": "PLL", "to": "OPERATING CLOCK (20MHz)"}
        ],
        "plain": ("In everyday terms: one part of the chip listens to the microprocessor and stores its instructions (which mode to decode in, which input to use). "
                  "The main part takes in the stream of data, checks it for errors, decodes it into separate channels in a small signal-processing computer with its own "
                  "memory for delays, and sends the channels out as three pairs. A clock circuit, driven by the crystal, keeps everything in step."),
        "readingKind": "derived", "readingConfidence": "high"
    },
    "schematicCrossRef": {
        "kind": "derived", "confidence": "medium",
        "basis": "Read by T06 from the DSP schematic sheet, pdfPage 56 (IC5 'DOLBY DIGITAL PRO LOGIC DECODER' YSS249-F, body about x 1410-2350, y 3850-4480). The schematic task is the authority for these values.",
        "pdfPage": 56, "bbox": [1280, 3700, 1300, 1060],
        "dcVoltagesPrinted": {"1": "5.0", "8": "2.4", "9": "2.5", "10": "0", "11": "3.5", "19": "3.5", "20": "3.5", "30": "0", "31": "5.0",
                              "32": "0", "33": "5.0", "34": "0", "35": "5.0", "36": "5.0", "37": "5.0", "40": "0", "41": "5.0",
                              "45": "1.8", "46": "1.8", "47": "1.8", "50": "0", "51": "5.0", "54": "0", "60": "0", "62": "5.1",
                              "66": "5.1", "67": "2.1", "68": "3.5", "69": "3.2", "71": "5.0", "80": "0", "81": "5.0",
                              "82": "2.5", "83": "2.5", "84": "1.2", "85": "2.5", "90": "0", "91": "5.0", "100": "0"},
        "uncertainVoltages": {"21": "printed value reads '5.8' (possibly a damaged '5.0'); VDD pin"},
        "facts": [
            "Crystal XL2 10MHz between XI (pin 8) and XO (pin 9) with R42 1K, R43 1M and C36/C37 27P; waveform reference point 3 is drawn at pin 9.",
            "PLL loop filter between CPO (11) and VIN (19): R53 820, C35 0.01, R56 200, C44 0.1/25; VREF (20) through R54 18K.",
            "OPORT0-OPORT5 (pins 32-37) carry the nets ISL0, ISL1, ISL2, RSL0, RSL1, DTSL.",
            "Schematic pin labels that differ from the IC table: pin 54 'AC3MT' (table MUTE), pin 62 '/ICA' (table /IC), pin 66 '/CE' (table /CS), pin 68 'TXD0' (table SI), pin 69 'SCK0' (table SCK).",
            "The schematic part number is printed 'YSS249-F'."
        ]
    },
    "diagnostics": [
        {"what": "Supply: all eight VDD pins should read about +5 V and all eight VSS pins 0 V. Check these first; a single open supply pin is unusual, but a missing +5 V rail on the DSP board kills every digital source.",
         "pins": [1, 21, 31, 41, 51, 71, 81, 91, 10, 30, 40, 50, 60, 80, 90, 100],
         "expect": "VDD about 5 V DC; VSS 0 V", "symptoms": ["no digital sound", "no AC-3"],
         "kind": "derived", "basis": "Pin table pdfPage 33-34 (+5V power supply / Ground terminal)", "confidence": "high"},
        {"what": "Reset: /IC (pin 62) must sit high (about 5 V) while the amplifier is on. If it stays low the decoder is held in reset. The same reset net (/ICA on the schematic) also feeds IC6 pin 3 and IC8 pin 23, so if all three chips look dead suspect the reset line rather than the chips.",
         "pins": [62], "expect": "High (schematic prints 5.1 V)", "symptoms": ["no digital sound", "no AC-3"],
         "kind": "derived", "basis": "Pin table ('Initial clear terminal', Ics input, active low by the '/' prefix); schematic pdfPage 56 net /ICA", "confidence": "medium"},
        {"what": "Clock: look for oscillation on XO (pin 9) and XI (pin 8) with an oscilloscope (use a x10 probe so the crystal is not loaded). The schematic fits a 10 MHz crystal (XL2); the internal PLL (CPO pin 11, VIN pin 19, VREF pin 20) multiplies it to the 20 MHz operating clock. No oscillation means no decoding at all.",
         "pins": [8, 9, 11, 19, 20], "expect": "10 MHz oscillation on pins 8/9 (about 2.4-2.5 V DC average); pins 11, 19 and 20 about 3.5 V DC on the schematic",
         "symptoms": ["no digital sound", "no AC-3"],
         "kind": "derived", "basis": "Pin table (crystal 5.0-40.0 MHz; PLL pins); block diagram 'OPERATING CLOCK (20MHz)'; schematic pdfPage 56", "confidence": "medium"},
        {"what": "Data arriving: SDIBCK (83) and SDIWCK (82) must carry the bit and word clocks from the digital receiver, and SDI0 (84) must show data when a digital source is playing. If the clocks are missing, the fault is upstream (DIR IC8 YM3436 or the selector), not in this chip.",
         "pins": [82, 83, 84, 85], "expect": "Square-wave clocks (about 2.5 V average on a DC meter); data bursts on pin 84",
         "symptoms": ["no digital sound", "no AC-3"],
         "kind": "derived", "basis": "Pin table; overall block diagram pdfPage 40 (signal enters at pin 84); schematic pdfPage 56 voltages", "confidence": "medium"},
        {"what": "Data leaving: SDO0 (47) should show data whenever sound should be present (front L/R). With a Dolby Digital source SDO1 (46) carries the surrounds and SDO2 (45) centre + LFE. SDOBCK (48) and SDOWCK (49) are the output clocks. Data in but nothing out, with supply, reset and clock good, points to the decoder chip or to its control data.",
         "pins": [45, 46, 47, 48, 49], "expect": "Data activity; about 1.8 V average printed on the schematic for pins 45-47",
         "symptoms": ["no digital sound", "no AC-3", "no Pro Logic", "missing centre/surround"],
         "kind": "derived", "basis": "Pin table functions for SDO0-2; schematic pdfPage 56", "confidence": "medium"},
        {"what": "Control link: /CS (66) idles high and pulses low, with clock on SCK (69) and data on SI (68), whenever the microprocessor changes the decoding mode or input. No activity at all when you change input or sound mode means the decoder never receives its instructions (microprocessor or wiring fault). SO (67) carries status back.",
         "pins": [66, 67, 68, 69], "expect": "Bursts of pulses when a mode is changed; /CS high at rest (schematic 5.1 V)",
         "symptoms": ["no AC-3", "no Pro Logic", "decoder mode does not change"],
         "kind": "derived", "basis": "Pin table (microprocessor interface pins); block diagram; schematic net names /CE, TXD0, SCK0, SO", "confidence": "medium"},
        {"what": "Status flags: AC3DATA (52) shows that an AC-3 stream has been recognised, CRC (53) that frames are arriving with errors, MUTE (54) that the chip has muted itself. If AC3DATA never changes with a known-good Dolby Digital source, the bitstream is not reaching the chip intact (source set to PCM, bad cable, DIR or RF demodulator fault). The amplifier's self-diagnosis shows the same decode information: DIAG menu No.3 and No.10.",
         "pins": [52, 53, 54, 55, 56, 57], "expect": "Flags change when a Dolby Digital source starts/stops (polarity not given in the manual)",
         "symptoms": ["no AC-3", "AC-3 drop-outs"],
         "kind": "derived", "basis": "Pin table; DIAG trouble table pdfPage 13 ('Failure of AC-3 decoder (YSS249): Check the decode information by using Menu No.3 and No.10')", "confidence": "medium"},
        {"what": "Port outputs: on the schematic OPORT0-OPORT5 (pins 32-37) are the selector control lines ISL0, ISL1, ISL2, RSL0, RSL1 and DTSL. They should change level when the input or the decoder (Dolby Digital / DTS) changes. If they never move, the chip is not accepting control data.",
         "pins": [32, 33, 34, 35, 36, 37], "expect": "Logic levels (0 V or 5 V) that change with input / decoder selection",
         "symptoms": ["no digital sound", "wrong digital input", "no DTS"],
         "kind": "derived", "basis": "Schematic pdfPage 56 net labels beside pins 32-37 (read by T06)", "confidence": "medium"},
        {"what": "Bypass test: the self-diagnosis can route the signal around this chip. DIAG menu No.2 offers paths that use and do not use AC3PLav; if sound returns when the chip is bypassed, the YSS249 (or its clock/control) is the fault.",
         "pins": [], "symptoms": ["no digital sound", "no Pro Logic"],
         "kind": "derived", "basis": "DIAG trouble table pdfPage 13 ('Malfunction of AC3PLav(YSS249): Check the signal in both paths using/not using AC3PLav in Menu No.2')", "confidence": "high"}
    ],
    "notes": [
        {"text": "Note) Listed below are symbols in the I/O column and their meanings.", "src": [34, 262, 3020, 1200, 48]},
        {"text": "Pins 64 and 65 are printed 'ITESTI24' and 'ITESTI25' in the pin table but 'TESTI24' and 'TESTI25' on the package drawing.",
         "kind": "derived", "basis": "Comparison of table (pdfPage 34) with drawing (pdfPage 32)", "confidence": "high", "src": [34, 274, 1153, 2023, 100]},
        {"text": "The drawing letters pin 57 as '2/0 MODE' and pin 52 as 'AC3 DATA' (with spaces); the table prints '2/0MODE' and 'AC3DATA'.",
         "kind": "derived", "basis": "Comparison of table with drawing", "confidence": "high", "src": [32, 1530, 560, 230, 170]},
        {"text": "The legend spells 'Schmidt trigger' (normally written Schmitt). The codes actually used in the table are Ic, Ics, It, Itp, Its, O, O*, AI, AO and blank (power pins).",
         "kind": "derived", "basis": "Legend under the table on pdfPage 34", "confidence": "high", "src": [34, 262, 3092, 1500, 200]},
        {"text": "The table function for pin 62 (/IC) reads 'Initial clear terminal;' and stops at the semicolon.", "src": [34, 274, 1054, 2023, 49]},
        {"text": "35 of the 100 pins are test pins (TESTCKO, TESTI00-TESTI30 - with 24/25 printed with a leading I -, TESTR1, TESTR2, TESTBRK) and 16 are supply/ground (8 x VDD, 8 x VSS), leaving 49 functional pins.",
         "kind": "derived", "basis": "Count of table rows", "confidence": "high"}
    ]
}

_n_test=sum(1 for q in pins if "TEST" in q["name"]); _n_pw=sum(1 for q in pins if q["name"] in ("VDD","VSS"))
assert (_n_test,_n_pw,len(pins))==(35,16,100),(_n_test,_n_pw)
