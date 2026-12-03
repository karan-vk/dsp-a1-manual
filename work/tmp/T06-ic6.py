# IC6 : PM4007A  AC-3 RF Demodulator -- pdfPage 35 (drawing + pins 1-29), 36 (pins 30-80), 37 (pins 81-100)
import runpy, os
C = runpy.run_path(os.path.join(os.path.dirname(__file__), "T06-common.py"))
rows_from_lines, interp = C["rows_from_lines"], C["interp"]

P35 = [1757, 1807, 1858, 1908, 1958, 2008, 2058, 2108, 2158, 2208, 2258, 2308, 2358, 2409, 2459, 2510, 2560, 2610,
       2659, 2709, 2759, 2809, 2858, 2908, 2958, 3009, 3059, 3109, 3159, 3209]
P36 = [603, 653, 702, 752, 802, 852, 902, 951, 1001, 1051, 1101, 1151, 1201, 1251, 1301, 1351, 1401, 1451, 1501,
       1551, 1601, 1652, 1701, 1750, 1800, 1850, 1900, 1950, 2000, 2050, 2101, 2151, 2200, 2250, 2299, 2348, 2399,
       2450, 2500, 2551, 2601, 2651, 2701, 2751, 2801, 2851, 2902, 2952, 3002, 3051, 3101, 3152]
P37 = [597, 646, 696, 746, 796, 846, 896, 946, 994, 1045, 1095, 1145, 1195, 1245, 1296, 1346, 1396, 1446, 1496, 1545, 1595]
assert (len(P35), len(P36), len(P37)) == (30, 52, 21)
ROW = {}
for p, b in rows_from_lines(P35, 1, 219, 2242).items(): ROW[p] = [35] + b
for p, b in rows_from_lines(P36, 30, 273, 2306, dy=-2).items(): ROW[p] = [36] + b
for p, b in rows_from_lines(P37, 81, 215, 2240).items(): ROW[p] = [37] + b

LQ, RQ = "“", "”"
def q(s): return LQ + s + RQ

TG = "IC test terminal, normally connected to ground (or unconnected)"      # wording on pdfPage 35
TGND = "IC test terminal, normally connected to GND (or unconnected)"        # wording on pdfPage 36-37
TOUT = "Output terminal for IC test"
TOUT2 = "Output for IC test"                                                 # wording on pdfPage 37
V5 = "+5V power supply"
G0 = "Ground terminal (0V)"
def ADR(n, extra=""): return "External RAM address output. Address %d%s" % (n, extra)
def DB(n): return "External RAM data terminal. Data bus %d" % n

