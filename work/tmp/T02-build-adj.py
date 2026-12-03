#!/usr/bin/env python3
"""T02: build data/manual/adjustments.json (pdfPage 10, manual page 8)."""
import json, os
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
PG = {"pdfPage": 10, "manualPage": 8}
def src(b=None):
    d = dict(PG)
    if b: d["bbox"] = [int(v) for v in b]
    return d
RX, RW = 277, 1825            # table x extent
ROWY = {"MAIN L": (768, 817), "MAIN R": (818, 867), "CENTER": (868, 917), "REAR L": (918, 967), "REAR R": (968, 1017), "FRONT L": (1018, 1067), "FRONT R": (1068, 1116)}
def rowsrc(k): y0, y1 = ROWY[k]; return src([RX, y0, RW, y1 - y0])

WW = {"partNo": "HZ003050", "description": "R.WW", "value": "0.22Ω 5W", "meaning": "single wire-wound resistor, two legs"}
MP = {"partNo": "VJ787600", "description": "R.MTL.PLAT", "value": "0.22Ω+0.22 5W", "meaning": "two 0.22 Ω metal-plate resistors in one body with three legs (shared centre leg)"}
TR330 = {"partNo": "VJ692700", "description": "VR.TRIM", "value": "B330Ω"}
TR470 = {"partNo": "VJ692800", "description": "VR.TRIM", "value": "B470Ω"}

