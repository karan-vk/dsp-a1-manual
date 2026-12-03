#!/usr/bin/env python3
# T12 builder part B: ics, transistors, diodes, trimmers, crystals, jumpers, cpuLines, busLabels, pathLabels.
import json, os
P = 57; MP = "69"
def S(b=None, **kw):
    s = {"pdfPage": P, "manualPage": MP}
    if b: s["bbox"] = b
    s.update(kw); return s
def D(basis, conf="medium"):
    return {"kind": "derived", "basis": basis, "confidence": conf}
B = {}

# ------------------------------------------------------------------ cpuLines (IC1)
TX = lambda n: round(1175 + (20 - n) * 23.26)          # top pins 20..1, left to right
LY = lambda n: round(3545 + (n - 21) * 23.35)          # left pins 21..40, top to bottom
BX = lambda n: round(1175 + (n - 41) * 23.26)          # bottom pins 41..60
RY = lambda n: round(3548 + (80 - n) * 23.33)          # right pins 80..61, top to bottom
def cl(pin, name, port, func, v, at, dirn, goes, **kw):
    d = {"pin": pin, "name": name, "port": port, "function": func, "voltage": v, "at": at, "direction": dirn, "goesTo": goes,
         "src": S([at[0] - 40, at[1] - 40, 80, 80])}
    d.update(kw); return d