T = [
    (1, "GND", "", "Ground (0V)"),
    (2, "VDD", "", V5),
    (3, "RESET", "I", "System resetting terminal (reset at " + q("L") + ")"),
    (4, "OSCON", "I", "Oscillation control terminal. Oscillation ON at " + q("H") + ", set to " + q("H") + " normally and to " + q("L") + " when in standby state"),
    (5, "DATA", "I", TG),
    (6, "MCK", "I", TG),
    (7, "MLTB", "I", TG),
    (8, "IDST", "O", TOUT),
    (9, "IDCK", "O", TOUT),
    (10, "IDO", "O", TOUT),
    (11, "TM0", "I", TG),
    (12, "ECCK", "O", TOUT),
    (13, "DEN", "O", TOUT),
    (14, "DRY", "O", TOUT),
    (15, "MSYC", "O", TOUT),
    (16, "TM1", "I", TG),
    (17, "A0", "O", ADR(0, " (LSB)")),
    (18, "A1", "O", ADR(1)),
    (19, "A2", "O", ADR(2)),
    (20, "A3", "O", ADR(3)),
    (21, "A4", "O", ADR(4)),
    (22, "A5", "O", ADR(5)),
    (23, "TM2", "I", TG),
    (24, "TM3", "I", TG),
    (25, "XOUT", "O", TOUT),
    (26, "XIN", "I", TG),
    (27, "XEXT", "I", TG),
    (28, "GND", "", G0),
    (29, "VDD", "", V5),
    (30, "A6", "O", ADR(6)),
    (31, "A7", "O", ADR(7)),
    (32, "GND", "", G0),
    (33, "VDD", "", V5),
    (34, "A12", "O", ADR(12)),
    (35, "A14", "O", ADR(14, " (MSB)")),
    (36, "WEB", "O", "External RAM write enable signal, active at " + q("L")),
    (37, "A13", "O", ADR(13)),
    (38, "A8", "O", ADR(8)),
    (39, "A9", "O", ADR(9)),
    (40, "GND", "", G0),
    (41, "A11", "O", ADR(11)),
    (42, "OEB", "O", "External RAM output enable signal, active at " + q("L")),
    (43, "A10", "O", ADR(10)),
    (44, "DB7", "I/O", DB(7)),
    (45, "DB6", "I/O", DB(6)),
    (46, "DB5", "I/O", DB(5)),
    (47, "DB4", "I/O", DB(4)),
    (48, "DB3", "I/O", DB(3)),
    (49, "DB2", "I/O", DB(2)),
    (50, "DB1", "I/O", DB(1)),
    (51, "DB0", "I/O", DB(0)),
    (52, "VDD", "", V5),
    (53, "GND", "", G0),
    (54, "TI1", "I", "IC test terminal, normally connected to VDD"),
    (55, "VIN", "I", "VCXO input"),
    (56, "VOUT", "O", "VCXO output"),
    (57, "TI2", "I", TGND),
    (58, "TI3", "I", TGND),
    (59, "TLDB", "I", TGND),
    (60, "TCK", "I", TGND),
    (61, "TRP", "O", TOUT),
    (62, "TDO", "O", TOUT),
    (63, "PDO", "O", "Output terminal for phase comparator (tri-state)"),
    (64, "TI4", "I", TGND),
    (65, "PDDIS", "I", "Input terminal to control PDO output. Output ON at " + q("L")),
    (66, "MUTO", "O", "Muting output. Muting available at " + q("H") + ". Setting becomes " + q("H") + " when " + q("MUTI=H") + " or AC-3 is asynchronous."),
    (67, "TI5", "I", TGND),
    (68, "VLDY", "O", TOUT),
    (69, "DASYO", "O", TOUT),
    (70, "DAOUT", "O", "Digital out output (serial data stream output)"),
    (71, "DAIN", "I", "Digital external input, through to DAOUT when DASEL is " + q("H") + "."),
    (72, "DASEL", "I", "Digital out select"),
    (73, "TI8", "I", TGND),
    (74, "C2F1", "O", "Terminal used to indicate error condition after C2 correction, whether completely corrected or not."),
    (75, "C2F0", "O", "Terminal used to indicate error condition after C2 correction, number of errors at C2."),
    (76, "C1F1", "O", "Terminal used to indicate error condition after C1 correction, whether any error exists at C1 or not."),
    (77, "C1F0", "O", "Terminal used to indicate error condition after C1 correction, number of errors at C1."),
    (78, "MUTI", "I", "Muting input. Muting available at " + q("H")),
    (79, "VDD", "", V5),
    (80, "GND", "", G0),
    (81, "AVDD", "", "+5V power supply for analog comparator"),
    (82, "CPIN", "I", "Analog comparator input, positive side (Non-reverse side: QPSK input)"),
    (83, "CMIN", "I", "Analog comparator input, negative side (reverse side)"),
    (84, "AGND", "", "Ground terminal for analog comparator (0V)"),
    (85, "TM4", "I", TGND),
    (86, "VDD", "", V5),
    (87, "DIN", "I", TGND),
    (88, "DOUT", "O", "Analog comparator result output"),
    (89, "DOUTB", "O", "Analog comparator result reverse output"),
    (90, "C9M", "O", "9.216MHz output, output divided into 2 at VIN (No.55 pin)"),
    (91, "GND", "", G0),
    (92, "WINGT", "O", TOUT2),
    (93, "SYST0", "O", TOUT2),
    (94, "SYST1", "O", TOUT2),
    (95, "ADST0", "O", TOUT2),
    (96, "ADST1", "O", TOUT2),
    (97, "TM5", "I", TGND),
    (98, "BUNRI", "I", TGND),
    (99, "AGND", "", "Ground terminal (0V) for 46.08MHz oscillator"),
    (100, "AVDD", "", "+5V power supply for 46.08MHz oscillator"),
]
assert [t[0] for t in T] == list(range(1, 101))

# arrow direction on the package drawing (pdfPage 35)
ARROW = {}
for p in (1, 2, 28, 29, 32, 33, 40, 52, 53, 79, 80, 81, 84, 86, 91, 99, 100): ARROW[p] = "none"
for p in list(range(44, 52)): ARROW[p] = "bidirectional"
IN = [3, 4, 5, 6, 7, 11, 16, 23, 24, 26, 27, 54, 55, 57, 58, 59, 60, 64, 65, 67, 71, 72, 73, 78, 82, 83, 85, 87, 97, 98]
for p in IN: ARROW[p] = "in"
for p in range(1, 101):
    ARROW.setdefault(p, "out")
