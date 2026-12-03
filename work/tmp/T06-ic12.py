# IC12 : M35013-076SP (P.C.B. VIDEO)  Super Impose -- pdfPage 39
import runpy, os
C = runpy.run_path(os.path.join(os.path.dirname(__file__), "T06-common.py"))
interp = C["interp"]

LQ, RQ = "“", "”"
X0, X1 = 219, 2260
# horizontal rules of the table (page px); rows 1+2 and 16+17 share one cell block
YL = [1432, 1589, 1711, 1793, 1915, 1997, 2043, 2201, 2286, 2406, 2451, 2537, 2620, 2703, 2785, 2906, 3027, 3149, 3198]
BLOCKS = [(1, 2), (3,), (4,), (5,), (6,), (7,), (8,), (9,), (10,), (11,), (12,), (13,), (14,), (15,), (16, 17), (18,), (19,), (20,)]
assert len(BLOCKS) == len(YL) - 1
ROW = {}
for i, blk in enumerate(BLOCKS):
    for p in blk:
        ROW[p] = [39, X0, YL[i], X1 - X0, YL[i + 1] - YL[i]]

HYS = "Hysteresis input. A pull-up resistor is built in."
POL = "The polarity can be selected when determining the font ROM."
F_OSC = ["External terminal of oscillation circuit for display.",
         "The standard oscillation frequency is about 7MHz.",
         "The display position in the horizontal direction and width of characters on the TV screen",
         "are determined according to this oscillation frequency."]
F_SYNC = ["External terminal of the oscillation circuit for generation of synchronous signals.",
          "The oscillation frequency is 14.32MHz when the NTSC system is used and 17.73MHz",
          "when the PAL system is used."]

# (pin, symbol, activeLow, terminal name, function lines as printed, derived direction)
T = [
    (1, "OSC1", False, "External terminal for oscillation circuit", F_OSC, "oscillator"),
    (2, "OSC2", False, "External terminal for oscillation circuit", F_OSC, "oscillator"),
    (3, "CS", True, "Chip select input",
     ["Chip select terminal", LQ + "L" + RQ + " is set when the serial data is transferred.", HYS], "I"),
    (4, "SCK", False, "Serial clock input",
     ["When CS terminal is " + LQ + "L" + RQ + ", the SIN serial data is taken in at the SCK rise.", HYS], "I"),
    (5, "SIN", False, "Serial data input",
     ["The data and addresses for the display control register and display data memory are input", "in serial form.", HYS], "I"),
    (6, "AC", True, "Auto clear input",
     ["The IC internal circuit is reset when in " + LQ + "L" + RQ + " state.", HYS], "I"),
    (7, "VDD2", False, "Power supply terminal",
     ["Analog type power supply terminal that should be connected to +5V."], "power"),
    (8, "CVIDEO", False, "Composite video signal output",
     ["Output terminal for composite video signal", "2Vp-p composite video signal is output.",
      "When making a superimposition, the character output and other features are superim-",
      "posed on the composite video signals input through the CVIN terminal."], "O"),
    (9, "LECHA", False, "Character level input",
     ["Input terminal to determine the output level for the characters in the composite video", "signals. The color of characters is white."], "I"),
    (10, "CVIN", False, "Video input",
     ["Input terminal for external composite video signals.",
      "When making a superimposition, the character output and other features are superim-", "posed on these composite video signals."], "I"),
    (11, "VSS", False, "Ground terminal", ["Connection to GND is made by using this terminal."], "ground"),
    (12, "P0", False, "Port 0 output", ["Port terminal output or character background signals (BLNK1*) are output.", POL], "O"),
    (13, "P1", False, "Port 1 output", ["Port terminal output or character background signals (CO1*) are output.", POL], "O"),
    (14, "P2", False, "Port 2 output", ["Port terminal output or character background signals (BLNK2*) are output.", POL], "O"),
    (15, "P3", False, "Port 3 output", ["Port terminal output or character background signals (CO2*) are output.", POL], "O"),
    (16, "OSCOUT", False, "Oscillation circuit for generation of synchronous signals", F_SYNC, "O"),
    (17, "OSCIN", False, "Oscillation circuit for generation of synchronous signals", F_SYNC, "I"),
    (18, "HOR*", False, "Horizontal synchronous signal input", ["Horizontal synchronous signals are input.", "Hysteresis input", POL], "I"),
    (19, "VERT*", False, "Vertical synchronous signal input", ["Vertical synchronous signals are input.", "Hysteresis input", POL], "I"),
    (20, "VDD1", False, "Power supply terminal", ["Digital type power supply terminal that should be connected to +5V."], "power"),
]
assert [t[0] for t in T] == list(range(1, 21))

