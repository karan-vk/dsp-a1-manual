# T07 builder, part 3: sheet 41 nodes: output stage, power amplifiers, power supply, video.

def XV(ref, typ):
    """VIDEO-board IC cross-reference: IC1-11 are on pdfPage 76 (manual p.88), IC12 onwards on pdfPage 77 (p.89)."""
    n = int(''.join(ch for ch in ref if ch.isdigit()))
    return X(ref, typ, 76 if n <= 11 else 77, "88" if n <= 11 else "89")

CPUPIN = lambda pin, name, func: {"ref": "MAIN CPU IC1 pin %d %s" % (pin, name), "type": func, "src": {"pdfPage": 25 if pin <= 29 else 26, "manualPage": "23" if pin <= 29 else "24"},
                                  "kind": "derived", "basis": "IC1 HD64F3337YF16 pin table (function column quoted)", "confidence": "high"}
OROW = {"L": 0, "R": 1, "C": 2, "SW L": 3, "SW M": 4, "SW R": 5, "FL": 6, "FR": 7, "RL": 8, "RR": 9}

# ---------------------------------------------------------------- front mix and main level
for ch, c in [("L", (1616, 558)), ("R", (1465, 765))]:
    N("sum-frontmix-" + ch.lower(), "(summing point, no text)", "other", "analog-audio", 41, pt(*c), "output", 0, OROW[ch],
      "A mixing point on the main %s line. When FRONT MIX is switched on, the front effect %s signal is added to the main %s signal here, so that a system without separate front effect speakers still gets that sound from the main speakers." % ("left" if ch == "L" else "right", "left" if ch == "L" else "right", "left" if ch == "L" else "right"),
      "Summing point on main %s: inputs = the %s line from the previous sheet and, through the FRONT MIX switch (IC5), front effect %s buffered by IC27. Output to IC22." % (ch, ch, "FL" if ch == "L" else "FR"),
      ic="", refs=[], symbol="circle with + (summing point)", channels=[ch], lane="main")
for nid, bb, ip, op, ch in [("buf-ic22-l", [1713, 537, 73, 46], 2, 1, "L"), ("buf-ic22-r", [1713, 745, 73, 46], 6, 7, "R")]:
    N(nid, "IC22", "buffer", "analog-audio", 41, bb, "output", 1, OROW[ch],
      "The amplifier stage that does the adding at the front-mix point for the main %s channel and passes the result on." % ("left" if ch == "L" else "right"),
      "Half of IC22 (FUNCTION board; parts list: µPC4570G2), input pin %d (an inverting input; it is the summing amplifier for the point before it), output pin %d, feeding MAIN LEVEL." % (ip, op),
      ic="IC22", refs=["IC22"], symbol="amplifier triangle", channels=[ch], pins={"in": [{"pin": ip}], "out": [{"pin": op}]},
      lane="main", **B_FUNC, crossRef=[XF("IC22", "uPC4570G2")],
      explain={"kind": "derived", "basis": "pin numbers 2 and 6 are the inverting inputs of a standard 8-pin dual op-amp; summing-amplifier role inferred", "confidence": "medium"},
      note="This IC22 is on the FUNCTION board; the DSP board has a logic IC with the same number.")
N("main-level", "MAIN LEVEL 0/-10dB Q348, 365", "volume", "analog-audio", 41, [1868, 518, 130, 301], "output", 2, 0,
  "A two-position level switch for the main left and right channels: normal, or 10 dB quieter. It is set in the SET MENU ('1F MAIN LEVEL' NORMAL / −10dB) and is meant for very efficient main speakers that would otherwise play louder than the rest.",
  "Main level 0 / −10 dB attenuator switched by transistors Q348 and Q365, in both main lines between IC22 and the output muting (Q301/Q302). Controlled by MAIN CPU pin 67 MLV 'Main level : 0dB/-10dB(H/L)'. SET MENU item 1F MAIN LEVEL (pdfPage 7).",
  ic="Q348,365", refs=["Q348", "Q365"], channels=["L", "R"], lane="main", rowSpan=2, **B_MAIN,
  crossRef=[CPUPIN(67, "MLV", "Main level : 0dB/-10dB(H/L)")],
  explain={"kind": "derived", "basis": "block label + MAIN CPU pin table pdfPage 26 + SET MENU table pdfPage 7", "confidence": "high"})
N("sw-front-mix", "FRONT MIX IC5", "selector", "analog-audio", 41, [1350, 870, 330, 80], "output", 0, 6,
  "The FRONT MIX switch: two contacts that move together. Closed, they pour the front effect left and right signals into the main left and right channels (for a '5-channel' system with no front effect speakers). Open, the front effect sound goes only to its own speakers (the full '7-channel' system).",
  "Two ganged on/off contacts (drawn as mechanical switch symbols joined by a dashed line), a section of IC5 (FUNCTION board; parts list: LC78213). Left contact: IC27 pin 7 (FR) → summing point on main R. Right contact: IC27 pin 1 (FL) → summing point on main L. SET MENU item 1E FRONT MIX: OFF-7ch / ON-5ch (pdfPage 7).",
  ic="IC5", refs=["IC5"], symbol="two switch contacts joined by a dashed line", channels=["FL", "FR"], lane="front", **B_FUNC,
  crossRef=[XF("IC5", "LC78213")], switchPositions=["OFF (7ch): open", "ON (5ch): closed"],
  explain={"kind": "derived", "basis": "block label + SET MENU table pdfPage 7 (1E FRONT MIX OFF-7ch / ON-5ch)", "confidence": "high"})
for nid, bb, ip, op, ch in [("buf-ic27-fl", [1588, 1027, 49, 72], 2, 1, "FL"), ("buf-ic27-fr", [1438, 1027, 49, 72], 6, 7, "FR")]:
    N(nid, "IC27", "buffer", "analog-audio", 41, bb, "output", 1, OROW[ch],
      "A buffer amplifier that takes a copy of the %s signal and offers it to the FRONT MIX switch." % CHNAME[ch],
      "Half of IC27 (FUNCTION board; parts list: µPC4570G2), input pin %d, output pin %d, drawn pointing upward. Input is tapped from the %s line after FRONT LEVEL IC8; output goes to the FRONT MIX contact." % (ip, op, ch),
      ic="IC27", refs=["IC27"], symbol="amplifier triangle (pointing up)", channels=[ch], pins={"in": [{"pin": ip}], "out": [{"pin": op}]},
      lane="front", **B_FUNC, crossRef=[XF("IC27", "uPC4570G2")],
      note="This IC27 is on the FUNCTION board; the DSP board has a different IC27 (NJM2904M).")

