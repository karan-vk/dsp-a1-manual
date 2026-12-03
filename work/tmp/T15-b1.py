# T15 build part 1: helpers, sheet header, summary, tables, notes, symbols
import json, math, os
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
PG = 61
MP = '73'

def src(bbox=None):
    s = {"pdfPage": PG, "manualPage": MP}
    if bbox: s["bbox"] = [int(v) for v in bbox]
    return s

def around(at, r=45):
    return [int(at[0] - r), int(at[1] - r), int(2 * r), int(2 * r)]

_circles = json.load(open(ROOT + '/work/tmp/T15-circles.json'))
def snap(x, y, tol=36):
    best = None; bd = 1e9
    for (cx, cy, r) in _circles:
        d = math.hypot(cx - x, cy - y)
        if d < bd: bd = d; best = (cx, cy)
    if best and bd <= tol: return [int(best[0]), int(best[1])]
    return [int(x), int(y)]

FULL = {
    'A970': ('2SA970', 'PNP'), 'C1815': ('2SC1815', 'NPN'), 'C2705': ('2SC2705', 'NPN'),
    'A1145': ('2SA1145', 'PNP'), 'C1846': ('2SC1846', 'NPN'), 'C4793': ('2SC4793', 'NPN'),
    'A1837': ('2SA1837', 'PNP'), 'C5200': ('2SC5200', 'NPN'), 'A1943': ('2SA1943', 'PNP'),
    'C2240': ('2SC2240', 'NPN'), 'D1915F': ('2SD1915F', 'NPN'), 'A933S': ('2SA933S', 'PNP'),
    'C1740S': ('2SC1740S', 'NPN'), 'DTC143XS': ('DTC143XS', 'NPN (digital transistor with built-in resistors)'),
    'B1375': ('2SB1375', 'PNP'),
}
def full(t):
    k = t.split('(')[0]
    return FULL[k]

sheet = {
    "pdfPage": PG, "manualPage": MP, "manualPagePrinted": "E-73/J-71",
    "title": "SCHEMATIC DIAGRAM (MAIN)",
    "titleBbox": [150, 215, 1180, 75],
    "model": "DSP-A1",
    "size": [8609, 6063],
    "boards": ["MAIN (1)", "MAIN (2)", "MAIN (3)", "MAIN (4)"],
    "boardOutlines": [
        {"board": "MAIN (1)", "labelAt": [6260, 5087], "bbox": [515, 420, 6080, 4720],
         "note": "Dash-dot outline. Holds the FUNCTION connector CB305, line muting, PRE OUT / MAIN IN jacks, the five power amplifiers, the speaker relays and their driver. The lower-left corner of this rectangle is cut out for MAIN (3)."},
        {"board": "MAIN (2)", "labelAt": [7718, 4650], "bbox": [7035, 2955, 770, 1770],
         "note": "Speaker terminal board: TE551/TE552, rear and front output coils, centre speaker mode switch SW303."},
        {"board": "MAIN (3)", "labelAt": [1322, 5097], "bbox": [525, 3185, 885, 1950],
         "note": "Power supply board: both bridge rectifiers and reservoir capacitors, fan drive, -VP regulator, FL filament feed."},
        {"board": "MAIN (4)", "labelAt": [3310, 3520], "bbox": [3265, 2940, 110, 500],
         "note": "Small 13-way link board. It carries the two connectors CB306 and CB312 (type 53290), which plug into CB307 and CB308 (type 52418) on MAIN (1). Reading of which pair sits on which board is derived from the bracket lines on the sheet and the 'FROM: MAIN (4)' notes on the MAIN (1) board drawing (pdfPage 48).", "kind": "derived", "confidence": "medium"}
    ],
    "designatorSeries": "MAIN (1)/(4): 301-577 (Q301-Q391, R301-R564, C301-C577, D301-D340, VR301-VR305, RY301-RY304, L301-L303, W3xx, CB305-CB312); MAIN (2): 5xx parts (TE551/552, C551-C564, R551-R557) plus L304-L307, R520/R527/R545/R546, SW303; MAIN (3): 101-118 (Q101-Q103, D101-D104, C101-C118, R101-R115, F101/F102, CB101-CB109); jacks PJ551-PJ556 and SW301 are on MAIN (1)",
    "gridRefs": {"cols": "A-N", "rows": "1-10",
                 "colEdges": [70, 590, 1182, 1771, 2363, 2953, 3547, 4132, 4723, 5316, 5906, 6489, 7080, 7667, 8257],
                 "rowEdges": [81, 599, 1190, 1777, 2369, 2953, 3545, 4129, 4723, 5315, 5900],
                 "note": "Margin letters/numbers are printed along the top and left edges; edges measured from the tick marks. Cross-references on the sheet use them, e.g. 'P-E73/J71 C-6' = this sheet (page E-73/J-71), column C row 6."},
    "src": src([0, 0, 8609, 6063])
}

