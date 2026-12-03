#!/usr/bin/env python3
"""T01 build script: writes data/manual/{overview,specs,set-menu}.json from hand-verified content.
(rear-panels.json is written by T01-build-rear.py.)  Run: python3 work/tmp/T01-build.py
Every string here was proofread against work/pages/full/p-02/03/05/07.png crops."""
import json, os
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
OUT = os.path.join(ROOT, 'data', 'manual')
os.makedirs(OUT, exist_ok=True)


def src(page, mpage, bbox=None):
    s = {"pdfPage": page, "manualPage": mpage}
    if bbox:
        s["bbox"] = [int(v) for v in bbox]
    return s


def dump(name, obj):
    p = os.path.join(OUT, name)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write('\n')
    json.load(open(p, encoding='utf-8'))
    print('wrote', p, os.path.getsize(p), 'bytes')


# ----------------------------------------------------------------------------------------------
# overview.json
# ----------------------------------------------------------------------------------------------
COVER = "cover"

front_features = [
    ("YAMAHA NATURAL SOUND AV AMPLIFIER DSP-A1", [1030, 925], "legend", "Maker and model name printed along the top of the front panel.", "The name plate: maker (Yamaha) and model (DSP-A1)."),
    ("CINEMA DSP 7ch / DOLBY DIGITAL / dts", [1600, 925], "legend", "Three format logos: CINEMA DSP 7ch, the Dolby double-D DIGITAL mark and dts.", "Badges saying which surround-sound systems the amplifier can decode: Yamaha's own 7-channel CINEMA DSP, Dolby Digital and DTS."),
    ("STANDBY/ON", [934, 1092], "button", "Power button (standby / on).", "The power button. In standby the amplifier is not fully off: parts of it stay powered so the remote control can wake it."),
    ("(remote sensor window)", [1052, 1118], "window", "Dotted square at the left end of the display window; not labelled on the drawing.", "The dotted square is drawn where the remote-control receiver sits behind the display window (derived: it is not labelled).", True),
    ("Display: MOVIE THEATER 1 / DGTL Spectacle", [1370, 1092], "display", "Fluorescent display shown with the sample text 'MOVIE THEATER 1' / 'DGTL Spectacle'. Left legends: dts, [DD DIGITAL], [DD PRO LOGIC], [DSP], and a small 'DIGITAL SOURCE  AC-3  DTS  PCM' line. Right legends: TV/DBS ◄ ► LD, VCR 1 ◄ ► MD/TAPE 1, VCR 2 ◄ ► TUNER, DVD/VCR 3 ◄ ► CD, V-AUX ◄ ► PHONO, SLEEP, TAPE 2 MON.", "The glowing display. Besides the two text lines it has small fixed words that light up to show which decoder is working (Dolby Digital, Pro Logic, DTS, DSP), what kind of digital signal is coming in, and which input is selected."),
    ("TAPE 2 MON / EXT. DECODER", [1785, 1090], "button", "Button below-right of the display, legend 'TAPE 2 MON' with '/EXT. DECODER' under it.", "Switches listening over to the TAPE 2 jacks or to the six-channel EXTERNAL DECODER INPUT jacks on the back."),
    ("INPUT SELECTOR", [1915, 1085], "knob", "Large rotary knob labelled INPUT SELECTOR.", "Turn it to choose which connected source (CD, LD, VCR ...) you hear and see."),
    ("VOLUME", [2138, 1085], "knob", "Large rotary knob labelled VOLUME with a scale printed round it: 60, 40, 28, 20, 16, 12, 8, 4, 2, 0 and '–dB' at the bottom.", "The main loudness control. The numbers are decibels below full volume: 0 is loudest, bigger numbers are quieter."),
    ("– SET MENU +", [1257, 1235], "buttons", "Two buttons under the legend '–  SET MENU  +' (behind the front door).", "Step through and change the SET MENU settings (the table on manual page 5)."),
    ("NEXT", [1372, 1235], "button", "Button under the legend 'NEXT'.", "Moves to the next item while you are in the SET MENU."),
    ("◁ PROGRAM ▷", [1495, 1235], "buttons", "Two buttons under the legend '◁ PROGRAM ▷'.", "Step backwards or forwards through the sound-field (DSP) programs."),
    ("EFFECT", [1598, 1235], "button", "Button under the legend 'EFFECT'.", "Turns the surround/DSP effect on or off."),
    ("INPUT MODE", [1668, 1235], "button", "Button under the legend 'INPUT MODE'.", "Chooses how the amplifier picks the signal for inputs that have digital jacks (automatic, or forced)."),
    ("PHONES", [1109, 1320], "jack", "Headphone jack.", "Plug headphones in here."),
    ("BASS EXTENSION  ON / OFF", [1193, 1320], "switch", "Push switch labelled BASS EXTENSION with ON (pushed in) / OFF (out) symbols.", "Adds a lift to the lowest notes of the main left/right speakers (the specifications give +6 dB at 70 Hz)."),
    ("BASS", [1287, 1320], "knob", "Rotary tone control, scale 5 – 0 – 5.", "Turns the low notes of the main speakers up or down."),
    ("TREBLE", [1390, 1320], "knob", "Rotary tone control, scale 5 – 0 – 5.", "Turns the high notes of the main speakers up or down."),
    ("BALANCE", [1497, 1320], "knob", "Rotary balance control, scale L 5 – 0 – 5 R.", "Shifts the sound towards the left or the right main speaker."),
    ("REC OUT", [1630, 1320], "selector", "Rotary selector labelled REC OUT. Legible position names round it: SOURCE (top), LD, TV/DBS, VCR 1, VCR 2, DVD/VCR 3, VIDEO AUX on the left and CD, MD/TAPE 1 on the right. The tiny lettering is only partly legible in the scan, so the list may be incomplete.", "Chooses which source is sent to the recording outputs, independently of what you are listening to. SOURCE means 'record whatever is selected'.", True),
    ("VIDEO AUX: S VIDEO / VIDEO / L AUDIO R", [1837, 1320], "jacks", "Front-panel auxiliary input: one S-video socket, one composite video jack and a left/right audio pair.", "A convenient front input for a camcorder or games console: picture (S-video or ordinary video) and stereo sound."),
]
remote_features = [
    ("YAMAHA REMOTE CONTROL TRANSMITTER", [445, 955], "Legend on the remote-control handset."),
    ("TRANSMIT (indicator window at the top)", [578, 940], "Small window at the top of the handset with a word above it that reads as TRANSMIT (tiny lettering, partly legible)."),
    ("MD/TAPE 1, CD, TUNER, VCR 1, LD, TV/DBS, VCR 2, DVD/VCR 3, V-AUX, TAPE 2 MON (/EXT. DEC.), PHONO", [578, 1250], "Column of input-selection keys, top to bottom as listed."),
    ("EFFECT", [578, 1482], "Key under the input keys."),
    ("OPERATION CONTROL", [578, 1585], "Round four-way pad labelled OPERATION CONTROL (play / skip / stop-pause style symbols)."),
    ("MASTER VOLUME / MUTE", [578, 1753], "Round pad labelled MASTER VOLUME with down (∨) and up (∧) halves and a MUTE key in the centre."),
    ("SYSTEM POWER ON / STANDBY", [512, 1745], "Two keys labelled SYSTEM POWER ON (upper) and STANDBY (lower)."),
    ("TV / VCR", [447, 1740], "Two keys labelled TV (upper) and VCR (lower)."),
]