# ---------------------------------------------------------------- -20 dB muting and level trims
N("mute-20db", "AUDIO MUTING −20dB", "other", "analog-audio", 41, [941, 908, 113, 1246], "output", 0, 2,
  "The audio-muting stage for the eight channels that enter here (center, three subwoofer lines, front effect and rear). When muting is on, it turns them down by 20 dB, to one tenth, instead of cutting them off completely. The main left and right channels have the same kind of stage on the previous sheet (Q107, Q108).",
  "Block labelled 'AUDIO MUTING −20dB' (text printed vertically) crossing the C, SW L, SW M, SW R, FL, FR, RL and RR lines at the left of the sheet, ahead of the level trims. No part numbers are printed in it. Specifications (pdfPage 5): AUDIO MUTING −20dB.",
  ic="", refs=[], channels=["C", "SW L", "SW M", "SW R", "FL", "FR", "RL", "RR"], lane="center", rowSpan=8,
  crossRef=[{"ref": "Specifications", "type": "AUDIO MUTING −20dB", "src": {"pdfPage": 5, "manualPage": "3"}, "kind": "derived", "basis": "specification table row", "confidence": "high"}],
  note="No reference designators are printed inside this block.")
for nid, lab, ref, bb, chs, lane, rng, menu in [
        ("center-level", "CENTER LEVEL +10~−40dB IC6", "IC6", [1139, 908, 157, 143], ["C"], "center", "+10 to −40 dB", "the center speaker"),
        ("subwoofer-level", "SUBWOOFER LEVEL 0~−20dB IC6,7", "IC6,7", [1139, 1137, 155, 295], ["SW L", "SW M", "SW R"], "sub", "0 to −20 dB", "the subwoofer outputs"),
        ("front-level", "FRONT LEVEL +10~−40dB IC8", "IC8", [1135, 1479, 155, 286], ["FL", "FR"], "front", "+10 to −40 dB", "the front effect speakers"),
        ("rear-level", "REAR LEVEL +10~−40dB IC9", "IC9", [1133, 1887, 155, 271], ["RL", "RR"], "rear", "+10 to −40 dB", "the rear speakers")]:
    refs = ["IC6", "IC7"] if ref == "IC6,7" else [ref]
    N(nid, lab, "volume", "analog-audio", 41, bb, "output", 1, OROW[chs[0]],
      "An electronic level control for %s. Unlike the master volume it has no knob: it is a chip whose setting the microcomputer changes in small steps (range %s) when you adjust the speaker balance with the remote control or the test tone. Because the setting is sent to the chip as data, a fault here can look like 'one group of speakers stuck quiet or silent'." % (menu, rng),
      "Electronic volume %s (FUNCTION board; parts list: LC7535), range %s as printed. Set by the MAIN CPU over its serial bus (pin 74 SCK, pin 75 SDT, chip-enable %s). DIAG note (pdfPage 13): a failure of the electronic volume is not detectable by DIAG; check the signal before and after it and the control signal from the CPU." % (ref, rng, "pin 72 CEL2, printed 'CEL2' at IC8/IC9 pin 14 on the FUNCTION schematic, pdfPage 57" if ref in ("IC8", "IC9") else "pin 71 CEL1 'CE: LC7824/LC75710NE/LC7535', printed 'CEL1' at IC6/IC7 pin 14 on the FUNCTION schematic, pdfPage 57"),
      ic=ref, refs=refs, typeNumber="LC7535", channels=chs, lane=lane, rowSpan=len(chs), **B_FUNC,
      crossRef=[XF(r, "LC7535") for r in refs] + [CPUPIN(72, "CEL2", "CE: LC75710NE/LC78213....") if ref in ("IC8", "IC9") else CPUPIN(71, "CEL1", "CE: LC7824/LC75710NE/LC7535")],
      rangeAsPrinted=lab.split(" LEVEL ")[1].rsplit(" ", 1)[0],
      explain={"kind": "derived", "basis": "block label + parts list type LC7535 + MAIN CPU pin table pdfPage 26 + DIAG troubleshooting table pdfPage 13", "confidence": "high"},
      note="These IC6-IC9 are on the FUNCTION board; the DSP and VIDEO boards have different parts with the same numbers.")

# ---------------------------------------------------------------- output muting, power amplifiers, relays
N("muting", "MUTING (Q301 Q302 Q307 Q368 Q309 Q308 Q303 Q304 Q305 Q306)", "other", "analog-audio", 41, [2046, 479, 98, 1834], "output", 4, 0,
  "The full-muting stage: ten transistor switches, one on each line-level output, that short the signal to ground to silence the amplifier completely. The microcomputer uses it at switch-on and switch-off, while inputs or programs are changing, and whenever a decoder reports an error, so that you never hear clicks, thumps or digital noise. If one channel is permanently silent at its pre-out socket although signal reaches this block, suspect its muting transistor or the mute control line.",
  "Tall block labelled MUTING holding one transistor per line: Q301 (L), Q302 (R), Q307 (C), Q368 (SW SPLIT L), Q309 (SW MONO), Q308 (SW SPLIT R), Q303 (FL), Q304 (FR), Q305 (RL), Q306 (RR). A dashed control arrow enters the top of the block (its source is not drawn). MAIN CPU pin 66 FMT 'Full mute'. It sits after all level controls and immediately before the pre-out jacks and the power amplifiers.",
  ic="Q301~309,368", refs=["Q301", "Q302", "Q307", "Q368", "Q309", "Q308", "Q303", "Q304", "Q305", "Q306"],
  channels=["L", "R", "C", "SW L", "SW M", "SW R", "FL", "FR", "RL", "RR"], lane="main", rowSpan=10, **B_MAIN,
  perChannel={"L": "Q301", "R": "Q302", "C": "Q307", "SW L": "Q368", "SW M": "Q309", "SW R": "Q308", "FL": "Q303", "FR": "Q304", "RL": "Q305", "RR": "Q306"},
  labelAsPrinted="MUTING / Q301 / Q302 / Q307 / Q368 / Q309 / Q308 / Q303 / Q304 / Q305 / Q306",
  crossRef=[CPUPIN(66, "FMT", "Full mute")],
  explain={"kind": "derived", "basis": "block label and transistor list as printed; the shunt-to-ground action is general practice; the control source (FMT) is from the MAIN CPU pin table pdfPage 26, not drawn on the block diagram", "confidence": "medium"},
  note="Q301-Q306 here are muting transistors on the MAIN board. The front-effect power amplifiers list transistors with the same numbers (Q301, Q302, Q303, Q304, Q305, Q306 …); those are different parts on another board.")
PA = [("pa-main-l", "Q312,314,316,318,320, 322,324,326,328,330, 379A/C,380A/C", [2474, 483, 242, 159], "L", "main", "main left", "MAIN"),
      ("pa-main-r", "Q311,313,315,317,319, 321,323,325,327,329, 377A/C,378A/C", [2473, 691, 242, 160], "R", "main", "main right", "MAIN"),
      ("pa-center", "Q341~347,349,350, 381A/C,382A/C,390", [2471, 906, 242, 160], "C", "center", "center", "MAIN"),
      ("pa-front-l", "Q301,302,305,306,309, 310A/C,312", [2466, 1544, 243, 159], "FL", "front", "front effect left", "FRONT"),
      ("pa-front-r", "Q303,304,307,308,313, 314A/C,316", [2464, 1749, 243, 157], "FR", "front", "front effect right", "FRONT"),
      ("pa-rear-l", "331~334,352~354,360, 366,364A/C,369A/C, 391", [2463, 1953, 243, 159], "RL", "rear", "rear left", "MAIN"),
      ("pa-rear-r", "Q335,337,338,351, 357~359,370,372,373, 371A/C,374A/C", [2462, 2157, 243, 160], "RR", "rear", "rear right", "MAIN")]