summary = {
    "beginner": "This sheet is the 'muscle' of the DSP-A1. It shows five of the amplifier's seven loudspeaker channels (front-left, called MAIN L; front-right, MAIN R; CENTER; REAR L; REAR R). Each channel is a separate power amplifier: a circuit that takes a small music signal of about one volt and makes an exact, much stronger copy that can move a loudspeaker. On the way in, every signal passes a 'muting' switch that silences it while the unit is switching things, and then the PRE OUT / MAIN IN sockets on the back panel. On the way out, each signal passes a relay (an electrically operated switch) that only connects the loudspeakers when the amplifier is healthy. The sheet also shows the main power supply (which turns the transformer's AC into the roughly ±48 V DC the amplifiers run on), the cooling-fan drive, a small supply for the display, and the 'watchdog' circuits that look for too much current or a dangerous steady (DC) voltage on a speaker output. If a watchdog sees trouble it tells the microprocessor, which switches the whole unit off and remembers why. Warning: the supply on this sheet stores a lot of energy (two 27000 µF capacitors charged to almost 100 V in total) - it can hurt you and destroy parts long after the mains plug is pulled.",
    "technician": "P.C.B. MAIN (1)-(4). MAIN (1): CB305 (21-pin, from FUNCTION (1)) brings ten line-level channels (L, R, C, SWL, SWM, SWR, FL, FR, RL, RR) plus +5M, PRD, PRI, SRY, /FMT, MLV and P/N. Twelve 2SD1915F shunt mute transistors (bases idle at -14.2 V from a -15 V zener bias, pulled positive by the PNP pair Q336/Q367 when /FMT goes low); Q348/Q365 form the MAIN L/R -10 dB 'main level' shunt attenuator (MLV). PRE OUT / MAIN IN jacks PJ551-PJ556. Five identical discrete amplifiers on ±47.7 V (±B1): 2SA970 PNP differential pair with 2SC1815 current-mirror load -> 2SC1815 VAS cascoded by 2SC2705 with a 2SA1145 ≈4 mA current source -> 2SC1846 Vbe multiplier (330 Ω trimmer) -> triple emitter follower 2SC2705/2SA1145 -> 2SC4793/2SA1837 -> one pair 2SC5200/2SA1943 with 0.22 Ω emitter resistors; closed-loop gain 1 + 33k/1.2k = 28.5 (29.1 dB). Each channel has a single-transistor V-I (load-line) over-current detector (2SC2240); the five collectors (plus the two front-effect channels via W311) are wire-ORed through 100 kΩ into Q356 (2SA970), which drives the PRI line. Each output also feeds the PRD line through 47-82 kΩ (DC detect, clamped by D321-D323). Speaker relays RY301-RY304 (24 V coils on +B2, switched by Q361 -> Q362/Q363 from SRY). MAIN (2): speaker terminals, rear/front output coils, centre A/B series-parallel switch SW303. MAIN (3): D101 + 2×27000 µF/71 V (±47.7 V), D102 + 2×4700 µF/45 V (±27.2 V, fused by F101/F102) for the front-effect amplifiers, relays, fan and mute bias; fan driver Q101/Q102 (current proportional to the CPU's FAN DAC voltage); -VP series regulator Q103/D104 (-31.7 V) and the 6.9 V AC FL filament feed; PRV1 supply-monitor node. MAIN (4): 13-way link board. No ICs on this sheet. The heat-sink temperature sensor (THM) is not drawn here.",
    "kind": "derived", "basis": "Reading of the whole sheet (pdfPage 61) plus the CPU port table on pdfPage 26 for signal names", "confidence": "high"
}