overview = {
    "_doc": ("Front matter of the Yamaha DSP-A1 service manual: cover data, the contents list mapped to PDF pages, the IMPORTANT "
             "NOTICE on the cover, the TO SERVICE PERSONNEL page (critical components, leakage-current test, chemical content notice), "
             "the market-code legend and the cabinet finishes. Conventions: `text` is always the manual's wording verbatim (including its "
             "own spelling slips, marked in `sic`); `plain` is my plain-language rewrite of that same text (kind 'derived' from the text "
             "beside it, confidence high; nothing is added); `beginner`, `why`, `safetyNote` and `explain` are explanations that are NOT "
             "printed in the manual and carry their own `kind` ('general' or 'derived') and `confidence` in a sibling object named "
             "`<field>Src` (e.g. `beginnerSrc`). Coordinates are pixels in work/pages/full/p-NN.png; bbox = [x, y, w, h], at = [cx, cy]. "
             "Fields added beyond the task schema: `product.cover` (every other string printed on the cover), `coverFigures` (the front-panel "
             "and remote-control drawings on the cover, with each labelled control), `contents[].printedPages` / `note` / `discrepancy`, "
             "`importantNotice[].n`/`kind`, `toServicePersonnel[].bullets`, `leakageTest.test` (structured limits), `markets[].summary` "
             "(per-market mains, consumption, video system and outlets gathered from the specification page) and `finishes[]` objects."),
    "_task": "T01",
    "_pages": [2, 3, 4],
    "product": {
        "model": "DSP-A1",
        "type": "DSP/AV AMPLIFIER",
        "maker": "YAMAHA CORPORATION",
        "makerAddress": "P.O.Box1, Hamamatsu, Japan",
        "documentTitle": "SERVICE MANUAL",
        "manualCode": "100611",
        "printed": "3K-626 [two small symbols] Printed in Japan '98.2",
        "printedNote": "The line at the bottom right of the cover reads '3K-626', then two small symbols (a square mark and a circled mark, probably paper/recycling marks; not legible as text), then \"Printed in Japan '98.2\", i.e. printed in Japan in February 1998. '100611' is printed in a box at the bottom left.",
        "src": src(2, COVER, [1040, 300, 1280, 520]),
        "cover": [
            {"what": "edge tab", "text": "DSP-A1", "src": src(2, COVER, [2395, 95, 85, 330])},
            {"what": "product type", "text": "DSP/AV AMPLIFIER", "src": src(2, COVER, [1310, 310, 990, 100])},
            {"what": "model", "text": "DSP-A1", "src": src(2, COVER, [1140, 440, 1160, 230])},
            {"what": "document title", "text": "SERVICE MANUAL", "src": src(2, COVER, [1370, 720, 930, 95])},
            {"what": "manual code (boxed)", "text": "100611", "src": src(2, COVER, [265, 3190, 180, 55])},
            {"what": "maker logo and address", "text": "YAMAHA / YAMAHA CORPORATION / P.O.Box1,Hamamatsu,Japan", "src": src(2, COVER, [1850, 3115, 460, 195])},
            {"what": "print line", "text": "3K-626 [symbols] Printed in Japan '98.2", "src": src(2, COVER, [1725, 3303, 585, 55])},
        ],
        "beginner": "The DSP-A1 is a home-cinema amplifier: one heavy box that selects between your audio and video sources, decodes surround sound (Dolby Digital, DTS, Dolby Pro Logic and Yamaha's own 'CINEMA DSP' sound fields) and contains seven power amplifiers to drive the speakers. This document is the factory service manual that Yamaha issued to its repair shops in February 1998.",
        "beginnerSrc": {"kind": "derived", "basis": "cover drawing (logos CINEMA DSP 7ch, DOLBY DIGITAL, dts), specification page (seven amplifier channels: main ×2, center, rear ×2, front ×2), print line '98.2", "confidence": "high"},
    },
    "coverFigures": [
        {
            "id": "front-panel",
            "title": "Front panel drawing (no caption printed)",
            "bbox": [815, 880, 1485, 660],
            "description": "Line drawing of the front of the amplifier. Upper half: STANDBY/ON button, the wide display window, a TAPE 2 MON button, the INPUT SELECTOR knob and the VOLUME knob. Lower half (normally hidden behind a hinged door): the SET MENU, NEXT, PROGRAM, EFFECT and INPUT MODE buttons, PHONES jack, BASS EXTENSION switch, BASS / TREBLE / BALANCE knobs, the REC OUT selector and the VIDEO AUX input jacks.",
            "features": [
                dict({"label": f[0], "at": f[1], "type": f[2], "what": f[3], "beginner": f[4],
                      "beginnerSrc": {"kind": "general", "confidence": "medium", "basis": "control names printed on the drawing plus ordinary AV-amplifier practice; the service manual itself does not describe the user controls"}},
                     **({"uncertain": True, "note": "Lettering too small in the 300-dpi 1-bit scan to be fully certain."} if len(f) > 5 else {}))
                for f in front_features
            ],
            "src": src(2, COVER, [815, 880, 1485, 660]),
        },
        {
            "id": "remote-control",
            "title": "Remote control transmitter drawing (no caption printed)",
            "bbox": [385, 890, 300, 1075],
            "description": "Line drawing of the handset, partly cut off at the bottom of the frame. The full remote-control section is on manual pages 99–103 (pdf pages 85–89).",
            "features": [{"label": f[0], "at": f[1], "what": f[2]} for f in remote_features],
            "note": "Key legends are tiny; the names were read from the drawing and agree with the input names on the front-panel display legend.",
            "src": src(2, COVER, [385, 890, 300, 1075]),
        },
    ],
    "contents": [
        {"title": "TO SERVICE PERSONNEL", "manualPages": "1", "pdfPages": [3], "src": src(2, COVER, [262, 2562, 965, 48])},
        {"title": "REAR PANELS", "manualPages": "1~2", "pdfPages": [3, 4], "src": src(2, COVER, [262, 2614, 965, 48])},
        {"title": "SPECIFICATIONS", "manualPages": "3~5", "pdfPages": [5, 6, 7], "note": "Manual page 3 = specification table, page 4 = sideways DSP parameter table, page 5 = SET MENU table and dimension drawings.", "src": src(2, COVER, [262, 2664, 965, 48])},
        {"title": "INTERNAL VIEW", "manualPages": "6", "pdfPages": [8], "src": src(2, COVER, [262, 2714, 965, 48])},
        {"title": "DISASSEMBLY PROCEDURES", "manualPages": "6~7", "pdfPages": [8, 9], "src": src(2, COVER, [262, 2764, 965, 48])},
        {"title": "ADJUSTMENTS", "manualPages": "8", "pdfPages": [10], "src": src(2, COVER, [262, 2815, 965, 48])},
        {"title": "SELF DIAGNOSIS FUNCTION", "manualPages": "9~21", "pdfPages": list(range(11, 24)), "src": src(2, COVER, [262, 2865, 965, 48])},
        {"title": "DISPLAY DATA", "manualPages": "21~22", "pdfPages": [23, 24], "src": src(2, COVER, [262, 2915, 965, 48])},
        {"title": "IC DATA", "manualPages": "23~37", "pdfPages": list(range(25, 40)), "src": src(2, COVER, [1335, 2562, 970, 48])},
        {"title": "BLOCK DIAGRAM", "manualPages": "38~41", "pdfPages": [40, 41], "note": "Two A3 spreads, each carrying two printed page numbers.", "src": src(2, COVER, [1335, 2614, 970, 48])},
        {"title": "PRINTED CIRCUIT BOARD", "manualPages": "42~64", "pdfPages": list(range(42, 54)), "note": "Twelve A3 spreads (two printed page numbers each); the last spread, pdf page 53, is manual pages 64–65 and also holds the pin connection diagram.", "src": src(2, COVER, [1335, 2664, 970, 48])},
        {"title": "PIN CONNECTION DIAGRAM", "manualPages": "65", "pdfPages": [53], "src": src(2, COVER, [1335, 2714, 970, 48])},
        {"title": "SCHEMATIC DIAGRAM", "manualPages": "66~73", "pdfPages": list(range(54, 62)), "src": src(2, COVER, [1335, 2764, 970, 48])},
        {"title": "PARTS LIST", "manualPages": "78~98", "pdfPages": list(range(62, 85)),
         "discrepancy": True,
         "note": "Printed as '78~98' on the cover, but the parts list really starts on manual page 74 (pdf page 62, headed 'PARTS LIST / ELECTRICAL PARTS LIST', printed page number 74). The cover entry looks like a misprint for 74~98. pdfPages here follow the real extent: electrical parts list pdf 62–78 (manual 74–91), exploded views pdf 79–80 (manual 92–94), mechanical parts list pdf 81–84 (manual 95–98).",
         "noteSrc": {"kind": "derived", "basis": "printed page number '74' and the heading on pdf page 62, compared with the cover's contents entry", "confidence": "high"},
         "src": src(2, COVER, [1335, 2815, 970, 48])},
        {"title": "REMOTE CONTROL TRANSMITTER", "manualPages": "99~103", "pdfPages": list(range(85, 90)), "src": src(2, COVER, [1335, 2865, 970, 48])},
    ],
    "contentsNotListed": [
        {"title": "Parts List for Carbon Resistors", "manualPages": "104", "pdfPages": [90], "note": "Present in the manual (pdf page 90) but not listed in the cover's contents.",
         "noteSrc": {"kind": "derived", "basis": "pdf page 90 heading and printed page number 104", "confidence": "high"}},
        {"title": "Back cover", "manualPages": None, "pdfPages": [91]},
        {"title": "HiFi Engine cover sheet (not part of the Yamaha manual)", "manualPages": None, "pdfPages": [1]},
    ],
    "contentsSrc": src(2, COVER, [262, 2440, 2045, 525]),
    "importantNotice": [
        {"n": 1, "heading": None, "kind": "statement",
         "text": "This manual has been provided for the use of authorized YAMAHA Retailers and their service personnel. It has been assumed that basic service procedures inherent to the industry, and more specifically YAMAHA Products, are already known and understood by the users, and have therefore not been restated.",
         "plain": "This manual was written for Yamaha dealers and their trained repair staff. It assumes you already know normal repair-shop practice and how Yamaha products are built, so it does not explain the basics.",
         "beginner": "Take this seriously if you are new: the manual tells you WHAT to check and adjust, not HOW to work safely inside mains-powered equipment. This site adds those basics, but they are our additions, not Yamaha's.",
         "beginnerSrc": {"kind": "general", "confidence": "high"},
         "src": src(2, COVER, [822, 1632, 1440, 112])},
        {"n": 2, "heading": "WARNING", "kind": "warning",
         "text": "Failure to follow appropriate service and safety procedures when servicing this product may result in personal injury, destruction of expensive components, and failure of the product to perform as specified. For these reasons, we advise all YAMAHA product owners that any service required should be performed by an authorized YAMAHA Retailer or the appointed service representative.",
         "plain": "If you service this amplifier without following proper repair and safety procedures you can hurt yourself, destroy expensive parts, and leave the amplifier working worse than it should. Yamaha therefore advises owners to have all repairs done by an authorised Yamaha dealer or its appointed service agent.",
         "beginner": "This is a mains-powered amplifier. Inside are parts connected directly to the wall socket, power-amplifier supply rails and large storage capacitors that hold a dangerous amount of energy and stay charged after the plug is pulled. A slip of a probe can injure you or destroy the output stage in an instant. (For scale only: the schematics print about +47.7 V / −47.6 V on the main, centre and rear output stages and about +27.2 V / −27.3 V on the front-effect stages at idle. These are schematic operating points, not maximum values.)",
         "beginnerSrc": {"kind": "derived", "confidence": "high", "basis": "general amplifier safety; the rail readings are the idle values printed on the MAIN schematic (pdfPage 61) and VIDEO (5) schematic (pdfPage 60), measured to circuit ground; the warning on page 2 itself gives no voltages"},
         "src": src(2, COVER, [822, 1757, 1440, 140])},
        {"n": 3, "heading": "IMPORTANT", "kind": "important", "sic": "'principle-agent' is the manual's own spelling (principal-agent is meant).",
         "text": "The presentation or sale of this manual to any individual or firm does not constitute authorization, certification or recognition of any applicable technical capabilities, or establish a principle-agent relationship of any form.",
         "plain": "Owning or buying this manual does not make you an authorised or certified Yamaha repairer, and it does not make you Yamaha's agent in any way.",
         "src": src(2, COVER, [822, 1911, 1440, 106])},
        {"n": 4, "heading": None, "kind": "statement",
         "text": "The data provided is believed to be accurate and applicable to the unit(s) indicated on the cover. The research, engineering, and service departments of YAMAHA are continually striving to improve YAMAHA products. Modifications are, therefore, inevitable and specifications are subject to change without notice or obligation to retrofit. Should any discrepancy appear to exist, please contact the distributor's Service Division.",
         "plain": "Yamaha believes the information is correct for the model named on the cover. Because Yamaha keeps improving its products, the design and the specifications can change without notice, and Yamaha is not obliged to update older units. If something in the manual does not match the amplifier in front of you, ask the distributor's service department.",
         "beginner": "Expect small differences between this manual and a real unit: a later production run can have changed parts. But what is fitted is not automatically right either: it could be an earlier wrong replacement, even at a safety-marked position. When the unit and the manual disagree, write down the part that is fitted, the model and any revision marks, and settle the difference from Yamaha service information or the distributor's service department (as the manual says) before choosing a replacement.",
         "beginnerSrc": {"kind": "derived", "confidence": "high", "basis": "the manual's own instruction on page 2 (contact the distributor's Service Division if a discrepancy appears) plus general repair practice"},
         "src": src(2, COVER, [822, 2027, 1440, 142])},
        {"n": 5, "heading": "WARNING", "kind": "warning", "sic": "'buss' is the manual's spelling of 'bus'.",
         "text": "Static discharges can destroy expensive components. Discharge any static electricity your body may have accumulated by grounding yourself to the ground buss in the unit (heavy gauge black wires connect to this buss).",
         "plain": "Static electricity from your body can destroy expensive parts. Before touching anything inside, discharge yourself by touching the amplifier's ground bus, the common ground point that the thick black wires connect to.",
         "beginner": "The digital chips in this amplifier (signal processors, memories, converters) can be killed by a static spark too small for you to feel. Touching the amplifier's ground before you touch a board brings you to the same voltage as the circuit, so no spark can jump. A grounded wrist strap does the same job continuously. Only do this with the mains plug pulled out.",
         "beginnerSrc": {"kind": "general", "confidence": "high"},
         "src": src(2, COVER, [822, 2184, 1440, 106])},
        {"n": 6, "heading": "IMPORTANT", "kind": "important",
         "text": "Turn the unit OFF during disassembly and part replacement. Recheck all work before you apply power to the unit.",
         "plain": "Switch the amplifier off before you take it apart or change a part. Check all your work again before you switch it back on.",
         "safetyNote": "'Off' at the front button is only standby on this amplifier. Pull the mains plug, and give the large power-supply capacitors time to discharge (and confirm with a meter) before touching the boards.",
         "safetyNoteSrc": {"kind": "general", "confidence": "high", "basis": "the front button is marked STANDBY/ON on the cover drawing; capacitor discharge is general practice"},
         "src": src(2, COVER, [819, 2292, 1442, 72])},
    ],
    "importantNoticeSrc": src(2, COVER, [795, 1535, 1510, 850]),
    "toServicePersonnel": [
        {"n": 1, "title": "Critical Components Information",
         "text": "1. Critical Components Information. Components having special characteristics are marked and must be replaced with parts having specifications equal to those originally installed.",
         "plain": "Some parts are specially marked in this manual because their exact properties matter for safety. When you replace one of these, the new part must have the same specifications as the original.",
         "beginner": "Certain parts, such as fuses, fusible (safety) resistors, mains capacitors, the power transformer and similar, are chosen so that the amplifier fails safely instead of catching fire or putting mains voltage on the case. Yamaha flags them in the schematic and parts list. Never fit a 'near enough' substitute for a flagged part. Fit the listed Yamaha part, or a replacement verified to meet every safety-critical specification of the original, not just its nominal rating: for a fuse also its time characteristic, breaking capacity and size; for a resistor its fusible or flame-proof type and wattage; for a capacitor its voltage and safety class; plus any safety approvals. Keep to the part listed for your board and market version.",
         "beginnerSrc": {"kind": "general", "confidence": "high", "basis": "general practice for safety-critical components; see the note at the head of the parts list (manual page 74) for the manual's own marking"},
         "src": src(3, "1", [212, 409, 960, 166])},
        {"n": 2, "title": "Leakage Current Measurement (For 120V Models Only)",
         "text": "2. Leakage Current Measurement (For 120V Models Only). When service has been completed, it is imperative to verify that all exposed conductive surfaces are properly insulated from supply circuits.",
         "bullets": [
             {"text": "Meter impedance should be equivalent to 1500 ohm shunted by 0.15µF.", "plain": "Use a leakage tester whose input looks like a 1500 Ω resistor in parallel with a 0.15 µF capacitor.", "src": src(3, "1", [208, 785, 965, 85])},
             {"text": "Leakage current must not exceed 0.5mA.", "plain": "The leakage current must be 0.5 mA or less.", "src": src(3, "1", [208, 892, 700, 50])},
             {"text": "Be sure to test for leakage with the AC plug in both polarities.", "plain": "Do the test with the supply connected both ways round (both polarities). On a service bench this is done with a leakage tester or test set-up that reverses the polarity for you; never force, file down or modify a polarized plug to turn it round.", "src": src(3, "1", [208, 962, 905, 90])},
         ],
         "plain": "After a repair (on the 120 V models) you must prove that no metal part a user can touch is connected to the mains. Do this by measuring the leakage current as described below.",
         "see": "leakageTest",
         "src": src(3, "1", [208, 593, 965, 460])},
    ],
    "toServicePersonnelSrc": src(3, "1", [208, 290, 2040, 765]),
    "leakageTest": {
        "title": "Leakage Current Measurement (For 120V Models Only)",
        "appliesTo": "For 120V Models Only (as printed). On the specification page the 120 V models are U (U.S.A.) and C (Canada); the multi-voltage R and T models can also be set to 120 V.",
        "appliesToSrc": {"kind": "derived", "basis": "heading on manual page 1 + Power Supply lines on manual page 3", "confidence": "high"},
        "text": "When service has been completed, it is imperative to verify that all exposed conductive surfaces are properly insulated from supply circuits. ● Meter impedance should be equivalent to 1500 ohm shunted by 0.15µF. ● Leakage current must not exceed 0.5mA. ● Be sure to test for leakage with the AC plug in both polarities.",
        "steps": [
            {"n": 1, "plain": "Finish the repair and put the amplifier completely back together (all covers and screws fitted).", "kind": "derived", "basis": "'When service has been completed'", "confidence": "high"},
            {"n": 2, "plain": "Stand the amplifier on an insulating (non-conducting) table, so the only path to earth is through your tester.", "kind": "derived", "basis": "figure: EQUIPMENT UNDER TEST drawn on an INSULATING TABLE", "confidence": "high"},
            {"n": 3, "plain": "Plug the amplifier into the wall outlet and switch it on.", "kind": "derived", "basis": "figure: plug drawn between WALL OUTLET and EQUIPMENT UNDER TEST", "confidence": "high"},
            {"n": 4, "plain": "Connect an AC leakage tester (or an equivalent meter network of 1500 Ω in parallel with 0.15 µF) between earth ground and each exposed metal part of the amplifier in turn, the cabinet, screws, jack shells, speaker terminals.", "kind": "derived", "basis": "figure: AC LEAKAGE TESTER OR EQUIVALENT with one lead to an earth symbol and one arrow to the equipment; text 'all exposed conductive surfaces'; bullet 1", "confidence": "high"},
            {"n": 5, "plain": "Read the leakage current. It must not be more than 0.5 mA on any exposed metal part.", "kind": "manual"},
            {"n": 6, "plain": "Repeat the measurements with the supply polarity reversed. Do this with the polarity-reversing switch of an approved leakage tester or a purpose-built bench test arrangement, on a qualified service bench. Do not pull the plug and turn it round in a wall outlet, and never force, file down or modify a polarized plug (the Canadian model's plug has a wide blade that must go in the wide slot). Both polarities must pass.", "kind": "derived", "basis": "Printed requirement: 'test for leakage with the AC plug in both polarities' (page 3). How to reverse polarity safely is added: the owner's manual's Canadian-model notice requires the wide blade in the wide slot, and the mechanical parts list (pdfPage 82, ref 16) gives one power cord VU122900 for U and C.", "confidence": "high", "url": "https://data.yamaha.com/files/download/other_assets/6/313916/DSP-A1.pdf#page=6"},
            {"n": 7, "plain": "If any reading is above 0.5 mA, do not return the amplifier to use: find and fix the insulation fault first.", "kind": "general", "confidence": "high"},
        ],
        "limits": [
            {"what": "leakage current (maximum)", "value": "0.5mA", "plainValue": "0.5 mA", "src": src(3, "1", [208, 892, 700, 50])},
            {"what": "meter impedance", "value": "1500 ohm shunted by 0.15µF", "plainValue": "1500 Ω in parallel with 0.15 µF", "src": src(3, "1", [208, 785, 965, 85])},
            {"what": "plug polarity", "value": "test with the AC plug in both polarities", "src": src(3, "1", [208, 962, 905, 90])},
        ],
        "test": {"maxLeakage_mA": 0.5, "meterResistance_ohm": 1500, "meterShuntCapacitance_uF": 0.15, "bothPlugPolarities": True},
        "figure": {
            "bbox": [1285, 448, 965, 372],
            "labels": [
                {"text": "WALL OUTLET", "at": [1360, 508]},
                {"text": "EQUIPMENT UNDER TEST", "at": [1728, 506]},
                {"text": "AC LEAKAGE TESTER OR EQUIVALENT", "at": [2125, 490]},
                {"text": "INSULATING TABLE", "at": [1725, 760]},
            ],
            "description": "Block sketch, left to right: a WALL OUTLET (two-slot socket); a mains plug and lead going to a box marked EQUIPMENT UNDER TEST, which sits on a slab marked INSULATING TABLE; and a box marked AC LEAKAGE TESTER OR EQUIVALENT. The tester has two connections: an arrow pointing at the equipment under test (its probe, touched to exposed metal) and a lead down to an earth-ground symbol.",
        },
        "beginner": "Mains electricity must never reach the metal a person can touch. After a repair a pinched wire, a missing insulating washer or a solder splash can create a hidden path from the mains side to the case. The leakage tester measures the tiny current that would flow through a person standing on the ground and touching the amplifier; the 1500 Ω / 0.15 µF network imitates the human body. For this post-service test on the 120 V models, Yamaha's limit is 0.5 mA: that is the most the tester may read with that network, in both supply polarities. It is a pass/fail limit for this test, not a promise that such a current is harmless to touch; anything above it means an insulation fault to find and fix. The test is done in both polarities because a fault may only show when the live conductor is on one particular side. Reverse the polarity with the tester or bench set-up, never by forcing or modifying the plug; the Canadian model has a polarized plug.",
        "beginnerSrc": {"kind": "general", "confidence": "high"},
        "technician": "Post-repair hot leakage check, 120 V models: EUT on insulating surface, powered from the line; leakage tester (1.5 kΩ // 0.15 µF network) from earth ground to every exposed conductive part; limit 0.5 mA (maximum measured value for this test, not a general safe-touch threshold); repeat in the reverse supply polarity using the tester's or bench supply's polarity-reversal facility. Do not reverse, force or modify the polarized (C model) plug.",
        "safetyNote": "This test is done with the amplifier live, on a qualified service bench with an approved leakage tester or test arrangement. Touch only the insulated probe. The manual prints the procedure for the 120 V models only; for other markets follow the local electrical-safety test requirement.",
        "safetyNoteSrc": {"kind": "general", "confidence": "high"},
        "src": src(3, "1", [208, 593, 2042, 460]),
    },
    "chemicalNotice": {
        "heading": "WARNING: CHEMICAL CONTENT NOTICE!",
        "text": "The solder used in the production of this product contains LEAD. In addition, other electrical/electronic and/or plastic (where applicable) components may also contain traces of chemicals found by the California Health and Welfare Agency (and possibly other entities) to cause cancer and/or birth defects or other reproductive harm.\n\nDO NOT PLACE SOLDER, ELECTRICAL/ELECTRONIC OR PLASTIC COMPONENTS IN YOUR MOUTH FOR ANY REASON WHATSOEVER!\n\nAvoid prolonged, unprotected contact between solder and your skin! When soldering, do not inhale solder fumes or expose eyes to solder/flux vapor!\n\nIf you come in contact with solder or components located inside the enclosure of this product, wash your hands before handling food.",
        "paragraphs": [
            {"text": "The solder used in the production of this product contains LEAD. In addition, other electrical/electronic and/or plastic (where applicable) components may also contain traces of chemicals found by the California Health and Welfare Agency (and possibly other entities) to cause cancer and/or birth defects or other reproductive harm.",
             "plain": "The solder in this amplifier contains lead. Other electrical, electronic and plastic parts may also contain traces of chemicals that the California Health and Welfare Agency (and possibly other bodies) has found to cause cancer, birth defects or other reproductive harm.",
             "src": src(3, "1", [212, 1196, 2050, 142])},
            {"text": "DO NOT PLACE SOLDER, ELECTRICAL/ELECTRONIC OR PLASTIC COMPONENTS IN YOUR MOUTH FOR ANY REASON WHATSOEVER!",
             "plain": "Never put solder or any electrical, electronic or plastic part in your mouth, for example, do not hold solder or screws between your lips or teeth.",
             "src": src(3, "1", [212, 1366, 2050, 98])},
            {"text": "Avoid prolonged, unprotected contact between solder and your skin! When soldering, do not inhale solder fumes or expose eyes to solder/flux vapor!",
             "plain": "Do not handle solder with bare hands for long periods. When soldering, do not breathe the fumes and keep the solder and flux vapour away from your eyes.",
             "src": src(3, "1", [212, 1505, 2050, 100])},
            {"text": "If you come in contact with solder or components located inside the enclosure of this product, wash your hands before handling food.",
             "plain": "After touching solder or any part inside the amplifier, wash your hands before you touch food.",
             "src": src(3, "1", [212, 1642, 2050, 100])},
        ],
        "plain": "The solder in this 1998 amplifier is leaded, and some parts may contain other harmful chemicals. Keep solder and parts out of your mouth, avoid long skin contact with solder, do not breathe soldering fumes or let them reach your eyes, and wash your hands after working inside the amplifier before you eat.",
        "beginner": "Lead is a poison that builds up in the body. The practical rules: work in a ventilated place or use a fume extractor, do not eat, drink or smoke at the bench, and wash your hands when you finish. If you repair with modern lead-free solder, be aware it needs a hotter iron and does not always mix well with the old leaded joints.",
        "beginnerSrc": {"kind": "general", "confidence": "high"},
        "src": src(3, "1", [212, 1098, 2050, 645]),
    },
    "markets": [],   # filled below
    "marketsNote": "The legend is printed once, at the bottom of the specification page (manual page 3), in bold italics. 'J' (Japan) is not in this legend. The spelling 'U. S. A model' is the manual's.",
    "marketsSrc": src(5, "3", [1285, 2585, 940, 170]),
    "finishes": [
        {"name": "Black", "asPrinted": ["Black Panel model (specification page)", "Black model (dimension drawing)"],
         "size": "435 x 191 x 473mm (17-1/8\" x 7-9/16\" x 18-5/8\")", "weight": "23.0kg (50 lbs. 11 oz)",
         "src": src(5, "3", [1285, 2185, 965, 85])},
        {"name": "Titanium", "asPrinted": ["Titanium & Gold Panel models (specification page)", "Titanium model & Gold model (dimension drawing)"],
         "size": "473 x 191.5 x 473mm (18-5/8\" x 7-9/16\" x 18-5/8\")", "weight": "25.0kg (55 lbs. 1 oz)",
         "src": src(5, "3", [1285, 2262, 965, 90])},
        {"name": "Gold", "asPrinted": ["Titanium & Gold Panel models (specification page)", "Titanium model & Gold model (dimension drawing)"],
         "size": "473 x 191.5 x 473mm (18-5/8\" x 7-9/16\" x 18-5/8\")", "weight": "25.0kg (55 lbs. 1 oz)",
         "src": src(5, "3", [1285, 2262, 965, 90])},
    ],
    "finishesNote": "The manual names three front-panel finishes: Black, Titanium and Gold. The titanium and gold versions are 38 mm wider (473 mm against 435 mm), 0.5 mm taller and 2 kg heavier; their dimension drawing shows an extra panel on each side of the cabinet. These pages do not say which markets received which finish, the parts lists (electrical: manual pages 74–91, mechanical: 95–98) are the place to look for finish- and market-specific parts.",
    "finishesNoteSrc": {"kind": "derived", "basis": "Dimensions and Weight lines on manual page 3; dimension drawings on manual page 5", "confidence": "high"},
}