for nid, parts, bb, ch, lane, name, brd in PA:
    extra = {}
    if nid == "pa-rear-l":
        extra["note"] = "The transistor list for this amplifier is printed without a leading 'Q' ('331~334,352~354,360, 366,364A/C,369A/C, 391')."
    if brd == "FRONT":
        extra.update(BRD("power-amplifier board for the front effect channels (transistors listed under P.C.B. VIDEO in the parts list)", "Q301-Q316 of the front-effect amplifiers appear in the electrical parts list section headed P.C.B. VIDEO (pdfPage 76-77), which also holds the power-supply parts; they are not the Q301-Q309 muting transistors of P.C.B. MAIN", "low"))
        extra["note"] = "These transistor numbers (Q301-Q316) repeat numbers used on the MAIN board for the muting transistors. Check the board name before ordering or measuring."
    else:
        extra.update(B_MAIN)
    N(nid, "POWER AMP " + parts, "power-amp", "analog-audio", 41, bb, "output", 6, OROW[ch],
      "The power amplifier for the %s speaker. Everything before this point is a small 'line-level' signal; this stage makes it powerful enough to move a loudspeaker. It is built from individual transistors (no amplifier chip), runs from the high-voltage supply rails and gets hot, and it is the part most likely to be damaged by a shorted speaker cable. A failed power amplifier usually puts DC on its output; the protection circuit then keeps the speaker relay open and switches the set off." % name,
      "Discrete power amplifier for %s. Block text as printed: 'POWER AMP' over the transistor list '%s' (A/C suffixes denote the paired output devices). Input from the %s; output through the SPEAKER RELAY to the %s speaker terminals. Supply: %s Idling-current adjustment is on pdfPage 10." % (ch, parts, "MAIN IN jack" if ch in ("L", "R", "C") else "MUTING block (the pre-out jack is a branch of the same line)", name, "±B2 only (+27.2 V / −27.3 V printed at the output collectors, VIDEO (5), pdfPage 60), via W311 → CB301." if brd == "FRONT" else "±B1 only (+47.7 V / −47.6 V printed at the output collectors, MAIN schematic pdfPage 61). The block diagram prints only 'POWER AMP ±B1, ±B2'; the split comes from the schematics."),
      ic=parts, refs=[parts], channels=[ch], lane=lane, partsAsPrinted=parts, **extra)
N("speaker-relay", "SPEAKER RELAY (RY301 RY301 RY302 RY303 RY303 RY304 RY304)", "relay", "analog-audio", 41, [2767, 479, 96, 1838], "output", 7, 0,
  "The speaker relays: electrically operated switches between the power amplifiers and the speaker terminals. They stay open for a few seconds after switch-on (so you hear no thump), and the microcomputer opens them instantly if the protection circuit detects a fault, to save your speakers. You can hear them click. 'No sound from any speaker but headphones work' very often means the relays have not closed, because of a protection condition, a relay drive fault, or worn relay contacts.",
  "Tall block labelled SPEAKER RELAY: RY301 (main L and R), RY302 (center), RY303 (front L and R), RY304 (rear L and R), four relays, seven contact sets. A dashed control arrow enters the top of the block (source not drawn). MAIN CPU pin 68 SRY 'Speaker relay'.",
  ic="RY301~304", refs=["RY301", "RY302", "RY303", "RY304"], channels=["L", "R", "C", "FL", "FR", "RL", "RR"], lane="main", rowSpan=10, **B_MAIN,
  perChannel={"L": "RY301", "R": "RY301", "C": "RY302", "FL": "RY303", "FR": "RY303", "RL": "RY304", "RR": "RY304"},
  labelAsPrinted="SPEAKER RELAY / RY301 / RY301 / RY302 / RY303 / RY303 / RY304 / RY304",
  crossRef=[CPUPIN(68, "SRY", "Speaker relay")],
  explain={"kind": "derived", "basis": "block label and relay list as printed; behaviour from general practice and the MAIN CPU pin table pdfPage 26", "confidence": "medium"})
N("center-speaker-sw", "CENTER SPEAKER SW SW303", "selector", "analog-audio", 41, [2928, 943, 78, 173], "output", 8, OROW["C"],
  "A switch that chooses which pair of center speaker terminals (A or B) is connected. The amplifier has two sets of center terminals so that, for example, one center speaker above and one below the screen can be wired up.",
  "Center speaker selector switch SW303 between relay RY302 and the CENTER A / CENTER B speaker terminals. Which combinations (A, B, A+B) it offers is not shown on the block diagram.",
  ic="SW303", refs=["SW303"], channels=["C"], lane="center", **B_MAIN,
  explain={"kind": "derived", "basis": "block label + topology; switch positions are not printed here", "confidence": "medium"})

# ---------------------------------------------------------------- power supply
N("ac-outlet-unswitched", "(two-slot box symbol, no text)", "supply", "power", 41, [4186, 1590, 57, 79], "power", 1, 1,
  "The rear-panel AC outlet that is not switched: a mains socket for another piece of equipment, wired straight to the incoming mains on the plug side of the power relay. It is live whenever the amplifier is plugged in, even in standby. Only some market models have rear AC outlets.",
  "Unswitched rear AC outlet, drawn as a box with two slots between the mains conductors on the plug side of the RY101 contact. The VIDEO schematic (pdfPage 60) shows the receptacle block TE101 on VIDEO (7), 'J,U,C,R,T MODEL': one outlet on AC2 (unswitched, plug side of RY101) and two on AC4 (switched), with AC1 the common return. The mains interference capacitor is a different part, C104 0.01 µF/275 V, drawn across the RY101 contacts on VIDEO (6); the block diagram does not show it.",
  ic="TE101", refs=["TE101"], symbol="two-slot box (AC receptacle)", lane="power", markets=["J", "U", "C", "R", "T"],
  serviceSrc={"pdfPage": 60, "manualPage": "72", "bbox": [5975, 4190, 855, 515]},
  explain={"kind": "derived", "basis": "block-diagram position (plug side of RY101) + TE101 drawing on the VIDEO schematic pdfPage 60 (AC2 = unswitched outlet); earlier extraction mis-read it as a line-filter capacitor (astra-B-019)", "confidence": "high"},
  safety="At mains voltage whenever the plug is in, even in standby. Anything plugged in here stays powered when the amplifier is off.")