L = []
L += [
 cl(1, "/RES", "RES", "Reset", "0", [TX(1), 3500], "in",
    "Collector of reset transistor Q3 (through the x=1734 riser), pulled up by R22 100 kΩ; also CB10 /RES",
    note="The sheet prints '0' beside this pin although the collector of Q3 on the same net is printed 4.8 V and the pin must be high for the CPU to run. Treat 4.8 V as the normal running level.", uncertain=True),
 cl(2, "XTAL", "XTAL", "Oscillator : 8MHz", "2.0", [TX(2), 3500], "osc", "R36 330 Ω -> ceramic resonator XL1. Waveform Point ⑥ is taken here."),
 cl(3, "EXTAL", "EXTAL", "Oscillator : 8MHz", "2.2", [TX(3), 3500], "osc", "Ceramic resonator XL1"),
 cl(4, "MD1", "MD1", "CPU mode - Normal : 5V", "4.6", [TX(4), 3500], "in", "+5BU through D6 and R35 12 kΩ (C25 1 µF, C24 0.1 µF); also CB10 MD1"),
 cl(5, "MD0", "MD0", "CPU mode - Normal : 5V", "4.8", [TX(5), 3500], "in", "Tied to +5BU"),
 cl(6, "/NMI", "NMI", "NMI Interrupt - Not used (5V)", "4.8", [TX(6), 3500], "in", "Tied to +5BU"),
 cl(7, "FVPP", "STBY/FVpp", "Standby - Not used (5V)", "4.6", [TX(7), 3500], "in", "+5BU through D7 and R25 12 kΩ (C17 1 µF, C16 0.1 µF); also CB10 FVPP"),
 cl(8, "VCC", "Vcc", "+5BU Power supply", "4.8", [TX(8), 3500], "supply", "+5BU (IC2 output through D9, held up by memory capacitor C21)"),
 cl(9, "CLK", "P52/SCK0", "COM: CLOCK", "5.1", [TX(9), 3500], "out", "R30 470 Ω -> CB6 CLK -> sub CPU on the DSP board"),
 cl(10, "STM", "P51/RxD0", "COM: RXD", "0", [TX(10), 3500], "in", "R26 470 Ω <- CB6 STM (data from the sub CPU to the main CPU)"),
 cl(11, "MTS", "P50/TxD0", "COM: TXD", "0", [TX(11), 3500], "out", "R29 470 Ω -> CB6 MTS (data from the main CPU to the sub CPU)"),
 cl(12, "VSS", "Vss", "Ground", "0", [TX(12), 3500], "supply", "Ground"),
 cl(13, "/MRQ", "P97/SDA", "COM: O-STROBE", "4.8", [TX(13), 3500], "out", "R28 470 Ω -> CB6 /MRQ (strobe from main to sub CPU)"),
 cl(14, "(no name)", "P96/φ", "Not used (0V)", "0", [TX(14), 3500], "unused", "Tied to ground"),
 cl(15, "/SBR", "P95", "Sub CPU reset", "4.8", [TX(15), 3500], "out", "R27 470 Ω -> CB6 /SBR"),
 cl(16, "/FLR", "P94", "FL driver reset", "4.8", [TX(16), 3500], "out", "CB4 /FLR -> display driver on the DSP board"),
 cl(17, "PSW", "P93", "Power SW detect", "0", [TX(17), 3500], "in", "CB4 PSW; R6 100 kΩ pull-down"),
 cl(18, "PDT", "P92/IRQ0", "Power detect", "4.7", [TX(18), 3500], "in",
    "Tap of divider R16 2.7 kΩ / R17 4.7 kΩ in the POWER DOWN DETECT block (Q1, D1, D2)",
    note="Route followed along the x=827 riser and the y=4358 run; the 7.5 V x 4.7/7.4 = 4.76 V divider value agrees with the printed 4.7 V.", **D("wire trace + voltage arithmetic", "medium")),
 cl(19, "REM", "P91/IRQ1", "Remocon in", "4.9", [TX(19), 3500], "in", "R19 470 Ω <- CB4 REM (remote-control receiver)"),
 cl(20, "/SRQ", "P90/IRQ2/ADTRG", "Strobe from Sub CPU", "5.1", [TX(20), 3500], "in", "CB6 /SRQ"),
 cl(21, "IPA", "P60/FTCI/KEYIN0", "I-SEL. encoder in A", "4.9", [1115, LY(21)], "in", "CB3 IPA; R12 47 kΩ pull-up to +5M, C5 1000 pF"),
 cl(22, "IPB", "P61/FTOA/KEYIN1", "I-SEL. encoder in B", "4.9", [1115, LY(22)], "in", "CB3 IPB; R9 47 kΩ pull-up to +5M, C8 1000 pF"),
 cl(23, "(no name)", "P62/FTIA/KEYIN2", "Not used (0V)", "0", [1115, LY(23)], "unused", "Ground"),
 cl(24, "VUP", "P63/FTIB/KEYIN3", "VUP(volume)  Stop : HI, Up : LO, Down : HI", "4.4", [1115, LY(24)], "out", "CB3 VUP -> volume motor driver on the TONE CON board"),
 cl(25, "VDN", "P64/FTIC/KEYIN4", "VDN(volume)  Stop : HI, Up : HI, Down : LO", "4.4", [1115, LY(25)], "out", "CB3 VDN -> volume motor driver on the TONE CON board"),
 cl(26, "VIND", "P65/FTID/KEYIN5", "Volume LED", "4.8", [1115, LY(26)], "out", "Base of Q2 (emitter follower) -> R24 150 Ω -> indicator LED inside VR101"),
 cl(27, "(no name)", "P66/FTOB/KEYIN6/IRQ6", "Not used (0V)", "0", [1115, LY(27)], "unused", "Ground"),
 cl(28, "(no name)", "P67/IRQ7/KEYIN7", "Not used (0V)", "0", [1115, LY(28)], "unused", "Ground"),
 cl(29, "AVCC", "AVcc", "+5M Power supply for AD", "4.9", [1115, LY(29)], "supply", "+5M rail (also the pull-up rail for R8-R12, R21)"),
 cl(30, "PRV", "P70/AN0", "Power supply error detect", "0.5", [1115, LY(30)], "in (A-D)",
    "CB4 PRV1 (MAIN (3) via DSP (3) W901 position 4 and CB901) joined to CB3 PRV2 (TONE CON (4)); C6 0.1 µF to ground and zener D3 UDZ4.7B as an over-voltage clamp",
    protection=True),
 cl(31, "PRD", "P71/AN1", "Power amplifier output DC detect", "0.4", [1115, LY(31)], "in (A-D)",
    "CB1 pin PRD (from the MAIN board), R10 100 kΩ pull-up to +5M", protection=True),
 cl(32, "KEY", "P72/AN2", "Key scan", "4.9", [1115, LY(32)], "in (A-D)", "CB4 KEY (resistor-ladder key matrix on the front panel); R11 10 kΩ pull-up to +5M, C4 0.1 µF"),
 cl(33, "REC", "P73/AN3", "Rec out selector posision detect", "2.5", [1115, LY(33)], "in (A-D)", "CB8 REC (REC OUT selector switch on the TONE CON board); R8 10 kΩ pull-up to +5M, C7 0.1 µF"),
 cl(34, "THM", "P74/AN4", "Radiator temperature detect", "1.3", [1115, LY(34)], "in (A-D)",
    "CB13 TH4 through R1 470 Ω. C11 0.1 µF shunts the connector side and C3 0.1 µF shunts the CPU side to ground. R14 100 Ω feeds the D4 clamp with R2 100 kΩ across D4. CB13 TH1 is tied to CB3 +5V.", protection=True, uncertain=True, note="The scan reads about 1.3 V. The tenths digit may also read as 5. Use the DIAG range."),
 cl(35, "(no name)", "P75/AN5", "Not used (0V)", "0", [1115, LY(35)], "unused", "Ground"),
 cl(36, "(no name)", "P76/AN6/DA0", "Not used (0V)", "0", [1115, LY(36)], "unused", "Ground"),
 cl(37, "FAN", "P77/AN7/DA1", "DAC output for Fan drive", "0", [1115, LY(37)], "out (D-A)", "R13 4.7 kΩ -> C1 0.1 µF + C2 -> CB4 FAN -> fan drive circuit"),
 cl(38, "AVSS", "AVss", "Ground for AD", "0", [1115, LY(38)], "supply", "Ground; C12 0.1 µF to AVCC"),
 cl(39, "/HMT", "P40/TMCI0", "Head phones mute", "0", [1115, LY(39)], "out", "R37 10 kΩ -> Q5/Q4 PNP Darlington (H.P. MUTE CONTROL) -> bus HMT -> CB8 HMT"),
 cl(40, "/HPI", "P41/TMO0", "Head phones detect", "4.9", [1115, LY(40)], "in", "CB8 /HPI (headphone-jack switch on the TONE CON board); R21 100 kΩ pull-up to +5M, C9 0.1 µF"),
]
for n in range(41, 47): L.append(cl(n, "(no name)", {41: "P42/TMRI0", 42: "P43/TMCI1", 43: "P44/TMO1", 44: "P45/TMRI1", 45: "P46/PW0", 46: "P47/PW1"}[n], "Not used (0V)", "0", [BX(n), 4035], "unused", "Ground bus under the IC"))
L.append(cl(47, "VCC", "Vcc", "+5BU Power supply", "4.8", [BX(47), 4035], "supply", "+5BU; C19 0.1 µF to pin 56"))
for n in range(48, 56): L.append(cl(n, "(no name)", "P2%d" % (55 - n), "Not used (0V)", "0", [BX(n), 4035], "unused", "Ground bus under the IC"))
L.append(cl(56, "VSS", "Vss", "Ground", "0", [BX(56), 4035], "supply", "Ground"))
for n in range(57, 61): L.append(cl(n, "(no name)", "P1%d" % (74 - n), "Not used (0V)", "0", [BX(n), 4035], "unused", "Ground bus under the IC"))
L += [
 cl(61, "(no name)", "P13", "Not used (0V)", "0", [1690, RY(61)], "unused", "Ground"),
 cl(62, "EX/AT", "P12", "SPI : FIXED/AUTO (H/L)", "0", [1690, RY(62)], "in", "Tied to ground on this board (reads L = AUTO)"),
 cl(63, "INP/N", "P11", "SPI : PAL/NTSC (H/L)", "0", [1690, RY(63)], "in", "Market jumper: J3 (J/U/C/R/T) to ground, or J4 (A/B/G) to the +5 V line"),
 cl(64, "RP/N", "P10", "R model PAL/NTSC SW detect", "0", [1690, RY(64)], "in", "Bus P/N -> CB1 P/N; R50 100 kΩ pull-up to +5M"),
 cl(65, "PRI", "P30", "Power amplifier excess current detect", "0", [1690, RY(65)], "in",
    "Bus PRI -> CB1 pin PRI (from the MAIN board); R49 100 kΩ pull-down and zener D11 UDZ4.7B clamp", protection=True),
 cl(66, "/FMT", "P31", "Full mute", "4.8", [1690, RY(66)], "out", "Bus /FMT -> CB1 /FMT (direct); R45 100 kΩ pull-down"),
 cl(67, "/MLV", "P32", "Main level : 0dB/-10dB(H/L)", "4.8", [1690, RY(67)], "out", "R46 10 kΩ -> Q7/Q6 PNP Darlington level shifter -> bus MLV -> CB1 MLV"),
 cl(68, "SRY", "P33", "Speaker relay", "4.8", [1690, RY(68)], "out", "Bus SRY -> CB1 SRY -> speaker relay drivers on the MAIN board"),
 cl(69, "PRY", "P34", "Power relay", "0", [1690, RY(69)], "out", "CB9 PRY -> power relay driver in the power supply",
    note="Printed 0 V although the set must be on for the other voltages to exist; either the line is active-low at the driver or the value was taken in standby. Check against the power-supply sheet.", uncertain=True),
 cl(70, "CET", "P35", "CE: TC9273N/TC9162AN", "0", [1690, RY(70)], "out", "R43 470 Ω -> CB5 CET -> TC9273N / TC9162AN input-selector ICs on DSP (5)"),
 cl(71, "CEL1", "P36", "CE: LC7824/LC75710NE/LC7535", "0", [1690, RY(71)], "out", "R44 470 Ω -> IC6 and IC7 CE pin 14, CB4 CEL1 for upper display IC902, CB2 CEL1 for VIDEO LC7824"),
 cl(72, "CEL2", "P37", "CE: LC75710NE/LC78213....", "0", [1690, RY(72)], "out", "R41 470 Ω -> CE pin 13 of IC3–IC5, CE pin 14 of IC8/IC9, and CB4 CEL2 for lower display IC901"),
 cl(73, "VSS", "Vss", "Ground", "0", [1690, RY(73)], "supply", "Ground; C27 0.1 µF"),
 cl(74, "SCK", "P80", "External clock", "0", [1690, RY(74)], "out", "R42 470 Ω -> SCK: CL pin 15 of IC3–IC5, CLK pin 12 of IC6–IC9, CB2, CB4 and CB5"),
 cl(75, "SDT", "P81", "External data", "0", [1690, RY(75)], "out", "R39 470 Ω -> SDT: DI pin 14 of IC3–IC5, DI pin 13 of IC6–IC9, CB2, CB4 and CB5"),
 cl(76, "CES", "P82", "CE: M35013", "4.8", [1690, RY(76)], "out", "R40 470 Ω -> CB2 CES -> M35013 on-screen-display IC on VIDEO (1)"),
 cl(77, "E/I", "P83", "Video Sync : External/Internal(H/L)", "0", [1690, RY(77)], "out", "CB2 E/I"),
 cl(78, "TXD", "P84/IRQ3/TxD1", "Programboot - Data transfer", "4.9", [1690, RY(78)], "out", "CB10 TXD; R34 12 kΩ pull-up"),
 cl(79, "RXD", "P85/IRQ4/RxD1", "Programboot - Data receive", "4.8", [1690, RY(79)], "in", "CB10 RXD; R33 12 kΩ pull-up"),
 cl(80, "VSY", "P86/SCK1/IRQ5/SCL", "V-sync detect", "0", [1690, RY(80)], "in", "CB2 VSY"),
]
B["cpuLines"] = L
B["cpuLinesNote"] = {
    "text": "name / voltage / at are read from this sheet; port / function are copied from the IC DATA table for IC1 on pdfPages "
            "25-26; goesTo is my wire tracing on this sheet. Lines flagged protection:true are the ones that make the "
            "amplifier shut down. For pins 9-11, 13 and 15 the pairing of each 470 Ω resistor (R26-R30) with its line is read "
            "from the resistor positions above the pins and is of medium confidence.",
    "kind": "derived", "basis": "sheet + IC DATA table (pdfPages 25-26)", "confidence": "medium", "src": S([1090, 3320, 620, 720])}