# sanity: arrows must agree with the table I/O column
for (p, name, io, fn) in T:
    exp = {"": "none", "I": "in", "O": "out", "I/O": "bidirectional"}[io]
    assert ARROW[p] == exp, (p, name, io, ARROW[p])

SCHEM_NAME = {13: "DEY", 27: "XNET", 92: "WIMGT", 65: "PDDI5",
              44: "D7", 45: "D6", 46: "D5", 47: "D4", 48: "D3", 49: "D2", 50: "D1", 51: "D0"}

EXPL_VDD = "One of the chip's +5 V logic supply pins. (The schematic prints 4.5 V beside the VDD pins of this chip.)"
EXPL_GND = "Ground (0 V) connection for the chip's logic."
EXPL_TIN = "Factory test input. In the amplifier it is tied to ground (or left open) and does nothing; it should simply read 0 V."
EXPL_TOUT = "Factory test output. It is not used by the amplifier; ignore it when fault-finding."

EXPLAIN = {
    3: "Reset input. Low resets the chip; it must be high for the demodulator to run. On the schematic it sits on the shared reset net /ICA.",
    4: "Switches the chip's oscillator on (high) or off (low, standby). It should be high whenever the amplifier is on; if it is low the chip has no clock and cannot demodulate.",
    25: "Listed as a test output. By its name it belongs to an unused crystal-oscillator pin pair (XIN/XOUT); the amplifier does not use it.",
    26: "Listed as a test input and tied to ground: this oscillator input is not used in the amplifier (the working clock crystal is on VIN/VOUT, pins 55/56).",
    27: "Listed as a test input and tied to ground (external-clock input, not used here).",
    36: "Write-enable line to the external memory chip (IC7): pulses low each time the demodulator stores a byte. Continuous pulsing shows the error-correction memory is being used, i.e. the chip is processing data.",
    42: "Output-enable line to the external memory chip (IC7): pulses low each time the demodulator reads a byte back.",
    54: "Factory test input that is tied to +5 V (not to ground like the others); it should read the supply voltage.",
    55: "Input of the chip's main clock oscillator. The schematic shows an 18.432 MHz crystal (XL4) with a tuning (varicap) diode here: a 'VCXO', a crystal oscillator whose frequency can be nudged slightly so that it follows the speed of the incoming data.",
    56: "Output of the main clock oscillator (pair with pin 55). A scope here should show the 18.432 MHz oscillation; no oscillation means no demodulation at all.",
    63: "Output of the phase comparator: it tells the external tuning circuit whether the chip's clock is running ahead of or behind the incoming data. It is filtered outside the chip (an op-amp on the schematic) and steers the VCXO on pins 55/56. Tri-state means it can switch itself off.",
    65: "Enables the phase-comparator output PDO (pin 63). Low = PDO on; it must be low for the clock to lock to the incoming data.",
    66: "Mute request to the rest of the amplifier. It goes high when the muting input MUTI is high or when the chip has not locked to an AC-3 RF signal. A permanent high here with a LaserDisc playing AC-3 means the demodulator is not locking.",
    70: "The recovered digital audio stream - the result of this chip's work. It goes to the digital input selector and then to the digital receiver (IC8) exactly like a coaxial or optical input.",
    71: "An external digital signal can be fed in here and passed straight through to DAOUT when DASEL is high (bypassing the demodulator). The schematic shows it at 0 V, i.e. unused.",
    72: "Chooses what appears on DAOUT: the demodulated RF signal, or (when high) the signal on DAIN. The schematic shows it at 0 V, so DAOUT always carries the demodulated signal.",
    74: "Error-correction status after the second correction stage (C2): shows whether the data could be completely corrected. Activity here means uncorrectable errors - expect clicks or drop-outs (dirty disc, weak RF signal).",
    75: "Error-correction status after the second stage (C2): indicates how many errors were found at that stage.",
    76: "Error-correction status after the first correction stage (C1): shows whether any error was found. Occasional activity is normal with a real disc.",
    77: "Error-correction status after the first stage (C1): indicates how many errors were found at that stage.",
    78: "Mute command into the chip. High forces muting (MUTO goes high). The schematic prints 4.9 V here, i.e. muted in the condition in which the voltages were measured.",
    81: "+5 V supply for the analog input comparator (the part that first receives the RF signal). The schematic prints 4.5 V.",
    82: "The RF signal input. The AC-3 RF signal from the LaserDisc player (after the amplifier/filter stage in front of this chip) arrives here; the comparator turns the small radio-frequency wave into clean logic pulses. 'QPSK' is the modulation method used to carry the data on the RF carrier.",
    83: "Reference (inverting) input of the RF comparator: a steady DC level that the RF signal on CPIN is compared with (about 2.3 V on the schematic).",
    84: "Ground for the analog input comparator.",
    88: "Output of the RF comparator: the RF signal squared up into logic pulses. With an AC-3 RF signal present it toggles rapidly; a static level means no RF is reaching the chip.",
    89: "Inverted copy of the RF comparator output.",
    90: "A 9.216 MHz clock output: the oscillator frequency on VIN (pin 55) divided by two. A quick way to confirm the oscillator is running.",
    99: "Ground for the chip's 46.08 MHz oscillator section (as the table calls it).",
    100: "+5 V supply for the chip's 46.08 MHz oscillator section (as the table calls it). The schematic prints 4.5 V.",
}
for n, p in zip(range(0, 6), range(17, 23)): EXPLAIN[p] = None
ADDR = {17: 0, 18: 1, 19: 2, 20: 3, 21: 4, 22: 5, 30: 6, 31: 7, 38: 8, 39: 9, 43: 10, 41: 11, 34: 12, 37: 13, 35: 14}
for p, n in ADDR.items():
    EXPLAIN[p] = ("Address line %d to the external memory chip (IC7, a 32 K x 8 static RAM on the schematic). The demodulator uses this memory as a "
                  "scratch pad for re-ordering the data and correcting errors; address lines pulse rapidly while data is being processed." % n)
