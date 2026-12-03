#!/usr/bin/env python3
"""T02: build data/manual/internal-view.json (pdfPage 8 top, manual page 6)."""
import json, os
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
PG = {"pdfPage": 8, "manualPage": 6}
def src(b=None):
    d = dict(PG)
    if b: d["bbox"] = [int(v) for v in b]
    return d
LY = [639, 693, 747, 800, 854, 907, 961, 1015, 1068, 1122, 1175, 1230]   # centre y of each legend line
def legend_bbox(i): return [1568, LY[i] - 27, 400, 54]

C = [
 dict(n=1, label="P.C.B. VIDEO (6)", at=[553, 432], target=[553, 645],
  where="Rear left corner, just inside the rear panel and directly behind the power transformer.",
  beginner="The mains-power entry board. The power cord arrives here, and this board passes mains electricity on, through the power relay, to the big power transformer. Most of it (the cord inlet, fuses, relay contacts and the primary of the small standby transformer) is at full mains voltage, which can kill, so treat it as the most dangerous board in the unit. It also carries a separate low-voltage part: the standby transformer's 11.3 V AC secondary, its rectifier and the relay-control circuit. Those are isolated from the mains but sit right next to it on the same board, so the whole assembly must be treated as hazardous. Never touch it while the plug is in the wall socket. Despite the word VIDEO in its name it has nothing to do with pictures.",
  technician="AC primary board. The PCB drawing on pdfPage 52 labels its connections FROM: POWER CORD, FROM: VOLTAGE SELECTOR, TO / FROM: POWER TRANSFORMER, TO: VIDEO (7), TO: VIDEO (8), TO: FUNCTION, and shows separate artwork for J, U, C / R, T / G / A, B models (CB101: Except J, CB102: J only).",
  basis="Connection labels printed beside P.C.B. VIDEO (6) on pdfPage 52; position read from the leader line on this drawing.", confidence="medium"),
 dict(n=2, label="P.C.B. MAIN (2)", at=[813, 432], target=[813, 593],
  where="Along the inside of the rear panel, left of centre, behind the row of loudspeaker terminals.",
  beginner="The loudspeaker terminal board. The terminals you clamp the speaker wires into are mounted on it. It carries the full amplified power on its way out to the speakers, so a burnt track or a cracked solder joint here makes one speaker cut out or go silent.",
  technician="Speaker terminal board. The PCB drawing on pdfPage 50 labels terminal groups FRONT R/L, REAR R/L, MAIN R/L and CENTER A/B (TE551, TE552), slide switch SW303 marked A OR B ↔ A + B, output coils L304 to L307, and TO: MAIN (1).",
  basis="Labels printed beside P.C.B. MAIN (2) on pdfPage 50.", confidence="high"),
 dict(n=3, label="P.C.B. VIDEO (1)", at=[942, 432], target=[961, 730],
  where="Standing on edge and running forward from the rear panel, right of centre, between the right-hand heat sink and the centre of the chassis.",
  beginner="A video socket and switching board. Video sockets on the rear panel are mounted on it, and it chooses which video source is passed on to the TV. If one video input gives no picture while the others work, start here.",
  technician="Video jack / selector board. The PCB drawing on pdfPage 50 labels jacks MONITOR OUT, DVD/VCR3 OUT/IN, VCR2 OUT/IN, VCR1 OUT/IN, TV/DBS and LD on it, and connections TO: FUNCTION, FROM: VIDEO (2), FROM: TONE CON (6), FROM: VIDEO (3). (VIDEO (2) and VIDEO (4) carry further video jacks with the same names; which of them is composite and which is S-video is for the PCB / schematic sections to state.)",
  basis="Labels printed beside P.C.B. VIDEO (1) on pdfPage 50.", confidence="medium"),
 dict(n=4, label="P.C.B. DSP (5)", at=[1135, 432], target=[1161, 617],
  where="Rear right, behind the rear panel, between the VIDEO (1) board and the upright DSP boards on the right-hand side.",
  beginner="The audio socket board. The rows of phono (RCA) sockets on the rear panel for ordinary analog audio are mounted on it: PHONO, CD, TUNER, the two tape / MD record and play pairs, and the six EXTERNAL DECODER INPUT sockets: MAIN L/R, SUB WOOFER, CENTER and SURROUND L/R. Those six are inputs: they receive the outputs of an external 5.1-channel decoder. They are not the PRE OUT outputs, which are a separate group on another board. Crackling or a dead channel on one analog input often comes from these sockets.",
  technician="Analog audio jack board. The PCB drawing on pdfPage 43 labels AUDIO SIGNAL R/L jacks PHONO, CD, TUNER, MD/TAPE1 PLAY and REC, TAPE2 PLAY and REC, MAIN, SUB WOOFER / CENTER, SURROUND, and connections FROM: FUNCTION, FROM: TONE CON (6), FROM: TONE CON (5). It carries no DSP chips despite its name.",
  basis="Labels printed beside P.C.B. DSP (5) on pdfPage 43.", confidence="high"),
 dict(n=5, label="P.C.B. DSP (1)", at=[1193, 432], target=[1219, 624],
  where="Standing on edge along the right-hand side of the chassis, running from the rear panel forward. Its outline is drawn with dashed lines because it is hidden under the right upper frame.",
  beginner="The main digital board, the computer part of the amplifier. The digital input sockets (coaxial and optical) are mounted on it, and it holds the chips that decode digital surround sound and create the DSP sound-field effects. Faults that only appear with digital sources, or only when a DSP program is switched on, point to this board.",
  technician="Main digital / DSP board. The PCB drawing on pdfPage 44 labels COAXIAL and OPTICAL jack groups (including AC-3 RF, LD, CD, TV/DBS, DVD/VCR3) and connections FROM: FUNCTION, FROM VIDEO (3), FROM: DSP (2). Removed together with DSP (2) in disassembly procedure 4 after taking off the right upper frame.",
  basis="Labels printed beside P.C.B. DSP (1) on pdfPage 44; dashed outline on this drawing; Fig. 2 on pdfPage 9.", confidence="medium"),
 dict(n=6, label="P.C.B. DSP (2)", at=[1270, 432], target=[1242, 735],
  where="Far right, on the outer side of the DSP (1) board, part-way back from the rear panel. Also drawn dashed (hidden under the right upper frame).",
  beginner="A small add-on board that plugs into the main digital board. Its connector signals are nearly all named DTS, so it is the DTS decoder: the part that turns a DTS digital soundtrack into separate speaker channels. If Dolby Digital works but DTS does not, suspect this board or its connector.",
  technician="DTS decoder daughter board. The PCB drawing on pdfPage 43 shows IC301 (80-pin), IC302, IC303, IC304 and crystal XL301, with connector signals DTS03, DTS02, DTS01, BCK, WCK, DTSI, GNDD, VCC, DTSBD, PINIT, MODC, MODB, MODA, /DRST, /HREQ, /SS, SCLK, MISO, MOSI, DTS, and the label FROM: DSP (1).",
  basis="Connector signal names printed beside P.C.B. DSP (2) on pdfPage 43; the function is my inference from those names.", confidence="medium"),
 dict(n=7, label="P.C.B. MAIN (3)", at=[471, 1503], target=[472, 1235],
  where="Far left, towards the front, standing on edge just inside the left side frame. The leader ends on the thin upright strip at the left edge of the chassis.",
  beginner="The main power supply board. It turns the low-voltage AC from the power transformer into the high DC voltages that feed the power amplifiers, and stores that energy in very large capacitors. Those capacitors can hold a dangerous charge for a long time after the amplifier is unplugged, so treat this board as live until you have checked it with a meter. It also has the fuses and the connector for the cooling fan.",
  technician="Power amplifier supply board. The PCB drawing on pdfPage 49 shows fuses F101 / F102, rectifiers D101 / D102, four large reservoir capacitors C111 to C114, the fan connector (FROM: FAN), FROM: POWER TRANSFORMER, FROM: DSP (3), TO: MAIN (1), the IMPEDANCE SELECTOR (MAIN 8Ω ↔ MAIN 4Ω) wiring on U, R, T, A, B models, and TO: DSP (6) on the C model only; the J model has its own artwork. Removed in disassembly procedure 5 after taking off the left side frame.",
  basis="Labels printed beside P.C.B. MAIN (3) on pdfPage 49; Fig. 3 on pdfPage 9.", confidence="medium"),
 dict(n=8, label="FAN", at=[558, 1503], target=[559, 1033],
  where="Front left quarter of the chassis, immediately in front of the power transformer.",
  beginner="The cooling fan. It moves air through the amplifier when the inside gets hot. A fan that never runs lets the amplifier overheat and shut down; a fan with worn bearings rattles or whines.",
  technician="Cooling fan, wired to P.C.B. MAIN (3) (the PCB drawing on pdfPage 49 labels a connector FROM: FAN). The only callout on this drawing that is not a circuit board.",
  basis="Leader line on this drawing; FROM: FAN label on pdfPage 49.", confidence="medium"),
 dict(n=9, label="P.C.B. VIDEO (5)", at=[813, 1503], target=[815, 971],
  where="Centre of the chassis between the two finned heat sinks, against the left-hand one. It is the smaller rectangle drawn over the larger MAIN (1) board.",
  beginner="The power amplifier board for the two FRONT effect speakers (the extra front pair used by the DSP sound fields, 35 W each). Its power transistors are bolted to the left heat sink. Two of the seven idling-current trimmers are on this board. Despite its name it handles audio power, not video.",
  technician="Front effect channel power amplifier. The PCB drawing on pdfPage 51 labels IDLING CURRENT ADJ. (FRONT Lch) and (FRONT Rch) and FROM: MAIN (1); the Test Point drawing on pdfPage 10 shows VR301 / R339 and VR302 / R350 inside this board's outline, and the adjustment table calls them VR301 / VR302 (VIDEO P.C.B.).",
  basis="Labels beside P.C.B. VIDEO (5) on pdfPage 51; Test Point drawing and adjustment table on pdfPage 10; rated power from the specifications on pdfPage 5.", confidence="high"),
 dict(n=10, label="P.C.B. VIDEO (3)", at=[900, 1503], target=[900, 1223],
  where="Across the front of the chassis, just behind the front panel. Seen from above it is the long thin strip running left to right in front of the heat sinks; it stands on edge on the sub chassis.",
  beginner="A low-voltage power supply board. It takes AC from the power transformer and makes the small, steady DC voltages (such as 5 V and ±15 V) that the video, digital and tone-control circuits run on. If several unrelated sections stop working at once, check the voltages from this board first. Despite its name it is a power supply, not a video circuit.",
  technician="Regulated low-voltage supply board. The PCB drawing on pdfPage 51 shows FROM: POWER TRANSFORMER, rectifiers D201 / D202, large reservoir capacitors, six heat-sinked regulators along one edge: three three-terminal NJM regulators (IC201 NJM78M15FA, IC202 NJM79M15FA, IC204 NJM79M05FA) and three four-pin PQ05RF1 regulators (IC203, IC205, IC206) whose fourth lead VC is an on/off control input, so a missing 5 V rail can be a control-signal problem rather than a dead regulator (schematic pdfPage 60, parts list pdfPage 77, pin chart pdfPage 53), output connector pins marked +5D1, +5D2, -5V, -15, +15, and TO: VIDEO (1), TO: DSP (1), TO: VIDEO (4), TO: TONE CON (4), FROM: TONE CON (1). Reached in disassembly procedure 6 by releasing the sub chassis.",
  basis="Labels printed beside P.C.B. VIDEO (3) on pdfPage 51; Fig. 4 on pdfPage 9.", confidence="medium"),
 dict(n=11, label="P.C.B. MAIN (1)", at=[973, 1503], target=[974, 1034],
  where="Centre of the chassis, lying flat between and under the two finned heat sinks.",
  beginner="The main power amplifier board. It holds the circuits that produce the loud signals for the main left and right, centre and rear (surround) speakers, 110 W each. The big output transistors along its two long edges are bolted to the heat sinks. Five of the seven idling-current trimmers are on this board.",
  technician="Main / centre / rear power amplifier board. The PCB drawing on pdfPage 48 labels IDLING CURRENT ADJ. (Lch), (Rch), (CENTER), (REAR Lch), (REAR Rch) and connections FROM: FUNCTION, TO: MAIN (2), TO: MAIN (3), TO: VIDEO (5), FROM: MAIN (4); the Test Point drawing on pdfPage 10 locates VR301 to VR305 and the 0.22 Ω emitter resistors on it.",
  basis="Labels beside P.C.B. MAIN (1) on pdfPage 48; Test Point drawing on pdfPage 10; rated power from pdfPage 5.", confidence="high"),
 dict(n=12, label="P.C.B. FUNCTION", at=[1142, 1503], target=[1163, 1031],
  where="Standing on edge, right of centre, running from front to back between the right-hand heat sink and the DSP boards. Its front end reaches the front panel.",
  beginner="The analog audio control board. It selects the input, sets the volume and routes the analog audio between the socket boards, the tone controls, the digital section and the power amplifiers. The VOLUME control is mounted at its front end. Faults that affect every source, such as no sound at all or a volume control that does nothing, lead here.",
  technician="Input selector / volume / signal routing board. The PCB drawing on pdfPages 45 and 46 labels VOLUME at one end and connections FROM: VIDEO (9), VIDEO (1), DSP (1), VIDEO (6), MAIN (1), DSP (5), DSP (3), TONE CON (1), TONE CON (4).",
  basis="Labels printed beside P.C.B. FUNCTION on pdfPage 45; leader line on this drawing.", confidence="medium",
  note="The leader line runs up the left edge of a narrow outline and hooks right at its top to meet the heavy vertical line at x≈1163; target is that meeting point. The heavy line is the board seen edge-on."),
]
callouts = []
for i, c in enumerate(C):
    o = {"n": c["n"], "label": c["label"], "at": c["at"], "target": c["target"],
         "side": "top" if c["n"] <= 6 else "bottom",
         "where": c["where"], "beginner": c["beginner"], "technician": c["technician"],
         "kind": "derived", "basis": c["basis"], "confidence": c["confidence"],
         "src": src(legend_bbox(i))}
    if "note" in c: o["note"] = c["note"]
    callouts.append(o)