def join(lines):
    out = ""
    for ln in lines:
        if out.endswith("-") and ln[:1].islower():
            out = out[:-1] + ln            # re-join a word hyphenated at the line end (superim-posed)
        else:
            out = (out + " " + ln).strip()
    return out

EXPLAIN = {
    1: "One side of the small coil-and-capacitor oscillator that times the dots of the on-screen characters (about 7 MHz). The schematic shows coil L1 (15 µH) with C31 and C32 (33 pF). If this oscillator stops there are no characters; if it drifts the text becomes wider or narrower and moves sideways.",
    2: "The other side of the character-dot oscillator (see pin 1). Both pins sit at about 2.3 V DC on the schematic when it is running.",
    3: "Chip-select line from the microprocessor: it goes low while new display text is being sent. At rest it is high (4.8 V on the schematic).",
    4: "Clock line from the microprocessor: each rising edge shifts in one bit of display data while chip-select is low.",
    5: "Data line from the microprocessor: carries what to show and where (character codes and their positions, and the display settings).",
    6: "Reset input, active low. It must be high (4.9 V on the schematic) for the chip to work. A resistor, capacitor and diode on the schematic (R51, C39, D1) hold it low for a moment at switch-on so the chip starts cleanly; if that capacitor leaks the pin stays low and there is no on-screen display.",
    7: "+5 V supply for the analog (video) part of the chip. Missing supply here = no video output from the chip.",
    8: "Video output: the picture that came in on CVIN with the white on-screen characters added (or the chip's own text screen). 2 V peak-to-peak composite video; it goes on to the monitor output circuit. This is the pin to check with an oscilloscope when the on-screen display or the monitor picture is missing.",
    9: "Sets how bright the white characters are. On the schematic it is tied to the +5 V line (4.9 V). If this voltage is missing the characters are dim or invisible even though everything else works.",
    10: "Video input: the composite video from the selected source that the characters are laid on top of.",
    11: "Ground (0 V) connection.",
    12: "Output that can be used either as a general on/off control line or to mark the area behind the characters (a 'blanking' signal, BLNK1). The schematic shows 4.9 V.",
    13: "Output that can be used either as a general control line or as a character signal (CO1). The schematic shows 4.9 V.",
    14: "Output that can be used either as a general control line or as a second blanking signal (BLNK2). The schematic shows 4.9 V.",
    15: "Output that can be used either as a general control line or as a second character signal (CO2). The schematic shows 4.9 V.",
    16: "Output side of the crystal oscillator from which the chip makes the video timing (synchronising) signals: 14.32 MHz in NTSC models, 17.73 MHz in PAL models (four times the colour-carrier frequency of each TV system). The schematic marks this pin as waveform check point 8. Without this clock the chip cannot generate its own picture timing.",
    17: "Input side of the video-timing crystal oscillator (see pin 16). About 2.2 V DC on the schematic when running.",
    18: "Input for an external horizontal synchronising signal (the pulse that marks the start of each picture line). The schematic shows 0 V here, so no external signal is applied in this amplifier.",
    19: "Input for an external vertical synchronising signal (the pulse that marks the start of each picture field). The schematic shows 0 V here, so no external signal is applied in this amplifier.",
    20: "+5 V supply for the digital (logic) part of the chip.",
}
CONNECTS = {
    1: "L1 15µH, C31 33P (schematic pdfPage 60)",
    2: "L1 15µH, C32 33P (schematic pdfPage 60)",
    6: "Power-on reset network R51 15K / C39 4.7/50 / D1 1SS133 (schematic pdfPage 60)",
    9: "+5 V line, together with VDD2 pin 7 (schematic pdfPage 60)",
    16: "Crystal XL1 with C37 / C38 (schematic pdfPage 60)",
    17: "Crystal XL1 with C37 / C38 (schematic pdfPage 60)",
}
IODER = {"I": "I", "O": "O", "power": "power", "ground": "ground", "oscillator": "oscillator"}