symbols = [
    {"symbol": "△ with ! (warning triangle)", "meaning": "Component having special (safety) characteristics; must be replaced with a part of the same specification as originally installed (note on the sheet).", "src": src([5100, 5690, 1250, 110])},
    {"symbol": "s1 ... s18 (small 's' with a number beside a part)", "meaning": "The part differs by market; look up the row with that number in the 'CIRCUIT CHANGES BY MARKET' table on this sheet.", "kind": "derived", "basis": "Row numbers in the table match the s-numbers printed beside the parts", "confidence": "high", "src": src([6925, 395, 1335, 1020])},
    {"symbol": "small mark + number (e.g. beside D302, Q340, Q361, RY303; rows 1, 3, 6, 7, 8, 9)", "meaning": "An alternative part type may be used; see the MARK / NUMBER / ALTERNATE USE table on this sheet.", "kind": "derived", "basis": "Table rows list the same designators that carry the marks", "confidence": "high", "src": src([7235, 1975, 885, 420])},
    {"symbol": "Grey shaded band with arrow along a wire", "meaning": "Main signal path highlight (drawn for the L channel from CB305 to the speaker terminal, and for the centre channel).", "kind": "derived", "confidence": "medium", "src": src()},
    {"symbol": "Dashed lines running from the relay coils to the relay contacts", "meaning": "Mechanical link: shows which contact belongs to which relay coil (RY301-RY304).", "kind": "general", "confidence": "high", "src": src([1300, 640, 5250, 820])},
    {"symbol": "Dash-dot line", "meaning": "Outline of one printed circuit board; the boxed name MAIN (1) ... MAIN (4) sits at a corner.", "kind": "general", "confidence": "high", "src": src()},
    {"symbol": "Bold (thick) connector pin", "meaning": "Pin 1 of that connector (W311 shows the figure 1 under its bold right-hand pin, FL).", "kind": "derived", "confidence": "medium", "src": src([3135, 5040, 320, 110])},
    {"symbol": "Numbers beside transistor leads (e.g. 47.7, -46.4, 0.6)", "meaning": "DC voltage in volts at that point with no signal, measured with a 10 MΩ DC voltmeter.", "src": src([5100, 5690, 1250, 110])},
    {"symbol": "Resistor value prefix '5P', '1P' (e.g. 5P0.22, 1P10, 1P33)", "meaning": "Power rating in watts before the 'P', then the value in ohms: 5P0.22 = 0.22 Ω 5 W, 1P10 = 10 Ω 1 W, 1P33 = 33 Ω 1 W. '5P0.22×2' is one 5 W package holding two 0.22 Ω resistors with a shared centre pin.", "kind": "derived", "basis": "Yamaha drawing convention; parts list (pdfPage 68-69) lists these as 0.22Ω+0.22 5W", "confidence": "high", "src": src()},
    {"symbol": "Capacitor values like 10/50, 100P/100, 27000/71", "meaning": "Capacitance / rated voltage: 10/50 = 10 µF 50 V, 100P/100 = 100 pF 100 V, 27000/71 = 27000 µF 71 V.", "kind": "general", "confidence": "high", "src": src()},
    {"symbol": "Wire colour codes beside wire numbers: RE, BL, BE, GY, YE, OR, VI", "meaning": "Colour of the lead: RE red, BL black, BE beige, GY grey, YE yellow, OR orange, VI violet.", "kind": "general", "confidence": "medium", "src": src()},
]

notes = [
    {"text": "* All voltages are measured with a 10MΩ/DC electric volt meter.", "plain": "Every DC voltage printed on this sheet was measured with a digital-type voltmeter whose input resistance is 10 MΩ. A meter with a much lower resistance will read lower at high-resistance points.", "bbox": [5100, 5690, 1130, 40], "src": src([5100, 5690, 1130, 40])},
    {"text": "* Components having special characteristics are marked △ and must be replaced with parts having specifications equal to those originally installed.", "plain": "Parts marked with the warning triangle are safety parts. Replace them only with the exact specified part - a 'similar' part can make the amplifier unsafe (fire or shock).", "bbox": [5100, 5730, 1250, 110], "src": src([5100, 5730, 1250, 110])},
    {"text": "* Schematic diagram is subject to change without notice.", "plain": "Yamaha may have changed the circuit during production; your unit can differ slightly from this drawing.", "bbox": [5100, 5840, 1000, 45], "src": src([5100, 5840, 1000, 45])},
    {"text": "X : NOT USED    O : USED", "plain": "In the market table an X means the part is not fitted for that market, an O means it is fitted.", "bbox": [8010, 285, 260, 100], "src": src([8010, 285, 260, 100])},
    {"text": "IDLING CURRENT ADJ. (MAIN L ch) / (MAIN R ch) / (CENTER) / (REAR L ch) / (REAR R ch)", "plain": "Captions with a leader line pointing at the five bias trimmers VR304, VR303, VR305, VR301 and VR302. These set the small standing ('idling') current of each amplifier's output transistors.", "bbox": [4660, 1470, 520, 45], "src": src([4660, 1470, 520, 45])},
    {"text": "NOTICE (model)  (J) JAPANESE  (U) U.S.A  (C) CANADIAN  (R) GENERAL  (A) AUSTRALIAN  (B) BRITISH  (G) EUROPEAN  (T) CHINA  (L) SINGAPORE", "plain": "Key to the market letters used in the table above it.", "bbox": [7700, 1490, 350, 380], "src": src([7700, 1490, 350, 380])},
]