M3 = "3"
market_rows = [
    ("U", "U. S. A model", "U.S.A.", [1290, 2588, 380, 40], "AC 120V, 60Hz", "500W", "NTSC", "2 switched (120W max. total) + 1 unswitched (180W max. total)", [345, 487, 838, 735]),
    ("C", "Canadian model", "Canada", [1290, 2630, 400, 40], "AC 120V, 60Hz", "500W, 650VA", "NTSC", "2 switched (100W max. total) + 1 unswitched (180W max. total)", [345, 1397, 838, 735]),
    ("B", "British model", "Britain", [1290, 2670, 370, 40], "AC 230V, 50Hz", "500W", "PAL", "1 switched (100W max. total)", [1425, 487, 815, 735]),
    ("A", "Australian model", "Australia", [1290, 2712, 420, 40], "AC 240V, 50Hz", "500W", "PAL", "1 switched (100W max. total)", [333, 2320, 840, 750]),
    ("G", "European model", "Europe", [1815, 2588, 410, 40], "AC 230V, 50Hz", "500W", "PAL", "1 switched (100W max. total)", [1405, 1400, 835, 735]),
    ("R", "General model", "General (other export markets)", [1815, 2630, 390, 40], "AC 110/120/220/240V 60/50Hz", "500W", "NTSC/PAL", "2 switched (100W max. total) + 1 unswitched (200W max. total)", [222, 2195, 1990, 845]),
    ("T", "China model", "China", [1815, 2670, 360, 40], "AC 110/120/220/240V 60/50Hz", "500W", "NTSC/PAL", "2 switched (100W max. total) + 1 unswitched (200W max. total)", [222, 2195, 1990, 845]),
]
for code, printed, region, bb, ps, pc, vid, outl, rp in market_rows:
    overview["markets"].append({
        "code": code,
        "name": printed,
        "asPrinted": f"{code} ....... {printed}",
        "region": region,
        "summary": {"powerSupply": ps, "powerConsumption": pc, "videoSignalType": vid, "acOutlets": outl,
                    "src": src(5, M3, [1285, 890, 965, 1250]),
                    "note": "Gathered from the Power Supply, Power Consumption, Video Signal Type and AC Outlets lines of the specification page; see specs.json for each line."},
        "rearPanelDrawing": {"pdfPage": 3 if code in ("R", "T") else 4, "manualPage": "1" if code in ("R", "T") else "2", "bbox": rp},
        "src": src(5, M3, bb),
    })