AT = {}
for i, y in enumerate(interp(10, 599, 1132)): AT[1 + i] = [396, y]
for i, y in enumerate(interp(10, 1132, 599)): AT[11 + i] = [694, y]

pins = []
for (p, name, low, tname, lines, direction) in T:
    d = {"pin": p, "name": name, "activeLow": low}
    d["terminalName"] = tname
    d["io"] = ""
    d["ioDerived"] = IODER[direction]
    d["function"] = join(lines)
    d["functionLines"] = lines
    d["explain"] = EXPLAIN[p]
    if p in CONNECTS: d["connectsTo"] = CONNECTS[p]
    if p in (1, 2): d["sharedRowWith"] = [1, 2]
    if p in (16, 17): d["sharedRowWith"] = [16, 17]
    if p in (3, 6):
        d["note"] = "Printed with an overbar (active low) in the table, on the package drawing and in the block diagram."
    if p == 4:
        d["note"] = "In the function text 'CS' is printed with an overbar."
    if p in (18, 19):
        d["nameOnDrawing"] = name[:-1]
        d["note"] = "The table prints an asterisk after the name; the package drawing and block diagram omit it. The asterisk goes with the remark that the polarity is chosen when the font ROM is defined (a factory option)."
    if p == 8:
        d["note"] = "On the package drawing the last character is a narrow glyph that looks like a zero ('CVIDE0'); the table and block diagram print CVIDEO."
    if p in (16, 17):
        d["nameOnBlockDiagram"] = {16: "OSC OUT", 17: "OSC IN"}[p]
    if p in (1, 2):
        d["nameOnBlockDiagram"] = {1: "OSC 1", 2: "OSC 2"}[p]
    d["drawingAt"] = AT[p]
    d["src"] = ROW[p]
    pins.append(d)
assert len(pins) == 20

