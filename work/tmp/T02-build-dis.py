#!/usr/bin/env python3
"""T02: build data/manual/disassembly.json (pdfPages 8-9, manual pages 6-7)."""
import json, os
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
def src(page, b=None):
    d = {"pdfPage": page, "manualPage": page - 2}
    if b: d["bbox"] = [int(v) for v in b]
    return d
GEN = "general"

procedures = [
 {"n": 1, "title": "Removal of Top Cover",
  "steps": [{"id": "a",
     "text": "Remove 8 screws ( ① ), 2 screws ( ② ) and 2 screws ( ③ ) and then remove the Top Cover in Fig. 1.",
     "plain": "Take out the 8 screws marked ①, the 2 screws marked ② and the 2 screws marked ③. Then lift off the top cover. Fig. 1 shows where each kind of screw is.",
     "screws": [{"mark": "①", "count": 8}, {"mark": "②", "count": 2}, {"mark": "③", "count": 2}],
     "removes": "Top Cover", "figure": "Fig. 1", "src": src(8, [270, 1962, 950, 92])}],
  "beginner": ("Before anything else: switch the amplifier off, pull the mains plug out of the wall, unplug every cable from the back, and wait several minutes. "
               "The amplifier weighs 23 kg (black model) or 25 kg (titanium and gold models), so set it on a firm table covered with a soft cloth and get help to move it. "
               "The top cover is the U-shaped metal lid that forms the top and both sides. Fig. 1 shows three kinds of screw. The eight ① screws go into the two sides of the cover, the two ② screws go down through the top surface, and the two ③ screws go into the rear edge of the cover from the back of the amplifier. "
               "On titanium and gold models there is also a decorative side panel on each side: the ① screws pass through these panels, so the panels come off first. On the black model there are no side panels and the ① screws go straight into the cover. "
               "Keep the three kinds of screw in separate labelled pots, because they are different. Then lift the cover clear without letting its edges scrape the parts inside. "
               "Even unplugged, the large capacitors inside can still hold a dangerous charge, so do not touch the boards yet."),
  "beginnerKind": "derived",
  "beginnerBasis": "Step text and Fig. 1 (both versions) for the screw positions and side panels; weights from the specifications on pdfPage 5; the unplug / wait / capacitor warnings are general safe practice for mains-powered amplifiers.",
  "confidence": "medium",
  "prerequisites": [],
  "minimumPrerequisites": {"procedures": [], "kind": "derived", "basis": "First step of the sequence.", "confidence": "high"},
  "modelDifferences": "Fig. 1 is drawn twice. Black model: top cover only. Titanium model (R, G only) and Gold model (R, T only): a Side Panel on each side, held by the same ① screws.",
  "src": src(8, [270, 1922, 950, 132])},
 {"n": 2, "title": "Removal of Bottom Cover",
  "steps": [{"id": "a",
     "text": "Remove 12 screws ( ④ ) and then remove the Bottom Cover in Fig. 1.",
     "plain": "Take out the 12 screws marked ④ from underneath, then lift off the bottom cover.",
     "screws": [{"mark": "④", "count": 12}],
     "removes": "Bottom Cover", "figure": "Fig. 1", "src": src(8, [270, 2146, 950, 88])}],
  "beginner": ("The bottom cover is the flat, slotted metal plate underneath the amplifier. Its twelve ④ screws go in from below, so the amplifier has to be stood on its side or turned over. "
               "It is heavy and, with the top cover already off, the parts inside are exposed: support it by the metal frame, never by a circuit board, a heat sink or the knobs, and rest it on something soft. "
               "Fig. 1 draws only four of the twelve screws, along one edge; the others are around the rest of the plate. Removing this cover gives access to the solder side of the boards that lie flat in the chassis."),
  "beginnerKind": "derived",
  "beginnerBasis": "Step text and Fig. 1 (screws drawn entering from below); the handling advice is general practice.",
  "confidence": "medium",
  "prerequisites": [1],
  "minimumPrerequisites": {"procedures": None, "status": "unknown", "kind": "derived", "confidence": "medium", "observation": "The ④ screws are drawn entering the bottom plate from underneath and nothing in Fig. 1 shows the top cover holding it; the manual nevertheless says to work in numbered order.", "observationGuess": [], "basis": "Not established. The manual says to remove parts in the numbered order, and the figures draw intermediate disassembly states (e.g. the front panel already off), so they do not prove what physically must come off first. Follow the manual's numbered order; the observation is a note, not an executable prerequisite."},
  "src": src(8, [270, 2104, 950, 130])},
 {"n": 3, "title": "Removal of Front Panel",
  "steps": [
    {"id": "a", "text": "Remove 2 knobs in Fig. 1.",
     "plain": "Pull the 2 knobs straight off their shafts.",
     "knobs": 2, "figure": "Fig. 1", "src": src(8, [270, 2330, 950, 42])},
    {"id": "b", "text": "Remove 4 screws ( ⑤ ) and then remove the Front Panel in Fig. 1.",
     "plain": "Take out the 4 screws marked ⑤, then ease the front panel forward and off.",
     "screws": [{"mark": "⑤", "count": 4}],
     "removes": "Front Panel", "figure": "Fig. 1", "src": src(8, [270, 2376, 950, 86])}],
  "beginner": ("The front panel is the whole decorative front of the amplifier. First pull the two round knobs straight off their shafts. If a knob is tight, wrap a cloth around it for grip; do not lever against the panel, which scratches easily. "
               "Then remove the four ⑤ screws. Fig. 1 draws one going down into the top edge of the panel and one going up into its bottom edge, which is why the top and bottom covers have to come off first. "
               "Ease the panel forward a little at a time and look behind it before pulling: if any cable or connector joins the panel to the chassis, unplug it rather than letting the panel hang on it. "
               "The shafts of the two controls stay on the chassis, as Fig. 2 to Fig. 4 show."),
  "beginnerKind": "derived",
  "beginnerBasis": "Step text and Fig. 1 (positions of the two ⑤ markers and the two knobs); Figs. 2-4 show the chassis with the panel off. The warning about cables is general practice: the figure does not show any.",
  "confidence": "medium",
  "prerequisites": [1, 2],
  "minimumPrerequisites": {"procedures": [1, 2], "kind": "derived", "basis": "One ⑤ screw is drawn entering the top edge of the panel from above and one entering the bottom edge from below.", "confidence": "medium"},
  "src": src(8, [270, 2286, 950, 176])},
 {"n": 4, "title": "Removal of DSP P.C.B. (1) & (2)",
  "steps": [{"id": "a",
     "text": "Remove 14 screws ( ⑥ ) and remove the right upper frame in Fig. 2.",
     "plain": "Take out the 14 screws marked ⑥, then lift away the right upper frame. The DSP (1) and DSP (2) boards are behind it.",
     "screws": [{"mark": "⑥", "count": 14}],
     "removes": "right upper frame (labelled Upper Frame in Fig. 2)", "figure": "Fig. 2", "src": src(9, [205, 466, 950, 86])}],
  "beginner": ("The two digital boards, DSP (1) and DSP (2), stand upright along the right-hand side of the amplifier (right as you face the front), hidden by a long metal plate that the manual calls the right upper frame. "
               "Fourteen ⑥ screws hold that plate. Fig. 2 draws five of them: on the top edge, on the side face and at both ends, so look all round the plate. When they are all out the plate lifts away and both boards are exposed. "
               "The manual stops there. It does not describe unplugging the boards themselves, so before you pull any connector, photograph it and label it. "
               "These boards carry delicate computer chips that static electricity can destroy: touch the bare metal chassis first, hold boards by their edges, and do not work on carpet. "
               "Note the box on this page: it applies if you go further and take the rear panel off."),
  "beginnerKind": "derived",
  "beginnerBasis": "Step text and Fig. 2; the board positions agree with callouts 5 and 6 of the INTERNAL VIEW; the static warning repeats the WARNING on the manual's cover page (pdfPage 2) in general terms.",
  "confidence": "medium",
  "prerequisites": [1, 2, 3],
  "minimumPrerequisites": {"procedures": None, "status": "unknown", "kind": "derived", "confidence": "low", "observation": "The upper frame sits under the top cover. Fig. 2 also draws the front panel already removed, so it may be needed as well; the manual does not say.", "observationGuess": [1], "basis": "Not established. The manual says to remove parts in the numbered order, and the figures draw intermediate disassembly states (e.g. the front panel already off), so they do not prove what physically must come off first. Follow the manual's numbered order; the observation is a note, not an executable prerequisite."},
  "src": src(9, [205, 418, 950, 135])},
 {"n": 5, "title": "Removal of Main P.C.B. (3)",
  "steps": [{"id": "a",
     "text": "Remove 5 screws ( ⑦ ) and 1 screw ( ⑧ ) and then remove the left side frame in Fig. 3.",
     "plain": "Take out the 5 screws marked ⑦ and the 1 screw marked ⑧, then remove the left side frame. The MAIN (3) board is behind it.",
     "screws": [{"mark": "⑦", "count": 5}, {"mark": "⑧", "count": 1}],
     "removes": "left side frame (labelled Side Frame (L) in Fig. 3)", "figure": "Fig. 3", "src": src(9, [205, 1353, 960, 80])}],
  "beginner": ("MAIN (3) is the main power supply board. It stands upright at the left-hand side of the amplifier, behind a long metal rail that the manual calls the left side frame. "
               "Five ⑦ screws and one different screw, ⑧, hold the rail. Fig. 3 draws ⑧ going down from above near the front end of the rail, two ⑦ screws at that end and one ⑦ at the rear of the chassis. Keep ⑧ separate so it goes back in the same hole. "
               "DANGER: this board carries the amplifier's largest capacitors, which store enough energy to injure you and to destroy parts, and can stay charged long after the plug is pulled. "
               "Before touching the board, measure the DC voltage across each large capacitor with a multimeter and wait until it has fallen to a few volts. Never short a capacitor with a screwdriver to empty it. "
               "As with the DSP boards, the manual only tells you how to uncover the board; photograph and label every connector before unplugging anything."),
  "beginnerKind": "derived",
  "beginnerBasis": "Step text and Fig. 3; the PCB drawing of MAIN (3) on pdfPage 49 shows the fuses, rectifiers and four large capacitors; the discharge advice is general safe practice.",
  "confidence": "medium",
  "prerequisites": [1, 2, 3, 4],
  "minimumPrerequisites": {"procedures": None, "status": "unknown", "kind": "derived", "confidence": "low", "observation": "The side frame is under the top cover. Fig. 3 draws the front panel already removed and one ⑦ screw at the front end of the frame, so the front panel (and therefore the bottom cover) may also have to be off; the manual does not say.", "observationGuess": [1], "basis": "Not established. The manual says to remove parts in the numbered order, and the figures draw intermediate disassembly states (e.g. the front panel already off), so they do not prove what physically must come off first. Follow the manual's numbered order; the observation is a note, not an executable prerequisite."},
  "src": src(9, [205, 1308, 960, 125])},
 {"n": 6, "title": "Removal of VIDEO P.C.B. (3)",
  "steps": [{"id": "a",
     "text": "Remove 7 screws ( ⑨ ) and 2 screws ( ⑩ ) and then remove the sub chassis in Fig. 4.",
     "plain": "Take out the 7 screws marked ⑨ and the 2 screws marked ⑩, then remove the sub chassis. The VIDEO (3) board is mounted on it.",
     "screws": [{"mark": "⑨", "count": 7}, {"mark": "⑩", "count": 2}],
     "removes": "sub chassis", "figure": "Fig. 4", "src": src(9, [205, 2338, 960, 78])}],
  "beginner": ("VIDEO (3) is the low-voltage power supply board. It is fixed to the sub chassis, the metal plate that runs across the front of the amplifier just behind the front panel. "
               "Seven ⑨ screws and two ⑩ screws hold the sub chassis. Fig. 4 draws one ⑨ at the left front corner and two more ⑨ plus one ⑩ low down at the front, near the two control shafts. "
               "The thick curved arrow in Fig. 4 shows the sub chassis being swung upwards and back once the screws are out, which brings the board into reach. "
               "The control shafts and their wiring are attached to this area, so move it gently and do not let it hang on its cables. This board also has sizeable capacitors: check that they are discharged before touching it."),
  "beginnerKind": "derived",
  "beginnerBasis": "Step text and Fig. 4 (screw markers and the curved arrow); the PCB drawing of VIDEO (3) on pdfPage 51 shows it is a regulator board with large capacitors. Reading the arrow as 'swing up' is my interpretation.",
  "confidence": "medium",
  "prerequisites": [1, 2, 3, 4, 5],
  "minimumPrerequisites": {"procedures": None, "status": "unknown", "kind": "derived", "confidence": "medium", "observation": "The sub chassis is directly behind the front panel, and Fig. 4 draws its screws entering from the front; the front panel needs procedures 1 and 2 first.", "observationGuess": [1, 2, 3], "basis": "Not established. The manual says to remove parts in the numbered order, and the figures draw intermediate disassembly states (e.g. the front panel already off), so they do not prove what physically must come off first. Follow the manual's numbered order; the observation is a note, not an executable prerequisite."},
  "src": src(9, [205, 2294, 960, 122])},
]