dump('overview.json', overview)

# ----------------------------------------------------------------------------------------------
# specs.json
# ----------------------------------------------------------------------------------------------
LX, LW = 205, 965     # left column x / width
RX, RW = 1285, 965    # right column


OM_SPEC_URL = "https://data.yamaha.com/files/download/other_assets/6/313916/DSP-A1.pdf#page=78"
OM_LOCAL = "work/tmp/T22a-pages/om/DSP-A1_om.pdf (printed page 76, SPECIFICATIONS)"


def om(value, condition=None, note=None):
    d = {"value": value, "kind": "external", "url": OM_SPEC_URL, "source": "Yamaha DSP-A1 owner's manual, SPECIFICATIONS", "localCopy": OM_LOCAL}
    if condition: d["condition"] = condition
    if note: d["note"] = note
    return d


def item(col, y, label, value, models=None, h=44, **extra):
    x, w = (LX, LW) if col == 'L' else (RX, RW)
    d = {"label": label, "value": value, "models": models, "src": src(5, M3, [x, y - 4, w, h])}
    d.update(extra)
    return d


def group(col, y0, y1, title, items, beginner, bkind="general", conf="high", **extra):
    x, w = (LX, LW) if col == 'L' else (RX, RW)
    g = {"title": title}
    g.update(extra)
    g["items"] = items
    g["beginner"] = beginner
    g["beginnerSrc"] = {"kind": bkind, "confidence": conf}
    g["src"] = src(5, M3, [x, y0 - 6, w, y1 - y0 + 6])
    return g