B["busLabels"] = [{"name": n, "y": y, "at": [x, y - 12], "meaning": m, "src": S([3470, y - 28, 130, 30])} for n, y, x, m in [
    ("G", 4687, 3490, "Logic ground to CB8 pin G"),
    ("HMT", 4710, 3505, "Headphone mute drive, Q4/Q5 -> CB8 HMT"),
    ("REC", 4733, 3505, "REC OUT selector position, CB8 REC -> IC1 pin 33"),
    ("/HPI", 4757, 3510, "Headphone detect, CB8 /HPI -> IC1 pin 40"),
    ("MLV", 4780, 3575, "Main level 0 dB/-10 dB, Q7/Q6 -> CB1 MLV"),
    ("PRI", 4803, 3575, "Power-amp excess current detect, CB1 PRI -> IC1 pin 65"),
    ("/FMT", 4825, 3580, "Full mute, IC1 pin 66 -> CB1 /FMT"),
    ("SRY", 4849, 3575, "Speaker relay, IC1 pin 68 -> CB1 SRY"),
    ("P/N", 4872, 3575, "PAL/NTSC switch sense, CB1 P/N -> IC1 pin 64"),
    ("PRD", 4895, 3575, "Power-amp output DC detect, CB1 PRD -> IC1 pin 31"),
    ("+5M", 4918, 3575, "+5M supply rail to CB1")]]

B["pathLabels"] = [
    {"text": "MAIN (L ch)", "bbox": [2450, 930, 265, 45], "follows": "Main left from CB7 DAL into the EXT/DSP/BYPASS switch"},
    {"text": "CENTER", "bbox": [2485, 625, 195, 40], "follows": "Centre from CB7 pin C"},
    {"text": "FRONT (L ch)", "bbox": [2885, 2840, 300, 40], "follows": "Front effect left from CB7 FL to the FL section of VR101"},
    {"text": "REAR (L ch)", "bbox": [2890, 3510, 305, 40], "follows": "Rear left from CB7 RL to IC3 pin 22"},
    {"text": "MAIN (L ch)", "bbox": [5430, 740, 290, 50], "follows": "Main left through the tone-control send/return (CB11/CB12/CB8)"},
    {"text": "CENTER", "bbox": [4960, 1720, 150, 40], "follows": "Centre after the centre level control"},
    {"text": "CENTER", "bbox": [6410, 2000, 190, 40], "follows": "Centre output towards CB1"},
    {"text": "MAIN (L ch)", "bbox": [7360, 2040, 260, 50], "follows": "Main left output into CB1 pin L"},
    {"text": "FRONT (L ch)", "bbox": [6570, 3370, 190, 40], "follows": "Front effect left output towards CB1"},
    {"text": "REAR (L ch)", "bbox": [6570, 3660, 260, 40], "follows": "Rear left output towards CB1"}]
for p in B["pathLabels"]: p["src"] = S(p["bbox"])

# ------------------------------------------------------------------ ICs
def half(pinp, pinn, pino, at, role, **kw):
    d = {"pins": {"in+": pinp, "in-": pinn, "out": pino}, "at": at, "role": role}; d.update(kw); return d
OPA = "8-pin dual op-amp (pinout drawn at right edge of sheet: 1 OUT1, 2 -IN1, 3 +IN1, 4 -Vcc, 5 +IN2, 6 -IN2, 7 OUT2, 8 +Vcc)"
QUAD = "14-pin quad op-amp (pinout drawn at right edge: 1 OUT A, 2 -IN A, 3 +IN A, 4 V+, 5 +IN B, 6 -IN B, 7 OUT B, 8 OUT C, 9 -IN C, 10 +IN C, 11 V-, 12 +IN D, 13 -IN D, 14 OUT D)"
ics = []
ics.append({"ref": "IC1", "type": "HD64F3337YF16", "function": "Main CPU: 8-bit flash microcomputer (key/remote/encoder input, relay and mute control, protection supervision, serial control of every switch and volume IC, link to the sub CPU)",
    "package": "80-pin flat package, pins on four sides", "bbox": [1150, 3525, 490, 485], "region": "main-cpu",
    "pinsRef": "see cpuLines[] for every pin (name, printed voltage, source/destination)",
    "partsList": "XU391B00 'CPU'", "src": S([1090, 3320, 620, 720])})
ics.append({"ref": "IC2", "type": "AN78N05", "function": "+5 V three-terminal regulator for the microcomputer supplies (+5BU, +5M)", "package": "3-pin",
    "bbox": [1110, 4375, 100, 70], "region": "standby-5v-regulator-and-backup",
    "pins": [{"pin": "IN", "label": "IN", "voltage": "11.3", "net": "+MB from CB9"}, {"pin": "OUT", "label": "OUT", "voltage": "5.5", "net": "D9 -> +5BU, D10 -> +5M"},
             {"pin": "COM", "label": "COM", "voltage": "0.6", "net": "Raised one diode drop above ground by D8 (bias through R23 2.7 kΩ from OUT)"}],
    "src": S([1085, 4370, 350, 330])})
SW = [("VDD", 19, "14.1"), ("/RES", 18, "14.1"), ("S", 17, None), ("VSS", 16, "0"), ("CL", 15, "0.1"), ("DI", 14, "0.1"), ("CE", 13, "0"), ("VEE", 12, "-14.0")]
def swpins(s_v):
    return [{"pin": n, "label": l, "voltage": (s_v if l == "S" else v)} for l, n, v in SW]