def L(text, at, kind=None, **kw):
    d = {"text": text, "at": [int(at[0]), int(at[1])]}
    if kind: d["type"] = kind
    d.update(kw); return d

figures = [
 {"id": "Fig. 1", "pdfPage": 8, "manualPage": 6, "bbox": [1370, 1900, 935, 1320],
  "caption": "Fig. 1",
  "models": "Titanium model (R, G only) & Gold model (R, T only)",
  "modelsNote": "This caption is printed under the large exploded drawing. The boxed drawing to its left is captioned Black model (see Fig. 1 (Black model) below). Both belong to Fig. 1.",
  "description": "Exploded drawing of the outer parts: the Top Cover with a Side Panel on each side, the chassis, the Front Panel with its two knobs pulled forward, and the Bottom Cover below, with numbered screws ① to ⑤.",
  "usedBy": [1, 2, 3],
  "labels": [
    L("①", [1451, 1946], "screw", note="Upper left: screw passing through the left Side Panel into the side of the Top Cover.", screwAt=[1489, 1975]),
    L("Top Cover", [1729, 1950], "part"),
    L("②", [1858, 2025], "screw", note="Screw going down into the top surface of the Top Cover.", screwAt=[1859, 2063]),
    L("③", [2067, 2157], "screw", note="Screw going into the rear edge of the Top Cover.", screwAt=[2031, 2177]),
    L("Side Panel", [2189, 2219], "part", note="Right-hand side panel."),
    L("Side Panel", [1424, 2327], "part", note="Left-hand side panel."),
    L("①", [2062, 2574], "screw", note="Lower right: screw passing through the right Side Panel.", screwAt=[2013, 2543]),
    L("⑤", [1418, 2580], "screw", note="Screw going down into the top edge of the Front Panel.", screwAt=[1418, 2617]),
    L("Bottom Cover", [2160, 2755], "part"),
    L("⑤", [1512, 2968], "screw", note="Screw going up into the bottom edge of the Front Panel.", screwAt=[1513, 2933]),
    L("④", [1672, 3030], "screw", screwAt=[1673, 2990]),
    L("④", [1723, 3063], "screw", screwAt=[1725, 3025]),
    L("④", [1784, 3100], "screw", screwAt=[1786, 3063]),
    L("④", [1886, 3144], "screw", screwAt=[1884, 3110]),
    L("Front Panel", [1531, 3072], "part"),
    L("Fig. 1", [2188, 3092], "caption"),
    L("Titanium model (R, G only) & Gold model (R, T only)", [1812, 3189], "caption")],
  "unlabelledParts": [{"name": "knob", "at": [1452, 2874]}, {"name": "knob", "at": [1447, 2918]}],
  "markersDrawn": {"①": 2, "②": 1, "③": 1, "④": 4, "⑤": 2},
  "markersNote": "The drawing shows fewer screw markers than the step text counts (8 × ①, 2 × ②, 2 × ③, 12 × ④, 4 × ⑤): each marker stands for all screws of that kind."},
 {"id": "Fig. 1 (Black model)", "pdfPage": 8, "manualPage": 6, "bbox": [273, 2530, 842, 682],
  "caption": "Black model",
  "models": "Black model",
  "description": "Boxed drawing of the Top Cover of the black model with screws ①, ② and ③. There are no Side Panels: the ① screws go straight into the sides of the cover. It has no figure number of its own; the step text refers to it as part of Fig. 1.",
  "usedBy": [1],
  "labels": [
    L("Black model", [373, 2550], "caption"),
    L("②", [789, 2640], "screw", screwAt=[790, 2673]),
    L("①", [432, 2699], "screw", note="Left side of the cover.", screwAt=[463, 2725]),
    L("③", [1020, 2795], "screw", note="Rear edge of the cover.", screwAt=[983, 2815]),
    L("①", [1022, 3049], "screw", note="Right side of the cover.", screwAt=[988, 3030]),
    L("Top Cover", [459, 3072], "part")],
  "markersDrawn": {"①": 2, "②": 1, "③": 1}},
 {"id": "Fig. 2", "pdfPage": 9, "manualPage": 7, "bbox": [820, 620, 1290, 750],
  "caption": "Fig. 2",
  "description": "The chassis with covers and front panel removed, seen from the front right. The long Upper Frame plate is drawn pulled away from the right-hand side, exposing the DSP (1) and DSP (2) boards, with five ⑥ screw markers.",
  "usedBy": [4],
  "labels": [
    L("DSP (1)", [1573, 727], "part"),
    L("⑥", [1642, 806], "screw"),
    L("⑥", [1770, 879], "screw"),
    L("Upper Frame", [2000, 944], "part", note="The step text calls this the right upper frame."),
    L("DSP (2)", [1639, 972], "part"),
    L("⑥", [1598, 1033], "screw"),
    L("⑥", [1764, 1271], "screw"),
    L("⑥", [1634, 1346], "screw"),
    L("Fig. 2", [1932, 1311], "caption")],
  "markersDrawn": {"⑥": 5},
  "markersNote": "Five ⑥ markers are drawn for the 14 screws in the step text."},
 {"id": "Fig. 3", "pdfPage": 9, "manualPage": 7, "bbox": [715, 1505, 955, 770],
  "caption": "Fig. 3",
  "description": "The chassis seen from the front left with the Side Frame (L) rail drawn lifted away from the left-hand side, and the MAIN (3) board pointed out behind it, with three ⑦ markers and one ⑧.",
  "usedBy": [5],
  "labels": [
    L("Side Frame (L)", [1042, 1528], "part", note="The step text calls this the left side frame."),
    L("MAIN (3)", [1353, 1534], "part"),
    L("⑧", [897, 1608], "screw", note="Drawn as a different, larger-headed screw going down from above near the front end of the frame."),
    L("⑦", [1477, 1667], "screw", note="At the rear of the chassis."),
    L("⑦", [831, 1699], "screw"),
    L("⑦", [741, 1774], "screw", note="At the front end of the side frame."),
    L("Fig. 3", [1611, 2234], "caption")],
  "markersDrawn": {"⑦": 3, "⑧": 1},
  "markersNote": "Three ⑦ markers are drawn for the 5 screws in the step text."},
 {"id": "Fig. 4", "pdfPage": 9, "manualPage": 7, "bbox": [810, 2490, 900, 660],
  "caption": "Fig. 4",
  "description": "The chassis seen from the front left. VIDEO (3) is pointed out behind the front sub chassis; a thick curved arrow shows the sub chassis swinging upward; three ⑨ markers and one ⑩ are drawn at the front.",
  "usedBy": [6],
  "labels": [
    L("VIDEO (3)", [904, 2537], "part"),
    L("(curved arrow)", [1155, 2778], "arrow", note="Not text: a thick curved arrow pointing up and back over the front edge of the chassis. I read it as the direction in which the sub chassis is swung out (derived, medium confidence)."),
    L("⑨", [840, 2928], "screw", note="At the left front corner."),
    L("⑩", [1078, 3069], "screw"),
    L("⑨", [1121, 3098], "screw"),
    L("⑨", [1154, 3122], "screw"),
    L("Fig. 4", [1651, 3086], "caption")],
  "markersDrawn": {"⑨": 3, "⑩": 1},
  "markersNote": "Three ⑨ markers and one ⑩ are drawn for the 7 and 2 screws in the step text."},
]