N("power-relay-contact", "(switch contact, no text; operated by RY101)", "relay", "power", 41, [4100, 1500, 80, 60], "power", 2, 0,
  "The contact of the power relay: the real on/off switch for the big transformer. There is no heavy mains switch on the front panel; pressing POWER (or the remote) only asks the microcomputer to pull this relay in.",
  "Normally-open contact in the live mains line between the plug and the fuse / main transformer primary, linked by a dashed line to relay coil RY101.",
  ic="RY101 (contact)", refs=["RY101"], symbol="switch contact with dashed mechanical link", lane="power",
  safety="Mains voltage on both sides when on; the plug side is live even in standby.")
N("ac-outlet-switched", "(two-slot box symbol, no text)", "supply", "power", 41, [4025, 1590, 57, 79], "power", 3, 1,
  "The switched rear-panel AC outlets: mains sockets that are powered only when the amplifier is switched on (through the power relay). Only some market models have them.",
  "Switched rear AC outlets, drawn as a box with two slots between the mains conductors after the RY101 contact. The VIDEO schematic (pdfPage 60) shows two outlets of TE101 (VIDEO (7), 'J,U,C,R,T MODEL') on AC4, the switched side of RY101, with AC1 the common return.",
  ic="TE101", refs=["TE101"], symbol="two-slot box (AC receptacle)", lane="power", markets=["J", "U", "C", "R", "T"],
  serviceSrc={"pdfPage": 60, "manualPage": "72", "bbox": [5975, 4190, 855, 515]},
  explain={"kind": "derived", "basis": "block-diagram position (switched side of RY101) + TE101 drawing on the VIDEO schematic pdfPage 60 (AC4 = switched outlets); earlier extraction mis-read it as a line-filter capacitor (astra-B-019)", "confidence": "high"},
  safety="At mains voltage when the set is on. The relay switches only one conductor; treat both as live whenever plugged in.")
N("fuse", "(fuse symbol, no text)", "supply", "power", 41, [3925, 1520, 95, 45], "power", 4, 0,
  "The mains fuse for the main transformer. If it blows, the set still wakes up from standby (the small standby transformer is not behind this fuse) but nothing else gets power. A blown fuse is a symptom: find out why (often a shorted power amplifier or rectifier) before replacing it, and only use the exact type and rating specified.",
  "Primary fuse in series with the main transformer primary, after the power relay contact. Unlabelled on the block diagram; rating and designator depend on market model (see parts list / schematic).",
  ic="", refs=[], symbol="fuse", lane="power", safety="Replace only with the specified type and rating.")
N("main-transformer", "(main power transformer, no text)", "supply", "power", 41, [3690, 1390, 110, 630], "power", 5, 0,
  "The main power transformer: the big, heavy iron block in the amplifier. It turns mains voltage into the several lower voltages the circuits need: high-voltage windings for the power amplifiers, and lower-voltage windings for the small-signal and digital circuits and the display.",
  "Main transformer, drawn as a long core with the primary on the right and secondaries on the left: four winding symbols into the D101/D102 rectifier block (±B1, ±B2), four into the D201/D202 block (±5, +10, +5D, −5D, ±15) and one winding for 'FL' (display filament). No designator is printed.",
  ic="", refs=[], symbol="transformer", lane="power", rowSpan=4,
  safety="Primary at mains voltage; the power-amplifier secondaries feed the ±B rails with large reservoir capacitors that stay charged after unplugging. ±B1 (+47.7 V / −47.6 V printed, MAIN schematic pdfPage 61) feeds the main, centre and rear amplifiers; ±B2 (+27.2 V / −27.3 V printed, VIDEO schematic pdfPage 60) feeds only the front effect amplifiers. Printed values are the manual's measurement condition, not maxima.")
N("standby-transformer", "T101", "supply", "power", 41, [3690, 1090, 120, 120], "power", 5, -2,
  "A small standby transformer that is connected to the mains all the time, even when the amplifier is 'off'. It keeps the microcomputer and remote sensor alive so that the set can be switched on from the remote control.",
  "Sub (standby) transformer T101. Its primary is wired directly across the mains on the plug side of the power relay contact; its secondary feeds rectifier D101, which supplies the relay coil RY101 circuit.",
  ic="T101", refs=["T101"], symbol="transformer", lane="power",
  safety="Live whenever the plug is in. Standby does not make the chassis safe.")
N("standby-rectifier", "D101", "supply", "power", 41, [3518, 1111, 132, 129], "power", 6, -2,
  "The rectifier for the standby supply: it turns the small transformer's AC into DC for the power relay and the always-on circuits.",
  "Rectifier D101 (block with a diode symbol) fed from T101; its output goes to the RY101 relay coil, which is switched to ground by Q101/Q102.",
  ic="D101", refs=["D101"], symbol="block with diode symbol", lane="power",
  note="Two different blocks on this drawing are labelled D101: this standby rectifier and the main rectifier 'D101 / D102'. They are different parts on different boards.")
N("power-relay", "RY101", "relay", "power", 41, [3432, 1129, 56, 88], "power", 7, -2,
  "The coil of the power relay. When current flows through it, its contact closes and connects the main transformer to the mains; the amplifier is then really 'on'.",
  "Relay coil RY101 (box with a cross), supplied from standby rectifier D101 and switched by Q101/Q102. A dashed line links it to its contact in the mains line.",
  ic="RY101", refs=["RY101"], symbol="relay coil (box with X)", lane="power")
N("relay-driver", "Q101 Q102", "other", "control", 41, [3320, 1105, 100, 170], "power", 8, -2,
  "The transistor switch that lets the microcomputer operate the power relay. A microcomputer pin is far too weak to drive a relay coil directly, so it turns on this transistor, which carries the coil current.",
  "Relay driver transistor(s) Q101, Q102 (one transistor symbol, emitter to ground, collector to RY101). The base is driven by the signal labelled 'IC1 PRY': MAIN CPU pin 69 PRY 'Power relay'.",
  ic="Q101,102", refs=["Q101", "Q102"], symbol="transistor", lane="power",
  crossRef=[CPUPIN(69, "PRY", "Power relay")], inputLabelAsPrinted="IC1 PRY",
  note="'Q101,102' is printed twice on this sheet: here (relay driver) and in the FAN CONTROL block. They are on different boards.")
N("rect-b", "D101 / D102", "supply", "power", 41, [3517, 1385, 130, 183], "power", 6, 0,
  "The main rectifier for the power amplifiers. It turns the transformer's high-voltage AC into the positive and negative DC supplies ('rails') that the seven power amplifiers run from. These rails are the most dangerous voltages inside the set after the mains itself, and their big reservoir capacitors can hold a charge after the plug is pulled.",
  "Rectifier block D101 / D102 (diode symbol) fed by four secondary winding symbols of the main transformer. Outputs ±B1 and ±B2, bracketed 'POWER AMP'. Lines also join it to the Q103 block above (−VP) and the FAN CONTROL block below. DIAG text (pdfPage 11) mentions the diode bridge D101 on the main P.C.B. (3) heat sink for J, U, C models.",
  ic="D101,D102", refs=["D101", "D102"], symbol="block with diode symbol", lane="power", rowSpan=2,
  safety="±B rails carry a dangerous amount of stored energy with large reservoir capacitors: ±B1 about +47.7 V / −47.6 V (MAIN schematic, pdfPage 61), ±B2 about +27.2 V / −27.3 V (VIDEO schematic, pdfPage 60). These are schematic operating points, not maxima. Discharge and measure before touching.",
  explain={"kind": "derived", "basis": "block diagram labels; the rail split (±B1 → MAIN-board main L/R, centre, rear L/R; ±B2 → VIDEO (5) front effect L/R only) comes from the MAIN (pdfPage 61) and VIDEO (pdfPage 60) schematics", "confidence": "high"})