ics.append({"ref": "IC3", "type": "LC78211", "function": "Analog Function Switch (serially controlled): source selection EXT / DSP / BYPASS for main L/R and EXT / DSP for centre, LFE, rear L/R",
    "package": "30-pin", "bbox": [5401, 4274, 165, 64], "region": "switch-ic-control-pins", "printedCaption": "EXT/DSP/BYPASS", "chipEnable": "CEL2", "addressSelect": "S:Lo",
    "pins": swpins("0"),
    "sections": [
        {"pins": "27, 28, 29, 30 -> 26 (RCOM1)", "at": [3125, 1435], "use": "Main L: 27 = EXT (XL via C112), 28 = DSP (DAL), 29 = BYPASS (analog L via C118), 30 = not used; common 26 -> IC11 pin 3"},
        {"pins": "1, 2, 3, 4 -> 5 (LCOM1)", "at": [3125, 1700], "use": "Main R: 1 = not used, 2 = BYPASS (analog R via C119), 3 = DSP (DAR), 4 = EXT (XR via C113); common 5 -> IC11 pin 5"},
        {"pins": "24, 25 -> 23 (RCOM2)", "at": [3127, 2040], "use": "Centre: 24 = EXT (XC via C114), 25 = DSP (C); common 23 -> IC12 pin 3"},
        {"pins": "6, 7 -> 8 (LCOM2)", "at": [3127, 2425], "use": "LFE: 6 = DSP (LFE), 7 = EXT (XSW via C115 and the R140 39 kΩ / R139 18 kΩ pad); common 8 -> IC12 pin 5"},
        {"pins": "21, 22 -> 20 (RCOM3)", "at": [3117, 3880], "use": "Rear L: 21 = EXT (XSL via C116), 22 = DSP (RL); common 20 -> IC13 pin 5"},
        {"pins": "9, 10 -> 11 (LCOM3)", "at": [3117, 4257], "use": "Rear R: 9 = DSP (RR), 10 = EXT (XSR via C117), and common 11 feeds IC13 pin 3"}],
    "pinoutFigure": [7620, 720, 520, 620], "kind": "derived", "basis": "switch symbols and wire tracing on the sheet", "confidence": "medium",
    "src": S([5285, 3920, 520, 420])})
ics.append({"ref": "IC4", "type": "LC78213", "function": "Analog Function Switch (serially controlled): bass-management routing",
    "package": "30-pin", "bbox": [5880, 4273, 165, 66], "region": "switch-ic-control-pins",
    "printedCaption": "BASS OUT TO MAIN ON/OFF / MAIN LARGE/SMALL / CENTER LARGE/SMALL / REAR LARGE/SMALL", "chipEnable": "CEL2", "addressSelect": "S:Lo",
    "pins": swpins("0"),
    "sections": [
        {"pins": "1, 2 -> 3 (LCOM1)", "at": [3800, 1490], "use": "BASS OUT TO MAIN, left: selects feedback divider of IC14 (pin 2 = R184/R185 with bass injection from IC18 through R190; pin 1 = R161/R186, no injection)", "voltage": "0.1"},
        {"pins": "30, 29 -> 28 (RCOM1)", "at": [3800, 1650], "use": "BASS OUT TO MAIN, right: same on the R half of IC14 (R189/R188 with R192, or R164/R187)", "voltage": "0.1"},
        {"pins": "7, 8 -> 9 (LCOM3)", "at": [4040, 2105], "use": "CENTER LARGE/SMALL: bypasses or inserts the centre high-pass filter IC19 (pin 1-3 half)"},
        {"pins": "4, 5 -> 6 (LCOM2)", "at": [4050, 3940], "use": "REAR LARGE/SMALL, rear L high-pass filter IC20"},
        {"pins": "27, 26 -> 25 (RCOM2)", "at": [4050, 4200], "use": "REAR LARGE/SMALL, rear R high-pass filter IC20"},
        {"pins": "10 -> 11 (LCOM4)", "at": [5560, 1500], "use": "MAIN LARGE/SMALL, left (with IC5 section at IC21)"},
        {"pins": "21 -> 20 (RCOM4)", "at": [5560, 1640], "use": "MAIN LARGE/SMALL, right"},
        {"pins": "22, 23, 24", "at": [3965, 2960], "use": "Pin 22 is directly on the Q109 base node (−13.9 V), also biased through R204 22 kΩ. Pins 23 and 24 are joined on the −14.0 V rail."}],
    "pinoutFigure": [7620, 1480, 520, 620], "kind": "derived", "basis": "switch symbols, printed captions and wire tracing", "confidence": "medium",
    "src": S([5835, 3950, 610, 390])})
ics.append({"ref": "IC5", "type": "LC78213", "function": "Analog Function Switch (serially controlled): mute control and output mixing",
    "package": "30-pin", "bbox": [6621, 4273, 165, 64], "region": "switch-ic-control-pins",
    "printedCaption": "AUDIO MUTE CONTROL / FRONT MIX ON/OFF / CENTER NONE / MAIN LARGE/SMALL", "chipEnable": "CEL2", "addressSelect": "S:Hi",
    "pins": swpins("0"),
    "sections": [
        {"pins": "2, 1 -> 3 (LCOM1)", "at": [5820, 1408], "use": "MAIN LARGE/SMALL, left: high-pass filter IC21 in or out"},
        {"pins": "30, 29 -> 28 (RCOM1)", "at": [5820, 1716], "use": "MAIN LARGE/SMALL, right"},
        {"pins": "4, 5 -> 6 (LCOM2)", "at": [6705, 1388], "use": "FRONT MIX from IC27 pin 1 via pin 4 (R296) and CENTER NONE via pin 5 (R286), summed at IC22 pin 2"},
        {"pins": "26, 27 -> 25 (RCOM2)", "at": [6705, 1748], "use": "CENTER NONE via pin 26 (R293) and FRONT MIX from IC27 pin 7 via pin 27 (R301), summed at IC22 pin 6"},
        {"pins": "21, 20", "at": [5554, 1230], "use": "AUDIO MUTE CONTROL: pin 21 is the 5.1 V feed and common pin 20 drives R246 (1 kΩ), the Q105–Q108 mute network and CB8 AMT", "voltage": "5.0"}],
    "pinoutFigure": [7620, 1480, 520, 620], "kind": "derived", "basis": "switch symbols, printed captions and wire tracing", "confidence": "medium",
    "discrepancy": True, "note": "Pin 17 is annotated 0 V, while the drawn wire ties it to VDD and the caption says S:Hi. Verify continuity to pin 19 and measure the actual board voltage.",
    "src": S([6560, 3950, 520, 390])})
VOLP = lambda s: [{"pin": 15, "label": "VCC", "voltage": "5.1"}, {"pin": 14, "label": "CE", "voltage": "0"}, {"pin": 13, "label": "DI", "voltage": "0.1"},
                  {"pin": 12, "label": "CLK", "voltage": "0.1"}, {"pin": 11, "label": "VSS", "voltage": "0"}, {"pin": 10, "label": "VDD", "voltage": "14.1"},
                  {"pin": 9, "label": "S", "voltage": s}, {"pin": 8, "label": "VEE", "voltage": "-14.0"}]
for ref, bb, ch, ce, s, sv, buf, reg in [
    ("IC6", [4645, 2345, 250, 45], "centre (one half) and subwoofer mono SWM (other half)", "CEL1", "S:Lo", "5.1", "IC28", "level-control-center-swm"),
    ("IC7", [6440, 2955, 250, 45], "subwoofer L (SWL) and subwoofer R (SWR)", "CEL1", "S:Hi", "14.1", "IC29", "level-control-subwoofer-lr"),
    ("IC8", [4644, 3318, 253, 49], "front effect L and R", "CEL2", "S:Lo", "5.1", "IC30", "level-control-front"),
    ("IC9", [4655, 4050, 250, 50], "rear L and R", "CEL2", "S:Hi", "14.1", "IC31", "level-control-rear")]:
    ics.append({"ref": ref, "type": "LC7535", "function": "Electric Controlled Volume (2-channel, 5 dB + 1 dB step ladders, serial control) - per-channel level trim for " + ch,
        "package": "22-pin", "bbox": bb, "region": reg, "chipEnable": ce, "addressSelect": s, "pins": VOLP(sv), "bufferIc": buf,
        "pinoutFigure": [7600, 3000, 640, 670],
        "note": "Supply/control-pin voltages are the values printed beside the IC body; S is tied to VCC (5.1 V) for S:Lo and to VDD (14.1 V) for S:Hi as drawn.",
        "src": S([bb[0] - 60, bb[1] - 330, 380, 720])})