rows = [
 {"item": "MAIN L", "itemMeaning": "Main (front) left speaker channel, 110 W.",
  "testPoint": "Between terminals of R333, or R394, at both ends", "testRefs": ["R333", "R394"], "measureAcross": "both ends",
  "testPlain": "Put the meter probes on the two legs of resistor R333. You may use R394 instead; either one will do.",
  "adjust": "VR304", "adjustBoard": "MAIN P.C.B.", "adjustPrinted": "VR304 (MAIN P.C.B.)", "boardInInternalView": "P.C.B. MAIN (1)",
  "rating": "2.5mV~6mV", "ratingMin_mV": 2.5, "ratingMax_mV": 6, "ratingCellSharedWith": ["MAIN R"],
  "location": "Left-hand heat sink side, towards the rear: VR304 is the rearmost trimmer on the left; R333 and R394 are just in front of it.",
  "parts": {"testResistors": {"refs": ["R333", "R394"], **WW, "partsListPage": [68, 69]}, "trimmer": {"ref": "VR304", **TR330, "partsListPage": 69}},
  "schematic": {"pdfPage": 61, "note": "R394 is in the emitter lead of the NPN output transistor and R333 in the emitter lead of the PNP one; both are marked 5P0.22. VR304 (B330) sits beside bias transistor Q326."}},
 {"item": "MAIN R", "itemMeaning": "Main (front) right speaker channel, 110 W.",
  "testPoint": "Between terminals of R334, or R393, at both ends", "testRefs": ["R334", "R393"], "measureAcross": "both ends",
  "testPlain": "Put the meter probes on the two legs of resistor R334. You may use R393 instead.",
  "adjust": "VR303", "adjustBoard": "MAIN P.C.B.", "adjustPrinted": "VR303 (MAIN P.C.B.)", "boardInInternalView": "P.C.B. MAIN (1)",
  "rating": "2.5mV~6mV", "ratingMin_mV": 2.5, "ratingMax_mV": 6, "ratingCellSharedWith": ["MAIN L"],
  "location": "Right-hand heat sink side, towards the rear: VR303 is the rearmost trimmer on the right; R393 and R334 are just in front of it.",
  "parts": {"testResistors": {"refs": ["R334", "R393"], **WW, "partsListPage": [68, 69]}, "trimmer": {"ref": "VR303", **TR330, "partsListPage": 69}},
  "schematic": {"pdfPage": 61, "note": "Labelled IDLING CURRENT ADJ. (MAIN R ch) on the schematic."}},
 {"item": "CENTER", "itemMeaning": "Centre speaker channel, 110 W.",
  "testPoint": "Between terminals of R455, at the center and one end", "testRefs": ["R445"], "testRefsPrinted": ["R455"], "testRefsCorrected": ["R445"], "measureAcross": "center and one end",
  "testPlain": "Use R445, the three-legged resistor beside VR305. Put one meter probe on its centre leg and the other on either outer leg. The printed table calls this resistor R455, which is a misprint: R455 is an unrelated 4.7 kΩ resistor (see note).",
  "uncertain": True,
  "note": "The table prints R455 (checked at 2x). The Test Point drawing and its inset on the same page both print R445. The schematic (pdfPage 61) shows R445 as the 5P0.22X2 emitter resistor of the centre output stage next to VR305, and R455 as an ordinary 4.7K resistor; the parts list (pdfPage 69) has R445 = VJ787600 0.22Ω+0.22 5W. So R455 in the table is a misprint for R445.",
  "adjust": "VR305", "adjustBoard": "MAIN P.C.B.", "adjustPrinted": "VR305 (MAIN P.C.B.)", "boardInInternalView": "P.C.B. MAIN (1)",
  "rating": "2.5mV~6mV", "ratingMin_mV": 2.5, "ratingMax_mV": 6, "ratingCellSharedWith": [],
  "location": "Right-hand heat sink side, in the middle: R445 with VR305 just in front of it.",
  "parts": {"testResistors": {"refs": ["R445"], **MP, "partsListPage": [69]}, "trimmer": {"ref": "VR305", **TR330, "partsListPage": 69}},
  "schematic": {"pdfPage": 61, "note": "Labelled IDLING CURRENT ADJ. (CENTER); R445 is marked 5P0.22X2."}},
 {"item": "REAR L", "itemMeaning": "Rear (surround) left speaker channel, 110 W.",
  "testPoint": "Between terminals of R551, at the center and one end", "testRefs": ["R511"], "testRefsPrinted": ["R551"], "testRefsCorrected": ["R511"], "measureAcross": "center and one end",
  "testPlain": "Use R511, the three-legged resistor beside MAIN VR301. Put one meter probe on its centre leg and the other on either outer leg. The printed table calls this resistor R551, which is a misprint (see note).",
  "uncertain": True,
  "note": "The table prints R551 (checked at 2x). The Test Point drawing and its inset both print R511. The schematic (pdfPage 61) shows R511 as the 5P0.22X2 emitter resistor of the REAR L output stage with VR301, and the parts list (pdfPage 69) has R511 = VJ787600 0.22Ω+0.22 5W; I found no R551 in the OCR of the schematics or parts list. So R551 in the table is a misprint for R511.",
  "adjust": "VR301", "adjustBoard": "MAIN P.C.B.", "adjustPrinted": "VR301 (MAIN P.C.B.)", "boardInInternalView": "P.C.B. MAIN (1)",
  "rating": "2.5mV~6mV", "ratingMin_mV": 2.5, "ratingMax_mV": 6, "ratingCellSharedWith": ["REAR R"],
  "location": "Left-hand heat sink side, nearest the front panel: VR301 with R511 beside it. Do not confuse it with the other VR301 on the VIDEO board further back.",
  "parts": {"testResistors": {"refs": ["R511"], **MP, "partsListPage": [69]}, "trimmer": {"ref": "VR301", **TR330, "partsListPage": 69}},
  "schematic": {"pdfPage": 61, "note": "Labelled IDLING CURRENT ADJ. (REAR L ch); R511 is marked 5P0.22X2."}},
 {"item": "REAR R", "itemMeaning": "Rear (surround) right speaker channel, 110 W.",
  "testPoint": "Between terminals of R517, at the center and one end", "testRefs": ["R517"], "measureAcross": "center and one end",
  "testPlain": "Put one meter probe on the centre leg of three-legged resistor R517 and the other probe on either outer leg.",
  "adjust": "VR302", "adjustBoard": "MAIN P.C.B.", "adjustPrinted": "VR302 (MAIN P.C.B.)", "boardInInternalView": "P.C.B. MAIN (1)",
  "rating": "2.5mV~6mV", "ratingMin_mV": 2.5, "ratingMax_mV": 6, "ratingCellSharedWith": ["REAR L"],
  "location": "Right-hand heat sink side, nearest the front panel: R517 with VR302 beside it. Do not confuse it with the other VR302 on the VIDEO board.",
  "parts": {"testResistors": {"refs": ["R517"], **MP, "partsListPage": [69]}, "trimmer": {"ref": "VR302", **TR330, "partsListPage": 69}},
  "schematic": {"pdfPage": 61}},
 {"item": "FRONT L", "itemMeaning": "Front effect left speaker channel (the extra front pair used by the DSP sound fields), 35 W.",
  "testPoint": "Between terminals of R339, at the center and one end", "testRefs": ["R339"], "measureAcross": "center and one end",
  "testPlain": "Put one meter probe on the centre leg of three-legged resistor R339 and the other probe on either outer leg.",
  "adjust": "VR301", "adjustBoard": "VIDEO P.C.B.", "adjustPrinted": "VR301 (VIDEO P.C.B.)", "boardInInternalView": "P.C.B. VIDEO (5)",
  "rating": "2.5mV~6mV", "ratingMin_mV": 2.5, "ratingMax_mV": 6, "ratingCellSharedWith": ["FRONT R"],
  "location": "On the smaller board between the heat sinks (left-hand side), rear half: VR301 with R339 just in front of it.",
  "parts": {"testResistors": {"refs": ["R339"], **MP, "partsListPage": [77]}, "trimmer": {"ref": "VR301", **TR470, "partsListPage": 77}},
  "schematic": {"pdfPage": 60, "bbox": [3050, 1130, 1100, 800], "note": "VIDEO (5) section of the schematic, upper of the two front-amp stages: VR301 (B470) beside bias transistor Q305, R339 marked 5P0.22X2 between output transistors Q310C (C4467) and Q310A (A1694). The printed label IDLING CURRENT ADJ. (FRONT L ch) sits below the stage with a leader line up to VR301."}},
 {"item": "FRONT R", "itemMeaning": "Front effect right speaker channel, 35 W.",
  "testPoint": "Between terminals of R350, at the center and one end", "testRefs": ["R350"], "measureAcross": "center and one end",
  "testPlain": "Put one meter probe on the centre leg of three-legged resistor R350 and the other probe on either outer leg.",
  "adjust": "VR302", "adjustBoard": "VIDEO P.C.B.", "adjustPrinted": "VR302 (VIDEO P.C.B.)", "boardInInternalView": "P.C.B. VIDEO (5)",
  "rating": "2.5mV~6mV", "ratingMin_mV": 2.5, "ratingMax_mV": 6, "ratingCellSharedWith": ["FRONT L"],
  "location": "On the smaller board between the heat sinks (left-hand side), front half: VR302 with R350 just in front of it.",
  "parts": {"testResistors": {"refs": ["R350"], **MP, "partsListPage": [77]}, "trimmer": {"ref": "VR302", **TR470, "partsListPage": 77}},
  "schematic": {"pdfPage": 60, "bbox": [3050, 1850, 1100, 800], "note": "VIDEO (5) section of the schematic, lower of the two front-amp stages: VR302 (B470) beside bias transistor Q307, R350 marked 5P0.22X2 between output transistors Q314C (C4467) and Q314A (A1694). The printed label IDLING CURRENT ADJ. (FRONT R ch) sits below the stage with a leader line up to VR302."}},
]
for r in rows:
    r["idleCurrent_mA"] = {"min": 11.4, "max": 27.3, "kind": "derived", "basis": "Ohm's law on the printed rating across one 0.22 Ω resistor (value from the parts list): 2.5 mV ÷ 0.22 Ω and 6 mV ÷ 0.22 Ω.", "confidence": "high"}
    r["partsKind"] = "derived"; r["partsBasis"] = "Parts list rows read from the image (pdfPages 68, 69, 77) and schematics pdfPage 61 (MAIN / CENTER / REAR) and pdfPage 60 (FRONT)."
    r["src"] = rowsrc(r["item"])