MK = ["J", "U.C", "R.T", "A", "B.G"]
tables = [
    {"title": "CIRCUIT CHANGES BY MARKET.", "bbox": [6925, 330, 1335, 1085],
     "columns": ["s (row no. printed beside the part)", "Parts"] + MK,
     "rows": [
        ["1", "C551, 552, 555, 557, 558, 561, 562", "X", "X", "X", "0.01/100 [UT65410]", "0.01/100 [UT65410]"],
        ["2", "C553, 554, 556, 559, 560, 563, 564", "0.022 [UA65422]", "0.022 [UA65422]", "0.022 [FG64422]", "0.022 [FG64422]", "0.022 [FG64422]"],
        ["3", "", "", "", "", "", ""],
        ["4", "F101, 102", "4A125V [VU07910]", "4A125V [VU07910]", "T4.0AL250 [KB00079]", "T4.0AL250 [KB00079]", "T4.0AL250 [KB00079]"],
        ["5", "TE551, 552", "VK17660", "VJ79260", "VJ79260", "VJ79260", "VV45250"],
        ["6", "PJ552", "VN93090", "VN93060", "VN93060", "VN93060", "VN93060"],
        ["7", "PJ554", "VN93080", "VN93070", "VN93070", "VN93070", "VN93070"],
        ["8", "PJ551", "VK17880", "VJ71540", "VJ71540", "VJ71540", "VJ71540"],
        ["9", "PJ555, 556", "VK17700", "VJ13360", "VJ13360", "VJ13360", "VJ13360"],
        ["10", "SW301", "X", "X", "VT90390", "X", "X"],
        ["11", "R558, 559", "1P180 [HL21518]", "1P220 [HL21522]", "1P220 [HL21522]", "1P220 [HL21522]", "1P220 [HL21522]"],
        ["12", "C565, 567", "X", "X", "X", "220P/100 [VD33990]", "220P/100 [VD33990]"],
        ["13", "C571, 572", "X", "X", "X", "470P [UA65247]", "470P [UA65247]"],
        ["14", "C573-577", "1000P/100 [UT65310]", "1000P/100 [UT65310]", "1000P/100 [UT65310]", "1200P/100 [UT65312]", "1200P/100 [UT65312]"],
        ["15", "J776", "O", "O", "X", "X", "X"],
        ["16", "", "", "", "", "", ""],
        ["17", "R560-564", "390 [HF45539]", "390 [HF45539]", "390 [HF45539]", "330 [HF45533]", "330 [HF45533]"],
        ["18", "C566, 568, 569", "X", "X", "X", "220P/100 [UT65222]", "220P/100 [UT65222]"],
        ["PCB", "", "VZ80110", "VZ80120", "VZ80130", "VZ80140", "VZ80150"],
        ["PWB", "", "XU336", "XU336", "XU337", "XU337", "XU337"]
     ],
     "explains": "Which parts change with the market the unit was built for. The small 's' number printed beside a part on the schematic points to the row here. Values in square brackets are Yamaha part numbers. Example: the two secondary fuses F101/F102 are 4 A 125 V types for Japan/U.S.A./Canada and T4.0 A L 250 V (slow-blow) types elsewhere; the radio-interference capacitors on the speaker terminals (row 1) and on the amplifier inputs (rows 12, 13, 18) are only fitted for Australia, Britain and Europe; the relay series resistors R558/R559 are 180 Ω 1 W for Japan and 220 Ω 1 W elsewhere.",
     "explainKind": "derived", "confidence": "high",
     "note": "Rows 3 and 16 are printed empty. Row 2 gives the same value (0.022) for all markets but two different part numbers.",
     "src": src([6925, 330, 1335, 1085])},
    {"title": "MARK / NUMBER / ALTERNATE USE", "bbox": [7235, 1975, 885, 420],
     "columns": ["MARK", "NUMBER", "ALTERNATE USE"],
     "rows": [
        ["1", "D301~309, 311, 312, 314~319, 321, 322", "1SS133, HSS104TD"],
        ["3", "", ""],
        ["6", "Q336, 367", "A933S(Q/R), A1115(E/F), A1309A(Q/R/S)"],
        ["7", "Q339, 340, 355, 375, 376", "C2240(GR/BL), C2909(S/T)"],
        ["8", "Q361", "C1740S(R/S), C2603(E/F), C3311A(Q/R/S)"],
        ["9", "RY303", "DH24D2-OT(M), JR2AD-DC24V"]
     ],
     "explains": "Alternative part types the factory may have fitted. A small mark with the row number is printed beside each listed part on the schematic. Row 3's mark is printed beside the bridge rectifier D102 on the sheet, but the row itself is left blank; rows 2, 4 and 5 are blank.",
     "explainKind": "derived", "confidence": "high",
     "src": src([7235, 1975, 885, 420])},
    {"title": "RESISTOR (symbol legend)", "bbox": [6640, 4790, 715, 395],
     "columns": ["REMARKS (symbol)", "PARTS NAME"],
     "rows": [
        ["NO MARK", "CARBON FILM RESISTOR (P=5)"],
        ["square with diagonal", "CARBON FILM RESISTOR (P=10)"],
        ["open triangle", "METAL OXIDE FILM RESISTOR"],
        ["hatched triangle", "METAL FILM RESISTOR"],
        ["square with cross", "METAL PLATE RESISTOR"],
        ["half-filled square", "FIRE PROOF CARBON FILM RESISTOR"],
        ["open square", "CEMENT MOLDED RESISTOR"],
        ["circle with slash", "SEMI VARIABLE RESISTOR"],
        ["filled square", "CHIP RESISTOR"]
     ],
     "explains": "Small symbols printed beside resistors tell you the construction. P=5 / P=10 is the lead pitch in mm. The emitter resistors (open square) are cement types; the half-filled square marks fire-proof carbon film resistors such as R111 and the -B feed resistors R383/R384/R440/R481 (parts list R.CAR.FP, safety parts). Fire-proof is not the same as fusible: the parts list names the fusible resistors separately as R.FUS (for example R382, R439, R441, R482).",
     "explainKind": "derived", "confidence": "medium",
     "src": src([6640, 4790, 715, 395])},
    {"title": "CAPACITOR (symbol legend)", "bbox": [7375, 4790, 780, 395],
     "columns": ["REMARKS (symbol)", "PARTS NAME"],
     "rows": [
        ["NO MARK (polarised symbol)", "ELECTROLYTIC CAPACITOR"],
        ["circle with cross (polarised symbol)", "TANTALUM CAPACITOR"],
        ["NO MARK (plain symbol)", "CERAMIC CAPACITOR"],
        ["circle with filled centre", "CERAMIC TUBULAR CAPACITOR"],
        ["double circle", "POLYESTER FILM CAPACITOR"],
        ["open circle", "POLYSTYRENE FILM CAPACITOR"],
        ["circle with vertical bar", "MICA CAPACITOR"],
        ["circle with P", "POLYPROPYLENE FILM CAPACITOR"],
        ["filled circle", "SEMICONDUCTIVE CERAMIC CAPACITOR"]
     ],
     "explains": "Small symbols printed beside capacitors tell you the type. Example: the 100P/500 compensation capacitors C346/C348 carry the mica mark; the Zobel capacitors (0.047/100) carry the polyester mark.",
     "explainKind": "derived", "confidence": "medium",
     "src": src([7375, 4790, 780, 395])},
    {"title": "NOTICE (model)", "bbox": [7700, 1490, 350, 380],
     "columns": ["Code", "Market"],
     "rows": [["J", "JAPANESE"], ["U", "U.S.A"], ["C", "CANADIAN"], ["R", "GENERAL"], ["A", "AUSTRALIAN"], ["B", "BRITISH"], ["G", "EUROPEAN"], ["T", "CHINA"], ["L", "SINGAPORE"]],
     "explains": "Market letters used on this sheet.",
     "src": src([7700, 1490, 350, 380])}
]