N("reg-vp", "Q103", "supply", "power", 41, [3518, 1294, 130, 51], "power", 7, -1,
  "A small regulator stage that makes '−VP', the negative voltage the fluorescent display needs to light up. If −VP is missing the display stays dark although the amplifier may otherwise work.",
  "Block Q103 with an arrow to '-VP'; joined by a vertical line to the D101/D102 rectifier block below it. 'VP' is one of the supplies monitored by the PS PRT protection (pdfPage 11).",
  ic="Q103", refs=["Q103"], lane="power",
  explain={"kind": "derived", "basis": "block diagram + DIAG PS PRT description on pdfPage 11 (lists 'VP' among the stabilising power sources); that −VP is the FL display supply is general practice for fluorescent tubes", "confidence": "medium"})
N("fan-control", "FAN CONTROL Q101,102", "other", "control", 41, [3517, 1609, 130, 102], "power", 7, 1,
  "The fan control circuit. A cooling fan runs when the amplifier is working hard; these transistors set its speed following an order from the microcomputer.",
  "Fan drive transistors Q101, Q102, supplied from the D101/D102 rectifier block above and driving the FAN motor. MAIN CPU pin 37 FAN 'DAC output for Fan drive'; pin 34 THM 'Radiator temperature detect' supplies the temperature information.",
  ic="Q101,102", refs=["Q101", "Q102"], lane="power", crossRef=[CPUPIN(37, "FAN", "DAC output for Fan drive"), CPUPIN(34, "THM", "Radiator temperature detect")],
  note="'Q101,102' is printed twice on this sheet (also at the power-relay driver); different boards.")
N("fan", "FAN (M)", "output", "power", 41, pt(3341, 1659, 32), "power", 8, 1,
  "The cooling fan motor.",
  "Fan motor (circle marked M, labelled FAN) driven by FAN CONTROL Q101,102.",
  ic="M", refs=[], symbol="circle marked M", lane="power", labelAsPrinted="FAN / M")
N("rect-low", "D201 IC201,202 / D202 IC203~206", "supply", "power", 41, [3515, 1752, 130, 184], "power", 6, 2,
  "The low-voltage power supply. Rectifiers D201 and D202 make DC, and six regulator chips hold it at steady voltages for the small-signal and digital circuits: ±15 V for the analog audio stages, +5 V and −5 V, and two separate digital +5 V supplies (+5D1 and +5D2). The '+10' line is not regulated: it is the raw rectified feed for the 5 V regulators and reads about 9 V. The block diagram's '−5D' is the −5V regulator; there is no separate −5D supply. A missing or wrong rail here can stop the whole digital section or make all audio distorted, so checking these voltages is one of the first steps in any repair.",
  "Rectifiers D201, D202 with regulators IC201, IC202 and IC203~206, fed by four secondary winding symbols. Outputs as printed: ±5, +10, +5D, -5D, ±15. Parts list (P.C.B. VIDEO section, pdfPage 77): IC201 NJM78M15FA (+15 V), IC202 NJM79M15FA (−15 V), IC203/205/206 PQ05RF1 (5 V 1 A), IC204 NJM79M05FA (−5 V). Service schematic (pdfPage 60): '+10' = unregulated D202 positive output (9.0 V printed); IC203 → +5V (4.8), IC204 → −5V (−4.8), IC205 → +5D2 (5.0), IC206 → +5D1 (5.2), IC201/202 → ±15 (14.7/−14.5). No output is named −5D there. PS PRT protection monitors ±15, ±5V, +5D1, +5D2, VP (pdfPage 11).",
  ic="D201,D202,IC201~206", refs=["D201", "D202", "IC201", "IC202", "IC203", "IC204", "IC205", "IC206"], symbol="block with diode symbol", lane="power", rowSpan=2,
  crossRef=[X("IC201", "NJM78M15FA", 77, "89"), X("IC202", "NJM79M15FA", 77, "89"), X("IC203", "PQ05RF1 5V1A", 77, "89"), X("IC204", "NJM79M05FA", 77, "89"),
            X("IC205", "PQ05RF1 5V1A", 77, "89"), X("IC206", "PQ05RF1 5V1A", 77, "89")],
  explain={"kind": "derived", "basis": "block labels + parts list type numbers (78xx/79xx/PQ05 regulator families) + DIAG PS PRT text pdfPage 11", "confidence": "medium"})

# ---------------------------------------------------------------- S-video
N("sv-input-selector", "INPUT SELECTOR IC4,5", "video-switch", "video", 41, [1587, 2523, 128, 110], "video-s", 1, 0,
  "The S-video input selector. S-video is a better-quality video connection that carries brightness and colour on separate wires. This switch passes on the S-video picture from the source you have selected.",
  "S-video source selector IC4, IC5 (VIDEO board; parts list: µPD4051BC 8-channel analog multiplexers; two ICs, taken to be one each for Y and C). Inputs: AUX, LD, TV, VCR1 IN, VCR2 IN, VCR3 IN. Output pin 3 to buffer IC1 and, by a line across the top of the video section, to pin 2 of the IC9 switch in the composite section. A dashed control arrow enters from above.",
  ic="IC4,5", refs=["IC4", "IC5"], pins={"out": [{"pin": 3}]}, lane="video-s", **B_VIDEO, crossRef=[XV("IC4", "uPD4051BC"), XV("IC5", "uPD4051BC")],
  note="These IC4/IC5 are on the VIDEO board; the FUNCTION board's IC4/IC5 are audio switches and the DSP board's are an SRAM and the YSS249.")
N("sv-vcr1-rec-selector", "VCR1 REC OUT SELECTOR IC6,7", "video-switch", "video", 41, [1585, 2708, 128, 135], "video-s", 1, 1,
  "Chooses which S-video picture is sent to VCR1 for recording. VCR1 has its own selector, so it can record one source while you watch another. VCR1's own input is deliberately not connected to it.",
  "S-video VCR1 record-out selector IC6, IC7 (µPD4051BC). Inputs as drawn: AUX, LD, TV, VCR2 IN, VCR3 IN (not VCR1 IN). Output pin 3 → buffer IC3 → VCR1 OUT. Dashed control arrow from above.",
  ic="IC6,7", refs=["IC6", "IC7"], pins={"out": [{"pin": 3}]}, lane="video-s", **B_VIDEO, crossRef=[XV("IC6", "uPD4051BC"), XV("IC7", "uPD4051BC")])