def lab(text, at, symbolAt, typ, rot, board, channel, **kw):
    d = {"text": text, "at": at, "symbolAt": symbolAt, "type": typ, "textRotation": rot, "board": board, "channel": channel}
    d.update(kw); return d
M1, V5 = "P.C.B. MAIN (1)", "P.C.B. VIDEO (5)"
labels = [
 lab("VR304", [785, 1876], [750, 1909], "trimmer", 0, M1, "MAIN L"),
 lab("R333", [848, 1976], [785, 1978], "resistor", 0, M1, "MAIN L"),
 lab("R394", [848, 2007], [785, 2006], "resistor", 0, M1, "MAIN L"),
 lab("VR301", [781, 2064], [783, 2094], "trimmer", 0, V5, "FRONT L", note="Inside the outlined smaller board. The adjustment table calls it VR301 (VIDEO P.C.B.)."),
 lab("R339", [772, 2181], [765, 2209], "resistor", 0, V5, "FRONT L", terminals=[[736, 2209], [765, 2209], [794, 2209]]),
 lab("VR302", [785, 2350], [782, 2383], "trimmer", 0, V5, "FRONT R", note="Inside the outlined smaller board. The adjustment table calls it VR302 (VIDEO P.C.B.)."),
 lab("R350", [781, 2448], [779, 2419], "resistor", 0, V5, "FRONT R", terminals=[[750, 2419], [779, 2419], [808, 2419]]),
 lab("VR301", [728, 2550], [757, 2545], "trimmer", 270, M1, "REAR L", note="Outside (in front of) the outlined smaller board. The adjustment table calls it VR301 (MAIN P.C.B.)."),
 lab("R511", [825, 2537], [794, 2532], "resistor", 270, M1, "REAR L", terminals=[[794, 2503], [794, 2532], [794, 2562]], note="The adjustment table prints R551 for this channel."),
 lab("VR303", [1060, 1835], [1057, 1908], "trimmer", 270, M1, "MAIN R"),
 lab("R393", [996, 1966], [1006, 2034], "resistor", 270, M1, "MAIN R", uncertain=True, note="R393 and R334 are drawn as two small symbols side by side at about (1006, 2034) and (1025, 2034). I take the left one as R393 because its label is directly above it; the drawing does not make this explicit."),
 lab("R334", [1051, 2025], [1025, 2034], "resistor", 270, M1, "MAIN R", uncertain=True, note="See R393: which of the two adjacent symbols is R334 is not explicit; taken as the right-hand one."),
 lab("R445", [990, 2167], [1019, 2168], "resistor", 270, M1, "CENTER", terminals=[[1019, 2138], [1019, 2167], [1019, 2197]], note="The adjustment table prints R455 for this channel."),
 lab("VR305", [1052, 2266], [1056, 2231], "trimmer", 0, M1, "CENTER"),
 lab("R517", [988, 2527], [1017, 2532], "resistor", 270, M1, "REAR R", terminals=[[1017, 2502], [1017, 2532], [1017, 2561]]),
 lab("VR302", [1056, 2525], [1055, 2596], "trimmer", 270, M1, "REAR R", note="Outside the outlined smaller board. The adjustment table calls it VR302 (MAIN P.C.B.)."),
]