RT, UCRT, BG = ["R", "T"], ["U", "C", "R", "T"], ["B", "G"]
groups = [
    group('L', 400, 606, "Minimum RMS Output Power Per Channel", [
        item('L', 440, "Main (20Hz–20kHz, 0.015% THD, 8Ω)", "110W + 110W"),
        item('L', 481, "Center (20Hz–20kHz, 0.015% THD, 8Ω)", "110W"),
        item('L', 523, "Rear (20Hz–20kHz, 0.015% THD, 8Ω)", "110W + 110W"),
        item('L', 565, "Front (1kHz, 0.05% THD, 8Ω)", "35W + 35W"),
    ], "The guaranteed continuous power of each of the seven built-in amplifiers into an 8 Ω speaker: 110 W for each main (left/right), center and rear channel across the whole audible range at very low distortion, and 35 W for each of the two small 'front effect' channels. For a repairer this is the pass mark: a healthy channel must reach this power on a dummy load before the waveform clips or distortion rises. A channel that clips early, or distorts well below this, has a fault in its power amplifier or supply.",
        technician="5 × 110 W (main L/R, center, rear L/R; 20 Hz–20 kHz, 0.015 % THD, 8 Ω) + 2 × 35 W (front effect L/R; 1 kHz, 0.05 % THD, 8 Ω)."),
    group('L', 604, 813, "Maxmum Power Per Channel", [
        item('L', 649, "Main (1kHz, 10% THD, 8Ω)", "150W + 150W", RT, ownerManual=om("150W+150W", "1 kHz, 10% THD, 6Ω, both channels driven [China and General models only]", "The owner's manual prints the same power and distortion figures into 6 Ω; the service manual prints 8 Ω. Which load Yamaha intended is unresolved.")),
        item('L', 690, "Center (1kHz, 10% THD, 8Ω)", "150W", RT, ownerManual=om("150W", "1 kHz, 10% THD, 6Ω, both channels driven [China and General models only]", "The owner's manual prints the same power and distortion figures into 6 Ω; the service manual prints 8 Ω. Which load Yamaha intended is unresolved.")),
        item('L', 730, "Rear (1kHz, 10% THD, 8Ω)", "150W + 150W", RT, ownerManual=om("150W+150W", "1 kHz, 10% THD, 6Ω, both channels driven [China and General models only]", "The owner's manual prints the same power and distortion figures into 6 Ω; the service manual prints 8 Ω. Which load Yamaha intended is unresolved.")),
        item('L', 772, "Front (1kHz, 10% THD, 8Ω)", "45W + 45W", RT, ownerManual=om("45W+45W", "1 kHz, 10% THD, 6Ω, both channels driven [China and General models only]", "The owner's manual prints the same power and distortion figures into 6 Ω; the service manual prints 8 Ω. Which load Yamaha intended is unresolved.")),
    ], "The power when the amplifier is driven hard into clipping (10 % distortion) at 1 kHz. It is always a bigger number than the clean 'RMS' power and is quoted only for the General and China models. Yamaha's own documents disagree on the load: this service page prints 8 Ω, the owner's manual prints the same figures into 6 Ω with both channels driven. Do not use this disputed, high-distortion figure as a bench acceptance test without the applicable service revision, at 10 % distortion the output is visibly flattened on an oscilloscope anyway.",
        titleAsPrinted="Maxmum Power Per Channel (R, T models only)", sic="'Maxmum' is the manual's spelling.", models=RT,
        discrepancy={"kind": "external", "url": OM_SPEC_URL, "localCopy": OM_LOCAL,
                     "text": "Service manual page 3 prints 8Ω for all four maximum-power entries. The owner's manual (Maximum Power [China and General models only]) prints 1 kHz, 10% THD, 6Ω, both channels driven, for the same 150W/150W/150W/45W figures. Both are kept; which load is the intended acceptance condition is unresolved."}),
    group('L', 813, 938, "Dynamic Power Per Channel", [
        item('L', 897, "Main (8Ω/6Ω/4Ω/2Ω)", "150W/180W/240W/340W", UCRT,
             parsed=[{"load": "8Ω", "power": "150W"}, {"load": "6Ω", "power": "180W"}, {"load": "4Ω", "power": "240W"}, {"load": "2Ω", "power": "340W"}]),
    ], "Short-burst power: what a main channel can deliver for a few thousandths of a second (a drum hit) before the power supply sags. The figure rises as the speaker impedance falls, showing that the output stage and supply can deliver heavy current briefly. It depends on healthy reservoir capacitors, tired capacitors reduce it.",
        titleAsPrinted="Dynamic Power Per Channel (U, C, R, T models only)", subtitle="(by IHF Dynamic Headroom Measuring Method)", models=UCRT),
    group('L', 938, 1023, "DIN Standard Output Power Per Channel", [
        item('L', 980, "Main (1kHz, 0.7% THD, 4Ω)", "180W", BG),
    ], "The same amplifier rated the German (DIN) way for the British and European models: 1 kHz, 4 Ω load, 0.7 % distortion. A lower load and a looser distortion limit give a bigger number; it is not a more powerful amplifier.",
        titleAsPrinted="DIN Standard Output Power Per Channel (B, G models only)", models=BG),
    group('L', 1023, 1107, "Dynamic Headroom", [
        item('L', 1065, "Main (8Ω)", "1.3dB", UCRT),
    ], "How much louder than its continuous rating the amplifier can go for a brief peak, in decibels. 1.3 dB corresponds to roughly 150 W peaks against the 110 W continuous rating.",
        titleAsPrinted="Dynamic Headroom (U, C, R, T models only)", models=UCRT),
    group('L', 1107, 1188, "IEC Power", [
        item('L', 1148, "Main (1kHz, 0.015% THD, 8Ω)", "120W", BG),
    ], "Another rating method (IEC) used for the British and European models: 120 W at 1 kHz into 8 Ω at 0.015 % distortion.",
        titleAsPrinted="IEC Power (B, G models only)", models=BG),
    group('L', 1188, 1274, "Damping Factor", [
        item('L', 1231, "Main, Center (20Hz–20kHz, 8Ω)", "200"),
    ], "A measure of how firmly the amplifier controls the speaker cone: the speaker impedance (8 Ω) divided by the amplifier's own output impedance. 200 means the output looks like about 0.04 Ω. Burnt speaker-relay contacts, a poor solder joint in the output path or a tired output inductor raise that resistance and lower this figure.",
        bkind="general"),
    group('L', 1274, 1439, "Input Sensitivity/Impedance", [
        item('L', 1315, "Phono MM", "2.5mV/47kΩ"),
        item('L', 1358, "CD etc", "150mV/47kΩ"),
        item('L', 1397, "MAIN IN", "1.0V/47kΩ"),
    ], "How small a signal at each input drives the amplifier to full rated power (with the volume at maximum), and the load the input presents to the source. A record-player cartridge gives only a few thousandths of a volt, so PHONO is far more sensitive than CD and the other line inputs. MAIN IN goes straight to the power amplifiers: 1 V there gives full power. Use these figures as test-signal levels when checking a channel."),
    group('L', 1439, 1567, "Maximum Input Signal", [
        item('L', 1482, "Phono MM", "130mV"),
        item('L', 1524, "CD etc", "2.3V"),
    ], "The largest input the first stages accept at 1 kHz before they overload (0.05 % distortion). If an input distorts at normal source levels below these figures, suspect the input stage rather than the power amplifier.",
        titleAsPrinted="Maximum Input Signal (1kHz, 0.05% THD)"),
    group('L', 1567, 1772, "Output Level/Impedance", [
        item('L', 1606, "REC OUT", "150mV/1kΩ", ownerManual=om("150 mV/1.5 kΩ", note="Owner's manual gives 1.5 kΩ; the service manual prints 1kΩ. Unresolved.")),
        item('L', 1647, "PRE OUT (MAIN, CENTER, REAR, FRONT)", "1V/1.2kΩ"),
        item('L', 1690, "SW OUT (SPLIT L/R)", "2.0V/1.2kΩ", ownerManual=om("1.2V/1.2 kΩ", "EFFECT OFF", "Owner's manual: SUBWOOFER (SPLIT L, R) (EFFECT OFF) 1.2V/1.2 kΩ. The service table states no effect condition for this row.")),
        item('L', 1730, "SW OUT (MONO)", "4.0V/1.2kΩ", ownerManual=om("2V/1.2 kΩ", "EFFECT OFF", "Owner's manual: SUBWOOFER (MONO) (EFFECT OFF) 2V/1.2 kΩ. The service table states no effect condition for this row.")),
    ], "The signal level at the line-level output jacks, and the output's own source impedance. REC OUT feeds recorders; PRE OUT are the preamplifier outputs for each channel; SW OUT are the subwoofer outputs (a mono jack and a split left/right pair). These are the levels to expect on an oscilloscope or millivoltmeter at those jacks when the unit is driven to rated output. Caution: Yamaha's owner's manual gives different figures for three rows; REC OUT 150 mV/1.5 kΩ, and with EFFECT OFF the subwoofer outputs 1.2 V (split) and 2 V (mono); and this service table names no effect condition. Establish the input signal and the mode before treating either set as a bench limit.",
        discrepancy={"kind": "external", "url": OM_SPEC_URL, "localCopy": OM_LOCAL,
                     "text": "Service page 3: REC OUT 150mV/1kΩ, SW OUT (SPLIT L/R) 2.0V/1.2kΩ, SW OUT (MONO) 4.0V/1.2kΩ, no effect condition. Owner's manual: REC OUT 150 mV/1.5 kΩ; SUBWOOFER (SPLIT L, R) (EFFECT OFF) 1.2V/1.2 kΩ; SUBWOOFER (MONO) (EFFECT OFF) 2V/1.2 kΩ. Both kept; unresolved."}),
    group('L', 1772, 1853, "Maximum Voltage Output", [
        item('L', 1812, "PRE OUT (MAIN L/R)", "3V"),
    ], "The most the main pre-outputs can deliver before distortion reaches 1 %.",
        titleAsPrinted="Maximum Voltage Output (20Hz–20kHz, 1% THD)"),
    group('L', 1853, 1981, "Headphone Jack Rated Output/Impedance", [
        item('L', 1899, "Input CD etc, 50mV RL=8Ω", "0.2V"),
        item('L', 1942, "Impedance", "100Ω"),
    ], "With 50 mV fed into a line input, the PHONES jack gives 0.2 V into an 8 Ω test load, and the jack has 100 Ω output impedance. The headphones have their own small amplifier: the schematic (pdfPage 59, PHONES AMP on the TONE CONTROL board) shows the dual op-amp IC804 (NJM4556AL) feeding the HL and HR lines through the two 100 Ω resistors R860 and R861. So for a dead or weak headphone channel while the speakers work, check that stage (IC804, R860/R861, its supply and the signal feeding it) and the jack, not the power amplifier.",
        bkind="derived", conf="high"),
    group('L', 1981, 2062, "Frequency Response", [
        item('L', 2022, "CD etc", "0±0.5dB"),
    ], "From the lowest to the highest audible note (20 Hz to 20 kHz) the line inputs are amplified equally, within half a decibel. A response that droops at either end points to dried-out coupling capacitors or a tone/filter circuit fault.",
        titleAsPrinted="Frequency Response (20Hz–20kHz)"),
    group('L', 2062, 2146, "RIAA Equalization Deviation", [
        item('L', 2104, "Phono MM", "0±0.5dB"),
    ], "Records are cut with the bass reduced and the treble boosted; the phono stage must apply the exact opposite curve (the RIAA curve). This line says it follows that curve within half a decibel. Drifted capacitors in the phono equaliser show up as an error here.",
        titleAsPrinted="RIAA Equalization Deviation (20Hz–20kHz)"),
    group('L', 2146, 2352, "Total Harmonic Distortion", [
        item('L', 2190, "Phono MM to REC OUT, 3V", "0.01%"),
        item('L', 2231, "CD etc to PRE OUT (MAIN L/R), 1V", "0.005%"),
        item('L', 2272, "MAIN IN to SP out (MAIN L/R, CENTER) 55W/8Ω", "0.005%", h=84,
             labelLines=["MAIN IN to SP out (MAIN L/R, CENTER)", "55W/8Ω"]),
    ], "Distortion is how much the amplifier alters the shape of the signal, as a percentage. Three paths are specified separately: the phono stage, the preamplifier, and the power amplifiers alone (MAIN IN to speaker terminals at half power). Testing the paths separately tells you which section a distortion fault is in.",
        titleAsPrinted="Total Harmonic Distortion (20Hz–20kHz)"),
    group('L', 2352, 2481, "Signal-to-Noise Ratio", [
        item('L', 2400, "Phono MM (Input Shorted), 5mV", "More than 86dB"),
        item('L', 2440, "CD etc (Input Shorted), 150mV", "More than 96dB"),
    ], "How far the background hiss and hum sit below the music. Bigger is quieter. The figure is measured under set conditions: IHF-A weighting, input shorted, at the stated reference levels (5 mV phono, 150 mV line). So passing or failing it needs that measurement, not your ears. Audible noise is still a useful symptom: hum usually points to power-supply filtering or a grounding fault, hiss to a noisy transistor or op-amp.",
        titleAsPrinted="Signal-to-Noise Ratio (IHF-A Network)"),
    group('L', 2481, 2564, "Residual Noise", [
        item('L', 2524, "MAIN L/R SP out", "150µV"),
    ], "The noise voltage left at the main speaker terminals with no signal: 150 millionths of a volt, inaudible from a normal listening position.",
        titleAsPrinted="Residual Noise (IHF-A Network)"),
    group('L', 2564, 2777, "Channel Separation", [
        item('L', 2607, "Phono MM Input shorted 1kHz/10kHz", "More than 70dB/60dB", h=84,
             labelLines=["Phono MM Input shorted", "1kHz/10kHz"]),
        item('L', 2688, "CD etc Input 5.1kΩ Terminated 1kHz/10kHz", "More than 70dB/60dB", h=84,
             labelLines=["CD etc Input 5.1kΩ Terminated", "1kHz/10kHz"]),
    ], "How little of the left signal leaks into the right channel and the other way round. Poor separation after a repair usually means a wiring, grounding or input-switching fault.",
        titleAsPrinted="Channel Separation (Vol –30dB)"),
    group('L', 2777, 3066, "Tone Control Characteristics", [
        item('L', 2858, "Bass: Boost/Cut", "±10dB (50Hz)", subgroup="Bass", labelAsPrinted="Boost/Cut"),
        item('L', 2898, "Bass: Turnover frequency", "350Hz", subgroup="Bass", labelAsPrinted="Turnover frequency"),
        item('L', 2980, "Treble: Boost/Cut", "±10dB (20kHz)", subgroup="Treble", labelAsPrinted="Boost/Cut"),
        item('L', 3023, "Treble: Turnover frequency", "3.5kHz", subgroup="Treble", labelAsPrinted="Turnover frequency"),
    ], "The range of the front-panel BASS and TREBLE knobs: each can raise or lower its end of the spectrum by up to 10 dB, measured at 50 Hz and 20 kHz. The 'turnover frequency' is where the control starts to act."),
    group('L', 3066, 3232, "Center Graphic Equalizer", [
        item('L', 3108, "Frequency", "100/300/1k/3k/10k"),
        item('L', 3148, "Boost/Cut", "±6dB"),
        item('L', 3190, "Q", "0.7"),
    ], "A five-band equaliser for the center speaker only, set from the SET MENU (item 6). It lets the tone of the center speaker be matched to the main speakers. Bands at 100 Hz, 300 Hz, 1 kHz, 3 kHz and 10 kHz, each adjustable by ±6 dB; Q is the width of each band."),
    group('R', 396, 730, "Cinema Equalizer", [
        item('R', 484, "High Shelving Filter: Frequency", "1k to 12.7kHz", subgroup="High Shelving Filter", labelAsPrinted="Frequency"),
        item('R', 525, "High Shelving Filter: Boost/Cut", "–9 to +6dB", subgroup="High Shelving Filter", labelAsPrinted="Boost/Cut"),
        item('R', 607, "Parametric Equalizer: Frequency", "1k to 12.7kHz", subgroup="Parametric Equalizer", labelAsPrinted="Frequency"),
        item('R', 651, "Parametric Equalizer: Boost/Cut", "–9 to +6dB", subgroup="Parametric Equalizer", labelAsPrinted="Boost/Cut"),
        item('R', 690, "Parametric Equalizer: Q", "1.85", subgroup="Parametric Equalizer", labelAsPrinted="Q"),
    ], "A digital treble-shaping equaliser for film sound, set from the SET MENU (item 7). It has two parts: a 'shelving' filter that tilts everything above a chosen frequency, and a 'parametric' filter that lifts or cuts a band around a chosen frequency. Both are done inside the DSP, so a fault here is a digital/settings matter, not an analogue one.",
        bkind="derived", conf="medium"),
    group('R', 730, 812, "Low Pass Filter Characteristics", [
        item('R', 772, "High cut Filter", "fc=90Hz, 24dB/oct"),
    ], "The subwoofer output passes through a low-pass filter with its cutoff at 90 Hz and a 24 dB per octave slope: sound above 90 Hz is not removed outright but is reduced more and more steeply (about 24 dB weaker at 180 Hz). Some output above 90 Hz is normal and is not a fault.",
        titleAsPrinted="Low Pass Filter Characteristics (Sub Woofer)"),
    group('R', 812, 856, "BASS EXTENSION", [
        item('R', 812, "BASS EXTENSION (Main L/R)", "+6dB (70Hz)"),
    ], "The front-panel BASS EXTENSION switch lifts the low bass of the main left/right channels by 6 dB around 70 Hz.",
        titleAsPrinted="BASS EXTENSION (Main L/R)", valueOnTitleLine=True),
    group('R', 856, 894, "AUDIO MUTING", [
        item('R', 856, "AUDIO MUTING", "–20dB"),
    ], "The MUTE key on the remote does not silence the sound completely; it drops the level by 20 dB (to about a tenth of the voltage).",
        bkind="derived", conf="medium", valueOnTitleLine=True),
    group('R', 894, 1393, "Video", [
        item('R', 981, "Video Signal Type (U, C models)", "NTSC", ["U", "C"], subgroup="Video Signal Type", labelAsPrinted="(U, C models)"),
        item('R', 1022, "Video Signal Type (A, B, G models)", "PAL", ["A", "B", "G"], subgroup="Video Signal Type", labelAsPrinted="(A, B, G models)"),
        item('R', 1066, "Video Signal Type (R, T models)", "NTSC/PAL", RT, subgroup="Video Signal Type", labelAsPrinted="(R, T models)"),
        item('R', 1105, "Video Signal Level", "1Vp-p/75Ω"),
        item('R', 1188, "S-Video Signal Level: Y", "1Vp-p/75Ω", subgroup="S-Video Signal Level", labelAsPrinted="Y"),
        item('R', 1230, "S-Video Signal Level: C", "0.286Vp-p/75Ω", subgroup="S-Video Signal Level", labelAsPrinted="C"),
        item('R', 1273, "Maximum Input Level", "1.5Vp-p"),
        item('R', 1314, "Video S/N", "50dB"),
        item('R', 1356, "Monitor Out Frequency response", "5Hz–10MHz, –3dB"),
    ], "The amplifier also switches pictures. These lines give the TV standard each market's unit is built for (NTSC for North America, PAL for Australia, Britain and Europe, switchable on the General and China models) and the standard video levels: 1 volt peak-to-peak into 75 Ω for composite video and for the brightness (Y) part of S-video, 0.286 V for the colour (C) part. When checking the video path with an oscilloscope, every video jack must be terminated in 75 Ω or the level reads double.",
        technician="Composite 1 Vp-p / 75 Ω; S-video Y 1 Vp-p, C 0.286 Vp-p / 75 Ω; max input 1.5 Vp-p; S/N 50 dB; monitor out 5 Hz–10 MHz –3 dB. R/T sets carry a PAL/NTSC slide switch on the rear panel (see rear-panels.json)."),
    group('R', 1393, 1605, "Power Supply", [
        item('R', 1440, "U, C models", "AC 120V, 60Hz", ["U", "C"]),
        item('R', 1482, "A model", "AC 240V, 50Hz", ["A"]),
        item('R', 1523, "B, G models", "AC 230V, 50Hz", ["B", "G"]),
        item('R', 1561, "R, T models", "AC 110/120/220/240V 60/50Hz", RT),
    ], "The mains voltage each market's unit is built for. Only the General (R) and China (T) models have a VOLTAGE SELECTOR on the back; all the others have a power transformer wound for one voltage only. Before powering any unit, check its model code and, on R/T sets, the selector position, a 120 V unit plugged into 230 V will be destroyed in seconds.",
        bkind="derived", conf="high",
        technician="U, C: 120 V 60 Hz. A: 240 V 50 Hz. B, G: 230 V 50 Hz. R, T: 110/120/220/240 V selectable, 50/60 Hz."),
    group('R', 1605, 1771, "Power Consumption", [
        item('R', 1648, "U model", "500W", ["U"]),
        item('R', 1690, "C model", "500W, 650VA", ["C"]),
        item('R', 1729, "A, B, G, R, T models", "500W", ["A", "B", "G", "R", "T"]),
    ], "The rated power drawn from the wall at the standard test condition: 500 W for every model (the Canadian model also quotes 650 VA, the 'apparent' power). At idle the amplifier draws far less. A unit that draws much more than normal at idle, or blows its fuse, has a shorted output stage or supply fault. Note: the rating plates drawn on the rear-panel pictures of the A, B, G and R/T models appear to read a different wattage (see rear-panels.json), the figure on the actual unit's plate is the one to trust.",
        bkind="derived", conf="medium"),
    group('R', 1771, 2149, "AC Outlets", [
        item('R', 1855, "2 Switched Outlets (U model)", "120W max. total", ["U"], subgroup="2 Switched Outlets", labelAsPrinted="(U model)"),
        item('R', 1898, "2 Switched Outlets (C, R, T models)", "100W max. total", ["C", "R", "T"], subgroup="2 Switched Outlets", labelAsPrinted="(C, R, T models)"),
        item('R', 1980, "1 Switched Outlets (A, B, G models)", "100W max. total", ["A", "B", "G"], subgroup="1 Switched Outlets", labelAsPrinted="(A, B, G models)"),
        item('R', 2064, "1 Unswitched Outlets (U, C models)", "180W max. total", ["U", "C"], subgroup="1 Unswitched Outlets", labelAsPrinted="(U, C models)"),
        item('R', 2105, "1 Unswitched Outlets (R, T models)", "200W max. total", RT, subgroup="1 Unswitched Outlets", labelAsPrinted="(R, T models)"),
    ], "Convenience mains sockets on the back for other equipment. 'Switched' sockets are turned on and off together with the amplifier (through an internal relay); the 'unswitched' socket is live whenever the amplifier is plugged in. The wattage is the most you may plug in. For a repairer: these sockets and their wiring carry mains voltage even when the amplifier is in standby.",
        note="The subgroup headings '1 Switched Outlets' and '1 Unswitched Outlets' are printed with the plural 's'.", bkind="general"),
    group('R', 2149, 2354, "Dimensions", [
        item('R', 2191, "Black Panel model", "435 x 191 x 473mm (17-1/8\" x 7-9/16\" x 18-5/8\")", h=84,
             finish="Black", mm={"w": 435, "h": 191, "d": 473}, inch={"w": "17-1/8", "h": "7-9/16", "d": "18-5/8"}),
        item('R', 2272, "Titanium & Gold Panel models", "473 x 191.5 x 473mm (18-5/8\" x 7-9/16\" x 18-5/8\")", h=84,
             finish="Titanium, Gold", mm={"w": 473, "h": 191.5, "d": 473}, inch={"w": "18-5/8", "h": "7-9/16", "d": "18-5/8"}),
    ], "Overall width × height × depth. The titanium and gold versions are wider because of the extra panel on each side of the cabinet. See set-menu.json → dimensions for the detailed drawings.",
        titleAsPrinted="Dimensions (W x H x D)", bkind="derived"),
    group('R', 2354, 2490, "Weight", [
        item('R', 2397, "Black Panel model", "23.0kg (50 lbs. 11 oz)", finish="Black", kg=23.0),
        item('R', 2440, "Titanium & Gold Panel models", "25.0kg (55 lbs. 1 oz)", finish="Titanium, Gold", kg=25.0),
    ], "This is a heavy unit: 23 to 25 kg, most of it the power transformer and heatsinks. Lift it with care and support the whole chassis when turning it over on the bench."),
]