N("sv-buf-ic3", "IC3", "video-amp", "video", 41, [1105, 2833, 127, 54], "video-s", 3, 1,
  "A video output amplifier that drives the cable to VCR1's S-video input.",
  "S-video output buffer IC3 (parts list: MC14576CP dual video amplifier): inputs pins 3 and 5, outputs pins 1 and 7 (the bracketed pin pairs = Y and C), driving the VCR1 OUT jack.",
  ic="IC3", refs=["IC3"], symbol="amplifier triangle (pointing left)", pins={"in": [{"pin": 3}, {"pin": 5}], "out": [{"pin": 1}, {"pin": 7}]},
  lane="video-s", **B_VIDEO, crossRef=[XV("IC3", "MC14576CP")])
N("sv-buf-ic1", "IC1", "video-amp", "video", 41, [1825, 2563, 128, 54], "video-s", 2, 0,
  "A video buffer amplifier after the S-video input selector. It feeds the selected picture to the VCR2 and VCR3 outputs, the monitor output path and the signal detector.",
  "S-video buffer IC1 on the VIDEO board (parts list: MC14576CP): inputs pins 3 and 5, outputs pins 1 and 7.",
  ic="IC1", refs=["IC1"], symbol="amplifier triangle", pins={"in": [{"pin": 3}, {"pin": 5}], "out": [{"pin": 1}, {"pin": 7}]},
  lane="video-s", **B_VIDEO, crossRef=[XV("IC1", "MC14576CP")],
  note="A third 'IC1': this video buffer on the VIDEO board, besides the MAIN CPU (FUNCTION board) and the SUB CPU (DSP board).")
N("sv-signal-detector", "SIGNAL DETECTOR IC13", "other", "video", 41, [2132, 2538, 170, 107], "video-s", 3, 0,
  "A circuit that checks whether an S-video signal is actually present on the selected source. Its answer steers the on-screen-display circuits: if there is S-video they follow it, otherwise they follow the ordinary composite video.",
  "S-video signal detector IC13 (parts list: TC74HCU04AP). Input from IC1. Its output is drawn dashed (a control signal) and goes to three places in the composite section: the IC9 switch (pins 1, 2 → 15) ahead of the sync detector, the SYNC SIGNAL DETECTOR, and the IC9 switch (pins 12, 13 → 14) in the monitor output.",
  ic="IC13", refs=["IC13"], lane="video-s", **B_VIDEO, crossRef=[XV("IC13", "TC74HCU04AP")],
  explain={"kind": "derived", "basis": "block name + dashed-line destinations traced on the drawing; the exact logic is not printed", "confidence": "medium"})
N("sv-inhibit-vcr2", "INHIBIT IC10,11", "video-switch", "video", 41, pt(1743, 3000), "video-s", 4, 2,
  "A safety switch for the VCR2 S-video output: it cuts the output off when VCR2 itself is the selected source, so that the recorder is never fed its own picture.",
  "On/off switch, sections of IC10/IC11 (parts list: µPD4053BC), pin 1 in → pin 15 out, between IC1 and output buffer Q7,9. Dashed control arrow from above.",
  ic="IC10,11", refs=["IC10", "IC11"], symbol="circled X (switch)", pins={"in": [{"pin": 1}], "out": [{"pin": 15}]},
  lane="video-s", **B_VIDEO, crossRef=[XV("IC10", "uPD4053BC"), XV("IC11", "uPD4053BC")])
N("sv-inhibit-vcr3", "INHIBIT IC10,11", "video-switch", "video", 41, pt(1817, 3138), "video-s", 4, 3,
  "The same kind of safety switch for the VCR3 S-video output: off when VCR3 is the selected source.",
  "On/off switch, sections of IC10/IC11 (µPD4053BC), pin 3 in → pin 4 out, feeding pin 13 of the REC/MON switch. Dashed control arrow from above.",
  ic="IC10,11", refs=["IC10", "IC11"], symbol="circled X (switch)", pins={"in": [{"pin": 3}], "out": [{"pin": 4}]},
  lane="video-s", **B_VIDEO, crossRef=[XV("IC10", "uPD4053BC"), XV("IC11", "uPD4053BC")])
N("sv-rec-mon", "REC/MON IC10,11", "video-switch", "video", 41, pt(1669, 3138), "video-s", 5, 3,
  "A switch that decides what the VCR3 output socket carries: the normal record signal (REC), or a copy of the monitor output including the on-screen display (MON). It is set in the SET MENU ('10 VCR3 VIDEO OUT' REC OUT / MONITOR), so the VCR3 output can be used as a second monitor output.",
  "Changeover, sections of IC10/IC11 (µPD4053BC): pin 13 = record signal from the INHIBIT switch, pin 12 = tap from the S-video MON output line, pin 14 = output to buffer Q5,8 → VCR3 OUT. Dashed control arrow from above. SET MENU item 10 VCR3 VIDEO OUT (pdfPage 7).",
  ic="IC10,11", refs=["IC10", "IC11"], symbol="circled X (switch)", pins={"in": [{"pin": 13, "from": "REC"}, {"pin": 12, "from": "MON"}], "out": [{"pin": 14}]},
  lane="video-s", **B_VIDEO, crossRef=[XV("IC10", "uPD4053BC"), XV("IC11", "uPD4053BC")], switchPositions=["REC", "MON"],
  explain={"kind": "derived", "basis": "switch label REC/MON + SET MENU table pdfPage 7 (10 VCR3 VIDEO OUT: REC OUT / MONITOR)", "confidence": "high"})
for nid, lab, bb, jack, row in [("sv-buf-q7-9", "Q7,9", [1127, 2971, 72, 52], "VCR2 OUT", 2), ("sv-buf-q5-8", "Q5,8", [1127, 3109, 72, 51], "VCR3 OUT", 3), ("sv-buf-q3-6", "Q3,6", [1127, 3178, 72, 51], "MON", 4)]:
    N(nid, lab, "video-amp", "video", 41, bb, "video-s", 6, row,
      "A two-transistor output stage that drives the cable from the %s S-video socket (one transistor for brightness, one for colour)." % jack,
      "S-video output buffer %s (two transistors, taken to be one each for Y and C) driving the %s jack." % (lab, jack),
      ic=lab, refs=["Q" + r for r in lab.replace("Q", "").split(",")], symbol="amplifier triangle (pointing left)", lane="video-s", **B_VIDEO)