for p in range(44, 52):
    EXPLAIN[p] = ("Data line %d shared with the external memory chip (IC7): bytes are written to and read back from the memory over these eight lines." % (51 - p))

CONNECTS = {
    3: "Reset net /ICA (schematic pdfPage 56) - shared with IC5 pin 62 and IC8 pin 23",
    4: "Pull-up R78 4.7K (schematic pdfPage 56)",
    55: "VCXO: crystal XL4 18.432MHz and varicap D12 (schematic pdfPage 56)",
    56: "VCXO: crystal XL4 18.432MHz (schematic pdfPage 56)",
    63: "Loop-filter op-amp IC19 (NJM2904M) in the block marked VCXO, which tunes varicap D12 (schematic pdfPage 56)",
    70: "Input selector IC24,25,27 -> DIR IC8 YM3436 (overall block diagram pdfPage 40)",
    82: "LD 'DOLBY DIGITAL RF' jack via RF amplifier Q1,2 / IC17,18,23 (overall block diagram pdfPage 40)",
    36: "RAM IC7 /WE (schematic pdfPage 56)",
    42: "RAM IC7 /OE (schematic pdfPage 56)",
}
for p in ADDR: CONNECTS[p] = "RAM IC7 (UM61256FS-15Q) address A%d (schematic pdfPage 56)" % ADDR[p]
for p in range(44, 52): CONNECTS[p] = "RAM IC7 (UM61256FS-15Q) data D%d (schematic pdfPage 56)" % (51 - p)

GROUP = {}
for p in ADDR: GROUP[p] = "External RAM address (A0-A14)"
for p in range(44, 52): GROUP[p] = "External RAM data bus (DB0-DB7)"
for p in (36, 42): GROUP[p] = "External RAM control"
for p in (74, 75, 76, 77): GROUP[p] = "Error correction flags (C1/C2)"
for p in (81, 82, 83, 84, 88, 89): GROUP[p] = "Analog comparator (RF input)"
for p in (55, 56, 63, 65, 90): GROUP[p] = "VCXO / clock recovery"
for p in (66, 78): GROUP[p] = "Muting"
for p in (70, 71, 72): GROUP[p] = "Digital out"

# pad centres on the package drawing (pdfPage 35)
AT = {}
for i, x in enumerate(interp(30, 779, 1717)): AT[1 + i] = [x, 1405]
for i, y in enumerate(interp(20, 1348, 730)): AT[31 + i] = [1766, y]
for i, x in enumerate(interp(30, 1717, 781)): AT[51 + i] = [x, 680]
for i, y in enumerate(interp(20, 730, 1350)): AT[81 + i] = [727, y]

TEST_IN = {5, 6, 7, 11, 16, 23, 24, 57, 58, 59, 60, 64, 67, 73, 85, 87, 97, 98}
TEST_OUT = {8, 9, 10, 12, 13, 14, 15, 61, 62, 68, 69, 92, 93, 94, 95, 96}

