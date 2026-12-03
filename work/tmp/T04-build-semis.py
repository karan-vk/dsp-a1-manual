#!/usr/bin/env python3
# T04: builds data/manual/semiconductors.json: the "PIN CONNECTION DIAGRAM" chart on the right half of pdfPage 53.
# All type numbers, lead labels and pin numbers were read from 1.5x-3x crops of work/pages/full/p-53.png.
# Cell boxes come from detecting the chart's ruled lines in the page image.
import json, os, re, collections
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
OUT = os.path.join(ROOT, 'data/manual/semiconductors.json')
P53 = {"pdfPage": 53, "manualPage": "64"}
P40 = {"pdfPage": 40, "manualPage": "38-39"}
def src(bbox, base=P53):
    d = dict(base); d["bbox"] = list(bbox); return d
G = lambda text, conf: {"text": text, "kind": "general", "confidence": conf}
def D(text, conf, basis, s=None):
    d = {"text": text, "kind": "derived", "confidence": conf, "basis": basis}
    if s: d["src"] = s
    return d

# ------------------------------------------------------------------ per-type knowledge (labelled; NOT printed in the chart)
BLOCK = "Block diagram, pdfPage 40 (printed E-38/J-36 – E-39/J-37), read from the image."
what = {
 "AN78N05":   G("Three-terminal voltage regulator with a fixed +5 V output.", "high"),
 "NJM79M05FA": G("Three-terminal negative voltage regulator with a fixed −5 V output.", "high"),
 "NJM79M15FA": G("Three-terminal negative voltage regulator with a fixed −15 V output.", "high"),
 "NJM78M15FA": G("Three-terminal voltage regulator with a fixed +15 V output.", "high"),
 "PQ05RF1":   G("5 V low-dropout voltage regulator with an extra on/off control pin (VC).", "high"),
 "NJM2068L-D": G("Dual low-noise operational amplifier (two audio op-amps in one package).", "high"),
 "NJM4556AL": G("Dual operational amplifier able to deliver a higher output current than usual.", "high"),
 "µPC4570HA": G("Dual low-noise operational amplifier.", "high"),
 "LB1641":    G("Motor driver IC: runs a small DC motor forwards or backwards (the kind of part used for a motor-driven volume control).", "medium"),
 "MC14576CP": G("Dual video amplifier.", "medium"),
 "MC14577CP": G("Dual video amplifier.", "medium"),
 "TC74HCU04AP": G("Six unbuffered inverters (high-speed CMOS logic).", "high"),
 "LC7824":    D("Not identified with certainty. On the VIDEO schematic it is IC8: its pins sit at plain logic levels (0 V or 4.9 V) and several of them run to the A/B/C select inputs of the 4051-type video switches (IC4, IC5, IC9), so it behaves as an output port that the main microcomputer sets with serial data and that tells the switch ICs which input to pass. The CPU pin list (pdfPage 26) names it on a chip-enable line together with LC75710NE and LC7535.", "medium", "Schematic diagram (VIDEO), pdfPage 60 (printed E-72/J-70), IC8 read from the image; parts list pdfPage 76 'IC8 XK313A00 IC LC7824'; pdfPage 26 'CE: LC7824/LC75710NE/LC7535'.", {"pdfPage": 60, "manualPage": "72", "bbox": [3138, 3941, 240, 64]}),
 "µPD4051BC": G("8-channel analogue multiplexer (an electronic 8-way switch, CMOS 4051 type).", "high"),
 "µPD4053BC": G("Three separate 2-way analogue switches (CMOS 4053 type).", "high"),
 "M35013-076SP": G("Probably the on-screen-display (OSD) character generator; '-076' is a factory ROM code.", "low"),
 "LC7535":    G("Electronic volume control (a stepped attenuator set by serial data).", "medium"),
 "TC9162AN":  G("Analogue switch array used as an audio signal selector.", "medium"),
 "TC9273N-004": G("Analogue switch array used as an audio signal selector.", "medium"),
 "LC78211":   G("Analogue function switch (audio signal selector set by serial data).", "medium"),
 "LC78213":   G("Analogue function switch (audio signal selector set by serial data).", "medium"),
 "HD6473257P10": G("Hitachi H8-family single-chip microcomputer (one-time-programmable type).", "medium"),
 "AK5391-VS": D("Analogue-to-digital converter: the block diagram labels AK5391 'AD' (IC9, 15, 16).", "high", BLOCK, src([1856, 1087, 112, 92], P40)),
 "UM61256FS-15Q": G("32 K × 8 static RAM (memory), 15 ns.", "medium"),
 "LC75710NE": D("Driver for the fluorescent display: the block diagram shows 'FL DRIVER IC901,902' feeding 'FL DISPLAY V901', and the DSP (3) schematic (pdfPage 58) labels IC901, 902 as LC75710NE. See data/manual/display.json.", "high", BLOCK, src([2948, 563, 134, 68], P40)),
 "PM4007A":   D("Demodulator for the LD (laser-disc AC-3 RF) input: the block diagram labels PM4007 'DE-MODULATOR' (IC6).", "high", BLOCK, src([1171, 566, 149, 117], P40)),
 "YSS249":    D("Dolby Digital / Pro Logic decoder: the block diagram labels YSS249 'DOLBY DIGITAL/ PRO LOGIC DECODER' (IC5).", "high", BLOCK, src([2048, 582, 170, 186], P40)),
 "NJM2068MD-T1": G("Dual low-noise operational amplifier, surface-mount version.", "high"),
 "NJM2904M-T1": G("Dual operational amplifier (2904 type), surface-mount.", "high"),
 "NJM2904G-T1": G("Dual operational amplifier (2904 type), surface-mount.", "medium"),
 "µPC4570G2": G("Dual low-noise operational amplifier, surface-mount version.", "high"),
 "TC74HC00AF": G("Four 2-input NAND gates (high-speed CMOS logic).", "high"),
 "TC74HC02AF-TP1": G("Four 2-input NOR gates (high-speed CMOS logic).", "high"),
 "TC74HCU04AF-TP1": G("Six unbuffered inverters (high-speed CMOS logic), surface-mount.", "high"),
 "µPC4574G2": G("Quad low-noise operational amplifier (four op-amps), surface-mount.", "high"),
 "M5M51008BFP-55": G("1-megabit (128 K × 8) static RAM, 55 ns.", "high"),
 "MSM27C131ZB": G("Probably a programmed read-only memory (the '27C' type number is the usual EPROM/OTP-ROM family name).", "low"),
 "HD64F3337YF16": G("Hitachi H8-family single-chip microcomputer with built-in flash memory.", "medium"),
 "YSS214":    D("Digital signal processor for the sound-field programmes: the block diagram labels YSS214 'DSP' (IC2).", "high", BLOCK, src([2523, 595, 113, 140], P40)),
 "TC4052BF":  G("Dual 4-channel analogue multiplexer (two electronic 4-way switches, CMOS 4052 type).", "high"),
 "TC74HC151AF": G("8-input data selector (digital multiplexer).", "high"),
 "TC74HC153AF": G("Dual 4-input data selector (digital multiplexer).", "high"),
 "TC74HC157AF": G("Quad 2-input data selector (digital multiplexer).", "high"),
 "AK4324-VF": D("Digital-to-analogue converter: the block diagram labels AK4324 'DAC' (IC10).", "high", BLOCK, src([2191, 1331, 99, 88], P40)),
 "YM3436DK":  D("Digital audio interface receiver ('DIR'): the block diagram labels YM3436 'DIR' (IC8), and the self-diagnosis text on pdfPage 23 writes 'DIR(YM3436)'.", "high", BLOCK, src([1673, 555, 130, 101], P40)),
 # diodes
 "1SR139-400": G("Rectifier diode (400 V class).", "medium"),
 "1SS133":    G("Small-signal switching diode.", "high"),
 "1SS270A":   G("Small-signal switching diode.", "medium"),
 "AK04":      G("Schottky barrier diode (low forward voltage).", "medium"),
 "MA185":     G("Small-signal diode.", "low"),
 "RB441Q-40": G("Schottky barrier diode (40 V class).", "medium"),
 "1SS355":    G("Surface-mount small-signal switching diode.", "high"),
 "KV1851-TL": D("Variable-capacitance diode (varicap): the chart itself draws the varicap symbol inside the package outline.", "high", "The symbol printed in this cell."),
 "S1NB20":    G("Bridge rectifier: four rectifier diodes in one package (about 1 A, 200 V class).", "medium"),
 "D3SBA20":   G("Bridge rectifier: four rectifier diodes in one package (about 4 A, 200 V class).", "medium"),
 "D15XB20":   G("Bridge rectifier: four rectifier diodes in one package (about 15 A, 200 V class).", "medium"),
 "RBA-406B":  G("Bridge rectifier: four rectifier diodes in one package.", "medium"),
}
def zener(t):
    m = re.match(r'(MTZJ|UDZS|UDZ)(\d+\.\d)', t)
    v = m.group(2).rstrip('0').rstrip('.') if m.group(2).endswith('.0') else m.group(2)
    return G("Zener diode, about %s V (the number in the type name is the Zener voltage; the letter after it is the maker's tolerance band)." % v, "high")