N("sv-osd-sw", "IC9 / C SIGNAL", "video-switch", "video", 41, pt(2063, 3208), "video-s", 5, 4,
  "The switch that puts the on-screen display (menus, volume bar, program names) into the S-video monitor output. It chooses between the plain picture from the source and the signal coming from the on-screen-display (superimpose) circuit.",
  "Changeover, a section of IC9 (VIDEO board; parts list: µPD4053BC) labelled 'C SIGNAL': pin 5 = selected S-video from IC1 (arrow from above), pin 3 = line arriving from the right, which comes from the SUPERIMPOSE IC12 output; pin 4 = output to buffer Q3,6 → S-video MON jack.",
  ic="IC9", refs=["IC9"], symbol="circled X (switch)", pins={"in": [{"pin": 5, "from": "IC1"}, {"pin": 3, "from": "SUPERIMPOSE IC12"}], "out": [{"pin": 4}]},
  lane="video-s", **B_VIDEO, crossRef=[XV("IC9", "uPD4053BC")], uncertain=True, labelAsPrinted="IC9 / C SIGNAL",
  note="The meaning of the printed words 'C SIGNAL' is not explained. S-video has two signals (Y = brightness, C = colour) but the block diagram draws them as one line, so this switch probably handles only the C (colour) signal while the on-screen characters are added to Y elsewhere. Check the VIDEO schematic (pdfPage 60).",
  explain={"kind": "derived", "basis": "line tracing + label 'C SIGNAL'; interpretation of how OSD reaches the S-video output is inferred", "confidence": "low"})

# ---------------------------------------------------------------- composite video
N("cv-input-selector", "INPUT SELECTOR IC402", "video-switch", "video", 41, [3207, 2463, 130, 109], "video-cv", 1, 0,
  "The composite video input selector. Composite video is the ordinary single-cable (yellow plug) video connection. This switch passes on the picture from the source you have selected.",
  "Composite video source selector IC402 on the VIDEO board (parts list: µPD4051BC). Inputs: AUX, LD, TV, VCR1 IN, VCR2 IN, VCR3 IN. Output pin 3 splits to: IC9 switch pin 1 (toward the sync detector), buffer IC401 (pins 3→1, to the VCR2/VCR3 outputs) and buffer IC2 (pins 5→7, to the monitor path). Dashed control arrow from above.",
  ic="IC402", refs=["IC402"], pins={"out": [{"pin": 3}]}, lane="video-cv", **B_VIDEO, crossRef=[XV("IC402", "uPD4051BC")],
  note="IC401-IC404 here are on the VIDEO board; the DSP board's IC401-IC405 are the analog audio selector parts.")
N("cv-vcr1-rec-selector", "VCR1 REC OUT SELECTOR IC403", "video-switch", "video", 41, [3205, 2641, 130, 140], "video-cv", 1, 1,
  "Chooses which composite video picture is sent to VCR1 for recording (any source except VCR1 itself).",
  "Composite VCR1 record-out selector IC403 (µPD4051BC). Inputs as drawn: AUX, LD, TV, VCR2 IN, VCR3 IN (not VCR1 IN). Output pin 3 → buffer IC401 (pins 5→7) → VCR1 OUT. Dashed control arrow from above.",
  ic="IC403", refs=["IC403"], pins={"out": [{"pin": 3}]}, lane="video-cv", **B_VIDEO, crossRef=[XV("IC403", "uPD4051BC")])
N("cv-buf-ic401-vcr1", "IC401", "video-amp", "video", 41, [2720, 2773, 123, 54], "video-cv", 3, 1,
  "A video output amplifier that drives the cable to VCR1's composite video input.",
  "Half of IC401 on the VIDEO board (parts list: MC14576CP), input pin 5, output pin 7, driving the VCR1 OUT jack.",
  ic="IC401", refs=["IC401"], symbol="amplifier triangle (pointing left)", pins={"in": [{"pin": 5}], "out": [{"pin": 7}]},
  lane="video-cv", **B_VIDEO, crossRef=[XV("IC401", "MC14576CP")])
N("cv-buf-ic401", "IC401", "video-amp", "video", 41, [3500, 2620, 53, 110], "video-cv", 2, 2,
  "A video buffer amplifier that feeds the selected picture to the VCR2 and VCR3 record outputs.",
  "Other half of IC401 (MC14576CP), input pin 3, output pin 1 (drawn pointing down), feeding the two INHIBIT switches of IC404.",
  ic="IC401", refs=["IC401"], symbol="amplifier triangle (pointing down)", pins={"in": [{"pin": 3}], "out": [{"pin": 1}]},
  lane="video-cv", **B_VIDEO, crossRef=[XV("IC401", "MC14576CP")])
N("cv-buf-ic2-in", "IC2", "video-amp", "video", 41, [3579, 2620, 53, 110], "video-cv", 2, 0,
  "A video buffer amplifier that carries the selected picture toward the monitor output.",
  "Half of IC2 on the VIDEO board (parts list: MC14576CP), input pin 5, output pin 7 (drawn pointing down), feeding pin 12 of the IC9 switch in the monitor output.",
  ic="IC2", refs=["IC2"], symbol="amplifier triangle (pointing down)", pins={"in": [{"pin": 5}], "out": [{"pin": 7}]},
  lane="video-cv", **B_VIDEO, crossRef=[XV("IC2", "MC14576CP")],
  note="This IC2 is on the VIDEO board; the DSP board's IC2 is the YSS214 sound-field processor.")
N("cv-inhibit-vcr2", "INHIBIT IC404", "video-switch", "video", 41, pt(3270, 2938), "video-cv", 4, 2,
  "A safety switch for the VCR2 composite video output: off when VCR2 itself is the selected source.",
  "On/off switch, a section of IC404 (parts list: µPD4053BC), pin 1 in → pin 15 out, between IC401 (pin 1) and output buffer Q401. Dashed control arrow from above.",
  ic="IC404", refs=["IC404"], symbol="circled X (switch)", pins={"in": [{"pin": 1}], "out": [{"pin": 15}]},
  lane="video-cv", **B_VIDEO, crossRef=[XV("IC404", "uPD4053BC")])
N("cv-inhibit-vcr3", "INHIBIT IC404", "video-switch", "video", 41, pt(3345, 3075), "video-cv", 4, 3,
  "The same safety switch for the VCR3 composite video output.",
  "On/off switch, a section of IC404 (µPD4053BC), pin 3 in → pin 4 out, feeding pin 13 of the REC/MON switch. Dashed control arrow from above.",
  ic="IC404", refs=["IC404"], symbol="circled X (switch)", pins={"in": [{"pin": 3}], "out": [{"pin": 4}]},
  lane="video-cv", **B_VIDEO, crossRef=[XV("IC404", "uPD4053BC")])
N("cv-rec-mon", "REC/MON IC404", "video-switch", "video", 41, pt(3195, 3075), "video-cv", 5, 3,
  "Decides what the VCR3 composite output carries: the record signal (REC) or a copy of the monitor output with the on-screen display (MON). Set by SET MENU '10 VCR3 VIDEO OUT'.",
  "Changeover, a section of IC404 (µPD4053BC): pin 13 = record signal from the INHIBIT switch, pin 12 = tap from the composite MON output line, pin 14 = output to buffer Q402 → VCR3 OUT. Dashed control arrow from above.",
  ic="IC404", refs=["IC404"], symbol="circled X (switch)", pins={"in": [{"pin": 13, "from": "REC"}, {"pin": 12, "from": "MON"}], "out": [{"pin": 14}]},
  lane="video-cv", **B_VIDEO, crossRef=[XV("IC404", "uPD4053BC")], switchPositions=["REC", "MON"],
  explain={"kind": "derived", "basis": "switch label REC/MON + SET MENU table pdfPage 7 (10 VCR3 VIDEO OUT: REC OUT / MONITOR)", "confidence": "high"})