def dual(ref, typ, func, reg, a, b, vp="14.1", vn="-14.0"):
    x0 = min(a["at"][0], b["at"][0]) - 70; y0 = min(a["at"][1], b["at"][1]) - 50
    x1 = max(a["at"][0], b["at"][0]) + 70; y1 = max(a["at"][1], b["at"][1]) + 50
    return {"ref": ref, "type": typ, "function": func, "package": OPA, "bbox": [x0, y0, x1 - x0, y1 - y0], "region": reg,
            "sections": [a, b], "pins": [{"pin": 8, "label": "+Vcc", "voltage": vp}, {"pin": 4, "label": "-Vcc", "voltage": vn}],
            "src": S([x0, y0, x1 - x0, y1 - y0])}
ics += [
 dual("IC11", "µPC4570G2", "Input buffers (voltage followers) for main L and R after the source switch", "input-buffer-main",
      half(3, 2, 1, [3290, 1420], "Main L follower"), half(5, 6, 7, [3290, 1724], "Main R follower"), "14.2", "-14.1"),
 dual("IC12", "µPC4570G2", "Input buffers for centre and LFE", "input-buffer-center-lfe",
      half(3, 2, 1, [3290, 2051], "Centre follower"), half(5, 6, 7, [3290, 2419], "LFE follower"), "14.2", "-14.1"),
 dual("IC13", "µPC4570G2", "Input buffers for rear L and R", "input-buffer-rear",
      half(5, 6, 7, [3292, 3888], "Rear L follower"), half(3, 2, 1, [3295, 4252], "Rear R follower"), "14.2", "-14.1"),
 dual("IC14", "NJM2068MD", "Make-up amplifiers after the master volume, main L and R, +16.5 dB (printed); also the point where bass is added in BASS OUT TO MAIN mode", "post-volume-amp-main",
      half(5, 6, 7, [3816, 1343], "Main L, +16.5dB"), half(3, 2, 1, [3816, 1801], "Main R, +16.5dB")),
 dual("IC15", "NJM2068MD", "Make-up amplifiers after the master volume: centre +16.5 dB, LFE +26.5 dB (printed)", "post-volume-amp-center-lfe",
      half(3, 2, 1, [3819, 2063], "Centre, +16.5dB"), half(5, 6, 7, [3819, 2445], "LFE, +26.5dB")),
 dual("IC16", "NJM2068MD", "Make-up amplifiers after the master volume, front effect L and R, +31.5 dB (printed)", "post-volume-amp-front",
      half(5, 6, 7, [3819, 3303], "Front L, +31.5dB"), half(3, 2, 1, [3817, 3640], "Front R, +31.5dB")),
 dual("IC17", "NJM2068MD", "Make-up amplifiers after the master volume, rear L and R, +31.5 dB (printed)", "post-volume-amp-rear",
      half(5, 6, 7, [3820, 3904], "Rear L, +31.5dB"), half(3, 2, 1, [3820, 4238], "Rear R, +31.5dB")),
 dual("IC18", "µPC4570G2", "Inverting amplifiers (R218/R219 4.7 kΩ in, R191/R193 10 kΩ feedback) that feed the bass signal into IC14 for BASS OUT TO MAIN", "bass-out-to-main",
      half(5, 6, 7, [4405, 1493], "Bass feed to main L (output pin 7 printed 0.2 V -> C165 -> R190 13 kΩ)"),
      half(3, 2, 1, [4405, 1654], "Bass feed to main R (output pin 1 printed 0.2 V -> C166 -> R192 13 kΩ)")),
 dual("IC19", "µPC4570G2", "Centre channel: LARGE/SMALL high-pass filter (one half) and centre output amplifier (other half)", "hpf-center",
      half(3, 2, 1, [4380, 2080], "Centre 2nd-order high-pass filter (C168, C169 0.027 µF; R194 47 kΩ, R195 91 kΩ)"),
      half(5, 6, 7, [5927, 2033], "Centre output amplifier, inverting (R213 2.2 kΩ + R253 1 kΩ in, R263 3.3 kΩ feedback), output through C231 47 µF")),
 dual("IC20", "µPC4570G2", "Rear L and R LARGE/SMALL high-pass filters", "hpf-rear",
      half(5, 6, 7, [4382, 3917], "Rear L high-pass (C172, C173 0.027 µF; R214 47 kΩ, R215 91 kΩ)"),
      half(3, 2, 1, [4385, 4222], "Rear R high-pass (C174, C175 0.027 µF; R216 91 kΩ, R217 47 kΩ)")),
 dual("IC21", "µPC4570G2", "Main L and R LARGE/SMALL high-pass filters / buffers after the tone-control return", "hpf-main",
      half(3, 2, 1, [5925, 1445], "Main L (C213, C214 0.01 µF; R249 82 kΩ)"), half(5, 6, 7, [5925, 1697], "Main R (C215, C216 0.01 µF; R260 82 kΩ)"), "14.1", "-14.1"),
 dual("IC22", "µPC4570G2", "Main L and R output amplifiers (inverting, R296/R297 and R301/R300 3.3 kΩ) with the FRONT MIX / CENTER NONE summing inputs", "main-output-amp",
      half(3, 2, 1, [6845, 1460], "Main L output -> CB1 L"), half(5, 6, 7, [6844, 1681], "Main R output -> CB1 R")),
 dual("IC23", "µPC4570G2", "Bass-mix summing amplifier for the mono subwoofer output SWM (one half; the other half is parked)", "bass-mix-summing",
      half(3, 2, 1, [5506, 2564], "SWM summer, inverting (R241 33 kΩ, R240 33 kΩ, C209 100 pF)"),
      half(5, 6, 7, [5350, 2490], "Not in the signal path (printed 13.3 V / -14.0 V / 13.3 V on pins 6 / 5 / 7: output parked at the positive rail)", uncertain=True)),
 dual("IC24", "µPC4570G2", "Bass-mix low-pass filter for SWM (two cascaded 2nd-order stages)", "bass-mix-lpf",
      half(5, 6, 7, [5808, 2562], "First stage (R254, R255 56 kΩ; C218 0.039 µF, C219 0.033 µF)"),
      half(3, 2, 1, [6095, 2572], "Second stage (R265-R267 82 kΩ; C232 5600 pF, C233 0.1 µF)")),
 dual("IC25", "µPC4570G2", "Bass-mix summing amplifiers for SWL and SWR", "bass-mix-summing",
      half(3, 2, 1, [5507, 2879], "SWL summer (R243 56 kΩ in, R242 33 kΩ feedback, C210 100 pF)"),
      half(5, 6, 7, [5507, 3085], "SWR summer (R244 56 kΩ in, R245 33 kΩ feedback, C211 100 pF)")),
 dual("IC27", "µPC4570G2", "Front effect L and R mix taps (inverting, 3.3 kΩ / 3.3 kΩ)", "front-output-buffer",
      half(3, 2, 1, [6091, 3494], "Front L mix tap (C238, R274, R284, C248)"), half(5, 6, 7, [6091, 3635], "Front R mix tap (C239, R275, R285, C249)"), "14.0", "-14.1"),
]
def quad(ref, func, reg, secs, vp="14.1", vn="-14.0"):
    xs = [s["at"][0] for s in secs]; ys = [s["at"][1] for s in secs]
    bb = [min(xs) - 70, min(ys) - 50, max(xs) - min(xs) + 140, max(ys) - min(ys) + 100]
    return {"ref": ref, "type": "µPC4574G2", "function": func, "package": QUAD, "bbox": bb, "region": reg, "sections": secs,
            "pins": [{"pin": 4, "label": "V+", "voltage": vp}, {"pin": 11, "label": "V-", "voltage": vn}], "src": S(bb)}