specs = {
    "_doc": ("Every line of the SPECIFICATIONS page (manual page 3, pdf page 5), in printed order: left column top to bottom, then right "
             "column. `groups[].title` is the bold heading without its bracketed qualifier; `titleAsPrinted` is the full heading when it "
             "carries a qualifier (test condition or model restriction); `models` (on a group or an item) is the list of market codes the "
             "line is restricted to, or null when it applies to all models. `items[].label` / `value` are the printed left and right "
             "halves of the line; where a line is nested under a sub-heading the label is given as 'Sub-heading: line' with the "
             "sub-heading in `subgroup` and the bare printed label in `labelAsPrinted`; two-line labels list the lines in `labelLines`. "
             "Typography: '–' (en dash) marks both ranges (20Hz–20kHz) and the minus sign (–20dB), Ω/µ/± as printed. `beginner` "
             "(what the figure means and why a repairer cares) and `technician` are NOT printed in the manual: their kind/confidence is in "
             "`beginnerSrc`. Extra fields: `parsed`, `mm`, `inch`, `kg`, `finish` (machine-readable copies of printed values), "
             "`valueOnTitleLine` (the heading line itself carries the value), `marketLegend` (the U/C/B/A/G/R/T key printed under the table), "
             "`pageHeading`. Verification fixes (2026-12-03): `ownerManual` on an item = the value Yamaha's owner's manual prints for the same line where it differs (kind external, url, condition, note); `discrepancy` on a group = both sources side by side. The printed service value always stays in `value`."),
    "_task": "T01",
    "_pages": [5],
    "pageHeading": {"text": "SPECIFICATIONS", "src": src(5, M3, [215, 278, 565, 58])},
    "groups": groups,
    "footnotes": [
        {"text": "* Specifications subject to change without notice.", "plain": "Yamaha may change these figures without telling anyone, so a later unit can differ slightly.", "src": src(5, M3, [1285, 2495, 760, 60])},
    ],
    "marketLegend": {
        "items": [
            {"code": "U", "text": "U ....... U. S. A model"}, {"code": "C", "text": "C ....... Canadian model"},
            {"code": "B", "text": "B ....... British model"}, {"code": "A", "text": "A ....... Australian model"},
            {"code": "G", "text": "G ....... European model"}, {"code": "R", "text": "R ....... General model"},
            {"code": "T", "text": "T ....... China model"},
        ],
        "layout": "Two columns in bold italics: left U, C, B, A; right G, R, T.",
        "src": src(5, M3, [1285, 2585, 940, 170]),
    },
    "legal": [
        {"about": "DTS", "text": "Manufactured under license from DTS technology LLC. Additionally licensed under the following U. S. patent 5,451,942 and national patent applications derived from PCT/US95/00959. Additional U. S. and foreign patents pending \"DTS\" logos are trademarks of DTS technology LLC. All rights reserved.",
         "plain": "The DTS surround decoder is built under licence from DTS; 'DTS' and its logos are DTS's trademarks.", "src": src(5, M3, [1285, 2784, 950, 215])},
        {"about": "Dolby", "text": "Manufactured under license from Dolby Laboratories Licensing Corporation. “Dolby”, “AC-3”, “PRO LOGIC”, and the double-D symbol [DD] are trademarks of Dolby Laboratories Licensing Corporation. Copyright 1992 Dolby Laboratories, inc. All rights reserved.",
         "note": "[DD] stands for the Dolby double-D symbol printed in the text. 'inc.' is lower-case in the manual.",
         "plain": "The Dolby Digital (AC-3) and Dolby Pro Logic decoders are built under licence from Dolby Laboratories; those names and the double-D symbol are Dolby's trademarks.", "src": src(5, M3, [1285, 3024, 950, 175])},
    ],
    "summary": {
        "beginner": "In one paragraph: seven amplifier channels: five big ones of 110 W (main left/right, center, rear left/right) and two small ones of 35 W (front effect left/right), plus line outputs for a subwoofer; inputs for a turntable, CD, tuner, two tape/MD recorders and five video sources; built in seven market versions that differ in mains voltage, TV standard and rear mains sockets; about 500 W from the wall and 23–25 kg on the bench.",
        "beginnerSrc": {"kind": "derived", "basis": "the specification lines in this file plus the rear-panel drawing", "confidence": "high"},
    },
}
n_items = sum(len(g["items"]) for g in groups)
specs["_counts"] = {"groups": len(groups), "items": n_items}
dump('specs.json', specs)