beginner = (
 "What this adjustment is. Each of the seven speaker channels ends in a pair of large output transistors bolted to a heat sink. One of the pair pushes current into the speaker and the other pulls it back. "
 "If each transistor switched fully off while the other was working, there would be a tiny gap every time the signal passed through zero, and that gap is heard as a gritty, harsh edge on quiet sounds (crossover distortion). "
 "To avoid the gap, a small steady current is kept flowing through both transistors all the time, even in silence. That standing current is the idling current (also called bias or quiescent current). "
 "A small adjustable resistor, called a trimmer and labelled VR on the board, sets it for each channel.\n\n"
 "Why it is measured in millivolts. You cannot easily put a current meter inside the amplifier, so the manual uses a part that is already there. "
 "In series with each output transistor is a resistor of very low value, 0.22 Ω (an emitter resistor). Any current through a resistor produces a small voltage across it, so measuring that voltage tells you the current: current = voltage ÷ resistance. "
 "The manual's limits of 2.5 mV to 6 mV across 0.22 Ω mean roughly 11 mA to 27 mA.\n\n"
 "What goes wrong if it is off. Too low (near 0 mV): the channel still plays, but quiet passages can sound rough. Too high: the transistors and the heat sink run hot with no music playing, parts age quickly, and in the worst case the current keeps climbing as the parts heat up (thermal runaway) until the transistors fail or the amplifier shuts itself down to protect itself. "
 "A reading that will not come into range, jumps about, or keeps rising is a fault to repair, not something to adjust away.\n\n"
 "When it is needed. Not as routine maintenance. Check it after replacing output or driver transistors, a trimmer or the bias parts of a channel, or when one channel runs noticeably hotter than the others.\n\n"
 "How to do it safely. This is done with the cover off and the amplifier switched on, so mains voltage and DC supplies of about 48 V either side of ground (nearly 100 V between them) are exposed close to where you work. Treat every bare metal part inside as live. "
 "If you have never worked inside live mains equipment, have someone experienced do it. The order below adds bench precautions to the manual's table (the manual itself gives only the warm-up condition and the limits). "
 "1) With the amplifier unplugged, remove the top cover (Disassembly procedure 1). Before you touch anything inside, measure the DC voltage across the big reservoir capacitors and wait until it has fallen close to 0 V: they stay charged after unplugging. "
 "2) Use a multimeter on its lowest DC voltage range (it must show tenths of a millivolt) and fit insulated clip probes. With the power off and the capacitors discharged, clip them onto the test resistor for one channel: R333 or R394 (MAIN L) or R334 or R393 (MAIN R) across both legs; for CENTER R445, REAR L R511, REAR R R517, FRONT L R339 and FRONT R R350, the centre leg and one outer leg. The printed table says R455 and R551 for CENTER and REAR L; those are misprints for R445 and R511. Make sure the clips cannot touch each other or anything else. "
 "3) Turn the volume fully down and make sure nothing is playing. Plug in and switch on while watching the meter. "
 "4) Check it straight away, before any warm-up: if the reading stays at 0 mV, climbs quickly, or is far above 6 mV, switch off and unplug at once. That channel has a fault, or a clip is in the wrong place. Find and repair it before you touch any trimmer. "
 "5) If the reading is steady and sensible, leave the amplifier on with no signal for 10 minutes, as the manual says, and keep an eye on the meter: the reading drifts as the amplifier warms up, and the limits apply to a warm, silent amplifier. "
 "6) Read the meter. If it is between 2.5 mV and 6 mV, leave the trimmer alone. If not, turn that channel's trimmer very slowly with a small insulated screwdriver; a tiny movement changes the reading a lot. Somewhere near the middle of the range, around 4 mV, is a sensible target. "
 "7) Switch off, unplug and check the capacitors are discharged again before you move the clips to the next channel. Repeat for all seven, then go round once more, because the channels on one heat sink warm each other. "
 "Keep one hand away from the chassis, do not let the screwdriver slip, and remember the heat sinks get hot.")