pins = []
for (p, name, io, fn) in T:
    d = {"pin": p, "name": name, "activeLow": name in ("WEB", "OEB", "RESET")}
    d["io"] = io
    d["ioOnDrawing"] = ARROW[p]
    d["function"] = fn
    if p in EXPLAIN and EXPLAIN[p]: d["explain"] = EXPLAIN[p]
    elif name == "VDD": d["explain"] = EXPL_VDD
    elif name == "GND": d["explain"] = EXPL_GND
    elif p in TEST_IN: d["explain"] = EXPL_TIN
    elif p in TEST_OUT: d["explain"] = EXPL_TOUT
    else: raise SystemExit("no explain for %d %s" % (p, name))
    if p in CONNECTS: d["connectsTo"] = CONNECTS[p]
    if p in GROUP: d["group"] = GROUP[p]
    if p in SCHEM_NAME: d["nameOnSchematic"] = SCHEM_NAME[p]
    if name in ("WEB", "OEB"):
        d["note"] = "No overbar is printed; the trailing 'B' and the function text (active at “L”) mark the signal as active low."
    if name == "RESET":
        d["note"] = "No overbar is printed; the function text (reset at “L”) makes it active low."
    if p == 10:
        d["note"] = "Last character is the letter O (IDO) in the table; compare pin 11 TM0, which ends in the digit zero."
    if p == 11:
        d["note"] = "Last character is the digit zero (TM0, series TM0-TM5); on the package drawing the character is indistinguishable from a letter O."
    d["drawingAt"] = AT[p]
    d["src"] = ROW[p]
    pins.append(d)
assert len(pins) == 100
assert len(TEST_IN | TEST_OUT) == 34