ics += [
 quad("IC26", "Bass-mix low-pass filters for SWL and SWR (two cascaded stages each)", "bass-mix-lpf", [
      {"pins": {"in+": 10, "in-": 9, "out": 8}, "at": [5809, 2874], "role": "SWL first stage (R256, R257 56 kΩ; C220 0.039 µF, C221 0.033 µF)"},
      {"pins": {"in+": 12, "in-": 13, "out": 14}, "at": [6094, 2884], "role": "SWL second stage (R268-R270 82 kΩ; C234 5600 pF, C235 0.1 µF)"},
      {"pins": {"in+": 5, "in-": 6, "out": 7}, "at": [5808, 3086], "role": "SWR first stage (R258, R259 56 kΩ; C222 0.033 µF, C223 0.039 µF)"},
      {"pins": {"in+": 3, "in-": 2, "out": 1}, "at": [6094, 3073], "role": "SWR second stage (R271-R273 82 kΩ; C237 5600 pF, C236 0.1 µF)"}]),
 quad("IC28", "Buffers around level-control IC6: centre in/out and SWM in/out", "level-control-center-swm", [
      {"pins": {"in+": 3, "in-": 2, "out": 1}, "at": [4668, 2113], "role": "Centre, buffer into IC6"},
      {"pins": {"in+": 5, "in-": 6, "out": 7}, "at": [4953, 2113], "role": "Centre, buffer out of IC6"},
      {"pins": {"in+": 12, "in-": 13, "out": 14}, "at": [4668, 2639], "role": "SWM, buffer into IC6"},
      {"pins": {"in+": 10, "in-": 9, "out": 8}, "at": [4953, 2639], "role": "SWM output amplifier, +6dB printed (R228, R229 4.7 kΩ), 0.7 V printed at the output"}]),
 quad("IC29", "Buffers around level-control IC7: SWL and SWR in/out", "level-control-subwoofer-lr", [
      {"pins": {"in+": 3, "in-": 2, "out": 1}, "at": [6460, 2760], "role": "SWL, buffer into IC7"},
      {"pins": {"in+": 12, "in-": 13, "out": 14}, "at": [6465, 3199], "role": "SWR, buffer into IC7"},
      {"pins": {"in+": 5, "in-": 6, "out": 7}, "at": [6950, 2880], "role": "SWL output amplifier, +6dB printed (R303 4.7 kΩ, R306 5.1 kΩ), 0.7 V printed at the output"},
      {"pins": {"in+": 10, "in-": 9, "out": 8}, "at": [6950, 3080], "role": "SWR output amplifier, +6dB printed (R304 4.7 kΩ, R307 5.1 kΩ)"}]),
 quad("IC30", "Buffers around level-control IC8: front effect L and R in/out", "level-control-front", [
      {"pins": {"in+": 3, "in-": 2, "out": 1}, "at": [4668, 3094], "role": "Front L, buffer into IC8"},
      {"pins": {"in+": 5, "in-": 6, "out": 7}, "at": [4950, 3094], "role": "Front L, buffer out of IC8"},
      {"pins": {"in+": 12, "in-": 13, "out": 14}, "at": [4668, 3595], "role": "Front R, buffer into IC8"},
      {"pins": {"in+": 10, "in-": 9, "out": 8}, "at": [4950, 3595], "role": "Front R, buffer out of IC8"}]),
 quad("IC31", "Buffers around level-control IC9: rear L and R in/out", "level-control-rear", [
      {"pins": {"in+": 3, "in-": 2, "out": 1}, "at": [4668, 3825], "role": "Rear L, buffer into IC9"},
      {"pins": {"in+": 5, "in-": 6, "out": 7}, "at": [4950, 3825], "role": "Rear L, buffer out of IC9"},
      {"pins": {"in+": 12, "in-": 13, "out": 14}, "at": [4668, 4320], "role": "Rear R, buffer into IC9"},
      {"pins": {"in+": 10, "in-": 9, "out": 8}, "at": [4950, 4320], "role": "Rear R, buffer out of IC9"}], "14.1", "-14.1"),
]
for i in ics:
    if i["ref"] in ("IC26", "IC28", "IC29", "IC30", "IC31") or (i["ref"] >= "IC11" and len(i["ref"]) == 4 and i["ref"] not in ("IC26",)):
        i.setdefault("note", "Section positions and op-amp pin numbers are read from the triangle symbols; passive values quoted in roles are as printed beside the stage.")
B["ics"] = ics
B["icPinoutFigures"] = [
    {"title": "IC3 : LC78211  Analog Function Switch", "bbox": [7620, 720, 520, 620],
     "pins": "L1 1, L2 2, L3 3, L4 4, LCOM1 5, L5 6, L6 7, LCOM2 8, L7 9, L8 10, LCOM3 11, VEE 12, CE 13, DI 14, CL 15, VSS 16, S 17, /RES 18, VDD 19, RCOM3 20, R8 21, R7 22, RCOM2 23, R6 24, R5 25, RCOM1 26, R4 27, R3 28, R2 29, R1 30",
     "blocks": ["LEVEL SHIFTER", "LATCH", "SHIFT REGISTER", "CONTROL"], "src": S([7620, 720, 520, 620])},
    {"title": "IC4, 5 : LC78213  Analog Function Switch", "bbox": [7620, 1480, 520, 620],
     "pins": "L1 1, L2 2, LCOM1 3, L3 4, L4 5, LCOM2 6, L5 7, L6 8, LCOM3 9, L7 10, LCOM4 11, VEE 12, CE 13, DI 14, CL 15, VSS 16, S 17, RES 18, VDD 19, RCOM4 20, R7 21, RCOM3 22, R6 23, R5 24, RCOM2 25, R4 26, R3 27, RCOM1 28, R2 29, R1 30",
     "blocks": ["LEVEL SHIFTER", "LATCH", "SHIFT REGISTER", "CONTROL"], "src": S([7620, 1480, 520, 620])},
    {"title": "IC6~9 : LC7535  Electric Controlled Volume", "bbox": [7600, 3000, 640, 670],
     "pins": "L5dB IN 1, L CT1 2, L CT2 3, L5dB OUT 4, L1dB IN 5, L1dB OUT 6, LVM 7, VEE 8, S 9, VDD 10, VSS 11, CLK 12, DI 13, CE 14, VCC 15, R VM 16, R1dB OUT 17, R1dB IN 18, R5dB OUT 19, R CT2 20, R CT1 21, R5dB IN 22",
     "blocks": ["LEVEL SHIFT", "LATCH", "SHIFT REGISTER", "CONTROL"], "src": S([7600, 3000, 640, 670])},
    {"title": "IC11~13, 18~25, 27 : µPC4570G2 / IC14~17 : NJM2068MD  Dual OP-Amp", "bbox": [7680, 3740, 480, 380],
     "pins": "OUT1 1, -IN1 2, +IN1 3, -Vcc 4, +IN2 5, -IN2 6, OUT2 7, +Vcc 8", "src": S([7680, 3740, 480, 380])},
    {"title": "IC26, 28~31 : µPC4574G2  4 Channel OP-Amp", "bbox": [7670, 4210, 400, 480],
     "pins": "OUT A 1, -IN A 2, +IN A 3, V+ 4, +INB 5, -INB 6, OUT B 7, OUT C 8, -INC 9, +INC 10, V- 11, +IN D 12, -IN D 13, OUT D 14", "src": S([7670, 4210, 400, 480])}]