IC = {
    "id": "video-ic12",
    "ref": "IC12", "board": "VIDEO",
    "partNumber": "M35013-076SP",
    "title": "Super Impose",
    "heading": "IC12 : M35013-076SP (P.C.B. VIDEO) / Super Impose",
    "headingSrc": {"pdfPage": 39, "manualPage": 37, "bbox": [218, 398, 840, 105]},
    "pages": [39],
    "manualPages": [37],
    "role": {
        "beginner": ("This chip puts the amplifier's menus and messages on your TV screen (the on-screen display: volume, input name, sound programme, "
                     "set-up menus). The picture from the selected video source passes through it on its way to the monitor output, and the chip paints white "
                     "letters on top of that picture - 'superimposing' them. When there is no picture it can produce a plain screen of text by itself. The "
                     "amplifier's microprocessor tells it which characters to show and where, over three wires; the letter shapes are stored inside the chip. "
                     "It needs two clocks of its own: one that sets the size and position of the letters and one for the TV timing signals. If the chip or one "
                     "of its clocks fails, the on-screen display disappears, shakes or is misplaced; because the picture passes through it, the monitor "
                     "picture can also be affected."),
        "technician": ("Mitsubishi M35013-076SP on-screen display (superimpose) controller, 20-pin DIP, +5 V (VDD1 digital pin 20, VDD2 analog pin 7, VSS pin 11). "
                       "Serial input /CS, SCK, SIN (3/4/5; hysteresis inputs with pull-ups; data latched on SCK rising edge while /CS = L) loads the display control "
                       "register and display data memory; character ROM is mask-programmed. Display dot clock: LC oscillator on OSC1/OSC2 (1/2), about 7 MHz, sets "
                       "horizontal position and character width. Sync generator oscillator on OSCIN/OSCOUT (17/16): 14.32 MHz NTSC, 17.73 MHz PAL. Composite video in "
                       "on CVIN (10), out on CVIDEO (8) at 2 Vp-p with characters superimposed; LECHA (9) sets character level (white). External sync inputs "
                       "HOR*/VERT* (18/19); P0-P3 (12-15) are port outputs or BLNK1/CO1/BLNK2/CO2. /AC (6) = reset, active low."),
        "kind": "derived",
        "basis": "Pin table and block diagram pdfPage 39; VIDEO schematic pdfPage 60 (IC12 lettered SUPERIMPOSE).",
        "confidence": "high"
    },
    "package": {
        "type": "DIP", "pinCount": 20, "pinsPerSide": [10, 10],
        "pin1": "top of the left side, next to the notch drawn in the middle of the top edge",
        "numbering": "counter-clockwise",
        "sides": {"left": [1, 10], "right": [11, 20]},
        "sideOrder": {"left": "top to bottom", "right": "bottom to top"},
        "drawingBbox": [285, 548, 535, 635], "pdfPage": 39,
        "note": "Two-row package (the 'SP' suffix); the drawing is a top view with pin numbers in boxes on each lead."
    },
    "pinColumns": ["Pin No.", "Symbol", "Terminal name", "Function"],
    "pins": pins,
    "ioLegend": [],
    "ioLegendNote": {"text": "The table has no I/O column and no legend. pins[].ioDerived gives the direction taken from the terminal name and function text.",
                     "kind": "derived", "basis": "pdfPage 39", "confidence": "high"},
    "blockDiagram": {
        "pdfPage": 39, "bbox": [945, 535, 1180, 750],
        "pinNumbersOnDiagram": True,
        "blocks": ["INPUT CONTROL", "DATA CONTROL", "ADDRESS CONTROL", "DISPLAY CONTROL REGISTER", "OSC (DISPLAY)", "TIMING GENERATOR",
                   "TIMING SIGNAL SEPARATION", "TUNING SIGNAL SELECTOR", "TUNING SIGNAL OSC", "H COUNTER", "DISPLAY POSITION DETECTOR",
                   "ADDRESS READ CONTROL", "TIMING GENERATOR", "DISPLAY DATA MEMORY", "DISPLAY CHARACTER ROM", "DISPLAY CONTROL",
                   "BLANKING CIRCUIT", "SHIFT REGISTER", "NTSC VIDEO OUTPUT"],
        "blocksNote": "TIMING GENERATOR appears twice: one in the centre (display timing, fed by OSC (DISPLAY)) and one on the right (video timing, fed by TUNING SIGNAL OSC).",
        "externalSignals": {
            "left": ["CS (3)", "SCK (4)", "SIN (5)", "VDD1 (20)", "AC (6)", "VSS (11)", "VDD2 (7)"],
            "top": ["OSC 1 (1)", "OSC 2 (2)", "HOR (18)", "VERT (19)"],
            "right": ["OSC IN (17)", "OSC OUT (16)", "CVIDEO (8)", "LECHA (9)", "CVIN (10)", "P0 (12)", "P1 (13)", "P2 (14)", "P3 (15)"]
        },
        "description": ("Data entry (left): CS (3), SCK (4) and SIN (5) enter INPUT CONTROL. Its output splits to DATA CONTROL and ADDRESS CONTROL. Both of these feed "
                        "the DISPLAY CONTROL REGISTER and, below it, the DISPLAY DATA MEMORY; the DISPLAY CONTROL REGISTER also feeds the DISPLAY DATA MEMORY. "
                        "Display clock (centre): OSC 1 (1) and OSC 2 (2) connect to the block OSC (DISPLAY), which exchanges signals with the centre TIMING GENERATOR "
                        "(one arrow each way) and sends a signal to INPUT CONTROL. The centre TIMING GENERATOR drives ADDRESS CONTROL, INPUT CONTROL, the DISPLAY "
                        "CONTROL REGISTER and the DISPLAY DATA MEMORY, and on its right side feeds the H COUNTER, the DISPLAY POSITION DETECTOR and ADDRESS READ CONTROL. "
                        "Position logic (centre right): H COUNTER -> DISPLAY POSITION DETECTOR -> ADDRESS READ CONTROL, which addresses the DISPLAY DATA MEMORY. A line from the "
                        "DISPLAY CONTROL REGISTER runs to the DISPLAY POSITION DETECTOR, the BLANKING CIRCUIT and DISPLAY CONTROL. "
                        "Character path (bottom): DISPLAY DATA MEMORY -> DISPLAY CHARACTER ROM -> SHIFT REGISTER -> DISPLAY CONTROL; the DISPLAY DATA MEMORY also feeds "
                        "DISPLAY CONTROL directly, and the BLANKING CIRCUIT feeds the SHIFT REGISTER. The DISPLAY POSITION DETECTOR also feeds DISPLAY CONTROL. "
                        "DISPLAY CONTROL drives the NTSC VIDEO OUTPUT block, the right-hand TIMING GENERATOR and the port pins P0 (12), P1 (13), P2 (14), P3 (15). "
                        "Video timing (top right): HOR (18) and VERT (19) enter the TUNING SIGNAL SELECTOR; TIMING SIGNAL SEPARATION also feeds the selector (one of its "
                        "lines joins the HOR line). OSC IN (17) enters and OSC OUT (16) leaves the TUNING SIGNAL OSC, which feeds the right-hand TIMING GENERATOR; that "
                        "generator receives signals from the H COUNTER and the DISPLAY POSITION DETECTOR, sends one back to the TUNING SIGNAL SELECTOR and drives the "
                        "NTSC VIDEO OUTPUT. The TUNING SIGNAL SELECTOR feeds the H COUNTER, OSC (DISPLAY) and the BLANKING CIRCUIT. "
                        "Video (bottom right): NTSC VIDEO OUTPUT receives LECHA (9) and CVIN (10) and outputs CVIDEO (8). "
                        "VDD1 (20), AC (6), VSS (11) and VDD2 (7) are shown at the lower left with no internal connection drawn."),
        "connections": [
            {"from": "CS (3), SCK (4), SIN (5)", "to": "INPUT CONTROL"},
            {"from": "INPUT CONTROL", "to": "DATA CONTROL, ADDRESS CONTROL"},
            {"from": "DATA CONTROL", "to": "DISPLAY CONTROL REGISTER, DISPLAY DATA MEMORY"},
            {"from": "ADDRESS CONTROL", "to": "DISPLAY CONTROL REGISTER, DISPLAY DATA MEMORY"},
            {"from": "DISPLAY CONTROL REGISTER", "to": "DISPLAY DATA MEMORY, DISPLAY POSITION DETECTOR, BLANKING CIRCUIT, DISPLAY CONTROL"},
            {"from": "OSC 1 (1), OSC 2 (2)", "to": "OSC (DISPLAY)"},
            {"from": "OSC (DISPLAY)", "to": "TIMING GENERATOR (centre)", "bidirectional": True},
            {"from": "OSC (DISPLAY)", "to": "INPUT CONTROL"},
            {"from": "TIMING GENERATOR (centre)", "to": "INPUT CONTROL, ADDRESS CONTROL, DISPLAY CONTROL REGISTER, DISPLAY DATA MEMORY, H COUNTER, DISPLAY POSITION DETECTOR, ADDRESS READ CONTROL"},
            {"from": "H COUNTER", "to": "DISPLAY POSITION DETECTOR, TIMING GENERATOR (right)"},
            {"from": "DISPLAY POSITION DETECTOR", "to": "ADDRESS READ CONTROL, TIMING GENERATOR (right), DISPLAY CONTROL"},
            {"from": "ADDRESS READ CONTROL", "to": "DISPLAY DATA MEMORY"},
            {"from": "DISPLAY DATA MEMORY", "to": "DISPLAY CHARACTER ROM, DISPLAY CONTROL"},
            {"from": "DISPLAY CHARACTER ROM", "to": "SHIFT REGISTER"},
            {"from": "BLANKING CIRCUIT", "to": "SHIFT REGISTER"},
            {"from": "SHIFT REGISTER", "to": "DISPLAY CONTROL"},
            {"from": "DISPLAY CONTROL", "to": "NTSC VIDEO OUTPUT, TIMING GENERATOR (right), P0 (12), P1 (13), P2 (14), P3 (15)"},
            {"from": "HOR (18), VERT (19), TIMING SIGNAL SEPARATION", "to": "TUNING SIGNAL SELECTOR"},
            {"from": "TUNING SIGNAL SELECTOR", "to": "H COUNTER, OSC (DISPLAY), BLANKING CIRCUIT"},
            {"from": "OSC IN (17)", "to": "TUNING SIGNAL OSC"},
            {"from": "TUNING SIGNAL OSC", "to": "OSC OUT (16), TIMING GENERATOR (right)"},
            {"from": "TIMING GENERATOR (right)", "to": "TUNING SIGNAL SELECTOR, NTSC VIDEO OUTPUT"},
            {"from": "LECHA (9), CVIN (10)", "to": "NTSC VIDEO OUTPUT"},
            {"from": "NTSC VIDEO OUTPUT", "to": "CVIDEO (8)"}
        ],
        "plain": ("In everyday terms: the microprocessor's messages are stored in a small memory inside the chip as a grid of character codes. Counters follow the TV picture "
                  "line by line; when the scan reaches a spot where a letter belongs, the chip looks up the letter's dot pattern in its built-in character store and "
                  "shifts the dots out one at a time. The output stage mixes those dots, as white, into the passing video signal. One oscillator sets the size of the "
                  "dots; a second, crystal-controlled one supplies the TV timing. 'Tuning signal' in the diagram means the synchronising (sync) signal - the pulses that "
                  "keep a TV picture steady - and 'timing signal separation' is the circuit that picks those pulses out of the incoming video."),
        "readingKind": "derived", "readingConfidence": "medium",
        "readingNote": "Arrow directions were read from 2x enlargements; the diagram has many crossing lines, so individual connections are medium confidence. The translation of 'TUNING SIGNAL' as sync signal is an interpretation."
    },
    "schematicCrossRef": {
        "kind": "derived", "confidence": "medium",
        "basis": "Read by T06 from the VIDEO schematic sheet, pdfPage 60 (IC12 M35013-076SP lettered SUPERIMPOSE, body about x 3180-3480, y 5320-5390). The schematic task is the authority for these values.",
        "pdfPage": 60, "bbox": [2960, 5180, 760, 620],
        "dcVoltagesPrinted": {"1": "2.3", "2": "2.3", "3": "4.8", "4": "0.1", "5": "0.1", "6": "4.9", "7": "4.9", "8": "2.0", "9": "4.9", "10": "1.6",
                              "11": "0", "12": "4.9", "13": "4.9", "14": "4.9", "15": "4.9", "16": "2.1", "17": "2.2", "18": "0", "19": "0", "20": "4.9"},
        "facts": [
            "Display oscillator: L1 15µH between pins 1 and 2 with C31 33P and C32 33P to ground.",
            "Sync oscillator: crystal XL1 between pins 16 and 17 with C37 and C38 (values lettered 's5' / 's6' on the sheet, i.e. given in a separate table); waveform reference point 8 is drawn at pin 16.",
            "Reset: pin 6 (/AC) is fed from a network R51 15K to +5 V, C39 4.7/50 to ground and D1 1SS133 back to +5 V (power-on reset with discharge diode).",
            "Pin 9 (LECHA) is drawn on the same +5 V node as pin 7 (VDD2); pins 18 (HOR) and 19 (VERT) are at 0 V; P0-P3 (pins 12-15) read 4.9 V.",
            "VDD pins are fed through R55 / R56 (1 ohm) with C29, C30 (0.1) and C33, C34 (47/10) decoupling."
        ]
    },
    "diagnostics": [
        {"what": "Supply: both supply pins must have +5 V - VDD1 (pin 20, digital) and VDD2 (pin 7, analog) - and VSS (pin 11) must be 0 V. Each is fed through its own small series resistor on the schematic; an open resistor leaves one half of the chip dead.",
         "pins": [20, 7, 11], "expect": "About 5 V on pins 20 and 7 (schematic prints 4.9 V); 0 V on pin 11",
         "symptoms": ["no on-screen display", "no picture at monitor out"],
         "kind": "derived", "basis": "Pin table pdfPage 39; schematic pdfPage 60", "confidence": "medium"},
        {"what": "Reset: /AC (pin 6) must be high. If it stays low the chip is held in reset and shows nothing. The pin is fed by a power-on reset network (R51, C39, D1 on the schematic); a leaky capacitor there holds it low.",
         "pins": [6], "expect": "High (schematic prints 4.9 V)", "symptoms": ["no on-screen display"],
         "kind": "derived", "basis": "Pin table ('The IC internal circuit is reset when in L state'); schematic pdfPage 60", "confidence": "medium"},
        {"what": "Display clock: OSC1 / OSC2 (pins 1 / 2) should show an oscillation of about 7 MHz (coil L1 and two capacitors). No oscillation = no characters. Wrong frequency = characters too wide, too narrow or shifted sideways, because this clock sets their width and horizontal position.",
         "pins": [1, 2], "expect": "About 7 MHz; about 2.3 V DC average on both pins",
         "symptoms": ["no on-screen display", "on-screen display wrong width or position"],
         "kind": "derived", "basis": "Pin table pdfPage 39 (about 7MHz; position and width depend on it); schematic pdfPage 60", "confidence": "medium"},
        {"what": "Video-timing clock: OSCOUT / OSCIN (pins 16 / 17) should show the crystal frequency - 14.32 MHz in NTSC models, 17.73 MHz in PAL models. The schematic marks pin 16 as a waveform check point. If it is dead the chip cannot generate picture timing: the text screen is missing or will not hold still.",
         "pins": [16, 17], "expect": "14.32 MHz (NTSC) or 17.73 MHz (PAL); about 2.1-2.2 V DC average",
         "symptoms": ["no on-screen display", "on-screen display rolls or tears", "unstable text screen"],
         "kind": "derived", "basis": "Pin table pdfPage 39; schematic pdfPage 60", "confidence": "medium"},
        {"what": "Commands from the microprocessor: /CS (pin 3) rests high and dips low, with clock pulses on SCK (pin 4) and data on SIN (pin 5), every time the display changes - for example when you turn the volume or press a key that brings up a menu. No activity = the microprocessor is not sending (or a broken connection between the boards). Activity but no characters, with supply, reset and both clocks good, points to the chip.",
         "pins": [3, 4, 5], "expect": "Bursts of pulses when the display should change; pin 3 about 4.8 V at rest",
         "symptoms": ["no on-screen display"],
         "kind": "derived", "basis": "Pin table pdfPage 39 (serial data taken in at SCK rise while CS is L)", "confidence": "medium"},
        {"what": "Video through the chip: CVIN (pin 10) should carry the incoming composite video and CVIDEO (pin 8) the same picture at about 2 V peak-to-peak with the characters added. Video on pin 10 but nothing on pin 8 = fault at this chip or its supplies; nothing on pin 10 = fault earlier in the video switching.",
         "pins": [10, 8], "expect": "Composite video; about 1.6 V (pin 10) and 2.0 V (pin 8) DC average on the schematic",
         "symptoms": ["no picture at monitor out", "no on-screen display"],
         "kind": "derived", "basis": "Pin table pdfPage 39 (2Vp-p composite video output; superimposed on CVIN); schematic pdfPage 60", "confidence": "medium"},
        {"what": "Character brightness: LECHA (pin 9) sets the level of the white characters; on the schematic it sits on the +5 V line. If it is low the characters are faint or absent while the picture itself is normal.",
         "pins": [9], "expect": "About 4.9 V", "symptoms": ["on-screen display faint", "no on-screen display"],
         "kind": "derived", "basis": "Pin table pdfPage 39; schematic pdfPage 60", "confidence": "medium"}
    ],
    "notes": [
        {"text": "Pins 1 and 2 share one 'Terminal name' / 'Function' cell in the table, as do pins 16 and 17; the shared text is repeated on both pins here (pins[].sharedRowWith).",
         "kind": "derived", "basis": "Table layout pdfPage 39", "confidence": "high"},
        {"text": "Names marked with an asterisk in the table (HOR*, VERT*, and BLNK1*, CO1*, BLNK2*, CO2* in the function text) are the signals whose polarity 'can be selected when determining the font ROM' - a choice fixed when the chip's character set is ordered, not something adjustable in service.",
         "kind": "derived", "basis": "Function column pdfPage 39", "confidence": "medium"},
        {"text": "The '-076' in the part number identifies the mask-programmed character set (font ROM) made for this product, so a generic M35013 with a different suffix would show different or wrong characters.",
         "kind": "general", "confidence": "medium"},
        {"text": "The output block in the diagram is lettered 'NTSC VIDEO OUTPUT' although the pin table gives oscillator frequencies for both NTSC (14.32MHz) and PAL (17.73MHz).",
         "kind": "derived", "basis": "pdfPage 39", "confidence": "high", "src": [39, 1840, 1040, 170, 110]},
        {"text": "The pin table function for pin 3 begins 'Chip select terminal' with no full stop before the next line; pin 8 likewise ('Output terminal for composite video signal').",
         "src": [39, 219, 1589, 2041, 122]}
    ]
}