for nid, lab, bb, jack, row in [("cv-buf-q401", "Q401", [2745, 2910, 73, 52], "VCR2 OUT", 2), ("cv-buf-q402", "Q402", [2745, 3047, 73, 53], "VCR3 OUT", 3)]:
    N(nid, lab, "video-amp", "video", 41, bb, "video-cv", 6, row,
      "A transistor output stage that drives the cable from the %s composite video socket." % jack,
      "Composite video output buffer %s driving the %s jack." % (lab, jack),
      ic=lab, refs=[lab], symbol="amplifier triangle (pointing left)", lane="video-cv", **B_VIDEO)
N("osd-source-sw", "IC9", "video-switch", "video", 41, pt(3721, 2529), "video-cv", 2, -1,
  "A switch that picks which picture the on-screen-display circuit should lock on to: the composite video of the selected source or its S-video signal. The S-video signal detector operates it automatically.",
  "Changeover, a section of IC9 (VIDEO board, µPD4053BC): pin 1 = composite video from INPUT SELECTOR IC402, pin 2 = S-video from INPUT SELECTOR IC4,5 (the line across the top of the video section), pin 15 = output to SYNC SIGNAL DETECTOR. Dashed control arrow from above, from SIGNAL DETECTOR IC13.",
  ic="IC9", refs=["IC9"], symbol="circled X (switch)", pins={"in": [{"pin": 1, "from": "composite"}, {"pin": 2, "from": "S-video"}], "out": [{"pin": 15}]},
  lane="video-cv", **B_VIDEO, crossRef=[XV("IC9", "uPD4053BC")],
  note="This IC9 is on the VIDEO board; the FUNCTION board's IC9 is the rear level control and the DSP board's IC9 is the A/D converter.")
N("sync-detector", "SYNC SIGNAL DETECTOR Q12~15 IC14", "other", "video", 41, [3858, 2626, 182, 141], "video-cv", 3, -1,
  "Every video picture contains timing pulses ('sync') that mark the start of each line and each frame. This circuit extracts those pulses so that the on-screen-display chip can put its characters at the right place on the screen. If it fails, the on-screen menus roll, tear or disappear while the picture itself passes through normally.",
  "Sync separator / detector built from Q12~15 and IC14 (parts list: TC74HCU04AP). Input from IC9 pin 15; two arrows go up into SUPERIMPOSE IC12 (taken to be horizontal and vertical sync). A dashed control line from SIGNAL DETECTOR IC13 also enters it. MAIN CPU pin 80 VSY 'V-sync detect' and pin 77 E/I 'Video Sync : External/Internal(H/L)' belong to this area.",
  ic="Q12~15,IC14", refs=["Q12~15", "IC14"], lane="video-cv", **B_VIDEO, crossRef=[XV("IC14", "TC74HCU04AP"), CPUPIN(80, "VSY", "V-sync detect"), CPUPIN(77, "E/I", "Video Sync : External/Internal(H/L)")],
  explain={"kind": "derived", "basis": "block name + topology + MAIN CPU pin table pdfPage 26; the meaning of the two arrows is inferred", "confidence": "medium"})
N("superimpose", "SUPERIMPOSE IC12", "osd", "video", 41, [3858, 2503, 182, 77], "video-cv", 4, -1,
  "The on-screen-display chip. It generates the letters and bars you see on the TV screen (menus, volume, sound-program names) and lays them over the picture: 'superimposes' them. With no video source it produces its own background so the menus are still visible.",
  "On-screen display IC12 (IC data pdfPage 39: 'IC12 : M35013-076SP (P.C.B. VIDEO)'). Timing from the SYNC SIGNAL DETECTOR (two arrows); a dashed control arrow enters from above. Its output goes through Q10 to pin 13 of the IC9 monitor switch (composite) and, by a long line around the right and bottom of the video section, to pin 3 of the 'C SIGNAL' IC9 switch (S-video). MAIN CPU pin 76 CES 'CE: M35013' with serial lines SCK/SDT (pins 74/75).",
  ic="IC12", refs=["IC12"], typeNumber="M35013-076SP", lane="video-cv", **B_VIDEO,
  crossRef=[XV("IC12", "M35013-076SP"), CPUPIN(76, "CES", "CE: M35013")],
  explain={"kind": "derived", "basis": "block name + IC data heading pdfPage 39 + MAIN CPU pin table pdfPage 26; the 'own background' behaviour is general practice for OSD ICs and is not printed on this sheet", "confidence": "medium"},
  note="This IC12 is on the VIDEO board; the DSP board's IC12 is a D/A converter and the FUNCTION board's IC12 is an op-amp.")
N("osd-buf-q10", "Q10", "video-amp", "video", 41, [4131, 2671, 51, 72], "video-cv", 5, -1,
  "A transistor buffer that carries the on-screen-display signal to the monitor output switch.",
  "Buffer transistor Q10 (triangle pointing down) between the SUPERIMPOSE IC12 output and pin 13 of the IC9 monitor switch.",
  ic="Q10", refs=["Q10"], symbol="amplifier triangle (pointing down)", lane="video-cv", **B_VIDEO)
N("osd-out-sw", "IC9", "video-switch", "video", 41, pt(4156, 2828), "video-cv", 6, 0,
  "The switch that puts the on-screen display into the composite monitor output: it chooses between the plain picture and the signal from the on-screen-display circuit.",
  "Changeover, a section of IC9 (µPD4053BC): pin 12 = selected composite video via IC2 (pin 7), pin 13 = OSD signal via Q10, pin 14 = output to buffer IC2 (pins 3→1) → MON. Dashed control line from SIGNAL DETECTOR IC13 arrives from the right.",
  ic="IC9", refs=["IC9"], symbol="circled X (switch)", pins={"in": [{"pin": 12, "from": "video"}, {"pin": 13, "from": "OSD"}], "out": [{"pin": 14}]},
  lane="video-cv", **B_VIDEO, crossRef=[XV("IC9", "uPD4053BC")])
N("cv-buf-ic2-out", "IC2", "video-amp", "video", 41, [4130, 2955, 51, 100], "video-cv", 7, 0,
  "The video output amplifier for the composite MONITOR OUT socket, the one that goes to your TV.",
  "Other half of IC2 (MC14576CP), input pin 3, output pin 1 (drawn pointing down), driving the MON jack. A tap from its output line also returns to pin 12 of the REC/MON switch (IC404).",
  ic="IC2", refs=["IC2"], symbol="amplifier triangle (pointing down)", pins={"in": [{"pin": 3}], "out": [{"pin": 1}]},
  lane="video-cv", **B_VIDEO, crossRef=[XV("IC2", "MC14576CP")])