# ------------------------------------------------------------------ transistors
T = lambda ref, typ, full, pol, role, at, reg, **kw: dict({"ref": ref, "type": typ, "fullType": full, "polarity": pol, "role": role, "at": at, "region": reg,
                                                           "src": S([at[0] - 60, at[1] - 60, 120, 120])}, **kw)
B["transistors"] = [
 T("Q1", "A933S[Q/R]", "2SA933S (Q/R); alternates 2SA1115 (E/F), 2SA1309A (Q/R/S)", "PNP", "Power-down detector switch: conducts while +MB is above about 7.5 V", [722, 4510], "power-down-detect",
   mark="※3", voltages={"E": "11.3", "B": "10.6", "C": "11.3"}),
 T("Q2", "C1740S[R/S]", "2SC1740S (R/S); alternates 2SC2603 (E/F), 2SC3311A (Q/R/S)", "NPN", "Emitter follower driving the volume-knob indicator LED from CPU pin 26 (VIND)", [1235, 2825], "volume-led-driver",
   mark="※4", voltages={"C": "4.9", "B": "4.8", "E": "4.1"}),
 T("Q3", "DTC144ES", "DTC144ES (NPN with built-in bias resistors)", "NPN (digital)", "Reset transistor: pulls /RES low for a moment when the supply comes up", [1000, 4580], "reset",
   voltages={"B(in)": "0", "C": "4.8", "E": "0"}),
 T("Q4", "A933S[Q/R]", "2SA933S (Q/R)", "PNP", "Output half of the headphone-mute Darlington", [1668, 4532], "hp-mute-control", mark="※3", voltages={"E": "4.9", "B": "4.3", "C": "4.3"}),
 T("Q5", "A933S[Q/R]", "2SA933S (Q/R)", "PNP", "Input half of the headphone-mute Darlington (base from CPU /HMT through R37 10 kΩ)", [1600, 4578], "hp-mute-control", mark="※3", voltages={"B": "3.7", "E": "4.3", "C": "4.3"}),
 T("Q6", "A933S[Q/R]", "2SA933S (Q/R)", "PNP", "Output half of the main-level (MLV) Darlington level shifter", [1975, 4530], "main-level-driver", mark="※3", voltages={"E": "4.9", "B": "4.4", "C": "-14.2"}),
 T("Q7", "A933S[Q/R]", "2SA933S (Q/R)", "PNP", "Input half of the MLV Darlington (base from CPU /MLV through R46 10 kΩ)", [1920, 4585], "main-level-driver", mark="※3", voltages={"B": "4.8", "E": "4.4", "C": "-14.2"}),
 T("Q105", "D1915F(S/T)", "2SD1915F (S/T)", "NPN", "Left centre fold-down shunt via R277 (330 Ω), base driven through R279", [6260, 1530], "audio-mute", voltages={"B": "-13.8"}),
 T("Q106", "D1915F(S/T)", "2SD1915F (S/T)", "NPN", "Right centre fold-down shunt via R282 (330 Ω), base driven through R280", [6260, 1607], "audio-mute", voltages={"B": "-13.8"}),
 T("Q107", "D1915F(S/T)", "2SD1915F (S/T)", "NPN", "Main L audio shunt via R288 (91 Ω), base driven through R289", [6492, 1530], "audio-mute", voltages={"B": "-13.8"}),
 T("Q108", "D1915F(S/T)", "2SD1915F (S/T)", "NPN", "Main R audio shunt via R291 (91 Ω), base driven through R290", [6492, 1607], "audio-mute", voltages={"B": "-13.8"}),
 T("Q109", "D1915F(S/T)", "2SD1915F (S/T)", "NPN", "Series switch on the centre feed to the bass mix; base directly on IC4 pin 22 and biased through R204", [3932, 2762], "center-mute", voltages={"C": "0.1", "E": "0", "B": "-13.9"}),
]

# ------------------------------------------------------------------ diodes
Dd = lambda ref, typ, role, at, reg, **kw: dict({"ref": ref, "type": typ, "role": role, "at": at, "region": reg, "src": S([at[0] - 50, at[1] - 50, 100, 100])}, **kw)
B["diodes"] = [
 Dd("D1", "1SS355", "Feeds the 6.8 V reference node from the Q1 collector node (7.5 V printed on the anode side, 6.8 V on the cathode side)", [680, 4582], "power-down-detect"),
 Dd("D2", "UDZ6.8B", "6.8 V zener reference of the power-down detector", [641, 4650], "power-down-detect", zener="6.8 V"),
 Dd("D3", "UDZ4.7B", "4.7 V zener clamp on the PRV (power-supply error) input, 0.5 V printed in normal operation", [835, 3965], "cpu-analog-inputs", zener="4.7 V"),
 Dd("D4", "1SS355", "Clamp diode on the THM (temperature) input through R14 100 Ω; 0.7 V printed on its anode", [735, 4025], "cpu-analog-inputs"),
 Dd("D5", "1SS355", "Discharge / clamp diode at the base input of reset transistor Q3", [896, 4650], "reset"),
 Dd("D6", "1SS355", "Isolates CPU pin MD1 (and CB10 MD1) from +5BU", [1500, 2985], "flash-programming-port", uncertain=True, note="Reference digit reads D6 (could be D8)."),
 Dd("D7", "1SS355", "Isolates CPU pin FVPP (and CB10 FVPP) from +5BU", [1360, 2985], "flash-programming-port"),
 Dd("D8", "1SS355", "Lifts the COM pin of regulator IC2 by one diode drop (0.6 V printed) so the regulator delivers 5.5 V", [1152, 4620], "standby-5v-regulator-and-backup",
    uncertain=True, note="Reference digit reads D8 (could be D6)."),
 Dd("D9", "1SS355", "Series diode from the regulator to +5BU; stops the memory capacitor C21 discharging back into the regulator when mains is removed", [1275, 4428], "standby-5v-regulator-and-backup"),
 Dd("D10", "1SS355", "Series diode from the regulator to the +5M rail", [1275, 4495], "standby-5v-regulator-and-backup"),
 Dd("D11", "UDZ4.7B", "4.7 V zener clamp on the PRI (excess current) input", [2105, 3930], "cpu-protection-digital-inputs", zener="4.7 V"),
 Dd("D12", "1SS355", "One of an anti-parallel pair joining two ground runs (both ends printed 0 V)", [2940, 3080], "ground-link"),
 Dd("D13", "1SS355", "The other diode of the anti-parallel ground-link pair", [2940, 3127], "ground-link"),
 Dd("D101", "UDZ5.1B", "5.1 V zener (with R125 1.5 kΩ and C107 47 µF) making the 5.1 V logic supply (VCC) of the LC7535 volume ICs from the positive analog rail", [1968, 1290], "logic-5v-zener", zener="5.1 V"),
]

