# T14 part 2a: regions for VIDEO(2), VIDEO(5), VIDEO(3)
PG = 60
MP = "72"


def src(b=None, **kw):
    s = {"pdfPage": PG, "manualPage": MP}
    if b:
        s["bbox"] = b
    s.update(kw)
    return s


def fm(symptom, suspects, why, check, conf="medium"):
    return {"symptom": symptom, "suspects": suspects, "why": why, "check": check, "kind": "derived", "confidence": conf}


def V(where, value, at, **kw):
    d = {"where": where, "value": value, "unit": "V", "at": at}
    d.update(kw)
    return d


def K(ref, typ, role, at, **kw):
    d = {"ref": ref, "type": typ, "role": role, "at": at}
    d.update(kw)
    return d


def regions_a():
    R = []

    # ------------------------------------------------------------------ VIDEO(2)
    R.append({
        "id": "v2-connectors",
        "name": "Composite video board: connectors to TONE CONTROL and to the S-video board",
        "bbox": [700, 930, 1470, 300],
        "board": "VIDEO(2)",
        "category": "connector-field",
        "beginner": "Two plugs along the top edge of the composite-video board. The small 2-pin one (CB401) brings in the "
                    "video from the front-panel VIDEO AUX socket. The 14-wire flat cable (CB402, cable #2) is the board's "
                    "lifeline: it carries the +5 V and -5 V supplies in, the six 'which source?' control lines in, and the "
                    "chosen picture out to the neighbouring S-video/on-screen-display board and back again for the "
                    "MONITOR OUT socket. A cracked solder joint or a half-seated flat cable here kills all composite video.",
        "technician": "CB401 (2P, PHL): VE (video earth), AXV (V-AUX composite in) from TONECON(6) via harness #82. "
                      "CB402 (14P, type 52044) to VIDEO(1) CB2 via flat cable #2: +5V, VG, SEL, -5V, VIA, VIB, VIC, VRA, "
                      "VRB, VRC, V3S, VR2, VR3, MON. SEL = selected composite video leaving for VIDEO(1) (it is the "
                      "'INPUT' net from IC402 pin 3); MON = monitor video (after OSD) returning from VIDEO(1). "
                      "VIA-VIC address the input selector IC402, VRA-VRC the REC OUT selector IC403; V3S, VR2, VR3 drive "
                      "the A/B/C controls of IC404 (order of the last three is my trace of nested lines, medium confidence).",
        "keyComponents": [K("CB401", "2P PHL", "V-AUX composite input from TONECON(6)", [987, 1170]),
                          K("CB402", "14P 52044", "flat cable #2 to VIDEO(1) CB2", [1702, 1160])],
        "signalsIn": [{"name": "AXV (V-AUX composite video)", "from": "CB401"},
                      {"name": "+5V, -5V, VG", "from": "CB402"},
                      {"name": "VIA, VIB, VIC, VRA, VRB, VRC, V3S, VR2, VR3 (select lines)", "from": "CB402"},
                      {"name": "MON (monitor video after OSD)", "from": "CB402"}],
        "signalsOut": [{"name": "SEL (selected composite video)", "to": "CB402"}],
        "supplies": ["+5V", "-5V"],
        "voltages": [],
        "failureModes": [
            fm("No composite picture from any source, S-video still works; or picture comes and goes when the cabinet is tapped",
               ["CB402", "CB2 (VIDEO(1))", "flat cable #2"],
               "All supplies, select lines and the selected video cross this one 14-way flat cable; oxidised contacts or a "
               "cracked joint open the path.",
               "With power on, measure +5V and -5V at CB402 (expect about +4.9 V and -4.9 V against VG). Reseat the cable, "
               "inspect the solder joints of both connectors under magnification.")
        ],
        "kind": "derived", "basis": "Connector pin labels printed at CB401/CB402; nets traced to IC402-IC404.",
        "confidence": "medium",
        "src": src([700, 930, 1470, 300])
    })

    R.append({
        "id": "v2-composite-jacks",
        "name": "Composite video jacks (LD, TV/DBS, VCR1, VCR2, DVD/VCR3, MONITOR OUT) with 75 Ω terminations",
        "bbox": [400, 1230, 640, 1855],
        "board": "VIDEO(2)",
        "category": "video",
        "beginner": "These are the yellow RCA (pin) video sockets on the back panel. Each INPUT socket has a 75 Ω resistor "
                    "to ground - video cables are designed to be 'terminated' in exactly 75 Ω, otherwise the picture gets "
                    "ghost edges. Each OUTPUT socket is fed through a 75 Ω resistor and a large capacitor. If one source "
                    "has no picture but others do, suspect its socket (the solder joints crack from plugging and "
                    "unplugging) before anything else.",
        "technician": "PJ401: LD in, TV/DBS in (R401, R402 75 Ω chip to video earth). PJ402: VCR1 IN (R403 75 Ω) and VCR1 OUT "
                      "(from IC401 pin 1 via C402 1000 µF/6.3 V and R404 75 Ω; R405 10 kΩ and C401 100 pF to earth). PJ403: "
                      "VCR2 IN (R406) and VCR2 OUT (Q401 emitter via C403 1000/6.3, R407 75 Ω; R408 10 kΩ, C404 100 pF). "
                      "PJ404: DVD/VCR3 IN (R409) and DVD/VCR3 OUT (Q402 emitter via C405 1000/6.3, R410 75 Ω; R411, C406). "
                      "PJ405: MON (MONITOR OUT) from IC404 pin 12 / MON line via C407 1000/6.3 and R412 75 Ω (R413 10 kΩ, "
                      "C408 100 pF). All input pins sit at 0 V DC. Jack part numbers differ for Japan (table rows 401, 402).",
        "keyComponents": [
            K("PJ401", "2-jack pin block", "LD / TV/DBS composite inputs", [702, 1390]),
            K("PJ402", "2-jack pin block", "VCR1 IN / OUT", [705, 1800]),
            K("PJ403", "2-jack pin block", "VCR2 IN / OUT", [708, 2215]),
            K("PJ404", "2-jack pin block", "DVD/VCR3 IN / OUT", [712, 2628]),
            K("PJ405", "pin jack", "MONITOR OUT (composite)", [713, 2930]),
            K("R401", "75 Ω chip", "LD input termination", [790, 1340]),
            K("R402", "75 Ω chip", "TV/DBS input termination", [790, 1550]),
            K("R403", "75 Ω chip", "VCR1 input termination", [790, 1745]),
            K("R406", "75 Ω chip", "VCR2 input termination", [790, 2155]),
            K("R409", "75 Ω chip", "DVD/VCR3 input termination", [795, 2570]),
            K("C402", "1000 µF 6.3 V", "VCR1 OUT coupling capacitor", [965, 2160]),
            K("C403", "1000 µF 6.3 V", "VCR2 OUT coupling capacitor", [965, 2320]),
            K("C405", "1000 µF 6.3 V", "DVD/VCR3 OUT coupling capacitor", [965, 2727]),
            K("C407", "1000 µF 6.3 V", "MONITOR OUT coupling capacitor", [970, 2925])
        ],
        "signalsIn": [{"name": "composite video from source components", "from": "PJ401-PJ404 (IN jacks)"},
                      {"name": "buffered REC OUT / monitor video", "from": "v2-video-amp-out-switch"}],
        "signalsOut": [{"name": "LD, TV/DBS, VCR1, VCR2, DVD/VCR3 inputs", "to": "v2-input-rec-selectors"},
                       {"name": "VCR1/VCR2/VCR3 OUT, MONITOR OUT", "to": "rear-panel jacks"}],
        "supplies": [],
        "voltages": [],
        "failureModes": [
            fm("Dark, low-contrast or rolling picture on one video OUTPUT (recorder or monitor), worse on dark scenes; other outputs fine",
               ["C402", "C403", "C405", "C407"],
               "The 1000 µF 6.3 V output coupling electrolytics dry out with age; their rising impedance at low frequency "
               "tilts the field-rate part of the video and upsets sync.",
               "Scope the video either side of the capacitor: the signal should look the same on both sides. Replace with a "
               "1000 µF, 6.3 V or higher, low-ESR part, observing polarity (+ towards the amplifier side as drawn).", "medium"),
            fm("One source has no picture or an intermittent picture; wiggling the plug changes it",
               ["PJ401", "PJ402", "PJ403", "PJ404", "PJ405"],
               "The jack blocks are soldered directly to the board and take all the mechanical strain of the cables.",
               "Resolder the jack's signal and ground pins. Check about 75 Ω from the centre pin of each INPUT jack to its "
               "shell with the unit unplugged.", "high")
        ],
        "kind": "derived", "basis": "Jack labels (LD, TV/DBS, VCR1, VCR2, DVD/VCR3, IN/OUT, MON) and component values "
                                    "printed on the sheet.", "confidence": "high",
        "src": src([400, 1230, 640, 1855])
    })

    R.append({
        "id": "v2-input-rec-selectors",
        "name": "Composite VIDEO SELECTOR: input selector IC402 and REC OUT selector IC403",
        "printedLabel": "VIDEO SELECTOR",
        "bbox": [1040, 1230, 1130, 860],
        "board": "VIDEO(2)",
        "category": "input-select",
        "beginner": "Two electronic 8-way switches. IC402 picks the one composite video source you have selected on the front "
                    "panel and passes it on as 'INPUT'. IC403 independently picks the source that is sent to the recorders' "
                    "REC OUT sockets, so you can watch one thing and record another. They are told what to pick by three "
                    "on/off control wires each. If the wrong source appears, or none, these chips or their control wires "
                    "are the place to look.",
        "technician": "IC402 and IC403 are µPD4051BC (TC4051BP alternative) run on VDD = +4.9 V, VEE = -4.9 V, VSS = 0, "
                      "INH = 0. Both have their eight X inputs wired to the same six sources (V-AUX on X0/pin 13, LD on "
                      "X1/pin 14, TV/DBS on X2/pin 15, VCR2 on X3/pin 12, VCR3/DVD on X5/pin 5, VCR1 on X7/pin 4; X4/pin 1 "
                      "and X6/pin 2 are tied to earth), as the truth table on VIDEO(1) states. IC402 pin 3 = net 'INPUT' "
                      "-> C410 10 µF/25 V -> IC401 pin 5, and also leaves the board as SEL. IC403 pin 3 = net 'REC OUT' -> "
                      "C409 10/25 -> IC401 pin 3. A/B/C of IC402 = VIA/VIB/VIC, of IC403 = VRA/VRB/VRC (from LC7824 IC8 on "
                      "VIDEO(1), 47 kΩ pull-downs R48-R53 there). Printed DC state: A = 0, B = 0, C = 4.9 V on both = code "
                      "100 = no source.",
        "keyComponents": [
            K("IC402", "UPD4051BC", "composite INPUT selector (8:1)", [1682, 1695]),
            K("IC403", "UPD4051BC", "composite REC OUT selector (8:1)", [1683, 1970]),
            K("C410", "10 µF 25 V", "couples INPUT net to video amp IC401 pin 5", [1345, 1885]),
            K("C409", "10 µF 25 V", "couples REC OUT net to video amp IC401 pin 3", [1290, 1885])
        ],
        "signalsIn": [{"name": "LD, TV/DBS, VCR1, VCR2, DVD/VCR3 composite", "from": "v2-composite-jacks"},
                      {"name": "AXV (V-AUX)", "from": "CB401"},
                      {"name": "VIA, VIB, VIC / VRA, VRB, VRC", "from": "CB402"}],
        "signalsOut": [{"name": "INPUT (selected composite)", "to": "v2-video-amp-out-switch"},
                       {"name": "SEL (same net, to VIDEO(1))", "to": "CB402"},
                       {"name": "REC OUT (selected for recording)", "to": "v2-video-amp-out-switch"}],
        "supplies": ["+5V", "-5V"],
        "voltages": [
            V("IC402 pin 16 VDD", "4.9", [1787, 1583]), V("IC402 pin 6 INH", "0", [1583, 1700]),
            V("IC402 pin 7 VEE", "-4.9", [1557, 1731]), V("IC402 pin 8 VSS", "0", [1580, 1761]),
            V("IC402 pin 11 A", "0", [1748, 1695]), V("IC402 pin 10 B", "0", [1748, 1730]),
            V("IC402 pin 9 C", "4.9", [1767, 1760]),
            V("IC403 pin 16 VDD", "4.9", [1790, 1859]), V("IC403 pin 6 INH", "0", [1581, 1978]),
            V("IC403 pin 7 VEE", "-4.9", [1557, 2009]), V("IC403 pin 8 VSS", "0", [1585, 2041]),
            V("IC403 pin 11 A", "0", [1777, 1973]), V("IC403 pin 10 B", "0", [1777, 2007]),
            V("IC403 pin 9 C", "4.9", [1790, 2038]),
            V("IC402 switch pins 13, 14, 15, 12, 1, 5, 2, 4 and common pin 3", "0", [1210, 1485],
              note="every switch pin is marked 0 V"),
            V("IC403 switch pins and common pin 3", "0", [1215, 1760], note="every switch pin is marked 0 V")
        ],
        "failureModes": [
            fm("No composite picture on any input although S-video works, or one specific composite input never appears",
               ["IC402", "IC8 (VIDEO(1))", "R48-R53 (VIDEO(1))", "CB402"],
               "A CMOS analog switch damaged by static or a hot-plugged video cable can go open or leaky on one channel; a "
               "missing select line gives the wrong channel.",
               "Select each source in turn and read A/B/C at IC402 pins 11/10/9 against the truth table (0 V or about "
               "4.9 V). Then scope pin 3: about 1 V p-p video should be present for the selected input and on the matching "
               "X pin.", "medium"),
            fm("Recorders receive no picture or the wrong source on REC OUT", ["IC403", "IC401"],
               "Same mechanism on the REC OUT selector.",
               "Check VRA/VRB/VRC at IC403 pins 11/10/9 and video at pin 3.", "medium"),
            fm("Both selectors dead, DC on the switch pins not 0 V", ["IC203/IC204 (VIDEO(3))", "CB402", "CB3 (VIDEO(1))"],
               "The switches need both +5 V and -5 V; if -5 V is missing the negative half of the video is clipped.",
               "Measure pin 16 (+4.9 V) and pin 7 (-4.9 V) on IC402.", "high")
        ],
        "kind": "derived", "basis": "Pin numbers, DC voltages and net names (INPUT, REC OUT) printed at IC402/IC403; "
                                    "source-to-pin mapping from the printed truth table and traced input lines (the "
                                    "per-pin source mapping is medium confidence).",
        "confidence": "medium",
        "src": src([1040, 1230, 1130, 860])
    })

    R.append({
        "id": "v2-video-amp-out-switch",
        "name": "Composite VIDEO AMP, VCR output switch IC404 and output drivers Q401/Q402",
        "printedLabel": "VIDEO AMP",
        "bbox": [1040, 2090, 1130, 995],
        "board": "VIDEO(2)",
        "category": "video",
        "beginner": "After a source has been picked, its weak signal has to be made strong enough to drive a 75 Ω cable. "
                    "IC401 holds two small video amplifiers: one feeds the VCR1 output directly, the other feeds a third "
                    "electronic switch (IC404) and two transistor 'followers' that drive the VCR2 and DVD/VCR3 outputs. "
                    "IC404 also decides whether the MONITOR OUT socket carries the plain picture or the picture with the "
                    "on-screen menus added. A fault here shows as a missing, dim or unstable picture on one recorder "
                    "output or on the monitor output.",
        "technician": "IC401 MC14576CP dual video amp on ±4.9 V. Section A (pins 3/2/1): REC OUT net via C409, R415 47 kΩ to "
                      "earth, all pins 0 V DC, output pin 1 -> C402 -> R404 -> VCR1 OUT. Section B (pins 5/6/7): INPUT net "
                      "via C410, biased by R414 220 kΩ to +4.9 V and R416 68 kΩ to earth (pin 5 = 1.1 V), output pin 7 = "
                      "2.3 V DC -> IC404. IC404 µPD4053BC (VDD 4.9, VEE -4.9, INH 0; A = B = C = 4.9 V in the printed "
                      "state): Y switch (pins 1/2 -> 15) feeds Q401 base, Z switch (pins 3/5 -> 4) feeds the X switch "
                      "'1' input pin 13, X switch (pin 13 = 2.3 V / pin 12 = 1.3 V = MON line -> common 14) feeds Q402 "
                      "base. Q401 and Q402 are 2SC2603 emitter followers (C 4.9, B 2.3, E 1.6 V) with 150 Ω + 150 Ω "
                      "emitter loads (R418/R420, R417/R419) to the negative rail, driving VCR2 OUT (C403/R407) and "
                      "DVD/VCR3 OUT (C405/R410). The pin-0 inputs (pins 2, 5 at 0 V) mute an output to earth when its own "
                      "recorder is the selected source, preventing a record loop. MON (1.3 V DC) also runs straight to "
                      "PJ405 via C407/R412. C411, C412 47 µF/10 V decouple the IC401 supplies.",
        "keyComponents": [
            K("IC401", "MC14576CP", "dual video amplifier (REC OUT buffer + selected-input amplifier)", [1330, 2160]),
            K("IC404", "UPD4053BC", "triple changeover switch: VCR2/VCR3 output source and mute", [1687, 2440]),
            K("Q401", "C2603[E/F]", "emitter follower driving VCR2 OUT", [1243, 2333], fullType="2SC2603"),
            K("Q402", "C2603[E/F]", "emitter follower driving DVD/VCR3 OUT", [1183, 2457], fullType="2SC2603"),
            K("C411", "47 µF 10 V", "supply decoupling", [1663, 2125]),
            K("C412", "47 µF 10 V", "supply decoupling", [1663, 2190])
        ],
        "signalsIn": [{"name": "INPUT", "from": "v2-input-rec-selectors"}, {"name": "REC OUT", "from": "v2-input-rec-selectors"},
                      {"name": "MON", "from": "CB402"}, {"name": "V3S, VR2, VR3", "from": "CB402"}],
        "signalsOut": [{"name": "VCR1 OUT", "to": "v2-composite-jacks"}, {"name": "VCR2 OUT", "to": "v2-composite-jacks"},
                       {"name": "DVD/VCR3 OUT", "to": "v2-composite-jacks"}, {"name": "MONITOR OUT", "to": "v2-composite-jacks"}],
        "supplies": ["+5V", "-5V"],
        "voltages": [
            V("IC401 pin 3 (+IN1)", "0", [1263, 2113]), V("IC401 pin 2 (-IN1)", "0", [1253, 2157]),
            V("IC401 pin 1 (OUT1)", "0", [1117, 2167]),
            V("IC401 pin 5 (+IN2) bias node", "1.1", [1387, 2120]), V("IC401 pin 6 (-IN2)", "0", [1383, 2155]),
            V("IC401 pin 7 (OUT2)", "2.3", [1547, 2130]),
            V("IC401 pin 8 (+Vcc)", "4.9", [1470, 2070]), V("IC401 pin 4 (-Vcc)", "-4.9", [1413, 2203]),
            V("Q401 collector", "4.9", [1203, 2290]), V("Q401 base", "2.3", [1290, 2311]), V("Q401 emitter", "1.6", [1210, 2363]),
            V("Q402 collector", "4.9", [1107, 2323]), V("Q402 base / IC404 pin 14", "2.3", [1248, 2468]),
            V("Q402 emitter", "1.6", [1147, 2487]),
            V("IC404 pin 1", "2.3", [1397, 2310]), V("IC404 pin 2", "0", [1493, 2333]),
            V("IC404 pin 3", "2.3", [1513, 2397]), V("IC404 pin 5", "0", [1493, 2428]),
            V("IC404 pin 13", "2.3", [1370, 2407]), V("IC404 pin 12 (MON line)", "1.3", [1370, 2460]),
            V("IC404 pin 16 VDD", "4.9", [1790, 2327]), V("IC404 pin 6 INH", "0", [1587, 2443]),
            V("IC404 pin 7 VEE", "-4.9", [1560, 2480]), V("IC404 pin 8 VSS", "0", [1587, 2503]),
            V("IC404 pin 11 A", "4.9", [1767, 2443]), V("IC404 pin 10 B", "4.9", [1767, 2475]),
            V("IC404 pin 9 C", "4.9", [1767, 2507])
        ],
        "failureModes": [
            fm("No or very weak composite video at VCR2 OUT or DVD/VCR3 OUT, VCR1 OUT normal",
               ["Q401", "Q402", "IC404", "C403", "C405"],
               "The followers are small-signal transistors feeding the rear jacks directly; a shorted cable or a hot-plug "
               "surge can damage them or the 4053 switch ahead of them.",
               "Compare with the printed DC: base 2.3 V, emitter 1.6 V, collector 4.9 V. A base at 2.3 V with emitter near "
               "0 V or -4.9 V means the transistor is open; no 2.3 V at the base points back to IC404 / IC401 pin 7.", "medium"),
            fm("Composite picture on all outputs is washed out, too bright or will not lock",
               ["IC401", "R414", "R416", "C410"],
               "The second amplifier section sets the DC level (1.1 V in, 2.3 V out) for everything downstream; a failed IC "
               "or leaky coupling capacitor shifts it and the followers clip sync tips.",
               "Measure IC401 pin 5 (1.1 V) and pin 7 (2.3 V). Check ±4.9 V on pins 8 and 4.", "medium")
        ],
        "kind": "derived", "basis": "Printed pin numbers and DC voltages around IC401, IC404, Q401, Q402; traced nets.",
        "confidence": "medium",
        "src": src([1040, 2090, 1130, 995])
    })

    # ------------------------------------------------------------------ VIDEO(5) front effect amps
    topo = (
        "Fully discrete, DC-coupled class-AB amplifier on ±27 V (+B2/-B2 from MAIN(1)). Input from the pre-out line via "
        "1 kΩ, 4.7 µF/50 V coupling and a 1 kΩ / 100 pF + 470 pF low-pass; 100 kΩ to earth. PNP differential pair "
        "(2SA970) with its tail fed through 12 kΩ from a zener-referenced node: 3.9 kΩ from +B2 into a 12 V zener (MTZJ12C, 47 µF across it) to earth, shared by both channels; a 330 kΩ resistor also ties the tail to the output node (tail node 0.6 V). The first transistor's collector "
        "load is 1.5 kΩ to -B2 and drives the NPN voltage-amplifier stage (2SC2705, emitter 47 Ω to -B2, Miller "
        "network 1000 pF + 330 Ω, 15 pF/500 V). Its collector load is a bootstrap/current-feed from +B2 through the bias "
        "spreader: a 2SC2240 Vbe multiplier whose base divider is 2.7 kΩ (collector to base) over the 470 Ω trimmer in series with a "
        "680 Ω fusible resistor (base to emitter) (about 2.3 V spread, +1.1 V to -1.2 V). Drivers 2SC4488 (NPN) / 2SA1708 (PNP) with a shared 330 Ω emitter resistor, 4.7 Ω base stoppers, then "
        "one complementary output pair 2SC4467 / 2SA1694 with a dual 0.22 Ω 5 W emitter resistor. Feedback 33 kΩ from "
        "the output to the second diff-pair base with 1.2 kΩ + 47 µF/16 V to earth (closed-loop gain about 28.5x, "
        "29 dB). Output Zobel 0.022 µF + 10 Ω 1 W. A 2SC2240 senses the voltage across the whole dual 0.22 Ω emitter resistor: one 5.6 kΩ runs from the "
        "upper (NPN-emitter) outer end to its base, the other 5.6 kΩ from the lower (PNP-emitter) outer end to its emitter, with 18 kΩ "
        "base-emitter (the centre terminal is the speaker output and is not part of the sense path; a 1SS270A diode pair and 120 kΩ shape the limit with output voltage) and pulls the PRI "
        "line (100 kΩ collector resistor, 47.5 V printed) when the output current is excessive. There is no speaker "
        "relay on this board: FL/FR go back to MAIN(1) through CB301."
    )

    R.append({
        "id": "front-effect-amp-l",
        "name": "FRONT (effect) left-channel power amplifier",
        "printedLabel": "FRONT POWER AMP / FRONT (L ch)",
        "bbox": [2500, 1140, 1700, 870],
        "board": "VIDEO(5)",
        "category": "power-amp",
        "channel": "FRONT L",
        "beginner": "This is the power amplifier for the FRONT left 'effect' speaker - one of the extra speakers Yamaha's "
                    "sound-field programs use, placed high at the front of the room. It takes the small signal made by the "
                    "DSP section and makes it powerful enough to move a loudspeaker. It is a smaller cousin of the main "
                    "amplifiers and runs on lower supply voltages (about ±27 V). A small screwdriver-adjustable part, "
                    "VR301, sets its 'idling current' - the trickle of current through the output transistors when no "
                    "music is playing; too little gives gritty sound at low volume, too much makes the transistors run "
                    "hot and eventually fail. If this channel is silent, distorted, hums, or the amplifier clicks off with "
                    "a protection message, this is where to look.",
        "technician": topo + " L-channel refs: R301, R302 100 kΩ, C302, R307, C301, C303; Q301/Q302; R305 3.9 kΩ, R306 "
                      "12 kΩ (tail, from the D301 node), R317 330 kΩ (tail to output node), R309 1.5 kΩ, R308 33 kΩ; Q306 with R322 47 Ω, C316, R323, C312, R321 47 kΩ; Q305 "
                      "with VR301 (B470), R316 2.7 kΩ, R319 680 Ω (fusible), R324 47 Ω, C314 47/50, C315, C310 100 pF/100 V; "
                      "Q309, Q312, R338 330 Ω, R335/R341 4.7 Ω; Q310C/Q310A, R339 5 W 0.22 Ω x2; feedback R318 33 kΩ, R320 "
                      "1.2 kΩ, C313 47/16; Zobel C324 0.022 + R354 1 W 10 Ω; C325 47/50; detector Q317 with R336 5.6 kΩ, "
                      "R337 18 kΩ (printed 18K), R340 5.6 kΩ, D302/D303 1SS270A, R343 120 kΩ, R353 100 kΩ to PRI. Local parts shared "
                      "by both channels: C305, C306 100 µF/50 V; R305 3.9 kΩ from +B2 into D301 MTZJ12C + C304 47/16 to G, whose "
                      "12 V node feeds both tail resistors R306 (L) and R310 (R). Over-current sense: R336 from the Q310C-emitter end "
                      "of R339 to the Q317 base, R340 from the Q310A-emitter end to the Q317 emitter, R337 base-emitter - i.e. the "
                      "voltage across both halves of R339 (differential, outer end to outer end). The idling-current reading is "
                      "still taken across R339 as described in the adjustment procedure.",
        "topologyRef": "This entry carries the full topology description; front-effect-amp-r is the mirror image.",
        "keyComponents": [
            K("Q301", "A970[GR/BL]", "PNP differential pair, input side", [2990, 1680], fullType="2SA970"),
            K("Q302", "A970[GR/BL]", "PNP differential pair, feedback side", [3115, 1680], fullType="2SA970"),
            K("Q306", "C2705[O/Y]", "NPN voltage-amplifier stage", [3295, 1860], fullType="2SC2705"),
            K("Q305", "C2240[GR/BL]", "bias (Vbe multiplier) transistor", [3320, 1540], fullType="2SC2240"),
            K("VR301", "B470 (470 Ω semi-variable)", "idling current adjustment, FRONT L", [3385, 1595]),
            K("Q309", "C4488[S/T]", "NPN driver", [3555, 1420], fullType="2SC4488"),
            K("Q312", "A1708[S/T]", "PNP driver", [3560, 1800], fullType="2SA1708"),
            K("Q310C", "C4467", "NPN output transistor", [3690, 1480], fullType="2SC4467"),
            K("Q310A", "A1694", "PNP output transistor", [3700, 1750], fullType="2SA1694"),
            K("R339", "5P0.22X2 (5 W, 0.22 Ω x 2)", "output emitter resistors; idling current is read across them", [3712, 1605]),
            K("Q317", "C2240[GR/BL]", "over-current detector, pulls PRI", [3890, 1525], fullType="2SC2240"),
            K("R319", "680 Ω fusible", "safety resistor in the bias/VAS feed", [3440, 1700]),
            K("R354", "1P10 (1 W 10 Ω)", "output Zobel resistor", [3955, 1840]),
            K("C324", "0.022 µF", "output Zobel capacitor", [3955, 1750]),
            K("R318", "33 kΩ", "feedback resistor", [3215, 1700]),
            K("C313", "47 µF 16 V", "feedback DC-blocking capacitor", [3150, 1790]),
            K("C302", "4.7 µF 50 V", "input coupling capacitor", [2775, 1690])
        ],
        "signalsIn": [{"name": "FLI (front L effect line-level input)", "from": "CB301"}],
        "signalsOut": [{"name": "FL (front L effect power output)", "to": "CB301"},
                       {"name": "PRI (over-current detect, shared L/R)", "to": "CB301"}],
        "supplies": ["+B2", "-B2", "G2", "E"],
        "voltages": [
            V("Q301/Q302 emitters (tail node)", "0.6", [3083, 1607]),
            V("Q301 collector / Q306 base", "-26.3", [2975, 1718]),
            V("Q306 base", "-26.3", [3215, 1832]),
            V("Q302 collector", "-27.0", [3120, 1718], uncertain=True, note="partly hidden by a wire in the scan"),
            V("Q306 emitter", "-26.9", [3250, 1890]),
            V("Q306 collector / Q312 base", "-1.2", [3518, 1816]),
            V("Q305 collector / Q309 base", "1.1", [3315, 1470]),
            V("Q305 base (VR301 node)", "-0.5", [3425, 1521]),
            V("Q305 emitter", "-1.2", [3335, 1580]),
            V("Q309 collector (+B2)", "27.2", [3546, 1338]),
            V("Q309 emitter / Q310C base", "0.5", [3610, 1490]),
            V("Q310C collector (+B2)", "27.2", [3734, 1419]),
            V("Q310C emitter", "0", [3715, 1520]),
            V("Q312 emitter / Q310A base", "-0.6", [3654, 1773]),
            V("Q312 collector (-B2)", "-27.3", [3543, 1856]),
            V("Q310A emitter", "0", [3690, 1700]),
            V("Q317 base", "0", [3850, 1496]), V("Q317 emitter", "0", [3894, 1559]),
            V("Q317 collector (PRI through R353)", "47.5", [3879, 1435]),
            V("D302/D303 nodes", "0", [3800, 1795])
        ],
        "adjustments": [{"ref": "VR301", "purpose": "idling current (FRONT L ch)", "at": [3385, 1595],
                         "note": "Printed caption 'IDLING CURRENT ADJ. (FRONT L ch)'. Procedure and target value are on "
                                 "manual page 8 (pdfPage 10)."}],
        "failureModes": [
            fm("Amplifier shuts down with a protection message as soon as it is switched on (PRI / overload or DC protection)",
               ["Q310C", "Q310A", "Q309", "Q312", "R339", "R335", "R341", "R338"],
               "A shorted output transistor puts a supply rail on the speaker line and usually takes its driver, base "
               "stopper and half of the 0.22 Ω emitter resistor with it.",
               "Unplugged and discharged: diode-test Q310C/Q310A collector-emitter (a short reads near 0 Ω). Measure "
               "R339: each half 0.22 Ω. R335/R341: 4.7 Ω. After repair bring the unit up on a current-limited supply or "
               "dim-bulb tester and confirm the FL line sits at 0 V before connecting a speaker.", "high"),
            fm("FRONT L effect speaker silent, no protection trip", ["C302", "Q301", "Q302", "CB301", "R319"],
               "An open input coupling capacitor, a cracked joint at CB301, or the open fusible resistor R319 removes drive "
               "without upsetting the DC balance enough to trip protection.",
               "Check the printed DC points: tail 0.6 V, Q306 base -26.3 V, output 0 V. Inject a signal at FLI (CB301) and "
               "follow it. R319 should measure 680 Ω.", "medium"),
            fm("Crossover distortion at low volume (thin, gritty sound) or heat sink of this channel runs hot",
               ["VR301", "Q305", "R316"],
               "The bias trimmer's wiper oxidises with age; an open wiper drives the idling current to an extreme.",
               "Measure the DC voltage across R339 as described in the adjustment procedure and readjust VR301; if the "
               "reading jumps while turning, replace the trimmer (470 Ω) and readjust from minimum.", "high"),
            fm("Hum or DC offset on the FRONT L output", ["C313", "Q301", "Q302", "D301", "C304"],
               "A leaky feedback capacitor C313 raises DC gain; an unmatched or damaged input pair shifts the offset.",
               "Output offset at CB301 FL should be within a few tens of millivolts of 0 V with no signal.", "medium")
        ],
        "kind": "derived", "basis": "Printed part types and DC voltages on the FRONT POWER AMP board; topology read from the "
                                    "drawing. D301/C304 (12 V reference for the input-pair tail) and the differential R336/R340 sense were re-traced "
                                    "for review astra-B (002/014). The exact shaping network around D302/D303/R343 was "
                                    "not traced end-to-end (medium confidence).",
        "confidence": "medium",
        "src": src([2500, 1140, 1700, 870])
    })

    R.append({
        "id": "front-effect-amp-r",
        "name": "FRONT (effect) right-channel power amplifier",
        "printedLabel": "FRONT POWER AMP",
        "bbox": [2500, 2010, 1700, 875],
        "board": "VIDEO(5)",
        "category": "power-amp",
        "channel": "FRONT R",
        "beginner": "The twin of the left-channel amplifier above, for the FRONT right effect speaker. Its idling-current "
                    "adjustment is VR302. The same symptoms and checks apply; comparing a voltage here with the same "
                    "point in the left channel is the fastest way to find which side is faulty.",
        "technician": "Identical topology to front-effect-amp-l. R-channel refs: R304 100 kΩ, C308 4.7/50, R311 1 kΩ, C307 "
                      "100 pF, C309 470 pF; Q303/Q304 (2SA970), R310 12 kΩ, R328 330 kΩ, R313 1.5 kΩ, R312 33 kΩ; Q308 "
                      "(2SC2705) with R333 47 Ω, C323 1000 pF, R334 330 Ω, C319 15 pF/500 V, R332 47 kΩ; Q307 (2SC2240) with "
                      "VR302 (B470), R327 2.7 kΩ, R330 680 Ω (fusible), C318 47/50; drivers Q313 (2SC4488) / Q316 "
                      "(2SA1708), R349 330 Ω, R346/R352 4.7 Ω, C317/C322 100 pF/100 V, C321 47/50; outputs Q314C (2SC4467) / "
                      "Q314A (2SA1694), R350 5 W 0.22 Ω x2; feedback R329 33 kΩ, R331 1.2 kΩ, C320 47/16; Zobel C327 0.022 + "
                      "R355 1 W 10 Ω; C326 47/50; detector Q318 (2SC2240) with R347 5.6 kΩ, R348 18 kΩ (printed 18K), R351 5.6 kΩ, "
                      "D304/D305 1SS270A, R345 120 kΩ, R356 100 kΩ to PRI.",
        "topologyRef": "front-effect-amp-l",
        "keyComponents": [
            K("Q303", "A970[GR/BL]", "PNP differential pair, input side", [3015, 2455], fullType="2SA970"),
            K("Q304", "A970[GR/BL]", "PNP differential pair, feedback side", [3120, 2455], fullType="2SA970"),
            K("Q308", "C2705[O/Y]", "NPN voltage-amplifier stage", [3300, 2640], fullType="2SC2705"),
            K("Q307", "C2240[GR/BL]", "bias (Vbe multiplier) transistor", [3315, 2310], fullType="2SC2240"),
            K("VR302", "B470 (470 Ω semi-variable)", "idling current adjustment, FRONT R", [3385, 2340]),
            K("Q313", "C4488[S/T]", "NPN driver", [3570, 2195], fullType="2SC4488"),
            K("Q316", "A1708[S/T]", "PNP driver", [3565, 2575], fullType="2SA1708"),
            K("Q314C", "C4467", "NPN output transistor", [3700, 2255], fullType="2SC4467"),
            K("Q314A", "A1694", "PNP output transistor", [3700, 2530], fullType="2SA1694"),
            K("R350", "5P0.22X2 (5 W, 0.22 Ω x 2)", "output emitter resistors", [3715, 2365]),
            K("Q318", "C2240[GR/BL]", "over-current detector, pulls PRI", [3895, 2295], fullType="2SC2240"),
            K("R330", "680 Ω fusible", "safety resistor in the bias/VAS feed", [3440, 2470]),
            K("R355", "1P10 (1 W 10 Ω)", "output Zobel resistor", [3960, 2130]),
            K("C327", "0.022 µF", "output Zobel capacitor", [3960, 2240]),
            K("C308", "4.7 µF 50 V", "input coupling capacitor", [2775, 2465])
        ],
        "signalsIn": [{"name": "FRI (front R effect line-level input)", "from": "CB301"}],
        "signalsOut": [{"name": "FR (front R effect power output)", "to": "CB301"},
                       {"name": "PRI (over-current detect, shared L/R)", "to": "CB301"}],
        "supplies": ["+B2", "-B2", "G2", "E"],
        "voltages": [
            V("Q303/Q304 emitters (tail node)", "0.6", [3085, 2378]),
            V("Q303 collector", "-26.2", [2990, 2490]),
            V("Q304 collector", "-27.0", [3120, 2492], uncertain=True, note="partly hidden by a wire in the scan"),
            V("Q308 base", "-26.2", [3215, 2610]),
            V("Q308 emitter", "-26.9", [3240, 2665]),
            V("Q308 collector / Q316 base", "-1.1", [3340, 2555]),
            V("Q307 collector / Q313 base", "1.1", [3320, 2243]),
            V("Q307 base (VR302 node)", "-0.5", [3430, 2290]),
            V("Q307 emitter", "-1.1", [3335, 2345]),
            V("Q313 collector (+B2)", "27.2", [3552, 2123]),
            V("Q313 emitter / Q314C base", "0.6", [3558, 2231]),
            V("Q314C collector (+B2)", "27.2", [3685, 2186]),
            V("Q316 emitter / Q314A base", "-0.6", [3554, 2503]),
            V("Q316 collector (-B2)", "-27.3", [3549, 2633]),
            V("Q318 base", "0", [3860, 2305]), V("Q318 emitter", "0", [3900, 2345]),
            V("Q318 collector (PRI through R356)", "47.4", [3930, 2200])
        ],
        "adjustments": [{"ref": "VR302", "purpose": "idling current (FRONT R ch)", "at": [3385, 2340],
                         "note": "Printed caption 'IDLING CURRENT ADJ. (FRONT R ch)'. Procedure on manual page 8 (pdfPage 10)."}],
        "failureModes": [
            fm("Protection trips at power-on; FRONT R output sits at a DC voltage",
               ["Q314C", "Q314A", "Q313", "Q316", "R350", "R346", "R352", "R349"],
               "Shorted output pair and collateral driver / emitter-resistor damage, as on the left channel.",
               "Same checks as the left channel using the R-channel parts; compare readings side by side.", "high"),
            fm("FRONT R effect speaker silent or distorted", ["C308", "Q303", "Q304", "R330", "VR302", "Q307"],
               "Open input coupling, open fusible resistor R330 (680 Ω) or a failed bias trimmer.",
               "Check tail 0.6 V, Q308 base -26.2 V, bias spread +1.1 / -1.1 V, output 0 V; readjust VR302.", "medium")
        ],
        "kind": "derived", "basis": "Printed part types and DC voltages; mirror of the L channel.", "confidence": "medium",
        "src": src([2500, 2010, 1700, 875])
    })

    # ------------------------------------------------------------------ VIDEO(3) regulators
    R.append({
        "id": "ps-rectifiers",
        "name": "Low-voltage supply: transformer input, bridge rectifiers and reservoir capacitors",
        "printedLabel": "POWER SUPPLY",
        "bbox": [4350, 1100, 730, 1640],
        "board": "VIDEO(3)",
        "category": "power-supply",
        "beginner": "The big power transformer has one small extra winding with five wires (grey, yellow, brown, yellow, "
                    "grey) that powers all the low-voltage electronics. It arrives here as alternating current (AC). Two "
                    "'bridge rectifiers' (D201, D202 - each is four diodes in one block) turn it into direct current, and "
                    "large electrolytic capacitors smooth it, like small reservoirs. The result is four rough, unregulated "
                    "voltages: about +19 V and -19 V, and about +9 V and -10 V. Nothing downstream works without them. "
                    "After 25 years the smoothing capacitors are the commonest wear item: when they dry out the "
                    "amplifier hums, the display flickers, or it trips its power-supply protection.",
        "technician": "One tapped secondary, leads GY-YE-BR-YE-GY, BR = centre tap to board ground G. CB201 (2P): GY, GY, "
                      "'AC31.5V' across the outer taps; C202, C203 0.027 µF/100 V from each leg to G; D201 S1NB20 bridge -> "
                      "+19.1 V (C206 4700 µF/25 V) and -19.6 V (C208 4700 µF/25 V). CB202 (3P): YE, BR, YE, 'AC15.7V' across "
                      "the inner taps; C204, C205 0.1 µF/100 V; D202 RBA-406B bridge -> +9.0 V (C210-C213, 6800 µF/16 V "
                      "each) and -9.8 V (C214 6800 µF/16 V). R204 and R205 (22 kΩ each) run from the two YE legs to a "
                      "common point that joins the PRV2 detection node: with both half-windings present the AC cancels; "
                      "lose one leg and AC appears on PRV2. Ground is tied to the chassis lug G201 through R201 2.2 Ω in "
                      "parallel with C201 0.1 µF. There are no secondary fuses on this board.",
        "keyComponents": [
            K("CB201", "2P", "AC31.5V input (GY, GY) from the power transformer", [4395, 1440]),
            K("CB202", "3P", "AC15.7V input (YE, BR, YE); BR = centre tap / ground", [4395, 2040]),
            K("D201", "S1NB20", "bridge rectifier for the ±19 V raw supply (feeds ±15 V regulators)", [4740, 1425]),
            K("D202", "RBA-406B", "bridge rectifier for the +9 / -10 V raw supply (feeds the 5 V regulators)", [4740, 1960]),
            K("C206", "4700 µF 25 V", "+19 V reservoir", [4960, 1330]),
            K("C208", "4700 µF 25 V", "-19 V reservoir", [4960, 1520]),
            K("C210", "6800 µF 16 V", "+9 V reservoir (one of four: C210-C213)", [4930, 1900]),
            K("C214", "6800 µF 16 V", "-9.8 V reservoir", [5000, 2060]),
            K("R204", "22 kΩ", "winding-presence sense (YE leg 1) to PRV2", [4640, 1930]),
            K("R205", "22 kΩ", "winding-presence sense (YE leg 2) to PRV2", [4640, 2130]),
            K("G201", "TP00385", "chassis ground lug", [4600, 2330])
        ],
        "signalsIn": [{"name": "AC31.5V (GY-GY)", "from": "mains-transformer-wiring-std"},
                      {"name": "AC15.7V (YE-BR-YE)", "from": "mains-transformer-wiring-std"}],
        "signalsOut": [{"name": "+19 V / -19 V raw", "to": "ps-15v-regulators"},
                       {"name": "+9.0 V / -9.8 V raw", "to": "ps-5v-regulators"},
                       {"name": "+9 V raw", "to": "ps-5d-regulators"},
                       {"name": "winding-presence sense", "to": "ps-voltage-detect"}],
        "supplies": [],
        "voltages": [
            V("CB201 across GY-GY", "AC31.5", [4460, 1300], note="printed 'AC31.5V'"),
            V("CB202 across YE-YE", "AC15.7", [4460, 1900], note="printed 'AC15.7V'"),
            V("D201 + output / C206", "19.1", [4821, 1295]),
            V("D201 - output / C208", "-19.6", [4821, 1560]),
            V("D202 + output / C210-C213", "9.0", [4832, 1814]),
            V("D202 - output / C214", "-9.8", [5228, 2111])
        ],
        "failureModes": [
            fm("Hum bars on the picture, hum in all channels, display flicker, or random 'PS PRT' shutdowns as the unit warms up",
               ["C206", "C208", "C210", "C211", "C212", "C213", "C214"],
               "Dried-out reservoir electrolytics leave large 100/120 Hz ripple; when the ripple troughs fall below a "
               "regulator's drop-out voltage its output sags and the CPU's supply monitor trips.",
               "DC at the bridges: about +19 V / -19.6 V and +9.0 V / -9.8 V. With the meter on AC volts the ripple across "
               "each reservoir should be well under 1 V. Replace with 105 °C parts of the same value and at least the "
               "same voltage rating.", "high"),
            fm("All four raw voltages missing although the main amplifiers' supply is present",
               ["CB201", "CB202", "power transformer low-voltage winding"],
               "Open connector joint or an open transformer winding / internal thermal fuse.",
               "Measure AC at CB201 (about 31.5 V) and CB202 (about 15.7 V end to end, half that from each YE to BR).", "medium"),
            fm("One polarity of a raw supply missing or low", ["D201", "D202"],
               "One diode of a bridge open (half-wave rectification, high ripple) or shorted.",
               "Diode-test the bridge out of circuit; all four junctions about 0.5-0.7 V one way, open the other.", "high")
        ],
        "kind": "derived", "basis": "Printed AC/DC voltages, lead colours at CB201/CB202 and the transformer drawing "
                                    "(lead order GY, YE, BR, YE, GY).", "confidence": "high",
        "src": src([4350, 1100, 730, 1640])
    })

    R.append({
        "id": "ps-15v-regulators",
        "name": "±15 V regulators (IC201, IC202)",
        "printedLabel": "REGULATOR",
        "bbox": [5080, 1100, 920, 660],
        "board": "VIDEO(3)",
        "category": "regulator",
        "beginner": "Regulators are three-legged chips that turn a rough voltage into an exact, quiet one. IC201 makes "
                    "+15 V and IC202 makes -15 V. These two rails power the analog audio stages on the TONE CONTROL "
                    "boards (input switching, volume, tone, pre-amplifiers). Small 1-watt metal-film resistors (safety parts) sit "
                    "in series before and after each regulator. If something downstream shorts they can overheat and open, "
                    "but they are not specified as fuses. If "
                    "either rail is missing you typically get no sound or badly distorted sound on every channel, and "
                    "the amplifier may shut itself down with a power-supply error.",
        "technician": "+19.1 V -> R206 (1 W 4.7 Ω metal film, safety part) -> IC201 NJM78M15FA (AN78M15F alternative): IN "
                      "18.1 V, COM 0, OUT 14.7 V -> R208 (1 W 1 Ω) -> C215 1000 µF/16 V -> '+15'. -19.6 V -> R207 (1 W "
                      "4.7 Ω) -> IC202 NJM79M15FA (AN79M15F): IN -18.7 V, OUT -14.5 V -> R209 (1 W 1 Ω) -> C216 1000/16 -> "
                      "'-15'. C207, C209 1 µF/50 V at the regulator inputs. The 1 V drop across R206 implies roughly "
                      "0.2 A load on +15. R210 and R211 (27 kΩ) feed +15 and -15 into the PRV2 detection node. Outputs "
                      "leave on CB203 (+15, -15) to TONECON(1). W201 (AG, G, VG) takes ground references to VIDEO(4). "
                      "R206-R209 are safety-marked metal-film resistors in the parts list (R.MTL.FLM: R206/R207 VP939700 "
                      "4.7 Ω 1 W, R208/R209 VP939500 1 Ω 1 W, pdfPage 77), not R.FUS fusible parts; no fusing action is "
                      "specified. Replace with the listed part numbers.",
        "keyComponents": [
            K("IC201", "NJM78M15FA", "+15 V regulator", [5265, 1230]),
            K("IC202", "NJM79M15FA", "-15 V regulator", [5265, 1550]),
            K("R206", "1P4.7 (1 W 4.7 Ω)", "series safety resistor ahead of IC201", [5105, 1245]),
            K("R207", "1P4.7 (1 W 4.7 Ω)", "series safety resistor ahead of IC202", [5105, 1530]),
            K("R208", "1P1 (1 W 1 Ω)", "series safety resistor after IC201", [5430, 1245]),
            K("R209", "1P1 (1 W 1 Ω)", "series safety resistor after IC202", [5430, 1530]),
            K("C215", "1000 µF 16 V", "+15 V output capacitor", [5530, 1310]),
            K("C216", "1000 µF 16 V", "-15 V output capacitor", [5530, 1470]),
            K("R210", "27 kΩ", "+15 sense into PRV2", [5610, 1330]),
            K("R211", "27 kΩ", "-15 sense into PRV2", [5610, 1450]),
            K("W201", "3P XH", "AG, G, VG to VIDEO(4) CB507 (harness #21)", [5885, 1655])
        ],
        "signalsIn": [{"name": "+19.1 V / -19.6 V raw", "from": "ps-rectifiers"}],
        "signalsOut": [{"name": "+15, -15", "to": "CB203 -> TONECON(1)"}, {"name": "+15/-15 sense", "to": "ps-voltage-detect"},
                       {"name": "AG, G, VG", "to": "W201 -> VIDEO(4)"}],
        "supplies": ["+15", "-15"],
        "voltages": [
            V("IC201 IN", "18.1", [5175, 1228]), V("IC201 COM", "0", [5265, 1300]), V("IC201 OUT", "14.7", [5360, 1228]),
            V("IC202 IN", "-18.7", [5162, 1534]), V("IC202 OUT", "-14.5", [5360, 1534])
        ],
        "failureModes": [
            fm("No sound or distorted sound on all channels; PS PRT shutdown about 2 s after power-on; +15 or -15 missing at CB203",
               ["R206", "R207", "R208", "R209", "IC201", "IC202", "C215", "C216"],
               "A shorted op-amp or capacitor on the TONE CONTROL boards overloads the rail; a 1 W metal-film series resistor can overheat and open (it is not a specified fusible part). "
               "A regulator can also fail on its own after years of heat.",
               "Measure IN and OUT of each regulator against the printed 18.1/14.7 V and -18.7/-14.5 V. Input present, "
               "output absent -> regulator or a short on the rail (measure rail-to-ground resistance with CB203 "
               "unplugged). Input absent -> R206/R207 open: find the cause before replacing.", "high"),
            fm("Low-level hum or hiss on all analog sources", ["C215", "C216", "C207", "C209"],
               "Output capacitors lose capacitance and the regulators can oscillate or pass ripple.",
               "Scope the ±15 rails: they should be flat to within a few millivolts.", "medium")
        ],
        "kind": "derived", "basis": "Printed regulator types and IN/COM/OUT voltages; resistor wattage from the value "
                                    "notation and the parts list (pdfPage 77).", "confidence": "high",
        "src": src([5080, 1100, 920, 660])
    })

    R.append({
        "id": "ps-5v-regulators",
        "name": "Analog +5V / -5V regulators (IC203, IC204)",
        "printedLabel": "REGULATOR",
        "bbox": [5080, 1760, 920, 400],
        "board": "VIDEO(3)",
        "category": "regulator",
        "beginner": "IC203 makes +5 V and IC204 makes -5 V for the video circuits (and a +5 V feed to the tone-control "
                    "board). The video switches need both polarities because a video signal swings a little above and "
                    "below zero. Lose either one and the picture disappears, tears or loses its on-screen menus.",
        "technician": "+9.0 V -> IC203 PQ05RF1 (low-drop 5 V regulator, 4-pin; pin 1 IN 9.0 V, pin 2 OUT 4.9 V, pin 3 GND 0) "
                      "-> '+5V' (4.8 V at the rail); C217 1 µF/50 V in, C218 47 µF/16 V out, D208 RB441Q-40 Schottky from "
                      "the output to ground as a reverse-voltage clamp. -9.8 V -> IC204 NJM79M05FA (AN79M05F): IN -9.8, COM "
                      "0, OUT -4.8 V -> '-5V'; C219 1/50, C220 47/16, D206 1SS133 clamp. R212 and R213 (10 kΩ) feed +5V and "
                      "-5V into PRV2. Outputs: W202 (+5V, -5V) to VIDEO(1) CB3 via harness #22; CB203 pin '-5V' to "
                      "TONECON(1); W203 pin '+5V' to TONECON(4).",
        "keyComponents": [
            K("IC203", "PQ05RF1", "+5 V low-drop regulator (video +5V)", [5310, 1810]),
            K("IC204", "NJM79M05FA", "-5 V regulator", [5325, 2100]),
            K("D208", "RB441Q-40", "Schottky clamp on the +5V output", [5520, 1885]),
            K("D206", "1SS133", "clamp diode on the -5V output", [5625, 2060]),
            K("C218", "47 µF 16 V", "+5V output capacitor", [5440, 1890]),
            K("C220", "47 µF 16 V", "-5V output capacitor", [5440, 2050]),
            K("R212", "10 kΩ", "+5V sense into PRV2", [5610, 1880]),
            K("R213", "10 kΩ", "-5V sense into PRV2", [5610, 2040]),
            K("W202", "2P", "+5V, -5V to VIDEO(1) CB3 (harness #22)", [5885, 1985])
        ],
        "signalsIn": [{"name": "+9.0 V / -9.8 V raw", "from": "ps-rectifiers"}],
        "signalsOut": [{"name": "+5V, -5V", "to": "W202 -> VIDEO(1) CB3"}, {"name": "-5V", "to": "CB203 -> TONECON(1)"},
                       {"name": "+5V", "to": "W203 -> TONECON(4)"}, {"name": "+5V/-5V sense", "to": "ps-voltage-detect"}],
        "supplies": ["+5V", "-5V"],
        "voltages": [
            V("IC203 pin 1 (IN)", "9.0", [5215, 1814], note="same node as D202 +"),
            V("IC203 pin 2 (OUT)", "4.9", [5395, 1790]),
            V("IC203 pin 3 (GND)", "0", [5310, 1880]),
            V("+5V rail", "4.8", [5455, 1817]),
            V("IC204 IN", "-9.8", [5228, 2111]), V("IC204 COM", "0", [5325, 2040]), V("IC204 OUT / -5V rail", "-4.8", [5396, 2109])
        ],
        "failureModes": [
            fm("No picture at all (composite and S-video), no on-screen display; audio normal",
               ["IC203", "IC204", "W202", "CB3 (VIDEO(1))", "C218", "C220"],
               "Every video switch and amplifier on VIDEO(1)/(2) runs from these two rails.",
               "Measure +4.8 V and -4.8 V at W202. If the raw 9.0 / -9.8 V is present but an output is missing, replace "
               "that regulator after checking the rail is not shorted.", "high"),
            fm("Picture clips or tears on bright scenes; -5V reads near 0 V", ["IC204", "D206", "C220"],
               "With -5V gone the switches' VEE sits at ground and negative video excursions are cut off.",
               "Check IC204 OUT (-4.8 V). A shorted D206 or C220 drags it to zero.", "medium")
        ],
        "kind": "derived", "basis": "Printed regulator types and pin voltages.", "confidence": "high",
        "src": src([5080, 1760, 920, 400])
    })

    R.append({
        "id": "ps-5d-regulators",
        "name": "Digital +5 V regulators: +5D2 (IC205) and +5D1 (IC206) with bypass resistors",
        "printedLabel": "REGULATOR",
        "bbox": [4860, 2160, 1140, 200],
        "board": "VIDEO(3)",
        "category": "regulator",
        "beginner": "Two more 5 V regulators that feed the digital side of the amplifier: '+5D1' goes to the DSP board "
                    "(the digital signal processors, memory and converters draw a lot of current) and both go to the "
                    "tone-control/microprocessor boards. Because the load is heavy, each regulator has a power resistor "
                    "connected across it that carries part of the current and shares the heat. These regulators and "
                    "resistors run warm for the whole life of the amplifier. If +5D1 fails the DSP stops: typically no "
                    "sound in digital or sound-field modes, a frozen or garbled display, or an immediate shutdown.",
        "technician": "Both are PQ05RF1 fed from the +9 V raw line (8.9 V at pin 1). IC205: pin 2 OUT 5.0 V = '+5D2' (to "
                      "CB203); R223 (1 W 56 Ω metal oxide, safety part) is wired from input to output in parallel with the "
                      "regulator as a current-sharing bypass; D204 AK04 and C222 47 µF/16 V on the output. IC206: pin 2 OUT "
                      "5.2 V = '+5D1' (to W204 x2 pins -> DSP(1), and CB203); its ground pin 3 is lifted to 0.2 V by D209 "
                      "RB441Q-40 with R222 2.2 kΩ from the output, which is why this rail is 5.2 V rather than 5.0 V "
                      "(compensating harness drop to the DSP board); R224 (2 W 27 Ω, safety part) bypasses it; D205 AK04 "
                      "and C221 47/16 on the output. With about 3.8 V across them the bypass resistors carry roughly 70 mA "
                      "(R223) and 140 mA (R224) and dissipate about 0.26 W and 0.5 W continuously. R215 and R214 (10 kΩ) "
                      "feed +5D2 and +5D1 into PRV2.",
        "keyComponents": [
            K("IC205", "PQ05RF1", "+5D2 regulator (5.0 V)", [4950, 2265]),
            K("IC206", "PQ05RF1", "+5D1 regulator (5.2 V, raised by D209)", [5325, 2250]),
            K("R223", "1 W 56 Ω (metal oxide)", "bypass resistor in parallel with IC205", [5080, 2190]),
            K("R224", "2P27 (2 W 27 Ω)", "bypass resistor in parallel with IC206", [5440, 2290]),
            K("D209", "RB441Q-40", "lifts IC206 ground pin by one Schottky drop (0.2 V)", [5340, 2470]),
            K("R222", "2.2 kΩ", "bias current for D209", [5290, 2420]),
            K("D204", "AK04", "protection diode on +5D2", [4912, 2430]),
            K("D205", "AK04", "protection diode on +5D1", [5265, 2400]),
            K("C222", "47 µF 16 V", "+5D2 output capacitor", [5010, 2420]),
            K("C221", "47 µF 16 V", "+5D1 output capacitor", [5400, 2420]),
            K("R214", "10 kΩ", "+5D1 sense into PRV2", [5483, 2400]),
            K("R215", "10 kΩ", "+5D2 sense into PRV2", [5528, 2370]),
            K("W204", "2P XH", "+5D1 x2 to DSP(1) (harness #24)", [5895, 2230])
        ],
        "signalsIn": [{"name": "+9 V raw (8.9 V)", "from": "ps-rectifiers"}],
        "signalsOut": [{"name": "+5D1", "to": "W204 -> DSP(1); CB203 -> TONECON(1)"},
                       {"name": "+5D2", "to": "CB203 -> TONECON(1)"},
                       {"name": "+5D1/+5D2 sense", "to": "ps-voltage-detect"}],
        "supplies": ["+5D1", "+5D2"],
        "voltages": [
            V("IC205 pin 1 (IN)", "8.9", [4905, 2215]), V("IC205 pin 2 (OUT) = +5D2", "5.0", [4990, 2215]),
            V("IC205 pin 3 (GND)", "0", [4950, 2330]),
            V("IC206 pin 1 (IN)", "8.9", [5275, 2190]), V("IC206 pin 2 (OUT) = +5D1", "5.2", [5375, 2190]),
            V("IC206 pin 3 (GND, lifted by D209)", "0.2", [5325, 2330])
        ],
        "failureModes": [
            fm("DSP dead: no sound-field processing or digital input, garbled or frozen display, or PS PRT shutdown; +5D1 low or missing at W204",
               ["IC206", "R224", "D209", "C221", "W204"],
               "IC206 and its 2 W bypass resistor run hot for decades; the regulator fails open or the solder joints of "
               "R224 and the regulator crack from heat cycling. If the regulator opens, R224 alone cannot hold 5 V under "
               "load and the rail collapses.",
               "+5D1 should be about 5.2 V at W204 with IC206 pin 3 at 0.2 V. Inspect and resolder R224, IC206 and W204. "
               "R224 should read 27 Ω (out of circuit).", "high"),
            fm("+5D1 reads too HIGH (6 V or more) - risk of damage to the DSP board",
               ["IC206", "R224", "D209", "R222"],
               "If the DSP load is unplugged or draws little, the bypass resistor pulls the output up; a shorted regulator "
               "or an open D209 path (pin 3 floating) also raises it.",
               "Never run the board with W204 unplugged and judge the reading: measure with the load connected. Pin 3 must "
               "be 0.2 V.", "medium"),
            fm("Microprocessor / tone-control logic misbehaves, +5D2 low", ["IC205", "R223", "D204", "C222"],
               "Same ageing mechanism on the +5D2 regulator.",
               "+5D2 should be 5.0 V at CB203; R223 should read 56 Ω.", "medium")
        ],
        "kind": "derived", "basis": "Printed pin voltages (8.9 / 5.0 / 0 and 8.9 / 5.2 / 0.2); wiring of R223/R224 and the "
                                    "two output lines traced at 2x zoom to W204 and CB203; resistor ratings from the parts "
                                    "list (R223 56 Ω 1 W, R224 27 Ω 2 W).", "confidence": "high",
        "src": src([4860, 2160, 1140, 200])
    })

    R.append({
        "id": "ps-voltage-detect",
        "name": "Supply-voltage detection (PRV2) and regulator output connectors",
        "bbox": [4860, 2360, 1140, 380],
        "board": "VIDEO(3)",
        "category": "protection",
        "beginner": "The amplifier's microprocessor continuously checks that every low-voltage supply is present. It does "
                    "this with one wire, called PRV2, that is connected through a resistor to each supply. The positive "
                    "and negative supplies are balanced so that, when all are correct, the wire sits at one particular "
                    "voltage. If any supply disappears - or one half of the transformer winding stops delivering - the "
                    "voltage on the wire moves, and the microprocessor switches the amplifier off within about two "
                    "seconds and shows 'PS PRT' in the self-diagnosis mode. So a PS PRT fault does not mean this "
                    "detector is broken: it means one of the rails on this board (or the display supply elsewhere) is "
                    "wrong. Measure each rail in turn.",
        "technician": "PRV2 summing node (vertical bus at about x = 5618) collects: R210 27 kΩ from +15, R211 27 kΩ from -15, "
                      "R212 10 kΩ from +5V, R213 10 kΩ from -5V, R214 10 kΩ from +5D1, R215 10 kΩ from +5D2, and the "
                      "R204/R205 (22 kΩ + 22 kΩ) midpoint from the two YE transformer legs. The ± pairs cancel, the two "
                      "+5D feeds do not, so the open-circuit node voltage is about +1.9 V when all rails are right "
                      "(calculated; the load on TONECON(4) will lower it). It leaves on W203 pin PRV2 to TONECON(4) "
                      "(harness #23), where it is scaled for a CPU A/D input. W203 also carries '+10' (the raw +9 V line), "
                      "G and +5V. CB203 (5P) carries +15, -15, -5V, +5D2, +5D1 to TONECON(1) (harness #85). G is bonded "
                      "to the chassis lug G202 through R218 2.2 Ω and C224 0.1 µF. The DIAG text (manual page 9) lists "
                      "what the PS protection watches: 'Transformer secondary winding VI x 2 (CB104), YE x 2 (CB202); "
                      "Stabilizing power source ±15, ±5V, +5D1, +5D2, VP' - the YE x 2 and the six regulated rails are "
                      "this network; the VI windings (CB104 on the MAIN sheet - not the fuse clip CB104 on this sheet) "
                      "and VP (display supply) are sensed elsewhere.",
        "keyComponents": [
            K("W203", "4P", "PRV2, +10, G, +5V to TONECON(4) (harness #23)", [5895, 2592]),
            K("CB203", "5P", "+15, -15, -5V, +5D2, +5D1 to TONECON(1) (harness #85)", [5895, 2415]),
            K("R218", "2.2 Ω", "ground-to-chassis link", [5560, 2660]),
            K("C224", "0.1 µF", "ground-to-chassis RF bypass", [5480, 2660]),
            K("G202", "TP00385", "chassis ground lug", [5295, 2685])
        ],
        "signalsIn": [{"name": "+15, -15, +5V, -5V, +5D1, +5D2 sense resistors", "from": "ps-15v-regulators, ps-5v-regulators, ps-5d-regulators"},
                      {"name": "YE x 2 winding sense (R204/R205)", "from": "ps-rectifiers"}],
        "signalsOut": [{"name": "PRV2", "to": "W203 -> TONECON(4) -> CPU A/D (PRV)"},
                       {"name": "+10 (raw +9 V)", "to": "W203 -> TONECON(4)"},
                       {"name": "+15, -15, -5V, +5D2, +5D1", "to": "CB203 -> TONECON(1)"}],
        "supplies": ["+15", "-15", "+5V", "-5V", "+5D1", "+5D2", "+10"],
        "voltages": [
            V("stray reading near G202 / R218 (ground-lift network)", "0.1", [5434, 2659], uncertain=True,
              note="OCR and the crop both show '0.1' here; it may be the value of C224 (0.1 µF) rather than a voltage.")
        ],
        "detectNetwork": [
            {"rail": "+15", "resistor": "R210", "value": "27 kΩ"}, {"rail": "-15", "resistor": "R211", "value": "27 kΩ"},
            {"rail": "+5V", "resistor": "R212", "value": "10 kΩ"}, {"rail": "-5V", "resistor": "R213", "value": "10 kΩ"},
            {"rail": "+5D1", "resistor": "R214", "value": "10 kΩ"}, {"rail": "+5D2", "resistor": "R215", "value": "10 kΩ"},
            {"rail": "AC15.7V YE leg 1", "resistor": "R204", "value": "22 kΩ"},
            {"rail": "AC15.7V YE leg 2", "resistor": "R205", "value": "22 kΩ"}
        ],
        "failureModes": [
            fm("'PS PRT' in self-diagnosis; power turns off about 2 seconds after switch-on",
               ["IC201", "IC202", "IC203", "IC204", "IC205", "IC206", "R206", "R207", "R208", "R209", "R223", "R224",
                "D201", "D202", "C206", "C208", "C210-C214"],
               "Any one rail missing or far off unbalances the PRV2 node; so does heavy ripple from dried reservoir "
               "capacitors or a missing half-winding.",
               "You have about 2 s per power-on. Clip the meter to one rail at CB203 / W202 / W204, power on, note the "
               "reading before shutdown, and repeat for each: +15 (14.7), -15 (-14.5), +5V (4.8), -5V (-4.8), +5D1 (5.2), "
               "+5D2 (5.0). The odd one out is the fault. The DIAG PRV value (menu 9) is normally 3-20.", "high"),
            fm("PS PRT although all six rails measure correctly", ["R210-R215", "R204", "R205", "W203", "TONECON(4) divider", "VP supply"],
               "An open sense resistor or connector, or a fault in the display supply (VP) or the VI windings that are "
               "sensed on other boards.",
               "Check each sense resistor value in circuit and continuity of PRV2 through W203.", "low")
        ],
        "kind": "derived", "basis": "Resistor network traced at 2x zoom; DIAG description on pdfPage 11 (manual page 9) and "
                                    "PRV definition on pdfPage 21. The nominal node voltage is calculated (unloaded).",
        "confidence": "medium",
        "src": src([4860, 2360, 1140, 380])
    })
    return R