IC = {
    "id": "dsp-ic6",
    "ref": "IC6", "board": "DSP",
    "boardPrinted": False,
    "boardNote": {"text": "The heading prints only 'IC6 : PM4007A' - no '(P.C.B. ...)' is given for this IC. It is on the DSP board: the overall block diagram (pdfPage 40) and the DSP schematic sheet (pdfPage 56) show IC6 PM4007A next to its RAM IC7.",
                  "kind": "derived", "basis": "pdfPage 35-37 headings; pdfPage 40; pdfPage 56", "confidence": "high"},
    "partNumber": "PM4007A",
    "title": "AC-3 RF Demodulator",
    "heading": "IC6 : PM4007A / AC-3 RF Demodulator",
    "headingSrc": {"pdfPage": 35, "manualPage": 33, "bbox": [210, 410, 480, 100]},
    "pages": [35, 36, 37],
    "manualPages": [33, 34, 35],
    "role": {
        "beginner": ("LaserDiscs carry Dolby Digital (AC-3) sound in an unusual way. Instead of an ordinary digital output, the player has an 'AC-3 RF' socket "
                     "where the digital data rides on a radio-frequency signal. This chip is the receiver for that signal: it takes what arrives at the amplifier's "
                     "DOLBY DIGITAL RF (LD) jack, recovers the data from the radio-frequency wave, checks it and repairs small errors (using the memory chip IC7 "
                     "beside it as a work area), and delivers an ordinary digital audio stream. That stream then goes through the same route as a coaxial or optical "
                     "input: digital receiver, then the Dolby Digital decoder. The chip is only used for the LD RF input. If it fails, Dolby Digital from a LaserDisc "
                     "does not work, while the coaxial and optical digital inputs are unaffected."),
        "technician": ("PM4007A AC-3 RF demodulator, 100-pin QFP, +5 V logic (VDD pins 2, 29, 33, 52, 79, 86) plus separate analog supplies (AVDD 81 for the input comparator, "
                       "AVDD 100 for the '46.08MHz oscillator'). QPSK RF enters the on-chip comparator at CPIN (82) against CMIN (83); sliced outputs DOUT/DOUTB (88/89). "
                       "Clock recovery: VCXO on VIN/VOUT (55/56) steered through the tri-state phase-comparator output PDO (63; enabled by PDDIS = L) and an external loop "
                       "filter; C9M (90) = 9.216 MHz = VIN / 2, so the VCXO runs at 18.432 MHz (XL4 on the schematic). Two-stage error correction with flags C1F0/C1F1 "
                       "(77/76) and C2F0/C2F1 (75/74), using an external 32 K x 8 SRAM over A0-A14, DB0-DB7, WEB (36), OEB (42). Output DAOUT (70) = serial digital-audio "
                       "stream; DAIN (71) is passed through instead when DASEL (72) = H. Muting: MUTI (78) in, MUTO (66) out (H when MUTI = H or AC-3 not synchronised). "
                       "RESET (3) active low; OSCON (4) H = oscillator running. 38 of the 100 pins are described as IC-test pins."),
        "kind": "derived",
        "basis": "Pin table pdfPage 35-37; overall block diagram pdfPage 40 (LD RF jack -> Q1,2 IC17,18,23 -> DEMODULATOR PM4007 IC6 with XL4 and RAM IC7 -> INPUT SELECTOR -> DIR); DSP schematic pdfPage 56; DIAG signal-flow diagram pdfPage 14 (RF -> DEM PM4007).",
        "confidence": "high"
    },
    "package": {
        "type": "QFP", "pinCount": 100, "pinsPerSide": [30, 20, 30, 20],
        "pin1": "bottom-left corner: pin 1 is the left-most pin of the bottom side; a small circle (index mark) is drawn inside the outline at that corner",
        "numbering": "counter-clockwise",
        "sides": {"bottom": [1, 30], "right": [31, 50], "top": [51, 80], "left": [81, 100]},
        "sideOrder": {"bottom": "left to right", "right": "bottom to top", "top": "right to left", "left": "top to bottom"},
        "drawingBbox": [550, 520, 1360, 1090], "pdfPage": 35,
        "note": "Each signal pin on the drawing has an arrow showing its direction (into the chip, out of it, or double-headed for the data bus); supply and ground pins have none. The arrows agree with the I/O column of the table for all 100 pins (see pins[].ioOnDrawing)."
    },
    "pinColumns": ["No.", "Name", "I/O", "Function"],
    "pins": pins,
    "ioLegend": [
        {"code": "I", "meaning": "Input", "kind": "derived", "basis": "No legend is printed for this table; standard abbreviations", "confidence": "high"},
        {"code": "O", "meaning": "Output", "kind": "derived", "basis": "No legend is printed for this table; standard abbreviations", "confidence": "high"},
        {"code": "I/O", "meaning": "Input and output (bidirectional)", "kind": "derived", "basis": "No legend is printed for this table; standard abbreviations", "confidence": "high"}
    ],
    "blockDiagram": None,
    "blockDiagramNote": {"text": "The manual prints no internal block diagram for IC6 - only the package drawing and the pin table.", "kind": "derived", "basis": "pdfPage 35-37", "confidence": "high"},
    "functionalOutline": {
        "text": ("How the chip works, pieced together from the pin table: (1) the RF signal goes into an analog comparator (CPIN/CMIN) that squares it up (DOUT/DOUTB); "
                 "(2) a clock-recovery loop - phase comparator output PDO, an external filter, and the voltage-controlled crystal oscillator on VIN/VOUT - locks the chip's "
                 "clock to the incoming data; C9M is that clock divided by two (9.216 MHz); (3) the recovered data is de-scrambled and error-corrected in two stages "
                 "called C1 and C2, using the external RAM as a buffer (address A0-A14, data DB0-DB7, WEB, OEB), with four flag pins reporting how the correction went; "
                 "(4) the corrected data is sent out as a serial digital-audio stream on DAOUT; (5) MUTO tells the rest of the amplifier to mute whenever the chip is "
                 "not locked to a valid AC-3 signal."),
        "kind": "derived", "basis": "Function column of the pin table pdfPage 35-37", "confidence": "medium"
    },
    "schematicCrossRef": {
        "kind": "derived", "confidence": "medium",
        "basis": "Read by T06 from the DSP schematic sheet, pdfPage 56 (IC6 'AC-3 RF DEMODULATOR' PM4007A, body about x 2950-3880, y 1050-1680; 'VCXO' block above it; RAM IC7 to its right). The schematic task is the authority for these values.",
        "pdfPage": 56, "bbox": [2560, 380, 1640, 1720],
        "dcVoltagesPrinted": {"1": "0", "2": "4.5", "3": "5.1", "5": "0", "6": "0", "7": "0", "11": "0", "16": "0",
                              "17": "0", "18": "0", "19": "0", "20": "0", "21": "0", "22": "0", "23": "0", "24": "0", "26": "0", "27": "0",
                              "28": "0", "29": "4.5", "30": "1.9",
                              "31": "0", "32": "0", "33": "4.5", "34": "1.2", "35": "0", "36": "4.5", "37": "0", "38": "0", "39": "0", "40": "0", "41": "0", "42": "4.5", "43": "1.2",
                              "44": "4.5", "45": "4.5", "46": "4.5", "47": "4.5", "48": "4.5", "49": "4.5", "50": "4.5", "51": "4.5",
                              "52": "4.5", "53": "0", "54": "4.5", "55": "2.1", "56": "2.4", "57": "0", "58": "0", "59": "0", "60": "0", "64": "0", "67": "0",
                              "70": "2.2", "71": "0", "72": "0", "73": "0", "78": "4.9", "79": "4.5", "80": "0",
                              "81": "4.5", "82": "4.0", "83": "2.3", "84": "0", "85": "0", "86": "4.5", "87": "0", "88": "4.5", "89": "0", "91": "0",
                              "97": "0", "98": "0", "99": "0", "100": "4.5"},
        "uncertainVoltages": {"4": "a '4.5' is printed between pins 3 and 4; taken to belong to OSCON (pin 4)"},
        "facts": [
            "The supply pins of IC6 are annotated 4.5 V on the schematic (the pin table calls them +5V).",
            "VCXO: crystal XL4 18.432MHz on VIN/VOUT (pins 55/56) with varicap diode D12 (KV1851-TL), R88 47, R89 1M, C74 18P, C82 0.01; op-amp IC19 (NJM2904M) with R85 120 / R86 47K / C70 0.1 / C71 47/16 forms the loop filter in the block lettered 'VCXO'. 18.432 MHz / 2 = 9.216 MHz, matching the C9M pin description.",
            "External RAM IC7 is a UM61256FS-15Q (32 K x 8 static RAM, 28 pins) wired to A0-A14, D0-D7, /WE (WEB), /OE (OEB); its /CS is drawn at 0 V.",
            "RESET (pin 3) is on the net lettered /ICA; OSCON (pin 4) has pull-up R78 4.7K.",
            "The printed DC values look like an idle (no RF) condition: MUTI 4.9 V (muted), DOUT 4.5 V / DOUTB 0 V static, data bus static at 4.5 V, DASEL and DAIN 0 V.",
            "Schematic pin labels that differ from the IC table: pin 13 'DEY' (table DEN), pin 27 'XNET' (table XEXT), pin 92 'WIMGT' (table WINGT), pin 65 'PDDI5' (table PDDIS), data pins 'D0-D7' (table DB0-DB7). These look like lettering slips on the schematic."
        ]
    },
    "diagnostics": [
        {"what": "Supply: the logic supply pins VDD and the two analog supply pins AVDD should all be near +5 V (the schematic prints 4.5 V at this chip), and all GND/AGND pins 0 V. AVDD pin 81 feeds the RF input comparator and AVDD pin 100 the oscillator section; if either is missing the chip cannot receive.",
         "pins": [2, 29, 33, 52, 79, 86, 81, 100, 1, 28, 32, 40, 53, 80, 91, 84, 99],
         "expect": "VDD / AVDD about 4.5-5 V; GND / AGND 0 V", "symptoms": ["no AC-3 from LD RF input"],
         "kind": "derived", "basis": "Pin table pdfPage 35-37; schematic pdfPage 56", "confidence": "medium"},
        {"what": "Reset and oscillator enable: RESET (pin 3) must be high (low = reset) and OSCON (pin 4) must be high (low = oscillator stopped / standby). Both low-or-stuck conditions make the chip look completely dead.",
         "pins": [3, 4], "expect": "Both high while the amplifier is on", "symptoms": ["no AC-3 from LD RF input"],
         "kind": "derived", "basis": "Pin table pdfPage 35 (reset at L; oscillation ON at H, set to H normally)", "confidence": "high"},
        {"what": "Clock: check for oscillation on VOUT/VIN (pins 56/55; 18.432 MHz crystal XL4 on the schematic) and for 9.216 MHz on C9M (pin 90), which is the same clock divided by two and is easier to probe. No clock = no demodulation.",
         "pins": [55, 56, 90], "expect": "18.432 MHz at pins 55/56 (about 2.1 / 2.4 V DC average); 9.216 MHz square wave at pin 90",
         "symptoms": ["no AC-3 from LD RF input"],
         "kind": "derived", "basis": "Pin table pdfPage 36-37 (VCXO input/output; C9M = 9.216MHz, VIN divided by 2); schematic pdfPage 56", "confidence": "medium"},
        {"what": "RF arriving: with a LaserDisc that has a Dolby Digital soundtrack playing and the player's AC-3 RF output connected, there must be an RF signal on CPIN (pin 82) riding on a DC level, with CMIN (pin 83) as the steady reference. The comparator outputs DOUT/DOUTB (pins 88/89) should then toggle rapidly. If CPIN is quiet, the fault is before the chip (jack, cable, RF amplifier stage) or the disc/player is not sending AC-3 RF.",
         "pins": [82, 83, 88, 89], "expect": "RF on pin 82; pin 83 about 2.3 V DC; pins 88/89 switching (static 4.5 V / 0 V on the schematic = no RF)",
         "symptoms": ["no AC-3 from LD RF input"],
         "kind": "derived", "basis": "Pin table pdfPage 37 (analog comparator, QPSK input); schematic pdfPage 56 voltages; block diagram pdfPage 40", "confidence": "medium"},
        {"what": "Lock: MUTO (pin 66) goes high when the chip is muted by MUTI (pin 78) or is not synchronised to an AC-3 signal. With LD RF selected and a valid signal, MUTI should go low and MUTO should drop low. MUTO stuck high with good RF and clock means the chip is not locking (check the clock-recovery loop: PDO pin 63, PDDIS pin 65 low, loop filter and varicap around the crystal).",
         "pins": [66, 78, 63, 65], "expect": "MUTO low when locked; high = muted / not synchronised",
         "symptoms": ["no AC-3 from LD RF input", "AC-3 drop-outs from LD"],
         "kind": "derived", "basis": "Pin table pdfPage 36 (MUTO, MUTI, PDO, PDDIS functions)", "confidence": "medium"},
        {"what": "Data out: DAOUT (pin 70) carries the recovered digital audio stream to the input selector and digital receiver. Activity here with no sound moves the search downstream (selector, DIR IC8, decoder IC5).",
         "pins": [70, 71, 72], "expect": "Continuous data stream on pin 70 (about 2.2 V average on the schematic); DASEL (72) low",
         "symptoms": ["no AC-3 from LD RF input"],
         "kind": "derived", "basis": "Pin table pdfPage 36; block diagram pdfPage 40", "confidence": "medium"},
        {"what": "Error-correction memory: while data is being demodulated the address lines, data bus, WEB (pin 36) and OEB (pin 42) to RAM IC7 are busy. A dead or stuck line (compare neighbouring address/data pins) gives corrupted data even though the chip locks. The flags C1F0/C1F1/C2F0/C2F1 (pins 77/76/75/74) show how hard the error correction is working: C2F1 activity means uncorrectable data.",
         "pins": [36, 42, 17, 44, 51, 74, 75, 76, 77], "expect": "Pulsing bus lines when RF is present; error flags mostly quiet with a clean disc",
         "symptoms": ["AC-3 drop-outs from LD", "noise bursts on LD AC-3"],
         "kind": "derived", "basis": "Pin table pdfPage 35-36 (external RAM pins, C1/C2 flags)", "confidence": "medium"},
        {"what": "Self-diagnosis shortcut: the amplifier reports an RF input / demodulator problem itself. In DIAG menu No.10, STATUS (1), bit 7 of the second byte reads 1 when something is wrong with the RF input or the demodulator.",
         "pins": [], "symptoms": ["no AC-3 from LD RF input"],
         "kind": "derived", "basis": "DIAG trouble table pdfPage 13: 'Failure of RF input or DEM (PM4007): An abnormality exists if \"1\" is detected at bit 7 of the second byte in Menu No.10 STATUS (1).'", "confidence": "high"}
    ],
    "notes": [
        {"text": "The headings on pdfPage 35, 36 and 37 read 'IC6 : PM4007A' / 'AC-3 RF Demodulator' with no P.C.B. name.", "src": [35, 210, 410, 480, 100]},
        {"text": "The table wording for unused test inputs changes between pages: 'normally connected to ground (or unconnected)' on manual page 33 and 'normally connected to GND (or unconnected)' on manual pages 34-35; test outputs are 'Output terminal for IC test' (pages 33-34) and 'Output for IC test' (page 35). Pin 54 (TI1) is the only test input 'normally connected to VDD'.",
         "kind": "derived", "basis": "Row-by-row reading of the table", "confidence": "high"},
        {"text": "Pin 1 is described as 'Ground (0V)'; the other ground pins as 'Ground terminal (0V)'.", "src": [35, 219, 1757, 2023, 50]},
        {"text": "The table names a '46.08MHz oscillator' only in the supply pins 99/100 (AGND/AVDD); no pin is described as its crystal connection. XIN/XOUT/XEXT (pins 26/25/27) are listed as IC test pins and the working crystal on the schematic is the 18.432 MHz VCXO on VIN/VOUT. 46.08 MHz is exactly 2.5 x 18.432 MHz, so it is presumably generated inside the chip.",
         "kind": "derived", "basis": "Pin table pdfPage 35-37; schematic pdfPage 56; arithmetic", "confidence": "low"},
        {"text": "Address pins are not in numerical order around the package (A0-A5 on pins 17-22, A6 30, A7 31, A12 34, A14 35, A13 37, A8 38, A9 39, A11 41, A10 43); the order mirrors the pin-out of a standard 28-pin 32 K x 8 static RAM so that the two chips can be wired side by side.",
         "kind": "derived", "basis": "Pin table; schematic pdfPage 56 (IC7 UM61256FS-15Q)", "confidence": "medium"}
    ]
}

_test=[q_ for q_ in pins if "IC test" in q_["function"]]
assert len(_test)==38, len(_test)