B["trimmers"] = [{
    "ref": "VR101", "type": "100KYX8 (printed) - RK16Y18MCL motor-driven 8-gang 100 kΩ potentiometer (parts list VZ621400, 'VR. MTR')",
    "purpose": "MASTER VOLUME: one shaft, eight tracks, one per channel, turned by hand or by its motor", "printedLabel": "MASTER VOLUME",
    "at": [3470, 2800], "bbox": [3430, 1440, 150, 2820], "region": "master-volume",
    "sections": [{"channel": "L", "at": [3466, 1490]}, {"channel": "R", "at": [3466, 1650]}, {"channel": "C", "at": [3470, 2110]}, {"channel": "LFE", "at": [3470, 2380]},
                 {"channel": "FL", "at": [3478, 3350]}, {"channel": "FR", "at": [3478, 3578]}, {"channel": "RL", "at": [3466, 3945]}, {"channel": "RR", "at": [3466, 4200]}],
    "extras": [{"what": "indicator LED", "at": [3555, 2650], "voltage": "2.0"}, {"what": "motor M", "at": [3555, 2780]}, {"what": "C122 0.1/25 across the motor", "at": [3600, 2780]}],
    "note": "This is a user control, not a service adjustment. There are no preset trimmers on this sheet.",
    "src": S([3430, 1440, 200, 2960])}]
B["crystals"] = [{"ref": "XL1", "type": "EFO-FC8004A4", "value": "8 MHz ceramic resonator with built-in load capacitors (parts list: 'RSNR. CE 8MHz', VE222400)",
    "purpose": "Clock for the main CPU IC1 (pins 2 XTAL / 3 EXTAL; R36 330 Ω in series with XTAL)", "at": [1635, 3385], "bbox": [1575, 3340, 125, 90], "region": "main-cpu",
    "src": S([1540, 3330, 180, 180])}]
B["jumpers"] = [
    {"ref": "J3", "mark": "※1", "value": "RD25000 (0 Ω jumper)", "fittedFor": "J, U, C, R, T", "purpose": "Ties CPU pin 63 (INP/N) to ground = NTSC market", "at": [1988, 4000], "region": "market-jumper", "src": S([1950, 3960, 80, 90])},
    {"ref": "J4", "mark": "※2", "value": "RD25000 (0 Ω jumper)", "fittedFor": "A, B, G", "purpose": "Ties CPU pin 63 (INP/N) to the +5 V line = PAL market", "at": [1988, 3785], "region": "market-jumper", "src": S([1950, 3745, 80, 90])}]
B["relays"] = []; B["fuses"] = []; B["switches"] = []; B["jacks"] = []
B["absentNote"] = {"text": "There are no relays, fuses, mechanical switches or jacks on this board. The relays that the CPU commands (PRY, SRY) are on the power-supply and MAIN boards.",
                   "kind": "derived", "confidence": "high", "src": S()}

ic5 = next(ic for ic in B["ics"] if ic["ref"] == "IC5")
ic5_pins = {pin["pin"]: pin for pin in ic5["pins"]}
control_pins = {
    12: ([6700, 4335], "Negative analog rail"),
    13: ([6723, 4335], "CEL2 from IC1 pin 72 through R41"),
    14: ([6746, 4335], "SDT from IC1 pin 75 through R39"),
    15: ([6769, 4335], "SCK from IC1 pin 74 through R42"),
    16: ([6769, 4273], "Analog ground"),
    17: ([6746, 4273], "Wired to VDD as drawn, consistent with S:Hi"),
    18: ([6723, 4273], "Tied to VDD"),
    19: ([6700, 4273], "Positive analog rail"),
}
for number, (point, net) in control_pins.items():
    ic5_pins[number].update(at=point, net=net, src=S(ic5["bbox"]))
ic5_pins[17].update(discrepancy=True, note=ic5["note"])

analog_pins = [
    (1, "L1", [5782, 1428], "Left high-pass leg via C213"),
    (2, "L2", [5782, 1405], "Left direct leg at the R247/R248 junction"),
    (3, "LCOM1", [5863, 1428], "Left selector common to IC21 inverting pin 2"),
    (4, "L3", [6678, 1376], "Front-effect left from IC27 pin 1 via R296"),
    (5, "L4", [6678, 1399], "Centre left fold-down via R286"),
    (6, "LCOM2", [6726, 1399], "Mix common to IC22 inverting pin 2"),
    (7, "L5", None, None),
    (8, "L6", None, None),
    (9, "LCOM3", None, None),
    (10, "L7", None, None),
    (11, "LCOM4", None, None),
    (20, "RCOM4", [5589, 1230], "Via R246 to AMT and Q105–Q108 drive"),
    (21, "R7", [5538, 1230], "5.1 V mute feed"),
    (22, "RCOM3", None, None),
    (23, "R6", None, None),
    (24, "R5", None, None),
    (25, "RCOM2", [6726, 1738], "Mix common to IC22 inverting pin 6"),
    (26, "R4", [6678, 1738], "Centre right fold-down via R293"),
    (27, "R3", [6678, 1761], "Front-effect right from IC27 pin 7 via R301"),
    (28, "RCOM1", [5863, 1709], "Right selector common to IC21 inverting pin 6"),
    (29, "R2", [5782, 1730], "Right direct leg at the R251/R252 junction"),
    (30, "R1", [5782, 1709], "Right high-pass leg via C216"),
]
for number, label, point, net in analog_pins:
    pin = {"pin": number, "label": label}
    if point:
        pin.update(at=point, net=net, src=S([point[0] - 30, point[1] - 24, 60, 48]), **D("Wire trace on the FUNCTION schematic", "high"))
    else:
        pin.update(net="No circuit connection shown on this sheet", src=S(ic5["pinoutFigure"]))
    ic5_pins[number] = pin
for number, voltage in [(4, "0"), (5, "0.2"), (6, "0"), (20, "5.0"), (21, "5.1"), (25, "0"), (26, "0.2"), (27, "0")]:
    ic5_pins[number]["voltage"] = voltage
ic5["pins"] = [ic5_pins[number] for number in range(1, 31)]

B["serialControlBus"] = [
    {"name": name, "cpuPin": pin, "resistor": ref, "resistanceOhms": 470, "at": point,
     "targets": targets, **D("FUNCTION IC1 series-resistor trace and destination labels", "high"), "src": S([435, 2070, 6495, 2520])}
    for name, pin, ref, point, targets in [
        ("SDT", 75, "R39", [1778, 3373], ["IC3–IC5 DI pin 14", "IC6–IC9 DI pin 13", "CB2 SDT", "CB4 SDT", "CB5 SDT"]),
        ("CES", 76, "R40", [1825, 3373], ["CB2 CES to M35013 on VIDEO (1)"]),
        ("CEL2", 72, "R41", [1942, 3373], ["IC3–IC5 CE pin 13", "IC8/IC9 CE pin 14", "CB4 CEL2 to DSP (3) IC901 lower display row"]),
        ("SCK", 74, "R42", [1802, 3420], ["IC3–IC5 CL pin 15", "IC6–IC9 CLK pin 12", "CB2 SCK", "CB4 SCK", "CB5 SCK"]),
        ("CET", 70, "R43", [1896, 3420], ["CB5 CET to TC9273N/TC9162AN on DSP (5)"]),
        ("CEL1", 71, "R44", [1964, 3420], ["IC6/IC7 CE pin 14", "CB2 CEL1 to LC7824 on VIDEO (1)", "CB4 CEL1 to DSP (3) IC902 upper display row"]),
    ]
]
for line in B["serialControlBus"]:
    if "CB4" in " ".join(line["targets"]):
        line["related"] = [{"pdfPage": 58, "what": "CB901 and display-driver serial pins"}]

json.dump(B, open(os.path.join(os.path.dirname(__file__), 'T12-part-b.json'), 'w'), ensure_ascii=False, indent=1)
print('part B ok', len(ics), 'ics', len(B["transistors"]), 'transistors', len(L), 'cpu lines')