technician = (
 "Seven bias trimmers, one per power amplifier channel. Precondition: 10 minutes after power ON, no signal. Measure DC mV across one 0.22 Ω emitter resistor and set 2.5 mV to 6 mV (≈ 11.4 to 27.3 mA per output device). "
 "MAIN L/R: single wire-wound resistors, either one, across both ends (L: R333 or R394 → VR304; R: R334 or R393 → VR303). "
 "CENTER, REAR L/R, FRONT L/R: three-terminal 0.22 Ω + 0.22 Ω metal-plate resistors, measured from the centre terminal to either end, i.e. across one half ('A or B' in the inset) (CENTER: R445 → VR305; REAR L: R511 → VR301; REAR R: R517 → VR302; FRONT L: R339 → VR301 on VIDEO (5); FRONT R: R350 → VR302 on VIDEO (5)). "
 "The table's R455 (CENTER) and R551 (REAR L) are misprints for R445 and R511: the drawing, inset, schematic and parts list agree on R445 / R511. "
 "Two different VR301 / VR302 pairs exist: MAIN P.C.B. (REAR L/R, VJ692700 B330Ω) and VIDEO P.C.B. (FRONT L/R, VJ692800 B470Ω); MAIN VR303 to VR305 are also B330Ω. "
 "Output stage as drawn on schematic pdfPage 61 (MAIN/CENTER/REAR POWER AMP): triple emitter follower, C2705[O/Y] / A1145[O/Y] pre-drivers, C4793 / A1837 drivers, C5200 / A1943 outputs, 0.22 Ω 5 W emitter resistors, C1846[S] bias transistor with the trimmer, about +47.7 V / -47.6 V on the collectors at idle; the schematic marks a MIN end beside each trimmer symbol. "
 "FRONT L/R on schematic pdfPage 60 (VIDEO (5)): two-stage follower, C4488[S/T] / A1708[S/T] drivers (Q309 / Q312, Q313 / Q315), C4467 / A1694 outputs (Q310C / Q310A, Q314C / Q314A), C2240[GR/BL] bias transistor (Q305, Q307) with the B470 trimmer, R339 / R350 = 5P0.22X2, about +27.2 V / -27.3 V on the output collectors at idle. "
 "After an output-stage repair set the trimmer for minimum current before first power-up and bring the unit up on a current-limited supply (general practice, not printed). "
 "Clip on only with the unit unplugged and C111/C112 verified discharged; monitor the mV reading from power-up and abort on 0 mV, a rapid rise or a gross over-range before the 10-minute warm-up or any trimming; re-isolate and re-verify discharge before each clip move (added bench guidance, not printed). "
 "Layout (Test Point drawing, rear of unit at top): left heat sink side from rear to front VR304 / R333 / R394, VIDEO (5) VR301 / R339, VIDEO (5) VR302 / R350, MAIN VR301 / R511; right side VR303 / R393 / R334, R445 / VR305, R517 / VR302.")