screwIndex = [
 {"mark": "①", "count": 8, "procedure": 1, "holds": "Top Cover (through the Side Panels on titanium and gold models)", "figure": "Fig. 1"},
 {"mark": "②", "count": 2, "procedure": 1, "holds": "Top Cover, top surface", "figure": "Fig. 1"},
 {"mark": "③", "count": 2, "procedure": 1, "holds": "Top Cover, rear edge", "figure": "Fig. 1"},
 {"mark": "④", "count": 12, "procedure": 2, "holds": "Bottom Cover", "figure": "Fig. 1"},
 {"mark": "⑤", "count": 4, "procedure": 3, "holds": "Front Panel", "figure": "Fig. 1"},
 {"mark": "⑥", "count": 14, "procedure": 4, "holds": "right upper frame", "figure": "Fig. 2"},
 {"mark": "⑦", "count": 5, "procedure": 5, "holds": "left side frame", "figure": "Fig. 3"},
 {"mark": "⑧", "count": 1, "procedure": 5, "holds": "left side frame", "figure": "Fig. 3"},
 {"mark": "⑨", "count": 7, "procedure": 6, "holds": "sub chassis", "figure": "Fig. 4"},
 {"mark": "⑩", "count": 2, "procedure": 6, "holds": "sub chassis", "figure": "Fig. 4"},
]