# ----------------------------------------------------------------------------------------------
# set-menu.json
# ----------------------------------------------------------------------------------------------
M5 = "5"
TX, TW = 216, 1682   # table left / width


def row(y, no, group, item_, preset, rng, beginner, conf="medium", h=42, **extra):
    d = {"no": no, "group": group, "item": item_, "preset": preset, "range": rng}
    d.update(extra)
    d["beginner"] = beginner
    d["beginnerSrc"] = {"kind": "derived", "basis": "the menu strings in this table read together with ordinary surround-amplifier practice; the service manual prints no description of the settings", "confidence": conf}
    d["src"] = src(7, M5, [TX, y - 6, TW, h])
    return d


G1, G2, G3, G4 = "1. SPEAKER SET", "2. LOW FREQ. TEST", "3. DOLBY DIGITAL SET", "4. DOLBY DIGITAL SET"
G7 = "7. CINEMA EQ."
set_menu = [
    row(474, "1", G1, "SPEAKER SET", None, None, "Heading for the six settings (1A–1F) that tell the amplifier what speakers are connected, so it can send the bass to speakers that can handle it.", "high", isGroupHeader=True),
    row(515, "1A", G1, "CENTER SPEAKER", "LARGE", "LARGE/SMALL/NONE", "Tells the amplifier whether the center speaker is a big full-range one (LARGE), a small one that should not get deep bass (SMALL), or not fitted at all (NONE; the center sound is then shared between the main left and right speakers)."),
    row(558, "1B", G1, "REAR SPEAKER", "LARGE", "LARGE/SMALL", "The same choice for the rear (surround) speakers: LARGE sends them the full range, SMALL redirects their deep bass elsewhere."),
    row(599, "1C", G1, "MAIN SPEAKER", "LARGE", "LARGE/SMALL", "The same choice for the main left and right speakers."),
    row(641, "1D", G1, "LFE/BASS OUT", "SUBWOOFER", "SUBWOOFER/MAIN/BOTH", "Chooses where the deep bass goes: the film's dedicated bass-effects (LFE) channel and the bass removed from any speakers set to SMALL: to the subwoofer output, to the main speakers, or to both."),
    row(683, "1E", G1, "FRONT MIX", "OFF-7ch", "OFF-7ch/ON-5ch", "The DSP-A1 has two extra 'front effect' speaker channels. OFF-7ch keeps them separate (seven speakers in use); ON-5ch mixes the front-effect sound into the main speakers for a five-speaker system without front-effect speakers."),
    row(725, "1F", G1, "MAIN LEVEL", "NORMAL", "NORMAL/–10dB", "Lowers the level of the main channels by 10 dB when set to –10dB: for very sensitive main speakers or an external power amplifier with high gain. The block diagram shows this as a 'MAIN LEVEL 0/-10dB' stage in the main-channel path.",
        beginnerBasis="menu strings + block diagram (pdf page 41): box 'MAIN LEVEL 0/-10dB Q348, 365' before the main pre-outs"),
    row(766, "2", G2, "LOW FREQ. TEST", "TONE : OFF", "ON/OFF", "A built-in low-frequency test tone, used to balance the subwoofer against the other speakers. This first line switches the tone on or off.", param="TONE"),
    row(806, "2", G2, "LOW FREQ. TEST", "OUTPUT : MAIN L", "L/C/R/RS/LS/SW/FRONT", "Chooses which speaker output the test tone is sent to: main left, center, main right, right surround, left surround, subwoofer or the front-effect pair.", param="OUTPUT", continuation=True),
    row(848, "2", G2, "LOW FREQ. TEST", "FREQUENCY : 88Hz", "35 to 250Hz", "Sets the pitch of the test tone anywhere from 35 Hz to 250 Hz (starting value 88 Hz).", param="FREQUENCY", continuation=True),
    row(890, "3", G3, "DOLBY DIGITAL SET", None, None, "Heading for the settings that apply only when a Dolby Digital (AC-3) signal is being decoded.", "high", isGroupHeader=True),
    row(931, "3A", G3, "LFE LEVEL", "0dB", "–20dB to 0dB", "Lets you turn the Dolby Digital bass-effects (LFE) channel down by up to 20 dB if explosions and rumbles are too heavy for the speakers. 0 dB is the level the film-makers intended."),
    row(971, "3B", G3, "DYNAMIC RANGE", "MAX", "MAX/STD/MIN", "Controls how big the difference between the quietest and loudest sounds of a Dolby Digital soundtrack is. MAX is the full cinema range; STD is a moderate range for normal home listening; MIN squeezes it most, for late-night listening at low volume."),
    row(1013, "3B", G3, "DYNAMIC RANGE", "HIGH LEVEL CUT SCALE", "1.0   0.0 to 1.0", "Fine adjustment used with the STD setting: how strongly the loudest passages are turned down. 1.0 applies the full amount of reduction the soundtrack asks for; 0.0 applies none.",
        sublabel="STD :", param="HIGH LEVEL CUT SCALE", presetInterpreted="1.0", rangeInterpreted="0.0 to 1.0", continuation=True,
        note="In this row and the next the table prints the parameter NAME in the PRESET VALUE column and puts both the preset (1.0) and the range (0.0 to 1.0) in the SETTING RANGES column. 'STD :' is printed in the SET MENU column, marking these as sub-settings of DYNAMIC RANGE = STD."),
    row(1054, "3B", G3, "DYNAMIC RANGE", "LOW LEVEL BOOST SCALE", "1.0   0.0 to 1.0", "Fine adjustment used with the STD setting: how strongly the quietest passages are turned up. 1.0 applies the full boost; 0.0 none.",
        sublabel="STD :", param="LOW LEVEL BOOST SCALE", presetInterpreted="1.0", rangeInterpreted="0.0 to 1.0", continuation=True),
    row(1096, "4", G4, "DOLBY DIGITAL SET", None, None, "Heading for a second decoder-specific group. It is printed 'DOLBY DIGITAL SET' again, but this is almost certainly a misprint for the DTS settings: the amplifier has a DTS decoder, and the LFE range below (–10 dB to +10 dB) is different from the Dolby Digital one in group 3.", "medium", isGroupHeader=True,
        uncertain=True, sic=True,
        note="Printed exactly as 'DOLBY DIGITAL SET' for both item 3 and item 4. Probably should read 'DTS SET' (derived, confidence medium): the unit decodes DTS (dts logo on the front panel, DTS licence text on the specification page) and item 4A has a different LFE range from 3A. Check the owner's manual or the unit's own display."),
    row(1138, "4A", G4, "LFE LEVEL", "0dB", "–10dB to +10dB", "Level of the bass-effects (LFE) channel for the second decoder group (probably DTS; see the note on item 4): it can be lowered or raised by up to 10 dB."),
    row(1180, "5", "5. CENTER DELAY", "CENTER DELAY", "0ms", "0ms to 5ms", "Delays the center speaker's sound by up to 5 thousandths of a second. If the center speaker is closer to you than the main speakers, a small delay makes its sound arrive at the same moment as theirs."),
    row(1222, "6", "6. CENTER GRAPHIC EQ.", "CENTER GRAPHIC EQ.", "EACH ch : 0dB", "100Hz to 10kHz, –6dB to +6dB", "A five-band tone equaliser for the center speaker only (bands at 100 Hz, 300 Hz, 1 kHz, 3 kHz and 10 kHz according to the specification page), each band adjustable from –6 dB to +6 dB. Used to match the center speaker's tone to the main speakers.",
        beginnerBasis="menu strings + specification page 'Center Graphic Equalizer: Frequency 100/300/1k/3k/10k, Boost/Cut ±6dB'"),
    row(1264, "7", G7, "CINEMA EQ.", "ALL “OFF”", "L, C, R EQ/FRONT EQ/REAR EQ ON/OFF", "A treble-shaping equaliser for film sound, in three separately switchable parts: one for the left/center/right speakers, one for the front-effect speakers and one for the rear speakers. All three start switched off."),
    row(1306, "7A", G7, "L, C, R EQ.", "HIGH 12.7kHz, –3dB PEQ 12.7kHz, –4dB", "HIGH, PEQ :   1kHz to 12.7kHz", "Cinema EQ for the left, center and right speakers. HIGH is a shelving filter (tilts everything above its frequency); PEQ is a parametric filter (lifts or cuts a band around its frequency). Each has a frequency from 1 kHz to 12.7 kHz and a gain from –9 dB to +6 dB.",
        rangeNote="The SETTING RANGES cell for 7A–7C is shared: line 1 'HIGH, PEQ : 1kHz to 12.7kHz' (frequency range, printed on the 7A line) and line 2 'GAIN : –9dB to +6dB' (printed on the 7B line)."),
    row(1347, "7B", G7, "FRONT EQ.", "HIGH 12.7kHz, 0dB PEQ 8kHz, –3dB", "GAIN :   –9dB to +6dB", "The same two filters for the front-effect speakers.",
        rangeInterpreted="HIGH, PEQ : 1kHz to 12.7kHz; GAIN : –9dB to +6dB (shared with 7A and 7C)"),
    row(1389, "7C", G7, "REAR EQ.", "HIGH 12.7kHz, 0dB PEQ 8kHz, –3dB", None, "The same two filters for the rear (surround) speakers.",
        rangeInterpreted="HIGH, PEQ : 1kHz to 12.7kHz; GAIN : –9dB to +6dB (shared with 7A and 7B; nothing is printed on the 7C line itself)"),
    row(1431, "8", "8. PARAMETER INITIALIZE", "PARAMETER INITIALIZE", "OFF", "PROGRAM 1 to 12", "Resets the adjustable parameters of one sound-field program (1 to 12) back to the factory values. Useful when a program sounds odd because someone has changed its settings (the factory values are in the parameter table on manual page 4)."),
    row(1472, "9", "9. MEMORY GUARD", "MEMORY GUARD", "OFF", "ON/OFF", "A lock. When ON, the program parameters and menu settings cannot be changed by accident. If a customer says the settings 'won't change', check this first."),
    row(1514, "10", "10. VCR3 VIDEO OUT", "VCR3 VIDEO OUT", "REC OUT", "REC OUT/MONITOR", "Decides what the DVD/VCR 3 video output jacks on the back carry: the recording signal for a third video recorder (REC OUT), or a second copy of the monitor picture (MONITOR). The rear panel carries a label saying the same thing: 'DVD/VCR 3 OUT can be used as a second monitor out, if selected by set menu'.",
        "high", beginnerBasis="menu strings + the note box printed beside the DVD/VCR 3 OUT jacks on the rear-panel drawing (manual page 1)"),
    row(1557, "11", "11. INPUT MODE", "INPUT MODE", "AUTO TV/DBS DVD/VCR3", "AUTO/LAST", "For the TV/DBS and DVD/VCR 3 inputs (inputs that have digital jacks as well as analogue ones): AUTO lets the amplifier detect the kind of signal automatically each time; LAST makes it start with whatever input mode was used last time."),
    row(1599, "12", "12. DIMMER", "DIMMER", "0", "–4 to 0", "Brightness of the front display: 0 is full brightness and –4 the dimmest."),
]