def polarity(base):
    if base.startswith(('2SA', '2SB')): return "PNP"
    if base.startswith(('2SC', '2SD')): return "NPN"
    if base.startswith('2SK'): return "N-channel FET"
    if base.startswith('DTA'): return "PNP with built-in bias resistors (ROHM 'digital transistor')"
    if base.startswith('DTC'): return "NPN with built-in bias resistors (ROHM 'digital transistor')"
    return None

def types_detail(types, category):
    out = []
    for t in types:
        m = re.match(r'^(\S+)(?: \(([^)]*)\))?$', t)
        base, ranks = m.group(1), m.group(2)
        d = {"type": t, "base": base}
        if ranks: d["ranks"] = [r.strip() for r in ranks.split(',')]
        if category == "Transistors":
            d["polarity"] = polarity(base)
        else:
            w = what.get(base, zener(base) if re.match(r'(MTZJ|UDZ)', base) else None)
            d["whatItIs"] = w
        out.append(d)
    return out

def cell(cid, category, types, bbox, package, pkgConf, pinCount, pinout, pins, plain, printed=None, numbersPrinted=False, note=None, extra=None, plainProv=None):
    c = collections.OrderedDict()
    c["id"] = cid
    c["types"] = types
    c["bbox"] = bbox
    c["package"] = package
    c["packageProvenance"] = {"kind": "derived", "confidence": pkgConf, "basis": "Shape and lead count of the outline drawing, plus general knowledge of the listed type numbers. The chart prints no package names."}
    c["pinCount"] = pinCount
    c["pinout"] = pinout
    c["numbersPrinted"] = numbersPrinted
    c["pins"] = pins
    if printed: c["printedText"] = printed
    c["plain"] = plain
    c["plainProvenance"] = plainProv or {"kind": "derived", "confidence": "high", "basis": "Restates the cell's drawing (see `pinout`) in everyday words; any safety remark is general practice."}
    if note: c["note"] = note
    c["typeDetails"] = types_detail(types, category)
    if extra: c.update(extra)
    c["src"] = src(bbox)
    return c

def corner_pins(n, kind):
    h = n // 2
    if kind == 'DIP':
        return [{"n": 1, "label": "1", "position": "near row, left end (the index-mark end)"},
                {"n": h, "label": str(h), "position": "near row, right end"},
                {"n": n, "label": str(n), "position": "far row, left end (directly behind pin 1)"}]
    if kind == 'SOP':
        return [{"n": 1, "label": "1", "position": "near row, left end (the index-mark end)"},
                {"n": h, "label": str(h), "position": "near row, right end"},
                {"n": h + 1, "label": str(h + 1), "position": "far row, right end"},
                {"n": n, "label": str(n), "position": "far row, left end (directly behind pin 1)"}]
def qfp_pins(sides):
    (b0, b1), (r0, r1), (t0, t1), (l0, l1) = sides
    return [{"n": b0, "label": str(b0), "position": "bottom side, left end (beside the index dot)"},
            {"n": b1, "label": str(b1), "position": "bottom side, right end"},
            {"n": r0, "label": str(r0), "position": "right side, bottom end"},
            {"n": r1, "label": str(r1), "position": "right side, top end"},
            {"n": t0, "label": str(t0), "position": "top side, right end"},
            {"n": t1, "label": str(t1), "position": "top side, left end"},
            {"n": l0, "label": str(l0), "position": "left side, top end"},
            {"n": l1, "label": str(l1), "position": "left side, bottom end"}]