doc = {
 "_doc": ("The INTERNAL VIEW drawing at the top of pdfPage 8 (manual page 6): a line drawing of the chassis seen from above with the top cover removed, with twelve numbered callouts and a printed key. "
          "callouts[].n and label are printed (label is verbatim from the key). at = centre of the numbered black bullet on the drawing. "
          "Fields beyond the sketch: target = the point where that bullet's leader line ends, i.e. the part itself (use this to place a hotspot on the board); side = whether the bullet sits above or below the drawing; "
          "where = position in the chassis in words; src.bbox = the line in the printed key. beginner / technician / where are my explanations (kind derived, with basis and confidence); "
          "the manual prints only the number and the name. viewingAssumption states how left / right / front / rear are used. unlabelled[] lists large parts that are drawn but have no callout. boardNaming explains Yamaha's board names."),
 "_task": "T02",
 "_pages": [8],
 "title": "INTERNAL VIEW",
 "titleSrc": src([280, 300, 560, 60]),
 "figure": {"pdfPage": 8, "manualPage": 6, "bbox": [425, 405, 870, 1125],
            "description": "Top view of the chassis with the top cover off. The rear panel with its sockets and speaker terminals is at the top of the drawing; the front panel with its two knobs is at the bottom. Six callout bullets (1 to 6) stand above the drawing and six (7 to 12) below it, each joined to its part by a thin leader line."},
 "key": {"bbox": [1568, 612, 400, 646], "pdfPage": 8, "description": "Printed list of the twelve callout numbers and names, to the right of the drawing."},
 "viewingAssumption": {
   "text": "You are looking straight down into the amplifier. The bottom edge of the drawing is the front panel and the top edge is the rear panel, so left and right in the drawing are the same as left and right when you stand in front of the amplifier. All 'where' descriptions use left / right as seen from the front.",
   "kind": "derived",
   "basis": "The two knobs at the bottom edge and the jacks at the top edge of the drawing; disassembly procedure 5 removes the 'left side frame' to reach MAIN (3) (callout 7, drawn on the left) and procedure 4 removes the 'right upper frame' to reach DSP (1) and (2) (callouts 5 and 6, drawn on the right).",
   "confidence": "high"},
 "callouts": callouts,
 "unlabelled": [
   {"name": "Power transformer", "bbox": [455, 685, 200, 310],
    "beginner": "The large block on the left is the power transformer, the heaviest part of the amplifier. It converts mains voltage into the lower voltages the circuits use. It is not numbered on the drawing.",
    "kind": "derived", "basis": "Shape and position on the drawing; several PCB drawings carry FROM: POWER TRANSFORMER labels.", "confidence": "medium", "src": src([455, 685, 200, 310])},
   {"name": "Heat sink (left)", "bbox": [668, 668, 110, 520],
    "beginner": "The column of horizontal fins left of centre is a heat sink: a finned aluminium block that carries heat away from the power transistors bolted to it. It gets hot in use.",
    "kind": "derived", "basis": "Finned outline on the drawing; the same outline appears on the Test Point drawing (pdfPage 10).", "confidence": "high", "src": src([668, 668, 110, 520])},
   {"name": "Heat sink (right)", "bbox": [1026, 668, 105, 520],
    "beginner": "The matching column of fins right of centre is the second heat sink, for the power transistors on the other edge of the main amplifier board.",
    "kind": "derived", "basis": "Finned outline on the drawing.", "confidence": "high", "src": src([1026, 668, 105, 520])},
   {"name": "Front panel and knobs", "bbox": [425, 1320, 870, 115],
    "beginner": "The thick bar across the bottom of the drawing is the front panel; the two shapes sticking out below it are the two knobs that disassembly procedure 3 tells you to pull off.",
    "kind": "derived", "basis": "Drawing; 'Remove 2 knobs' in disassembly procedure 3.", "confidence": "medium", "src": src([425, 1320, 870, 115])},
   {"name": "Rear panel sockets and terminals", "bbox": [430, 505, 860, 70],
    "beginner": "The row of small shapes across the top edge is the rear panel with its sockets and speaker terminals seen from above.",
    "kind": "derived", "basis": "Drawing.", "confidence": "medium", "src": src([430, 505, 860, 70])}],
 "boardNaming": {
   "text": "Yamaha gives each circuit board the name of the board assembly it belongs to (MAIN, VIDEO, DSP, FUNCTION) plus a number in brackets for the individual piece. The name tells you which assembly, and so which page of the parts list, a board belongs to; it does not reliably tell you what the board does. In this amplifier VIDEO (6) is the mains input board, VIDEO (5) is a power amplifier, VIDEO (3) is a power supply and DSP (5) is an analog audio socket board.",
   "kind": "derived",
   "basis": "Comparison of the names in this key with the connection labels on the PCB drawings (pdfPages 43 to 52) and the parts-list headings P.C.B. FUNCTION / MAIN / DSP / VIDEO (pdfPages 63 to 77).",
   "confidence": "medium"},
 "notOnThisDrawing": {
   "text": "Boards named elsewhere in the manual but without a callout here include DSP (3), DSP (4), DSP (6), MAIN (4), VIDEO (2), VIDEO (4), VIDEO (7), VIDEO (8), VIDEO (9) and the TONE CON boards.",
   "kind": "derived", "basis": "Board names found on the PCB pages (pdfPages 42 to 53) compared with this key.", "confidence": "medium"},
}
out = os.path.join(ROOT, 'data', 'manual', 'internal-view.json')
json.dump(doc, open(out, 'w'), ensure_ascii=False, indent=2)
print(out, len(callouts), 'callouts')
items = []
for c in callouts:
    items.append({'label': str(c['n']), 'at': c['at']}); items.append({'label': 't%d' % c['n'], 'at': c['target'], 'color': '#3cb44b'})
    items.append({'label': 'k%d' % c['n'], 'bbox': c['src']['bbox'], 'color': '#f58231'})
items.append({'label': 'fig', 'bbox': doc['figure']['bbox'], 'color': '#4363d8'})
items.append({'label': 'title', 'bbox': doc['titleSrc']['bbox'], 'color': '#4363d8'})
for u in doc['unlabelled']: items.append({'label': u['name'], 'bbox': u['bbox'], 'color': '#911eb4'})
json.dump(items, open(os.path.join(ROOT, 'work', 'tmp', 'T02-ov8b.json'), 'w'))