dim_black = [
    {"what": "overall width", "mm": 435, "inch": "17-1/8", "asPrinted": "435(17-1/8\")", "view": "front", "at": [572, 2918]},
    {"what": "rear protrusion (jacks and terminals beyond the back of the cabinet)", "mm": 21.5, "inch": "7/8", "asPrinted": "21.5 (7/8\")", "view": "top", "at": [889, 1866]},
    {"what": "cabinet depth (body only)", "mm": 429, "inch": "16-7/8", "asPrinted": "429 (16-7/8\")", "view": "top", "at": [894, 2207]},
    {"what": "overall depth (rear terminals to front knobs)", "mm": 473, "inch": "18-5/8", "asPrinted": "473 (18-5/8\")", "view": "top", "at": [980, 2222]},
    {"what": "front protrusion (knobs beyond the front of the cabinet)", "mm": 22.5, "inch": "7/8", "asPrinted": "22.5 (7/8\")", "view": "top", "at": [889, 2578]},
    {"what": "cabinet height without feet", "mm": 170, "inch": "6-11/16", "asPrinted": "170 (6-11/16\")", "view": "front", "at": [890, 2765]},
    {"what": "overall height including feet", "mm": 191, "inch": "7-9/16", "asPrinted": "191 (7-9/16\")", "view": "front", "at": [975, 2775]},
    {"what": "foot height", "mm": 21, "inch": "13/16", "asPrinted": "21 (13/16\")", "view": "front", "at": [888, 2968]},
]
dim_tg = [
    {"what": "overall width", "mm": 473, "inch": "18-5/8", "asPrinted": "473(18-5/8\")", "view": "front", "at": [1635, 2915]},
    {"what": "rear protrusion (jacks and terminals beyond the back of the cabinet)", "mm": 21.5, "inch": "7/8", "asPrinted": "21.5 (7/8\")", "view": "top", "at": [1983, 1868]},
    {"what": "cabinet depth (body only)", "mm": 429, "inch": "16-7/8", "asPrinted": "429 (16-7/8\")", "view": "top", "at": [1984, 2205]},
    {"what": "overall depth (rear terminals to front knobs)", "mm": 473, "inch": "18-5/8", "asPrinted": "473 (18-5/8\")", "view": "top", "at": [2068, 2220]},
    {"what": "front protrusion (knobs beyond the front of the cabinet)", "mm": 22.5, "inch": "7/8", "asPrinted": "22.5 (7/8\")", "view": "top", "at": [1980, 2576]},
    {"what": "cabinet height without feet", "mm": 170.5, "inch": "6-11/16", "asPrinted": "170.5 (6-11/16\")", "view": "front", "at": [1980, 2762]},
    {"what": "overall height including feet", "mm": 191.5, "inch": "7-9/16", "asPrinted": "191.5 (7-9/16\")", "view": "front", "at": [2066, 2768]},
    {"what": "foot height", "mm": 21, "inch": "13/16", "asPrinted": "21 (13/16\")", "view": "front", "at": [1978, 2968]},
]
WHATSRC = {"kind": "derived", "basis": "which extension lines each dimension arrow spans in the drawing; the manual prints only the numbers", "confidence": "high"}

setmenu = {
    "_doc": ("The SET MENU TABLE and the two dimension drawings from manual page 5 (pdf page 7). `setMenu` has one object per printed "
             "table line, in printed order: `no` is the number of the menu item the line belongs to ('1A', '2', ...); `group` is the "
             "numbered top-level item it sits under; `item` the SET MENU column; `preset` the PRESET VALUE column and `range` the SETTING "
             "RANGES column, verbatim (null = cell empty). Lines that continue an item (the three LOW FREQ. TEST parameters, the two STD "
             "scale lines) repeat the item's `no` with `continuation: true` and name the parameter in `param`; group heading lines have "
             "`isGroupHeader: true`. `presetInterpreted` / `rangeInterpreted` give my reading where the table's columns are used "
             "irregularly. Ranges are written with 'to' (for example '0.0 to 1.0') and '–' is the minus sign. `beginner` (what the setting does) is NOT in the "
             "manual: it is derived from the menu strings and general practice, labelled in `beginnerSrc`. `dimensions` has one object per "
             "drawing: `values[]` lists every printed dimension with mm (number), inch (string as printed, without the inch mark), "
             "`asPrinted`, the view it is drawn on and `at` (centre of the printed number); `what` is my naming of the dimension "
             "(`whatSrc`). Weight is not on this page; it is copied from the specification page with its own src. Extra fields: "
             "`tableSrc`, `columns`, `howToUse`, `unitsNote`, `checks`; on the item 4 / 4A lines `operationalLabel` = the label confirmed "
             "by Yamaha's owner's manual (DTS SET) where the service table misprints the heading (kept as printed in `item`/`group`)."),
    "_task": "T01",
    "_pages": [7],
    "title": "SET MENU TABLE",
    "tableSrc": src(7, M5, [212, 365, 1690, 1275]),
    "columns": ["No.", "SET MENU", "PRESET VALUE", "SETTING RANGES"],
    "howToUse": {
        "beginner": "The SET MENU is the amplifier's set-up menu, reached with the SET MENU –/+ and NEXT buttons behind the front-panel door (drawn on the cover). 'Preset value' is the factory setting: what you should see after the memory has been reset or the back-up has been lost. After a repair, compare the unit's settings with this table, a 'fault' such as no subwoofer output or a silent center speaker is often just a setting (1D set to MAIN, 1A set to NONE).",
        "beginnerSrc": {"kind": "derived", "basis": "table headings; SET MENU / NEXT buttons on the cover's front-panel drawing", "confidence": "medium"},
    },
    "setMenu": set_menu,
    "dimensions": [
        {"models": "Black model", "caption": "● Black model", "finishes": ["Black"], "bbox": [205, 1765, 880, 1300],
         "views": [{"view": "top", "bbox": [300, 1920, 560, 610], "description": "Top view: rear panel (with protruding jacks and terminals) at the top of the drawing, front panel with knobs at the bottom."},
                   {"view": "front", "bbox": [300, 2650, 560, 270], "description": "Front view: standing on its feet."}],
         "values": [dict(v, whatSrc=WHATSRC) for v in dim_black],
         "weight": {"asPrinted": "23.0kg (50 lbs. 11 oz)", "kg": 23.0, "src": src(5, "3", [1285, 2391, 965, 46]), "note": "Printed on the specification page (manual page 3), not on the drawing."},
         "specLine": "435 x 191 x 473mm (17-1/8\" x 7-9/16\" x 18-5/8\")",
         "src": src(7, M5, [205, 1765, 880, 1300])},
        {"models": "Titanium model & Gold model", "caption": "● Titanium model & Gold model", "finishes": ["Titanium", "Gold"], "bbox": [1285, 1765, 880, 1300],
         "views": [{"view": "top", "bbox": [1345, 1920, 595, 610], "description": "Top view. Unlike the black model, a separate panel is drawn along each side of the cabinet."},
                   {"view": "front", "bbox": [1345, 2650, 595, 270], "description": "Front view, with the side panels visible at the left and right edges."}],
         "values": [dict(v, whatSrc=WHATSRC) for v in dim_tg],
         "weight": {"asPrinted": "25.0kg (55 lbs. 1 oz)", "kg": 25.0, "src": src(5, "3", [1285, 2434, 965, 46]), "note": "Printed on the specification page (manual page 3), not on the drawing."},
         "specLine": "473 x 191.5 x 473mm (18-5/8\" x 7-9/16\" x 18-5/8\")",
         "differencesFromBlack": "38 mm wider (473 against 435 mm) because of the side panels; 0.5 mm taller (170.5 / 191.5 against 170 / 191 mm); depth identical; 2 kg heavier.",
         "differencesSrc": {"kind": "derived", "basis": "comparison of the two drawings and the two weight lines", "confidence": "high"},
         "src": src(7, M5, [1285, 1765, 880, 1300])},
    ],
    "unitsNote": {"text": "Units : mm (inch)", "src": src(7, M5, [1930, 3170, 300, 45])},
    "checks": {
        "note": "Arithmetic cross-checks of the printed dimensions (all consistent): 21.5 + 429 + 22.5 = 473 (depth); 170 + 21 = 191 and 170.5 + 21 = 191.5 (height). Both drawings agree with the Dimensions lines of the specification page.",
        "kind": "derived", "confidence": "high",
    },
    "beginner": "Why a repairer cares about size and weight: the amplifier needs a bench at least half a metre deep, weighs as much as a large suitcase, and has knobs at the front and terminals at the back that stick out about 2 cm; do not stand it on its face or its back without supports, or the knobs, jacks and speaker terminals take the load.",
    "beginnerSrc": {"kind": "general", "confidence": "high"},
}
# ---- verification fixes (astra-A-021, astra-A-022; 2026-12-03): owner's-manual routing for 1D and DTS SET for group 4.
OM_SET_URL = "https://data.yamaha.com/files/download/other_assets/6/313916/DSP-A1.pdf"
OM_LOCAL_PDF = "work/tmp/T22a-pages/om/DSP-A1_om.pdf"
for r in set_menu:
    if r["no"] == "1D":
        r["beginner"] = ("Chooses where the film's bass-effects channel (LFE) and the deep bass taken from any speakers set to SMALL are sent. "
                         "SUBWOOFER: both go to the subwoofer output. MAIN (for a system without a subwoofer): both go to the main speakers, "
                         "which also keep their own full-range sound. BOTH: like SUBWOOFER, the LFE channel and the redirected bass go to the "
                         "subwoofer; in addition, when the main speakers are set to LARGE, the low bass of the main channels is played by the "
                         "main speakers and also copied to the subwoofer. BOTH does not send the LFE channel to the main speakers.")
        r["beginnerSrc"] = {"kind": "external", "url": OM_SET_URL + "#page=29", "localCopy": OM_LOCAL_PDF, "confidence": "high",
                            "basis": "Yamaha DSP-A1 owner's manual, SET MENU item 1D. LFE/BASS OUT (Choices SW/MAIN/BOTH): routing of LFE and redirected bass for each choice. The service manual prints only the menu strings."}
    if r["no"] == "4" and r.get("isGroupHeader"):
        r.pop("uncertain", None)
        r["operationalLabel"] = "DTS SET"
        r["beginner"] = ("Heading for the DTS settings. The service manual prints 'DOLBY DIGITAL SET' here a second time; Yamaha's owner's manual "
                         "names this group '4. DTS SET', so the repeated Dolby heading is a misprint.")
        r["beginnerSrc"] = {"kind": "external", "url": OM_SET_URL + "#page=36", "localCopy": OM_LOCAL_PDF, "confidence": "high",
                            "basis": "Owner's manual: '4. DTS SET' with '4A. LFE LEVEL' (Adjusting the output level at the LFE channel)."}
        r["note"] = ("Printed exactly as 'DOLBY DIGITAL SET' for both item 3 and item 4 (kept as printed, sic). Yamaha's owner's manual names "
                     "item 4 'DTS SET' and item 4A 'LFE LEVEL', so the operational label is DTS SET.")
        r["group"] = G4
    if r["no"] == "4A":
        r["operationalLabel"] = "4A. LFE LEVEL (DTS)"
        r["beginner"] = ("Level of the bass-effects (LFE) channel of DTS soundtracks: it can be lowered or raised by up to 10 dB (factory "
                         "setting 0 dB). The Dolby Digital LFE level is item 3A.")
        r["beginnerSrc"] = {"kind": "external", "url": OM_SET_URL + "#page=36", "localCopy": OM_LOCAL_PDF, "confidence": "high",
                            "basis": "Owner's manual: 4. DTS SET / 4A. LFE LEVEL."}
setmenu["_counts"] = {"setMenuLines": len(set_menu), "numberedItems": len({r["no"] for r in set_menu}), "dimensionValues": len(dim_black) + len(dim_tg)}
dump('set-menu.json', setmenu)