DIP_PLAIN = "Find the pin-1 mark at one end of the chip (%s). Hold the chip with that end on the left and the legs pointing down. Pin 1 is the first leg of the row nearest you, at the marked end. Count along the near row to pin %d, then come back along the far row from pin %d to pin %d, so the highest-numbered pin is directly behind pin 1."
SOP_PLAIN = "This is a small surface-mount chip with legs on its two long sides. Find the pin-1 mark (%s) and hold the chip with the marked end on the left, looking down on the top. Pin 1 is the first leg of the near row at that end. Count along the near row to pin %d, then come back along the far row from pin %d to pin %d."
QFP_PLAIN = "This is a flat chip with legs on all four sides, drawn as seen from above (the printed side). The small dot in one corner marks pin 1. With the dot at the bottom left, pin 1 is the left-most leg on the bottom edge; count anticlockwise: along the bottom to pin %d, up the right-hand side from %d to %d, back along the top from %d to %d, and down the left-hand side from %d to %d."
IDX_ND = ("a half-round notch drawn in the left-hand end of the body and a small dot on the top beside pin 1", "a half-moon notch in the end of the body, usually with a small dot beside pin 1")
IDX_N = ("a half-round notch drawn in the left-hand end of the body", "a half-moon notch in the end of the body")
IDX_DIMPLE = ("a round dimple drawn on the top of the body near pin 1 (no end notch is drawn)", "a round dimple in the top surface near one corner")
IDX_BEVEL = ("no end notch is drawn; a bevel line is drawn along the near long edge of the top, i.e. the edge on the pin-1 side", "on this small package a sloping (bevelled) edge along the pin-1 side, and often a dot by pin 1")
def dip(cid, types, bbox, n, pkg, conf="high", note=None, idx=IDX_ND):
    return cell(cid, "ICs", types, bbox, pkg, conf, n,
                "Perspective view from above and in front. Index: %s. Corner pins numbered in the drawing: 1 (near row, left end), %d (near row, right end), %d (far row, left end). Pins therefore run 1…%d left to right along the near row and %d…%d right to left along the far row (anticlockwise seen from above)." % (idx[0], n // 2, n, n // 2, n // 2 + 1, n),
                corner_pins(n, 'DIP'), DIP_PLAIN % (idx[1], n // 2, n // 2 + 1, n), numbersPrinted=True, note=note, extra={"indexMark": idx[0]})
def sop(cid, types, bbox, n, pkg, conf="high", note=None, idx=IDX_N):
    return cell(cid, "ICs", types, bbox, pkg, conf, n,
                "Perspective view from above and in front. Index: %s. Corner pins numbered in the drawing: 1 (near row, left end), %d (near row, right end), %d (far row, right end), %d (far row, left end). Pins run anticlockwise seen from above." % (idx[0], n // 2, n // 2 + 1, n),
                corner_pins(n, 'SOP'), SOP_PLAIN % (idx[1], n // 2, n // 2 + 1, n), numbersPrinted=True, note=note, extra={"indexMark": idx[0]})
def qfp(cid, types, bbox, n, sides, pkg, conf="high", note=None):
    (b0, b1), (r0, r1), (t0, t1), (l0, l1) = sides
    return cell(cid, "ICs", types, bbox, pkg, conf, n,
                "Flat top view with the index dot in the bottom-left corner. Numbers printed at the ends of each side: bottom %d–%d (left to right), right %d–%d (bottom to top), top %d–%d (right to left), left %d–%d (top to bottom), i.e. anticlockwise from the dot." % (b0, b1, r0, r1, t0, t1, l0, l1),
                qfp_pins(sides), QFP_PLAIN % (b1, r0, r1, t0, t1, l0, l1), numbersPrinted=True, note=note)

REG_CAUTION = "A voltage regulator fitted or probed the wrong way round is destroyed at switch-on and can take other parts with it. Before soldering, check the lead order against the legend printed on the circuit board and the regulator's own data sheet."
ics = [
 cell("ic-01", "ICs", ["AN78N05"], [2708, 492, 286, 315],
      "3-lead moulded power package with one mounting hole (TO-126 style)", "medium", 3,
      "Drawn upright, front (moulded, marked) face toward the viewer, leads pointing down. Leads numbered 1, 2, 3 from left to right. Legend printed beside the drawing: 1:INPUT, 2:COMMON, 3:OUTPUT.",
      [{"n": 1, "label": "INPUT", "position": "left lead"}, {"n": 2, "label": "COMMON", "position": "centre lead"}, {"n": 3, "label": "OUTPUT", "position": "right lead"}],
      "Hold the part with its front face toward you and the legs pointing down. Left leg = input (the unregulated voltage goes in), middle leg = common (ground), right leg = output (the regulated +5 V comes out). " + REG_CAUTION,
      printed=["1:INPUT", "2:COMMON", "3:OUTPUT"], numbersPrinted=True),
 cell("ic-02", "ICs", ["NJM79M05FA", "NJM79M15FA"], [2994, 492, 302, 315],
      "TO-220F (fully moulded TO-220 with mounting hole), 3 leads", "high", 3,
      "Physical lead order (manufacturer's data, NJR NJM79M00FA TO-220F front view): marked face toward you, leads pointing down, left to right 1 COMMON, 2 INPUT, 3 OUTPUT. The service chart's drawing numbers the leads 3, 2, 1 from the left, which mirrors this; see pinoutAsPrinted and discrepancy.",
      [{"n": 1, "label": "COMMON", "position": "left lead (front view, leads down)"}, {"n": 2, "label": "INPUT", "position": "centre lead"}, {"n": 3, "label": "OUTPUT", "position": "right lead (front view, leads down)"}],
      "These are NEGATIVE regulators (−5 V and −15 V). Hold the part with its printed face toward you and the legs pointing down. From the left: common (ground), input, output. This is the maker's order. The manual's little drawing shows the legs the other way round (output on the left, common on the right); do not wire or probe from the drawing. " + REG_CAUTION,
      printed=["1:COMMON", "2:INPUT", "3:OUTPUT"], numbersPrinted=True,
      plainProv={"kind": "external", "confidence": "high", "url": "https://media.digikey.com/pdf/Data%20Sheets/NJR%20PDFs/NJM79M00%20Series.pdf#page=1", "basis": "New Japan Radio NJM79M00 data sheet, TO-220F package outline (local copy work/tmp/T22b-datasheets/njm79m.pdf, page 1): 1 COMMON, 2 IN, 3 OUT, numbered 1-2-3 from the left. Functions agree with the VIDEO schematic (pdfPage 60: IC202 NJM79M15FA, IC204 NJM79M05FA, IN on the −18.7 V / −9.8 V side)."},
      extra={"pinoutAsPrinted": "Drawn upright with the thick moulded body in front of the tab (i.e. seen from the front), leads pointing down. Leads numbered 3, 2, 1 from left to right (pin 1 is the RIGHT-hand lead in the drawing). Legend printed beside the drawing: 1:COMMON, 2:INPUT, 3:OUTPUT.",
             "pinsAsPrinted": [{"n": 1, "label": "COMMON", "position": "right lead as drawn"}, {"n": 2, "label": "INPUT", "position": "centre lead"}, {"n": 3, "label": "OUTPUT", "position": "left lead as drawn"}],
             "uncertain": True,
             "discrepancy": {"kind": "external", "confidence": "high",
                             "url": "https://media.digikey.com/pdf/Data%20Sheets/NJR%20PDFs/NJM79M00%20Series.pdf#page=1",
                             "printed": "Leads drawn 3-2-1 from the left with 1 COMMON, 2 INPUT, 3 OUTPUT: physically OUTPUT - INPUT - COMMON from the left (front view).",
                             "manufacturer": "NJR NJM79M00FA (TO-220F) front view, leads down: 1 COMMON, 2 INPUT, 3 OUTPUT from the left.",
                             "text": "The service chart's drawing is the mirror image of the manufacturer's physical lead order. The pin numbers and functions in the legend agree with the data sheet; the drawn positions do not. Use the data-sheet order: front view, leads down, left to right COMMON, INPUT, OUTPUT.",
                             "src": {"pdfPage": 53, "manualPage": "64", "bbox": [2994, 492, 302, 315]},
                             "alsoSee": "https://pccomponents.com/datasheets/NJRC-79M05A.pdf#page=1"},
             "caution": {"kind": "external", "confidence": "high", "url": "https://media.digikey.com/pdf/Data%20Sheets/NJR%20PDFs/NJM79M00%20Series.pdf#page=1",
                         "text": "The manual's drawing for NJM79M05FA / NJM79M15FA shows the leads mirrored. Wire and probe from the maker's order: printed face toward you, leads down, left to right 1 COMMON, 2 INPUT, 3 OUTPUT. Check against the board and the data sheet before fitting."}}),
 cell("ic-03", "ICs", ["NJM78M15FA"], [3296, 492, 292, 315],
      "TO-220F (fully moulded TO-220 with mounting hole), 3 leads", "high", 3,
      "Physical lead order (manufacturer's data, Nisshinbo/NJR NJM78M00FA TO-220F front view): marked face toward you, leads pointing down, left to right 1 INPUT, 2 COMMON (GND), 3 OUTPUT. The service chart draws the same physical order but numbers the leads 3-2-1 from the left, so its pin numbers 1 and 3 are interchanged; see pinoutAsPrinted and discrepancy.",
      [{"n": 1, "label": "INPUT", "position": "left lead (front view, leads down)"}, {"n": 2, "label": "COMMON", "position": "centre lead"}, {"n": 3, "label": "OUTPUT", "position": "right lead (front view, leads down)"}],
      "Positive +15 V regulator. With the printed face toward you and legs down, from the left: input, common (ground), output. In the maker's data that is pin 1, pin 2, pin 3. The manual's chart calls the left leg pin 3 and the right leg pin 1, so do not go by its pin numbers; go by position or function. " + REG_CAUTION,
      printed=["1: OUTPUT", "2: COMMON", "3: INPUT"], numbersPrinted=True,
      plainProv={"kind": "external", "confidence": "high", "url": "https://www.nisshinbo-microdevices.co.jp/en/pdf/datasheet/NJM78M00_E.pdf#page=1", "basis": "Nisshinbo (NJR) NJM78M00 data sheet, NJM78M00FA package (local copy work/tmp/T22b-datasheets/njm78m.pdf, page 1): 1 IN, 2 GND, 3 OUT. Functions agree with the VIDEO schematic (pdfPage 60: IC201 NJM78M15FA, IN on the 18.1 V side, OUT 14.7 V)."},
      extra={"pinoutAsPrinted": "Drawn upright with the thick moulded body in front of the tab (seen from the front), leads pointing down. Leads numbered 3, 2, 1 from left to right (pin 1 is the RIGHT-hand lead in the drawing). Legend printed beside the drawing: 1: OUTPUT, 2: COMMON, 3: INPUT.",
             "pinsAsPrinted": [{"n": 1, "label": "OUTPUT", "position": "right lead as drawn"}, {"n": 2, "label": "COMMON", "position": "centre lead"}, {"n": 3, "label": "INPUT", "position": "left lead as drawn"}],
             "discrepancy": {"kind": "external", "confidence": "high",
                             "url": "https://www.nisshinbo-microdevices.co.jp/en/pdf/datasheet/NJM78M00_E.pdf#page=1",
                             "printed": "1 OUTPUT, 2 COMMON, 3 INPUT, leads drawn 3-2-1 from the left: physically INPUT - COMMON - OUTPUT from the left (front view).",
                             "manufacturer": "NJM78M00FA (TO-220F): 1 IN, 2 GND, 3 OUT, numbered 1-2-3 from the left.",
                             "text": "The physical order in the chart agrees with the data sheet, but its pin numbers 1 and 3 are swapped. Where a pin number is used for testing or fitting, use the data-sheet numbering: pin 1 INPUT (left), pin 2 COMMON, pin 3 OUTPUT (right).",
                             "src": {"pdfPage": 53, "manualPage": "64", "bbox": [3296, 492, 292, 315]}},
             "caution": {"kind": "external", "confidence": "high", "url": "https://www.nisshinbo-microdevices.co.jp/en/pdf/datasheet/NJM78M00_E.pdf#page=1",
                         "text": "The manual numbers the NJM78M15FA leads 1 OUTPUT / 3 INPUT; the maker numbers them 1 INPUT / 3 OUTPUT. The physical positions agree (input left, output right, front view). Go by position or function, not by the manual's pin number."}}),
 cell("ic-04", "ICs", ["PQ05RF1"], [3588, 492, 294, 315],
      "TO-220 full-mould type with 4 leads", "high", 4,
      "Drawn upright with the moulded body in front of the tab (seen from the front), four leads pointing down. The left-most lead is marked 1 and the right-most 4. Legend printed beside the drawing: 1: VIN, 2: VO, 3: GND, 4: VC.",
      [{"n": 1, "label": "VIN", "position": "left-most lead"}, {"n": 2, "label": "VO", "position": "second from left (number not printed on the drawing)"},
       {"n": 3, "label": "GND", "position": "third from left (number not printed on the drawing)"}, {"n": 4, "label": "VC", "position": "right-most lead"}],
      "A 5 V regulator with four legs. With the body toward you and legs down, from the left: 1 = VIN (voltage in), 2 = VO (5 V out), 3 = GND (ground), 4 = VC (control: the amplifier's logic uses this leg to switch the 5 V output on and off). " + REG_CAUTION,
      printed=["1: VIN", "2: VO", "3: GND", "4: VC"], numbersPrinted=True),
 cell("ic-05", "ICs", ["NJM2068L-D", "NJM4556AL"], [3882, 492, 295, 315],
      "8-pin SIP (single in-line package: one row of 8 leads)", "high", 8,
      "Perspective view of the front face, leads pointing down. A round index mark is drawn on the front face at the left-hand end. The left-most lead is marked 1 and the right-most 8.",
      [{"n": 1, "label": "1", "position": "left end (beside the index mark)"}, {"n": 8, "label": "8", "position": "right end"}],
      "A chip with a single row of 8 legs. Hold it with the printed face toward you, legs down; the small mark on the body is at the left end. Pin 1 is the left-most leg and the pins count along to 8 at the right.", numbersPrinted=True),
 cell("ic-06", "ICs", ["µPC4570HA"], [4177, 492, 259, 315],
      "9-pin slim SIP (one row of 9 leads)", "high", 9,
      "Perspective view of the front face, leads pointing down; the top-left corner of the body is drawn chamfered (cut off). The left-most lead is marked 1 and the right-most 9.",
      [{"n": 1, "label": "1", "position": "left end (chamfered end)"}, {"n": 9, "label": "9", "position": "right end"}],
      "A chip with a single row of 9 legs. Hold it with the printed face toward you, legs down, cut-off corner at the left. Pin 1 is the left-most leg; count to 9 at the right.", numbersPrinted=True),
 cell("ic-07", "ICs", ["LB1641"], [4436, 492, 286, 315],
      "10-pin SIP (one row of 10 leads)", "high", 10,
      "Perspective view of the front face, leads pointing down; a notch is drawn in the left-hand end of the body. The left-most lead is marked 1 and the right-most 10.",
      [{"n": 1, "label": "1", "position": "left end (notched end)"}, {"n": 10, "label": "10", "position": "right end"}],
      "A chip with a single row of 10 legs. Hold it with the printed face toward you, legs down, notch at the left. Pin 1 is the left-most leg; count to 10 at the right.", numbersPrinted=True),
 dip("ic-08", ["MC14576CP", "MC14577CP"], [2708, 807, 287, 283], 8, "8-pin DIP (dual in-line package)"),
 dip("ic-09", ["TC74HCU04AP"], [2995, 807, 302, 283], 14, "14-pin DIP"),
 dip("ic-10", ["LC7824", "µPD4051BC", "µPD4053BC"], [3297, 807, 307, 283], 16, "16-pin DIP"),
 dip("ic-11", ["M35013-076SP"], [3604, 807, 327, 283], 20, "20-pin DIP (shrink type, closer lead spacing)", "medium"),
 dip("ic-12", ["LC7535"], [3931, 807, 351, 283], 22, "22-pin DIP", "medium"),
 dip("ic-13", ["TC9162AN", "TC9273N-004"], [4282, 807, 440, 283], 28, "28-pin DIP (shrink type, closer lead spacing)", "medium"),
 dip("ic-14", ["LC78211", "LC78213"], [2708, 1090, 357, 415], 30, "30-pin DIP (shrink type, closer lead spacing)", "medium", idx=IDX_N),
 dip("ic-15", ["HD6473257P10"], [3065, 1090, 480, 415], 64, "64-pin shrink DIP", "high", idx=IDX_DIMPLE),
 sop("ic-16", ["AK5391-VS", "UM61256FS-15Q"], [3545, 1090, 386, 321], 28, "28-pin SOP (small-outline surface-mount package)"),
 qfp("ic-17", ["LC75710NE"], [3931, 1090, 351, 410], 64, ((1, 16), (17, 32), (33, 48), (49, 64)), "64-pin QFP (quad flat package), 16 leads per side"),
 qfp("ic-18", ["PM4007A", "YSS249"], [4282, 1090, 440, 408], 100, ((1, 30), (31, 50), (51, 80), (81, 100)), "100-pin rectangular QFP, 30 leads on the long sides and 20 on the short sides",
     note="Two large circles are drawn on the top of the body (mould marks); the small circle in the bottom-left corner is the pin-1 index."),
 sop("ic-19", ["NJM2068MD-T1", "NJM2904M-T1", "NJM2904G-T1", "µPC4570G2"], [2708, 1505, 357, 253], 8, "8-pin SOP (surface-mount)", idx=IDX_BEVEL,
     note="The suffixes -T1 are tape-and-reel packing codes, not part of the electrical type."),
 sop("ic-20", ["TC74HC00AF", "TC74HC02AF-TP1", "TC74HCU04AF-TP1", "µPC4574G2"], [3065, 1505, 480, 253], 14, "14-pin SOP (surface-mount)",
     note="The suffixes -TP1 are tape-and-reel packing codes."),
 sop("ic-21", ["M5M51008BFP-55", "MSM27C131ZB"], [3545, 1411, 386, 310], 32, "32-pin SOP (surface-mount)"),
 qfp("ic-22", ["HD64F3337YF16"], [3931, 1500, 351, 545], 80, ((1, 20), (21, 40), (41, 60), (61, 80)), "80-pin QFP, 20 leads per side",
     note="Two large circles are drawn on the top of the body (mould marks); the small circle in the bottom-left corner is the pin-1 index."),
 qfp("ic-23", ["YSS214"], [4282, 1498, 440, 547], 128, ((1, 32), (33, 64), (65, 96), (97, 128)), "128-pin QFP, 32 leads per side",
     note="The bottom-left corner of the body is drawn chamfered, with the pin-1 index dot beside it."),
 sop("ic-24", ["TC4052BF", "TC74HC151AF", "TC74HC153AF", "TC74HC157AF"], [2708, 1758, 357, 290], 16, "16-pin SOP (surface-mount)"),
 sop("ic-25", ["AK4324-VF"], [3065, 1758, 480, 290], 24, "24-pin SOP (narrow-pitch surface-mount)", idx=IDX_ND),
 qfp("ic-26", ["YM3436DK"], [3545, 1721, 386, 325], 44, ((1, 11), (12, 22), (23, 33), (34, 44)), "44-pin QFP, 11 leads per side",
     note="The bottom-left corner of the body is drawn chamfered, with the pin-1 index dot beside it."),
]

TO92_NOTE = {"kind": "general", "confidence": "medium"}
VIEW_WARNING = "The sketch is a perspective drawing and does not state which face of the body (the flat printed face or the rounded back) is uppermost, so the left/right order when you hold the part cannot be taken from the drawing with certainty."
trs = [
 cell("tr-01", "Transistors", ["2SA933S (Q, R)", "2SC1740S (R, S)", "2SC2603 (E, F)", "2SD1915F (S, T)", "DTC114ES", "DTC143XS", "DTC144ES"], [2709, 2155, 381, 324],
      "small leaded plastic transistor, three leads in a row (TO-92 class; ROHM calls its version SPT)", "medium", 3,
      "Drawn lying on its side, body at the upper right, the three parallel leads running down to the lower left. The lead ends are labelled, from the upper (farther) lead to the lower (nearer) lead: B, C, E, collector in the middle.",
      [{"n": 1, "label": "B", "position": "upper / farther lead as drawn"}, {"n": 2, "label": "C", "position": "middle lead"}, {"n": 3, "label": "E", "position": "lower / nearer lead as drawn"}],
      "Small three-legged transistors. As drawn, the middle leg is the collector (C); the base (B) and emitter (E) are the two outer legs. For most parts in this family, when you look at the flat printed face with the legs pointing down, the order from the left is E – C – B. If in doubt, a multimeter on diode test will show two junctions meeting at the base leg.",
      plainProv={"kind": "general", "confidence": "medium", "basis": "The E-C-B order quoted is the makers' usual order for these families, not something the chart states; see viewNote / standardOrder."},
      extra={"viewNote": dict(TO92_NOTE, text=VIEW_WARNING + " The drawn order B-C-E agrees with the makers' usual order for these types (emitter, collector, base from the left when you face the flat printed side with the leads down) if the sketch shows the part with its rounded back uppermost."),
             "standardOrder": {"kind": "general", "confidence": "medium", "text": "E – C – B, left to right, facing the flat (printed) side with the leads pointing down. Well established for the ROHM types 2SA933S, 2SC1740S and DTC114ES / DTC143XS / DTC144ES (where E = GND, C = OUT, B = IN); assumed, not checked, for 2SC2603 and 2SD1915F."}}),
 cell("tr-02", "Transistors", ["2SA1037K (Q, R, S)", "2SC2412K (Q, R, S)", "2SC3326 (A, B)", "DTA143ES", "DTA144EK"], [3090, 2155, 389, 324],
      "3-lead surface-mount mini-mould package (SOT-23 / SC-59 class)", "high", 3,
      "Drawn from above at an angle: a small rectangular body with one lead on the far side, labelled C, and two leads on the near side, labelled B (left / nearer the viewer) and E (right).",
      [{"n": 1, "label": "C", "position": "the single lead, on its own side of the body"}, {"n": 2, "label": "B", "position": "left lead of the pair (viewed from above with the pair toward you)"}, {"n": 3, "label": "E", "position": "right lead of the pair"}],
      "Tiny surface-mount transistors with three solder tabs. The tab that is alone on one side is the collector (C). Turn the part so the two-tab side faces you, looking down on the top: left tab = base (B), right tab = emitter (E).",
      note="The chart lists DTA143ES in this surface-mount cell. In ROHM's type numbering the final 'S' normally means the leaded SPT package (like DTC114ES / DTC143XS / DTC144ES in the first cell) and 'K' the surface-mount one (general knowledge, confidence medium); the parts list (pdfPage 77, Q4 'TR.DGT DTA143ES') puts it on a board whose neighbouring transistors are leaded types. So the real DTA143ES is probably the leaded outline of the first cell, not this one; check the part on the board.",
      extra={"uncertain": True, "uncertainItem": "DTA143ES, printed in this cell, but probably belongs with the leaded outline (see note)."}),
 cell("tr-03", "Transistors", ["2SA970 (GR, BL)", "2SA1015 (Y)", "2SC535 (A, B, C)", "2SC1145 (O, Y)", "2SC1815 (Y)", "2SC2240 (GR, BL)", "2SC2705 (O, Y)", "2SC2878 (A, B)"], [3479, 2155, 472, 324],
      "small leaded plastic transistor, three leads in a row (TO-92 / TO-92MOD class)", "high", 3,
      "Drawn lying on its side, body at the upper right, the three parallel leads running down to the lower left. The lead ends are labelled, from the upper (farther) lead to the lower (nearer) lead: E, C, B, collector in the middle. (Note: the outer labels are the other way round from the first cell.)",
      [{"n": 1, "label": "E", "position": "upper / farther lead as drawn"}, {"n": 2, "label": "C", "position": "middle lead"}, {"n": 3, "label": "B", "position": "lower / nearer lead as drawn"}],
      "Small three-legged transistors, mostly Toshiba types. The middle leg is the collector (C). Looking at the flat printed face with the legs pointing down, the order from the left is E – C – B (emitter, collector, base).",
      plainProv={"kind": "general", "confidence": "medium", "basis": "The E-C-B order quoted is the makers' usual order for these families; the chart's sketch agrees with it if it is drawn flat-face-up (see viewNote / standardOrder)."},
      note="'2SC1145 (O, Y)' is what the chart prints, but the parts list has no 2SC1145: it lists '2SA1145 O,Y' (for example Q327 and Q328 on pdfPage 68), which is the PNP partner of the 2SC2705 printed two lines below. The chart entry is therefore almost certainly a misprint for 2SA1145 (derived, confidence medium-high). Transcribed as printed.",
      extra={"uncertain": True, "uncertainItem": "2SC1145 (O, Y): legible, but very probably a misprint for 2SA1145 (O, Y).",
             "viewNote": dict(TO92_NOTE, text=VIEW_WARNING + " The drawn order E-C-B agrees with Toshiba's usual order (emitter, collector, base from the left when you face the flat printed side with the leads down) if the sketch shows the part with its flat face uppermost."),
             "standardOrder": {"kind": "general", "confidence": "medium", "text": "E – C – B, left to right, facing the flat (printed) side with the leads pointing down. Well established for 2SA970, 2SA1015, 2SC1815, 2SC2240, 2SC2705 (and 2SA1145) and 2SC2878; assumed for 2SC535."}}),
 cell("tr-04", "Transistors", ["2SK246 (Y)"], [3951, 2155, 271, 324],
      "small leaded plastic package, three leads in a row (TO-92)", "high", 3,
      "Drawn standing upright, leads pointing down, with what appears to be the flat face toward the viewer (left-front) and the rounded side to the right. Leads labelled from left to right: S, G, D.",
      [{"n": 1, "label": "S", "position": "left lead as drawn"}, {"n": 2, "label": "G", "position": "middle lead"}, {"n": 3, "label": "D", "position": "right lead as drawn"}],
      "This is a field-effect transistor (FET), so its legs are called source (S), gate (G) and drain (D) instead of emitter, base and collector. As drawn, with the legs down: left = source, middle = gate, right = drain.",
      extra={"viewNote": dict(TO92_NOTE, confidence="low", text="Which face is toward the viewer is judged from the shading of a very small sketch; treat the left/right sense as probable, not certain, and confirm with the part's data sheet.")}),
 cell("tr-05", "Transistors", ["2SA1708 (S, T)", "2SC4488 (S, T)"], [2709, 2479, 245, 334],
      "small moulded power transistor without a mounting hole, flat body with a stepped top edge, 3 leads", "low", 3,
      "Drawn upright, broad front face toward the viewer, leads pointing down. Leads labelled from left to right: E, C, B.",
      [{"n": 1, "label": "E", "position": "left lead"}, {"n": 2, "label": "C", "position": "centre lead"}, {"n": 3, "label": "B", "position": "right lead"}],
      "Medium-size transistors with a flat body. Front face toward you, legs down: left = emitter, middle = collector, right = base."),
 cell("tr-06", "Transistors", ["2SC1846 (S)"], [2954, 2479, 246, 334],
      "TO-126 style moulded power transistor with one mounting hole, 3 leads", "medium", 3,
      "Drawn upright, front face (with the mounting hole) toward the viewer, leads pointing down. Leads labelled from left to right: E, C, B.",
      [{"n": 1, "label": "E", "position": "left lead"}, {"n": 2, "label": "C", "position": "centre lead"}, {"n": 3, "label": "B", "position": "right lead"}],
      "A small power transistor with a screw hole. Front face toward you, legs down: left = emitter, middle = collector, right = base."),
 cell("tr-07", "Transistors", ["2SA1837", "2SB1375", "2SC4793", "2SD2396 (J, K)"], [3200, 2479, 344, 334],
      "TO-220 fully-moulded (insulated) power transistor with mounting hole, 3 leads", "high", 3,
      "Drawn upright with the thick moulded body in front of the tab (seen from the front), leads pointing down. Leads labelled from left to right: B, C, E.",
      [{"n": 1, "label": "B", "position": "left lead"}, {"n": 2, "label": "C", "position": "centre lead"}, {"n": 3, "label": "E", "position": "right lead"}],
      "Driver-size power transistors with a screw hole in the tab. Body toward you, legs down: left = base, middle = collector, right = emitter."),
 cell("tr-08", "Transistors", ["2SA1694 (O, P, Y)", "2SC4467 (O, P, Y)"], [3544, 2479, 309, 334],
      "TO-3P class large power transistor with mounting hole, 3 leads", "high", 3,
      "Drawn upright, front face toward the viewer, leads pointing down. Leads labelled from left to right: B, C, E.",
      [{"n": 1, "label": "B", "position": "left lead"}, {"n": 2, "label": "C", "position": "centre lead"}, {"n": 3, "label": "E", "position": "right lead"}],
      "Large output-stage transistors that bolt to the heatsink. Front (printed) face toward you, legs down: left = base, middle = collector, right = emitter. The metal back of this kind of package is normally connected to the collector, which is why an insulating washer is used against the heatsink."),
 cell("tr-09", "Transistors", ["2SA1943 (O, R)", "2SC5200 (O, R)"], [3853, 2479, 369, 334],
      "TO-3P(L) class extra-large power transistor with mounting hole and side notches, 3 leads", "high", 3,
      "Drawn upright, front face toward the viewer, leads pointing down. Leads labelled from left to right: B, C, E.",
      [{"n": 1, "label": "B", "position": "left lead"}, {"n": 2, "label": "C", "position": "centre lead"}, {"n": 3, "label": "E", "position": "right lead"}],
      "The biggest output transistors in the amplifier. Front (printed) face toward you, legs down: left = base, middle = collector, right = emitter. They sit on the power-amplifier supply rails (the schematic prints about +47.7 V / −47.6 V on the main, centre and rear output stages at idle): never touch or probe them with the amplifier plugged in unless you are trained to work on live equipment, and remember the big supply capacitors stay charged after switch-off."),
]
dio = [
 cell("di-01", "Diodes", ["1SR139-400", "1SS133", "1SS270A", "AK04", "MA185", "MTZJ2.0B", "MTZJ5.1B", "MTZJ6.8B", "MTZJ11.0B", "MTZJ12.0C", "MTZJ15.0B", "MTZJ27.0B", "MTZJ30.0D", "RB441Q-40"], [2713, 2914, 440, 318],
      "axial-lead diode (cylindrical body with a wire lead at each end)", "high", 2,
      "A cylindrical body with a black band near one end and a wire lead out of each end. The lead at the banded end is labelled Cathode; the lead at the plain end is labelled Anode. Two small diode symbols are drawn beside it (an ordinary diode and a Zener diode), lined up the same way as the body.",
      [{"n": 1, "label": "Anode", "position": "lead at the plain end"}, {"n": 2, "label": "Cathode", "position": "lead at the end with the band"}],
      "A diode lets current flow one way only: in at the anode, out at the cathode. The painted band on the body always marks the cathode end. Fit a replacement with its band the same way round as the old one (the board is usually printed with a matching band).",
      printed=["Anode", "Cathode"],
      note="The type numbers are printed in two columns inside the one cell: 1SR139-400, 1SS133, 1SS270A, AK04, MA185 on the left; the eight MTZJ Zener types and RB441Q-40 on the right. One drawing serves them all."),
 cell("di-02", "Diodes", ["1SS355", "UDZ4.7BTE-17", "UDZS5.1BTE-17", "UDZS6.8BTE-17"], [3153, 2914, 362, 318],
      "2-terminal surface-mount mini-mould diode (SOD-323 class)", "medium", 2,
      "A small rectangular body with a black band across one end, drawn with a lead out of each end. The lead at the banded end is labelled Cathode; the lead at the plain end is labelled Anode.",
      [{"n": 1, "label": "Anode", "position": "terminal at the plain end"}, {"n": 2, "label": "Cathode", "position": "terminal at the end with the band"}],
      "Tiny surface-mount diodes. As with the larger ones, the band (a printed line on the top) marks the cathode end.",
      printed=["Anode", "Cathode"],
      note="The chart prints 'UDZS5.1BTE-17' and 'UDZS6.8BTE-17' (with an S) but 'UDZ4.7BTE-17' (without). The parts list prints all three without the S: 'UDZ 6.8BTE-17 6.8V', 'UDZ 4.7BTE-17 4.7V', 'UDZ 5.1BTE-17 5.1V' (pdfPage 64, D2, D3, D101). Transcribed as printed here. 'TE-17' is a tape-and-reel packing code."),
 cell("di-03", "Diodes", ["KV1851-TL"], [3515, 2914, 210, 318],
      "3-lead surface-mount mini-mould package (SOT-23 class)", "high", 3,
      "Flat top view of a 3-lead mini-mould body: one lead at the top centre, two leads at the bottom (left and right). Inside the outline a variable-capacitance diode symbol is drawn on a line from the top lead to the bottom-LEFT lead: the capacitor/bar (cathode) end is toward the top lead and the triangle's base (anode) end toward the bottom-left lead. Nothing is drawn to the bottom-right lead. No lead names or numbers are printed.",
      [{"n": 1, "label": "cathode (by the drawn symbol)", "position": "single lead, top centre"}, {"n": 2, "label": "anode (by the drawn symbol)", "position": "bottom-left lead"}, {"n": 3, "label": "no connection drawn", "position": "bottom-right lead"}],
      "A special diode used as a voltage-controlled capacitor (for tuning a clock oscillator, for example). It is in the same tiny three-tab package as the surface-mount transistors, but only two of the tabs are used.",
      note="The anode/cathode assignment is read from the direction of the small symbol drawn inside the outline (derived, confidence medium); the chart prints no words for this cell. '-TL' is a tape-and-reel packing code.",
      extra={"uncertain": True, "uncertainItem": "Lead functions are inferred from a small drawn symbol, not printed as text."}),
 cell("di-04", "Diodes", ["S1NB20"], [3725, 2914, 288, 318],
      "4-pin DIP bridge rectifier", "high", 4,
      "A low rectangular block with a bevelled end, standing on four short pins (two per long side), seen from above and in front. '+' and '−' are marked on the top face. Three pins are visible and labelled: '~' on the pin at the left (bevelled) end, '+' on the near front pin, '−' on the pin at the right end. The fourth pin is hidden behind the body and not labelled.",
      [{"n": 1, "label": "~", "position": "visible pin at the left (bevelled) end"}, {"n": 2, "label": "+", "position": "near front pin, below the '+' mark on the top"},
       {"n": 3, "label": "−", "position": "pin at the right end, below the '−' mark on the top"}, {"n": 4, "label": "(not shown; by elimination the second '~')", "position": "hidden pin"}],
      "A bridge rectifier turns AC from a transformer winding into DC. It has four legs: two marked '~' take the AC in (either way round), '+' is the positive DC output and '−' the negative DC output. The same marks are moulded on the top of the real part; use those.",
      printed=["+", "−", "~", "+", "−"],
      note="The identity of the hidden fourth pin (the second AC input) is by elimination (a bridge has two '~' pins), not printed.",
      extra={"numberingNote": "The n values here are just the order in which the pins are described; the chart prints no pin numbers for this part."}),
 cell("di-05", "Diodes", ["D3SBA20", "D15XB20", "RBA-406B"], [4013, 2914, 342, 318],
      "4-lead single-in-line bridge rectifier (flat body with a mounting hole)", "high", 4,
      "A flat upright body with a hole near the top and one top corner cut off (at the left as drawn), four leads in a row pointing down. Leads labelled from left to right: +, ~, ~, −.",
      [{"n": 1, "label": "+", "position": "left lead (cut-corner end)"}, {"n": 2, "label": "~", "position": "second lead"}, {"n": 3, "label": "~", "position": "third lead"}, {"n": 4, "label": "−", "position": "right lead"}],
      "The larger bridge rectifiers for the power supplies. Front face toward you, legs down, cut-off corner at the left: '+' (positive DC out), then the two '~' legs (AC in from the transformer), then '−' (negative DC out). These sit directly on the main supply: discharge the reservoir capacitors and unplug the amplifier before touching them.",
      printed=["+", "~", "~", "−"],
      extra={"numberingNote": "The n values are the left-to-right order as drawn; the chart prints no pin numbers for this part."}),
]

data = collections.OrderedDict()
data["_doc"] = (
    "The semiconductor outline chart 'PIN CONNECTION DIAGRAM／半導体外形図' printed on the right half of pdfPage 53 (the left half of the sheet is PRINTED CIRCUIT BOARD VIDEO (7)(8)(9), "
    "covered by another task). The sheet's printed page number is 'E-64/J-62' (English manual page 64, Japanese page 62), recorded as manualPage \"64\". "
    "Shape: `title`, then `groups` = ICs / Transistors / Diodes exactly as the chart divides them; each group has `cells`, one per outline drawing, in reading order (left to right, top to bottom). "
    "Per cell: `types` = every type number printed in the cell, exactly as printed, including the rank letters in brackets; `bbox` = the cell's ruled box on the page (px, 300 dpi, from the detected rule lines); "
    "`package` = my identification of the outline (derived; the chart prints no package names; see `packageProvenance`); `pinCount`; `pinout` = the lead identification exactly as drawn, in words; "
    "`pins` = the leads/pins that the drawing actually labels, with `label` as printed and `position` describing where that lead is in the drawing: EXCEPT cells ic-02 and ic-03 (NJM79M05FA/15FA, NJM78M15FA), where the chart is wrong: there `pins` / `pinout` give the manufacturer's physical front-view order and numbering (kind external, see plainProvenance), and the printed drawing is kept in `pinsAsPrinted` / `pinoutAsPrinted` with a `discrepancy` object citing both sources. "
    "IMPORTANT: `pins[].n` is a printed pin number only where `numbersPrinted` is true (regulators, SIP/DIP/SOP/QFP ICs). For transistors and diodes the chart prints letters/words, not numbers, and `n` is merely the order in which `pinout` lists the leads. "
    "Fields added beyond the task schema: `id`; `numbersPrinted`; `printedText` (legend strings printed beside a drawing); `plain` (beginner how-to-find-the-pins text, kind general/derived); "
    "`typeDetails` (per type: `base` type without rank, `ranks`, and for transistors `polarity` from the JIS/ROHM type-number prefix, labelled once per group in `polarityProvenance`, and for ICs and diodes `whatItIs`, each labelled kind general or derived with confidence (null where I could not identify the part with confidence); "
    "these are NOT printed in the chart, and the IC-data section and parts list remain the authority on what a part does); `viewNote` / `standardOrder` (general-knowledge cross-check of lead order where the perspective sketch is ambiguous); "
    "`indexMark` (how pin 1 is marked in a DIP/SOP drawing), `plainProvenance`, `numberingNote`, `caution`, `uncertain`, `uncertainItem`; group-level `heading`, `headingSrc`, `bbox`, `howToRead`; top-level `rankLetters`, `beginner`, `technician`, `doubts`. "
    "Characters: µ is written for the micro sign in µPC… / µPD… exactly as the chart prints it; the minus sign of bridge rectifiers is written −."
)
data["_task"] = "T04"
data["_pages"] = [53]
data["title"] = {"text": "PIN CONNECTION DIAGRAM／半導体外形図",
                 "translation": {"kind": "general", "confidence": "high", "text": "The Japanese half of the title, 半導体外形図, means 'semiconductor outline drawings'."},
                 "printedPage": "E-64/J-62",
                 "src": src([2700, 298, 1350, 86])}
data["beginner"] = {
    "kind": "general", "confidence": "high",
    "text": "Semiconductors, that is transistors, diodes and integrated circuits (ICs, 'chips'), only work if every leg goes to the right place, and nothing on the part itself tells you which leg is which. This chart is the key. Each box shows a sketch of one body shape, the type numbers used in this amplifier that come in that shape, and how its legs are identified: by number for ICs (you only need to find pin 1, the rest follow in order), by letter for transistors (B = base, C = collector, E = emitter; for the one FET, S = source, G = gate, D = drain), and by Anode / Cathode or + / − / ~ for diodes and bridge rectifiers. Use it when you measure a part in the circuit, when you compare a suspect part with the schematic, and above all before you solder in a replacement. A few entries in this chart look wrong or are ambiguous (see `doubts`), so for anything in the power supply or output stage double-check against the board markings and the part's data sheet."
}
data["technician"] = {
    "kind": "derived", "confidence": "high", "basis": "Summary of the chart as transcribed below.",
    "text": "26 IC outlines (TO-126/TO-220F regulators with function legends, SIP8/9/10, DIP8–DIP64, SOP8–SOP32, QFP44/64/80/100/128; QFPs drawn top view, pin 1 at the bottom-left index, anticlockwise), 9 transistor outlines (two TO-92 families drawn with opposite outer-lead labels: ROHM-style group B-C-E as drawn, Toshiba group E-C-B as drawn; SOT-23 class with C on the single-lead side; 2SK246 S-G-D; small power E-C-B; TO-220 full-pack, TO-3P and TO-3P(L) B-C-E from the front) and 5 diode outlines (axial and SOD-323-class with banded cathode, SOT-23 varicap, DIP and SIP bridges). Rank suffixes in brackets are hFE (or IDSS) classes. Known anomalies (checked against the NJR/Nisshinbo data sheets): NJM79M05FA/15FA drawn lead positions mirrored (use 1 COMMON, 2 IN, 3 OUT from the left, front view); NJM78M15FA pin numbers 1 and 3 swapped (data sheet 1 IN, 2 GND, 3 OUT from the left); '2SC1145' is almost certainly 2SA1145; DTA143ES listed under the SMD outline; UDZS vs UDZ spelling."
}
data["rankLetters"] = {
    "kind": "general", "confidence": "high",
    "text": "The letters in brackets after a transistor type, (Q, R), (GR, BL), (O, Y), (S, T), (J, K) and so on, are the maker's gain classes ('hFE rank'; for the FET 2SK246 the letter is its drain-current class). Each maker uses its own letters. The chart lists the classes Yamaha accepts for that type; the parts list shows the same letters. A replacement should carry one of the listed letters, and transistors working as a matched pair should have the same letter."
}
data["groups"] = [
    collections.OrderedDict([("category", "ICs"), ("heading", "● ICs"), ("headingSrc", src([2700, 438, 110, 40])), ("bbox", [2706, 490, 2018, 1560]),
        ("howToRead", {"kind": "general", "confidence": "high",
                       "text": "ICs are identified by pin number. Every package has a pin-1 mark (a notch or dimple at one end, a dot, or a cut-off corner) and the pins are counted from there anticlockwise as you look down on the top of the chip. The drawings print only the first and last number of each row or side. The four voltage regulators at the top left are the exception: they have three or four legs and the chart prints what each leg does."}),
        ("cells", ics)]),
    collections.OrderedDict([("category", "Transistors"), ("heading", "● Transistors"), ("headingSrc", src([2700, 2093, 251, 42])), ("bbox", [2707, 2153, 1517, 662]),
        ("polarityProvenance", {"kind": "general", "confidence": "high", "basis": "typeDetails[].polarity is not printed in the chart. It follows from the Japanese (JIS) type-number prefix (2SA/2SB = PNP, 2SC/2SD = NPN, 2SK = N-channel FET) and from ROHM's naming of resistor-equipped transistors (DTA = PNP, DTC = NPN). For the probable misprint '2SC1145' the polarity shown is that of the type as printed (NPN); the 2SA1145 actually in the parts list is PNP."}),
        ("howToRead", {"kind": "general", "confidence": "high",
                       "text": "Transistor legs are named by letter: B = base (the control input), C = collector, E = emitter. The one field-effect transistor uses S = source, G = gate, D = drain. Type numbers beginning 2SA or 2SB are PNP types, 2SC or 2SD are NPN types, 2SK is an N-channel FET; DTA… / DTC… are PNP / NPN transistors with bias resistors built in (so they do not test like a plain transistor on a multimeter). The upright drawings of the larger packages show the front (printed) face with the legs pointing down."}),
        ("cells", trs)]),
    collections.OrderedDict([("category", "Diodes"), ("heading", "● Diodes"), ("headingSrc", src([2709, 2867, 163, 31])), ("bbox", [2711, 2912, 1646, 322]),
        ("howToRead", {"kind": "general", "confidence": "high",
                       "text": "A diode has an anode and a cathode; current flows from anode to cathode. The band on the body marks the cathode. Bridge rectifiers contain four diodes and have four legs: two AC inputs marked ~, and the DC outputs marked + and −."}),
        ("cells", dio)]),
]
data["doubts"] = [
    {"cell": "ic-02", "item": "NJM79M05FA / NJM79M15FA lead positions mirrored", "severity": "safety-relevant",
     "note": "Legend '1:COMMON 2:INPUT 3:OUTPUT' with leads drawn 3-2-1 from the left gives OUTPUT-INPUT-COMMON from the left, the mirror image of the NJR NJM79M00FA data sheet (COMMON-INPUT-OUTPUT, 1-2-3 from the left). `pins` holds the data-sheet order; the drawing is kept in pinsAsPrinted / pinoutAsPrinted."},
    {"cell": "ic-03", "item": "NJM78M15FA pin numbers 1 and 3 interchanged", "severity": "safety-relevant",
     "note": "Legend '1: OUTPUT 2: COMMON 3: INPUT' with leads drawn 3-2-1: physical order correct (INPUT-COMMON-OUTPUT from the left), but the NJM78M00FA data sheet numbers them 1 IN, 2 GND, 3 OUT. `pins` holds the data-sheet numbering; the print is kept in pinsAsPrinted / pinoutAsPrinted."},
    {"cell": "tr-03", "item": "2SC1145 (O, Y)", "severity": "probable misprint",
     "note": "Clearly printed '2SC1145', but the parts list has only '2SA1145 O,Y' (checked in the image of pdfPage 68, Q327/Q328; OCR finds 2SA1145 on pdfPages 67–68 and 2SC1145 nowhere). Almost certainly 2SA1145 (PNP)."},
    {"cell": "tr-02", "item": "DTA143ES under the surface-mount outline", "severity": "probable misplacement",
     "note": "ROHM 'ES' types are normally leaded (SPT); the parts list calls it 'TR.DGT DTA143ES' (pdfPage 77, Q4). It probably belongs with the leaded outline of tr-01."},
    {"cell": "tr-01, tr-03", "item": "viewing side of the two TO-92 sketches", "severity": "ambiguity",
     "note": "The two small-transistor sketches label the outer leads in opposite orders (B-C-E and E-C-B). The labels themselves are clearly legible; what the sketches do not make certain is which face of the body is uppermost. Both agree with the makers' usual E-C-B (flat face toward you, leads down) if the first is drawn round-side-up and the second flat-side-up. Collector is the centre lead in both."},
    {"cell": "tr-04", "item": "2SK246 view", "severity": "ambiguity", "note": "S-G-D left to right as drawn; the facing side is judged from a tiny sketch."},
    {"cell": "di-02", "item": "UDZS5.1BTE-17 / UDZS6.8BTE-17", "severity": "spelling difference",
     "note": "Chart prints UDZS…, parts list (pdfPage 64) prints UDZ ….  Transcribed as printed."},
    {"cell": "di-03", "item": "KV1851-TL lead functions", "severity": "inferred", "note": "No words printed; anode/cathode read from the direction of the drawn varicap symbol."},
    {"cell": "ic-01", "item": "AN78N05 package name", "severity": "minor", "note": "The outline (rectangular moulded body, one hole, 3 leads) is identified as TO-126 style from the sketch only."},
    {"cell": "all", "item": "whatItIs / polarity / package", "severity": "provenance", "note": "These fields are general knowledge or derived from other pages, not printed in the chart; each carries its own kind/confidence."}
]

# ------------------------------------------------------------------ checks + write
n_types = sum(len(c["types"]) for g in data["groups"] for c in g["cells"])
ids = [c["id"] for g in data["groups"] for c in g["cells"]]
assert len(ids) == len(set(ids))
for g in data["groups"]:
    for c in g["cells"]:
        for td in c["typeDetails"]:
            if g["category"] == "Transistors": assert td["polarity"], td
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(data, open(OUT, 'w'), ensure_ascii=False, indent=2)
print('wrote', OUT)
for g in data["groups"]: print(g["category"], 'cells', len(g["cells"]), 'types', sum(len(c["types"]) for c in g["cells"]))
print('total types', n_types)