doc = {
 "_doc": ("DISASSEMBLY PROCEDURES from pdfPages 8-9 (manual pages 6-7): six numbered procedures, four figures (Fig. 1 is drawn in two versions) and one Note box. "
          "procedures[].steps[].text is the manual's wording verbatim (circled screw numbers written as ①…⑩); plain is my rewrite. screws[] gives each screw mark and the count printed in the step; knobs is used where the step removes knobs. "
          "Fields beyond the sketch: steps[].removes (the part that comes off), procedures[].beginnerKind / beginnerBasis / confidence (the beginner text is my own explanation, not printed), "
          "procedures[].modelDifferences, and procedures[].minimumPrerequisites. prerequisites follows the manual's printed rule '(Remove parts in the order as numbered.)', so it lists every earlier procedure; "
          "minimumPrerequisites is my own estimate from the figures of what really has to be off first (kind derived, often low confidence); where that estimate is not established (procedures 2, 4, 5, 6; verification fix astra-A-026) it has procedures: null and status: 'unknown', the figure reading is kept in observation / observationGuess, and the manual's numbered order (prerequisites) is the supported workflow. "
          "figures[] has one entry per drawing; the boxed 'Black model' drawing has no number of its own and is stored as 'Fig. 1 (Black model)'. figures[].labels[].at is the centre of the printed label text or of the circled screw number; "
          "type is part / screw / caption / arrow; screwAt (where given) is the centre of the little screw drawn beside that number. markersDrawn counts how many markers of each kind the drawing shows, which is fewer than the screw counts in the text. "
          "screwIndex[] is a lookup from screw mark to count, procedure and what it holds. safety[] is general advice added by me (kind general). The manual gives no screw sizes on these pages; the exploded views and mechanical parts list (pdfPages 79-84) are the place to look."),
 "_task": "T02",
 "_pages": [8, 9],
 "title": "DISASSEMBLY PROCEDURES",
 "titleSrc": src(8, [275, 1805, 930, 62]),
 "intro": "(Remove parts in the order as numbered.)",
 "introPlain": "Do the numbered procedures in order, starting from 1: each one assumes the earlier ones have been done.",
 "introSrc": src(8, [1205, 1812, 770, 55]),
 "safety": [
   {"plain": "Switch off, pull the mains plug out of the wall and wait several minutes before removing any cover. Parts inside are connected directly to the mains, and the large capacitors on the power supply boards can stay charged with dangerous voltages after the plug is out. Measure before you touch.", "kind": GEN, "confidence": "high"},
   {"plain": "The amplifier weighs 23.0 kg (black panel model) or 25.0 kg (titanium and gold panel models). Lift it with a helper, and work on a firm table covered with a soft cloth.", "kind": "derived", "basis": "Weight figures from the specifications, pdfPage 5.", "confidence": "high"},
   {"plain": "Keep each numbered kind of screw in its own labelled container. The numbers ① to ⑩ mark different screws, and a longer screw driven into the wrong hole can damage a board or short something underneath.", "kind": GEN, "confidence": "medium"},
   {"plain": "Static electricity from your body can destroy the chips on the DSP boards. Touch the bare metal chassis before handling a board and hold boards by their edges.", "kind": "derived", "basis": "The manual's cover page (pdfPage 2) carries a WARNING that static discharges can destroy expensive components.", "confidence": "high"},
   {"plain": "The manual only describes how to uncover the boards. Before unplugging any connector or wire, photograph it and label it so it goes back in the same place.", "kind": GEN, "confidence": "medium"}],
 "procedures": procedures,
 "figures": figures,
 "screwIndex": screwIndex,
 "notes": [
   {"heading": "Note :",
    "text": "1.When the rear panel has been removed, the ground wire of the input/output pin jack becomes loose. Connect it to the chassis by using a lead wire.",
    "plain": "If you take the rear panel off, the ground (earth) connection of the phono input and output sockets is no longer made. Before running the amplifier like that, join the sockets' ground to the metal chassis with a length of wire.",
    "why": "The phono (pin jack) sockets get their ground connection through the rear panel. With the panel off, that ground is left floating, so the amplifier would hum loudly, measurements would be meaningless and circuits could be stressed. A temporary wire from the socket ground to the chassis restores the connection while you test.",
    "whyKind": "derived", "whyBasis": "The note itself plus general grounding practice; the manual gives no reason.", "confidence": "medium",
    "appliesTo": "Any work with the rear panel removed. The manual prints no separate procedure for removing the rear panel; the box sits beside procedure 4.",
    "src": src(9, [1292, 399, 944, 193])}],
 "coverage": {
   "text": "The six procedures cover the top cover, bottom cover, front panel, the two DSP boards behind the right upper frame, MAIN (3) behind the left side frame and VIDEO (3) on the sub chassis. The manual prints no removal procedure for the rear panel, the power transformer, the MAIN (1) power amplifier board and heat sinks, the FUNCTION board or the other VIDEO / DSP boards.",
   "kind": "derived", "basis": "Complete reading of pdfPages 8 and 9.", "confidence": "high"},
}
out = os.path.join(ROOT, 'data', 'manual', 'disassembly.json')
json.dump(doc, open(out, 'w'), ensure_ascii=False, indent=2)
print(out, len(procedures), 'procedures', sum(len(p['steps']) for p in procedures), 'steps', len(figures), 'figures', sum(len(f['labels']) for f in figures), 'labels')
for pg in (8, 9):
    items = []
    for p in procedures:
        if p['src']['pdfPage'] == pg:
            items.append({'label': 'P%d' % p['n'], 'bbox': p['src']['bbox'], 'color': '#4363d8'})
            for s in p['steps']: items.append({'label': '%d%s' % (p['n'], s['id']), 'bbox': s['src']['bbox'], 'color': '#f58231'})
    for f in figures:
        if f['pdfPage'] == pg:
            items.append({'label': f['id'], 'bbox': f['bbox'], 'color': '#911eb4'})
            for l in f['labels']:
                items.append({'label': l['text'][:12], 'at': l['at'], 'color': '#e6194b'})
                if 'screwAt' in l: items.append({'label': 's', 'at': l['screwAt'], 'color': '#3cb44b'})
            for u in f.get('unlabelledParts', []): items.append({'label': u['name'], 'at': u['at'], 'color': '#008080'})
    if pg == 8:
        items.append({'label': 'title', 'bbox': doc['titleSrc']['bbox']}); items.append({'label': 'intro', 'bbox': doc['introSrc']['bbox']})
    else:
        for n in doc['notes']: items.append({'label': 'note', 'bbox': n['src']['bbox']})
    json.dump(items, open(os.path.join(ROOT, 'work', 'tmp', 'T02-ov%d.json' % pg), 'w'))