doc = {
 "_doc": ("ADJUSTMENTS from pdfPage 10 (manual page 8). The page contains one adjustment (IDLING CURRENT ADJUSTMENT: a precondition sentence and a 7-row table) and the Test Point drawing with its 'A or B' inset. "
          "idlingCurrent.rows[] keeps the table exactly as printed in item / testPoint / adjustPrinted / rating; adjust and adjustBoard split the printed 'VRxxx (… P.C.B.)' cell. "
          "Fields beyond the sketch: itemMeaning, testPlain, measureAcross, ratingCellSharedWith (the Rating cell is printed once for each merged pair of rows), boardInInternalView (the board name used on the INTERNAL VIEW key), location (where the parts are on the Test Point drawing, in words), "
          "on the two rows where the table's resistor number is a misprint (CENTER, REAR L) testRefs holds the CORRECT reference to probe (R445, R511), testRefsPrinted the reference as printed (R455, R551; the printed wording stays in testPoint), testRefsCorrected repeats the correct one for older readers, plus uncertain + note; parts (part numbers and values looked up in the parts list; kind derived), schematic (where the stage is drawn), idleCurrent_mA (computed). "
          "idlingCurrent.procedure[] is a step-by-step version written by me (kind general/derived) because the manual prints only the table; each step has n, id (stable key), title, plain, kind, and addedBenchGuidance: true where the step is a bench precaution not printed in the manual (discharge check, monitoring from power-up, stop rule before warm-up or trimming). idlingCurrent.discrepancies[] lists the misprints. "
          "testPointFigure.labels[] has every reference printed on the drawing (16): at = centre of the printed text, symbolAt = centre of the component symbol it names (use this for a hotspot), textRotation = 0 for normal text and 270 for text that reads bottom-to-top, "
          "type = trimmer or resistor, board and channel from the adjustment table, terminals = the three leg holes of the three-legged resistors (ends and centre; the middle one is the centre leg). "
          "testPointFigure.inset describes the 'A or B' drawing: labels[] are its printed texts, pins[] the three drawn legs. All coordinates are page pixels on pdfPage 10."),
 "_task": "T02",
 "_pages": [10],
 "title": "ADJUSTMENTS",
 "titleSrc": src([275, 425, 540, 58]),
 "idlingCurrent": {
   "title": "IDLING CURRENT ADJUSTMENT",
   "titleSrc": src([262, 535, 830, 52]),
   "precondition": "Before this adjustment, wait for 10 minutes with no signal applied after the power is turned ON.",
   "preconditionPlain": "Switch the amplifier on, play nothing through it, and wait 10 minutes before you measure or adjust.",
   "preconditionWhy": "The idling current changes as the transistors and heat sinks warm up, and any music signal would swamp the tiny reading. The limits in the table apply only to a warmed-up amplifier that is passing no signal.",
   "preconditionWhyKind": "general", "preconditionWhyConfidence": "high",
   "preconditionSrc": src([272, 600, 1070, 95]),
   "tableColumns": ["Item", "Test Point", "Adjustment point", "Rating (DC)"],
   "tableSrc": src([277, 718, 1826, 399]),
   "rows": rows,
   "discrepancies": [
     {"where": "CENTER row, Test Point column", "printed": "R455", "shouldBe": "R445",
      "evidence": "Test Point drawing and inset on the same page print R445; schematic pdfPage 61 shows R445 = 5P0.22X2 in the centre output stage and R455 = 4.7K; parts list pdfPage 69 lists R445 as VJ787600 R.MTL.PLAT 0.22Ω+0.22 5W.",
      "kind": "derived", "confidence": "high", "src": rowsrc("CENTER")},
     {"where": "REAR L row, Test Point column", "printed": "R551", "shouldBe": "R511",
      "evidence": "Test Point drawing and inset print R511; schematic pdfPage 61 shows R511 = 5P0.22X2 in the stage labelled IDLING CURRENT ADJ. (REAR L ch); parts list pdfPage 69 lists R511 as VJ787600 0.22Ω+0.22 5W; no R551 was found.",
      "kind": "derived", "confidence": "high", "src": rowsrc("REAR L")}],
   "procedure": [
     {"n": 1, "id": "access", "title": "Unplug and take off the top cover", "plain": "Unplug the amplifier and remove the top cover (Disassembly procedure 1).", "kind": "derived", "basis": "The trimmers and resistors are on boards under the top cover (Test Point drawing)."},
     {"n": 2, "id": "discharge", "title": "Check the big capacitors are discharged", "plain": "Before touching anything inside, measure the DC voltage across the large reservoir capacitors (C111 and C112 on the MAIN board) and wait until it is close to 0 V. They stay charged after the plug is pulled.", "kind": "general", "confidence": "high", "addedBenchGuidance": True, "basis": "Added bench precaution, not printed on pdfPage 10. The reservoir capacitors are C111/C112 27000µF 71V on MAIN (parts list); page 2 tells service staff to switch the unit off for disassembly."},
     {"n": 3, "id": "meter", "title": "Set up the meter", "plain": "Set a multimeter to its lowest DC voltage range, one that reads tenths of a millivolt, and fit insulated clip probes.", "kind": "general"},
     {"n": 4, "id": "clip", "title": "Clip on to the first channel: power off", "plain": "With the power off and the capacitors discharged, clip the probes to that channel's test resistor. MAIN L: R333 or R394, MAIN R: R334 or R393, across both legs. CENTER: R445, REAR L: R511, REAR R: R517, FRONT L: R339, FRONT R: R350, from the centre leg to one outer leg. The printed table names R455 and R551 for CENTER and REAR L; those are misprints for R445 and R511. Check the clips cannot touch each other or neighbouring parts.", "kind": "derived", "basis": "Test Point column, the Test Point drawing and the A or B inset (pdfPage 10); R445/R511 corrections from the drawing, schematic pdfPage 61 and parts list pdfPage 69."},
     {"n": 5, "id": "power", "title": "Volume down, switch on, watch the meter", "plain": "Turn the volume fully down and make sure no source is playing. Plug in and switch on while watching the meter. After an output-stage repair, bring the amplifier up on a current-limited supply (series lamp or variac) with the trimmer at its MIN end.", "kind": "general", "confidence": "high", "addedBenchGuidance": True, "basis": "General bench practice; the schematic (pdfPage 61) marks a MIN end beside each trimmer."},
     {"n": 6, "id": "stop", "title": "Stop at once if a channel misbehaves", "plain": "Check the reading straight away, before any warm-up or adjustment. If it stays at 0 mV, climbs quickly, or is far above 6 mV, switch off and unplug at once. The channel has a fault, or a clip is on the wrong part. Check the set-up and repair the channel before touching the trimmer.", "kind": "general", "confidence": "high", "addedBenchGuidance": True, "basis": "Added bench precaution. The manual defines only the warm, no-signal acceptance point (pdfPage 10); it does not direct ten minutes of operation or trimming into a fault."},
     {"n": 7, "id": "warm", "title": "Wait 10 minutes with no signal", "plain": "If the reading is steady and plausible, leave the amplifier on with no signal for 10 minutes, as the manual says. Keep watching: a reading that keeps climbing on its own is a fault (step 6), not something to trim away.", "kind": "derived", "basis": "Printed precondition (pdfPage 10); the monitoring advice is general practice."},
     {"n": 8, "id": "adjust", "title": "Read, and turn the trimmer only if outside the limits", "plain": "Read the meter. It should show between 2.5 mV and 6 mV DC. Ignore the sign: a minus only means the probes are the other way round. If the reading is outside the limits, turn that channel's trimmer (Adjustment point column) very slowly with a small insulated screwdriver until it is inside them; about 4 mV is a sensible target. Take care to pick the right VR301 or VR302: there is one pair on the MAIN board and another on the VIDEO board.", "kind": "derived", "basis": "Rating (DC) and Adjustment point columns; the mid-range target is a suggestion, the manual gives only the limits."},
     {"n": 9, "id": "next", "title": "Next channel, then a second round", "plain": "Switch off, unplug and check the reservoir capacitors are discharged again before moving the clips to the next channel. Repeat until all seven channels are done, then check every channel once more with the amplifier fully warm.", "kind": "general", "confidence": "high", "addedBenchGuidance": True}],
   "safety": [
     {"plain": "This adjustment is made with the cover off and the amplifier live. Mains voltage and DC supplies of roughly 48 V either side of ground are within reach. Do not attempt it unless you are used to working on live mains equipment.", "kind": "derived", "basis": "Schematic pdfPage 61 prints about 47.7 V and -47.6 V on the main / centre / rear output transistors and pdfPage 60 about 27.2 V and -27.3 V on the front ones; these are the idle values printed there, other points in the unit may be higher; mains is present on the primary side.", "confidence": "high"},
     {"plain": "Attach and move meter probes only with the amplifier unplugged and the reservoir capacitors checked discharged. A probe that slips between a resistor leg and the heat sink or a neighbouring part can destroy the output stage instantly.", "kind": "general", "confidence": "high"},
     {"plain": "Watch the meter from the moment of switch-on. Zero, a quickly rising reading or one far above 6 mV means switch off and repair first; never trim a channel that is behaving like that.", "kind": "general", "confidence": "high"},
     {"plain": "Use an insulated screwdriver on the trimmers and turn them a little at a time.", "kind": "general", "confidence": "high"},
     {"plain": "Heat sinks become hot. Large capacitors stay charged after switch-off.", "kind": "general", "confidence": "high"}],
   "beginner": beginner,
   "beginnerKind": "general",
   "beginnerBasis": "General audio amplifier practice applied to the printed table; the 0.22 Ω value comes from the parts list (pdfPages 68, 69, 77) and the supply voltages from schematics pdfPages 60 and 61.",
   "beginnerConfidence": "high",
   "technician": technician,
   "technicianKind": "derived",
   "technicianBasis": "Adjustment table and Test Point drawing (pdfPage 10); parts list pdfPages 68, 69, 77; schematic pdfPage 61 (regions around VR303, VR304, VR305, VR301 viewed) and pdfPage 60 (both front-amp stages viewed).",
   "technicianConfidence": "high"},
 "testPointFigure": {
   "pdfPage": 10, "manualPage": 8, "bbox": [322, 1466, 1175, 1620],
   "title": "Test Point", "titleSrc": src([262, 1340, 320, 62]),
   "description": "An enlarged part of the INTERNAL VIEW drawing (chassis seen from above, rear panel at the top, front panel and knobs at the bottom, so left and right are as seen from the front). It shows the middle of the chassis: the two finned heat sinks and, between them, the power amplifier boards, with the seven idling-current trimmers (drawn as small squares with a slot) and the nine emitter resistors used as test points, each named. A thin rectangle against the left heat sink outlines the smaller VIDEO (5) board that lies over the MAIN (1) board.",
   "orientation": {"top": "rear panel", "bottom": "front panel", "left": "left as seen from the front", "kind": "derived", "basis": "Same outline as the INTERNAL VIEW on pdfPage 8, where the knobs are at the bottom.", "confidence": "high"},
   "videoBoardOutline": {"bbox": [713, 2035, 188, 437], "board": "P.C.B. VIDEO (5)",
                         "note": "Thin rectangle enclosing VR301 / R339 / VR302 / R350. It matches callout 9, P.C.B. VIDEO (5), on the INTERNAL VIEW, and the adjustment table's 'VIDEO P.C.B.' for these two trimmers.", "kind": "derived", "confidence": "high"},
   "labels": labels,
   "inset": {
     "bbox": [1612, 2105, 392, 478],
     "description": "A small drawing of one three-legged resistor: a flat rectangular block with three legs in a row, one at each end and one in the centre. It is headed 'A or B' and lists R445, R511, R517, R339 and R350. Bracket A joins the centre leg and the far end leg; bracket B joins the centre leg and the near end leg. It means: on these five resistors, measure between the centre leg and either one of the end legs; pair A or pair B will do. Each of these parts is two 0.22 Ω resistors in one body sharing the centre leg, so each pair is one 0.22 Ω resistor. Do not measure across the two outer legs: that spans both resistors and would read about double.",
     "descriptionKind": "derived", "basis": "The inset drawing, the Test Point column wording 'at the center and one end', and the parts list entry VJ787600 R.MTL.PLAT 0.22Ω+0.22 5W for all five references (pdfPages 69, 77).", "confidence": "high",
     "appliesTo": ["R445", "R511", "R517", "R339", "R350"],
     "notFor": {"refs": ["R333", "R394", "R334", "R393"], "why": "These four are ordinary two-legged 0.22 Ω resistors, measured across both ends."},
     "labels": [
       {"text": "A or B", "at": [1680, 2134]},
       {"text": "A", "at": [1717, 2212], "note": "Leader lines to the centre leg and the far (right) end leg."},
       {"text": "B", "at": [1634, 2283], "note": "Leader lines to the centre leg and the near (left) end leg."},
       {"text": "R445", "at": [1946, 2357]},
       {"text": "R511", "at": [1946, 2404]},
       {"text": "R517", "at": [1946, 2450]},
       {"text": "R339", "at": [1946, 2496]},
       {"text": "R350", "at": [1946, 2542]}],
     "pins": [{"role": "end (near, pair B)", "at": [1730, 2345]}, {"role": "centre (common to A and B)", "at": [1780, 2317]}, {"role": "end (far, pair A)", "at": [1831, 2285]}]}},
}
out = os.path.join(ROOT, 'data', 'manual', 'adjustments.json')
json.dump(doc, open(out, 'w'), ensure_ascii=False, indent=2)
print(out, len(rows), 'rows', len(labels), 'figure labels', len(doc['testPointFigure']['inset']['labels']), 'inset labels')
items = []
for r in rows: items.append({'label': r['item'], 'bbox': r['src']['bbox']})
ic = doc['idlingCurrent']
for k, v in (('title', doc['titleSrc']), ('ictitle', ic['titleSrc']), ('pre', ic['preconditionSrc']), ('tptitle', doc['testPointFigure']['titleSrc'])):
    items.append({'label': k, 'bbox': v['bbox'], 'color': '#4363d8'})
json.dump(items, open(os.path.join(ROOT, 'work', 'tmp', 'T02-ov10a.json'), 'w'))
items = [{'label': 'fig', 'bbox': doc['testPointFigure']['bbox'], 'color': '#4363d8'}, {'label': 'V5', 'bbox': doc['testPointFigure']['videoBoardOutline']['bbox'], 'color': '#911eb4'},
         {'label': 'inset', 'bbox': doc['testPointFigure']['inset']['bbox'], 'color': '#4363d8'}]
for l in labels:
    items.append({'label': l['text'], 'at': l['at'], 'color': '#e6194b'}); items.append({'label': '', 'at': l['symbolAt'], 'color': '#3cb44b'})
    for t in l.get('terminals', []): items.append({'label': '', 'at': t, 'color': '#f58231'})
for l in doc['testPointFigure']['inset']['labels']: items.append({'label': l['text'], 'at': l['at'], 'color': '#e6194b'})
for p in doc['testPointFigure']['inset']['pins']: items.append({'label': p['role'][:6], 'at': p['at'], 'color': '#3cb44b'})
json.dump(items, open(os.path.join(ROOT, 'work', 'tmp', 'T02-ov10b.json'), 'w'))
