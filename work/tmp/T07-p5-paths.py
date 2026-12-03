# T07 builder, part 5: lanes, layout regions, legend, printed notes, curated paths, supply links, duplicates, doubts, _doc.
# (exec'd by T07-build.py after parts 1-4; uses NODES, EDGES, TERMS, IDS, src, MP)

LANES = [
    {"id": "source-digital", "name": "Digital inputs", "domain": "digital-audio"},
    {"id": "source-analog", "name": "Analog inputs", "domain": "analog-audio"},
    {"id": "ext-decoder", "name": "6-channel EXT. DECODER input", "domain": "analog-audio"},
    {"id": "rec-out", "name": "Record outputs (digital and analog)", "domain": "analog-audio"},
    {"id": "decode", "name": "Digital receive / decode / DSP", "domain": "digital-audio"},
    {"id": "main", "name": "Main L/R", "domain": "analog-audio"},
    {"id": "center", "name": "Center", "domain": "analog-audio"},
    {"id": "sub", "name": "Subwoofer / LFE (SW L, SW M, SW R)", "domain": "analog-audio"},
    {"id": "front", "name": "Front effect L/R", "domain": "analog-audio"},
    {"id": "rear", "name": "Rear (surround) L/R", "domain": "analog-audio"},
    {"id": "phones", "name": "Headphones", "domain": "analog-audio"},
    {"id": "control", "name": "Microcomputers, display, keys, protection", "domain": "control"},
    {"id": "power", "name": "Power supply", "domain": "power"},
    {"id": "video-s", "name": "S-video", "domain": "video"},
    {"id": "video-cv", "name": "Composite video and on-screen display", "domain": "video"},
]

# Macro placement of the layout regions; each node's layout.col/row is local to its region.
REGIONS = [
    {"id": "control", "name": "Microcomputers and user interface", "place": {"x": 1, "y": 0}, "sheet": 40},
    {"id": "digital-in", "name": "Digital inputs and digital record output", "place": {"x": 0, "y": 1}, "sheet": 40},
    {"id": "decode", "name": "Digital receiver, decoders, sound-field DSP and D/A converters", "place": {"x": 1, "y": 1}, "sheet": 40},
    {"id": "analog-in", "name": "Analog inputs and analog record outputs", "place": {"x": 0, "y": 2}, "sheet": 40},
    {"id": "ext-in", "name": "6-channel external decoder input", "place": {"x": 0, "y": 3}, "sheet": 40},
    {"id": "channels", "name": "Channel switching, master volume, tone, balance, speaker-size filters, headphones", "place": {"x": 2, "y": 1}, "sheet": 40},
    {"id": "bass", "name": "Bass management (subwoofer mixes and bass return)", "place": {"x": 2, "y": 2}, "sheet": 40},
    {"id": "output", "name": "Level trims, muting, pre-outs, power amplifiers, speaker relays and terminals", "place": {"x": 3, "y": 1}, "sheet": 41},
    {"id": "power", "name": "Power supply", "place": {"x": 3, "y": 3}, "sheet": 41},
    {"id": "video-s", "name": "S-video", "place": {"x": 0, "y": 4}, "sheet": 41},
    {"id": "video-cv", "name": "Composite video and on-screen display", "place": {"x": 1, "y": 4}, "sheet": 41},
]

GEN = {"kind": "general", "confidence": "high"}
LEGEND = {
    "_note": "The sheets carry no printed legend. These are the drawing conventions as used on pdfPage 40-41, with their usual meaning.",
    "explain": GEN,
    "symbols": [
        {"symbol": "triangle", "meaning": "amplifier or buffer stage (op-amp section, transistor buffer); points in the direction of signal flow", "nodeKinds": ["buffer", "amp", "filter"]},
        {"symbol": "circle with ×", "meaning": "electronic change-over switch (one section of an analog-switch IC or digital selector); the arrows show which lines are inputs", "nodeKinds": ["selector"]},
        {"symbol": "circle with +", "meaning": "summing (mixing) point: the signals arriving at it are added", "nodeIds": ["sum-main-l", "sum-main-r", "sum-swl", "sum-swm", "sum-swr", "sum-frontmix-l", "sum-frontmix-r"]},
        {"symbol": "small box with −3dB / −4.5dB", "meaning": "fixed attenuator (resistor pad) that lowers the level by the printed amount"},
        {"symbol": "box H.P.F. / L.P.F.", "meaning": "high-pass filter (removes bass) / low-pass filter (keeps only bass)"},
        {"symbol": "dashed arrow with no source", "meaning": "control input from a microcomputer; the source is not drawn (see controlStubs and controlLinks)"},
        {"symbol": "dashed line between two blocks", "meaning": "control or mechanical coupling (relay armature, motor turning the volume control, FRONT MIX switch ganging, signal-detector outputs)"},
        {"symbol": "double-headed open arrow", "meaning": "two-way bus (between SUB CPU and MAIN CPU)"},
        {"symbol": "circled numbers at a block edge", "meaning": "IC pin numbers; stored as fromPin / toPin on edges and in node.pins"},
        {"symbol": "double circle", "meaning": "RCA (phono) socket"},
        {"symbol": "square with inner square", "meaning": "optical (TOSLINK) socket"},
        {"symbol": "round socket with pins", "meaning": "S-video (4-pin mini-DIN) socket"},
        {"symbol": "coil pairs and parallel bars", "meaning": "transformer windings and core"},
        {"symbol": "box with diode symbol", "meaning": "rectifier (and regulators where IC numbers are printed)"},
    ],
}

# --------------------------------------------------------------------------------------------
# Verbatim printed text that is not a block, terminal or edge label.
NOTES = [
    {"text": "■BLOCK DIAGRAM／ブロックダイアグラム", "role": "sheet title", "bbox": [640, 300, 1080, 80], "pdfPage": 40},
    {"text": "DSP-A1", "role": "model header", "bbox": [4614, 197, 150, 36], "pdfPage": 40},
    {"text": "E-39/J-37", "role": "printed page numbers (English p.39 / Japanese p.37)", "bbox": [4665, 3286, 188, 33], "pdfPage": 40},
    {"text": "DSP/ BYPASS", "role": "label over the two IC3 switches that choose DSP output or the analog bypass for main L/R", "bbox": [2360, 1238, 165, 55], "pdfPage": 40},
    {"text": "EXT. DECODER", "role": "label at the foot of the dashed control line that runs through the six IC3 EXT. DECODER switches", "bbox": [2507, 2700, 179, 26], "pdfPage": 40},
    {"text": "(unlabelled dash-dot vertical line)", "role": "drawing construction line", "bbox": [3790, 400, 25, 2200], "pdfPage": 40,
     "note": "A faint dash-dot line runs top to bottom near x=3800, crossing the headphone and bass-management area without joining anything. It carries no label; most likely the boundary between the two printed pages of the spread. Not a signal.",
     "kind": "derived", "basis": "page image", "confidence": "low"},
    {"text": "■BLOCK DIAGRAM／ブロックダイアグラム", "role": "sheet title", "bbox": [410, 290, 1210, 80], "pdfPage": 41},
    {"text": "DSP-A1", "role": "model header", "bbox": [421, 189, 150, 36], "pdfPage": 41},
    {"text": "E-40/J-38", "role": "printed page numbers (English p.40 / Japanese p.38)", "bbox": [335, 3280, 210, 45], "pdfPage": 41},
    {"text": "MAIN", "role": "group label for the MAIN L/R pre-out / main-in jacks", "bbox": [2179, 649, 84, 30], "pdfPage": 41},
    {"text": "CENTER", "role": "group label for the three CENTER jacks", "bbox": [2281, 928, 136, 32], "pdfPage": 41},
    {"text": "SUB WOOFER", "role": "bracketed group label for SPLIT L / MONO / SPLIT R", "bbox": [2470, 1270, 160, 85], "pdfPage": 41},
    {"text": "FRONT", "role": "group label for the FRONT L/R pre-out jacks", "bbox": [2163, 1604, 112, 31], "pdfPage": 41},
    {"text": "REAR", "role": "group label for the REAR L/R pre-out jacks", "bbox": [2158, 2011, 96, 31], "pdfPage": 41},
    {"text": "MAIN", "role": "speaker-terminal group label", "bbox": [3140, 653, 88, 28], "pdfPage": 41},
    {"text": "CENTER", "role": "speaker-terminal group label (A and B terminals)", "bbox": [3137, 1014, 137, 31], "pdfPage": 41},
    {"text": "FRONT", "role": "speaker-terminal group label", "bbox": [3132, 1718, 116, 31], "pdfPage": 41},
    {"text": "REAR", "role": "speaker-terminal group label", "bbox": [3133, 2119, 93, 35], "pdfPage": 41},
    {"text": "MUTING", "role": "word printed inside the tall output-muting block, beside Q309", "bbox": [2049, 1341, 86, 27], "pdfPage": 41},
    {"text": "POWER AMP", "role": "destination label beside the ±B1 / ±B2 rails of the power supply", "bbox": [3256, 1458, 158, 31], "pdfPage": 41},
    {"text": "C SIGNAL", "role": "label under the IC9 switch that inserts the on-screen display into the S-video monitor output (the C, chroma, part of S-video)", "bbox": [2011, 3231, 103, 27], "pdfPage": 41},
    {"text": "(unlabelled dash-dot vertical line)", "role": "drawing construction line", "bbox": [2525, 250, 25, 2200], "pdfPage": 41,
     "note": "A faint dash-dot line runs top to bottom near x=2537, through the power-amplifier blocks, without joining anything. It carries no label; most likely the boundary between the two printed pages of the spread. Not a signal.",
     "kind": "derived", "basis": "page image", "confidence": "low"},
]
for nt in NOTES:
    nt["src"] = src(nt["pdfPage"], nt["bbox"])

# --------------------------------------------------------------------------------------------
# Supply relations. The block diagram draws the rails as labelled stubs; only what is printed is linked.
SUPPLY_LINKS = []
# Rail split from the schematics (astra-B-005): ±B1 → the five MAIN-board amplifiers, ±B2 → the two VIDEO (5) front effect amplifiers.
_B_SPLIT = {"rail-b1": (("pa-main-l", "pa-main-r", "pa-center", "pa-rear-l", "pa-rear-r"), "+47.7 V / −47.6 V", src(61, [4500, 655, 1380, 970]),
                        "MAIN schematic (pdfPage 61): output collectors of the main, centre and rear amplifiers printed 47.7 / −47.6; VIDEO sheet (pdfPage 60) rail table routes +B1/−B1 from D101 to MAIN (1) only"),
            "rail-b2": (("pa-front-l", "pa-front-r"), "+27.2 V / −27.3 V", src(60, [2440, 1080, 1770, 1780]),
                        "VIDEO schematic (pdfPage 60): FRONT effect output collectors printed 27.2 / −27.3; ±B2 from D102 reaches VIDEO (5) CB301 pins 3/4 via W311 (pdfPage 61)")}
for rail, (pas, volts, ssrc, basis) in _B_SPLIT.items():
    for pa in pas:
        SUPPLY_LINKS.append({"from": rail, "to": pa, "signal": "power-amplifier supply rail", "printedVoltage": volts, "drawnOnBlockDiagram": False,
                             "kind": "derived", "basis": basis + ". The block diagram itself prints only 'POWER AMP' beside ±B1/±B2. Printed values are the manual's measurement condition; model (SW701 4/8 Ω on the Canadian model) and mains tolerance change them.",
                             "confidence": "high", "src": ssrc, "blockDiagramSrc": src(41, [3256, 1400, 158, 160])})
SUPPLY_LINKS.append({"from": "rail-fl", "to": "fl-display", "signal": "display filament winding", "drawnOnBlockDiagram": False,
                     "kind": "derived", "basis": "winding labelled FL; FL is the fluorescent display V901 (general practice: the tube filament runs from a separate low-voltage AC winding)",
                     "confidence": "medium", "src": src(41, [3420, 1975, 120, 40])})
SUPPLY_LINKS.append({"from": "standby-rectifier", "to": "power-relay", "signal": "standby DC for the power-relay coil", "drawnOnBlockDiagram": True,
                     "kind": "manual", "src": src(41, [3432, 1111, 220, 129])})

# --------------------------------------------------------------------------------------------
# Curated end-to-end paths. Every consecutive pair in `nodes` (and in each branch) must be an edge in EDGES (checked below).
def P(id, name, channel, nodes, beginner, technician=None, branches=None, mode=None, **kw):
    p = {"id": id, "name": name}
    if channel: p["channel"] = channel
    if mode: p["mode"] = mode
    p["nodes"] = nodes
    if branches: p["branches"] = branches
    p["beginner"] = beginner
    if technician: p["technician"] = technician
    p["explain"] = kw.pop("explain", {"kind": "derived", "basis": "edges of this graph (pdfPage 40-41) plus the DIAG signal-path drawings and text (pdfPage 14-19)", "confidence": "medium"})
    p.update(kw)
    PATHS.append(p)

PATHS = []
MAIN_L_TAIL = ["buf-ic11-l", "master-volume", "buf-ic14-l", "sw-bassret-l", "bass-extension", "buf-ic801-l", "tone-control", "balance", "buf-ic802-l",
               "sw-hpf-main-l", "mute-main", "sum-main-l", "sum-frontmix-l", "buf-ic22-l", "main-level", "muting", "out-pre-main-l", "in-main-in-l",
               "pa-main-l", "speaker-relay", "sp-main-l"]
MAIN_R_TAIL = [x.replace("-l", "-r") if x not in ("master-volume", "bass-extension", "tone-control", "balance", "mute-main", "main-level", "muting", "speaker-relay") else x for x in MAIN_L_TAIL]
CENTER_TAIL = ["buf-ic12-c", "master-volume", "buf-ic15-c", "buf-ic803-c-pre", "tone-control", "buf-ic803-c-post", "sw-hpf-center", "mute-20db",
               "center-level", "muting", "out-pre-center-1", "in-center-main-in", "pa-center", "speaker-relay", "center-speaker-sw", "sp-center-a"]
REAR_L_TAIL = ["buf-ic13-rl", "master-volume", "buf-ic17-rl", "sw-hpf-rear-l", "mute-20db", "rear-level", "muting", "pa-rear-l", "speaker-relay", "sp-rear-l"]
REAR_R_TAIL = ["buf-ic13-rr", "master-volume", "buf-ic17-rr", "sw-hpf-rear-r", "mute-20db", "rear-level", "muting", "pa-rear-r", "speaker-relay", "sp-rear-r"]
FRONT_L_TAIL = ["dac-buf-fl", "master-volume", "buf-ic16-fl", "mute-20db", "front-level", "muting", "pa-front-l", "speaker-relay", "sp-front-l"]
FRONT_R_TAIL = ["dac-buf-fr", "master-volume", "buf-ic16-fr", "mute-20db", "front-level", "muting", "pa-front-r", "speaker-relay", "sp-front-r"]
AN_FRONT = ["an-input-selector", "tape2-monitor", "an-buf-ic402"]

P("analog-cd-to-main-bypass", "Analog CD → main speakers, DSP bypassed (direct)", "L",
  ["in-an-cd"] + AN_FRONT + ["sw-dsp-bypass-l", "sw-ext-l"] + MAIN_L_TAIL,
  "A CD player's analog output enters at the CD socket. The input selector picks it, it passes the tape-monitor switch and a buffer, and then, because no sound effect is wanted, it goes straight round the digital section through the DSP/BYPASS switch. From there it goes through the motor-driven volume control, the bass-extension, tone and balance stages, the speaker-size filter switch (left set to full range here), the muting stages and the main level switch, out of the MAIN pre-out, back in at MAIN IN, into the main power amplifier, through the speaker relay to the MAIN speaker terminals. The signal is never converted to digital.",
  "an-buf-ic402 (IC402) feeds IC3 'DSP/BYPASS' pin directly, skipping AK5391 / YSS214 / AK4324 (DIAG 'MAIN BYPASS', pdfPage 14). Right channel is the mirror path (branch). Full-range route through IC5 shown; with MAIN SMALL the H.P.F. IC21 is switched in (hpf-main-l).",
  branches=[["in-an-cd"] + AN_FRONT + ["sw-dsp-bypass-r", "sw-ext-r"] + MAIN_R_TAIL],
  mode="EFFECT OFF / MAIN BYPASS")

P("analog-with-dsp-effect", "Analog source with a DSP sound field → main, front effect and rear speakers", "L",
  ["in-an-cd"] + AN_FRONT + ["adc", "sw-ic36", "ac3-decoder", "sw-ic30-a", "dsp", "dac-main", "dac-buf-l", "sw-dsp-bypass-l", "sw-ext-l"] + MAIN_L_TAIL,
  "When a hall or cinema effect is switched on, the analog signal is turned into numbers by the A/D converter. The Dolby chip just passes plain PCM through, and the sound-field processor (YSS214) uses its memory to create the reflections of a real room. It sends separate signals to four D/A converters: the main pair (shown here), the front-effect pair (extra speakers at the front, for the sense of height and width) and the rear pair. Each comes back to analog, goes through the master volume and its own level trim, and reaches its own power amplifier and speakers.",
  "AK5391 (IC9) → IC36 → YSS249 (PCM pass-through, DIAG pdfPage 14 'YSS249 runs in PCM (pass-through) mode') → IC30 → YSS214 (IC2, SRAM IC3/4/37) → AK4324 ×4. Branches show FL and RL; FR/RR mirror them.",
  branches=[["dsp", "dac-front"] + FRONT_L_TAIL,
            ["dsp", "dac-rear", "dac-buf-rl", "sw-ext-rl"] + REAR_L_TAIL],
  mode="DSP program on (analog source)")

P("digital-pcm-optical", "Digital PCM (optical CD input) → main speakers", "L",
  ["in-opt-cd", "opt-buf-cd", "dig-sw-cd", "dig-input-selector", "dir", "sw-ic36", "ac3-decoder", "sw-ic30-a", "dsp", "dac-main", "dac-buf-l", "sw-dsp-bypass-l", "sw-ext-l"] + MAIN_L_TAIL,
  "A CD player's optical output enters as light pulses. A receiver buffer turns it into an electrical signal; a small switch picks optical or coaxial for the CD input, and the input selector picks the CD. The DIR (digital audio receiver) locks onto the signal and recovers the audio data. With no surround decoding needed it passes through the Dolby chip unchanged, through the sound-field processor, and the main-channel D/A converter turns it back into analog for the main speakers. A coaxial digital input follows exactly the same route from its own buffer onwards.",
  "IC21 (optical receiver buffer) → IC21/22/23 coax/opt switch → IC24/25/27 → YM3436 DIR (IC8) → IC36 → YSS249 → IC30 → YSS214 → AK4324 IC10. The DIR also has a direct line to YSS214 SI3 (pin 38): DIAG 'CDSP DIRECT' (pdfPage 16) uses it (branch).",
  branches=[["in-coax-cd", "coax-buf-cd", "dig-sw-cd"], ["dir", "dsp"]],
  mode="digital PCM input")

P("dolby-digital-coax-to-center", "Dolby Digital via coaxial input (DVD) → center speaker", "C",
  ["in-coax-dvd-vcr3", "coax-buf-dvd-vcr3", "dig-sw-dvd-vcr3", "dig-input-selector", "dir", "sw-ic36", "ac3-decoder", "sw-ic30-b", "dsp", "dac-center-lfe", "dac-buf-c", "sw-ext-c"] + CENTER_TAIL,
  "A DVD player's coaxial digital output carries a Dolby Digital (AC-3) bitstream. After the input selector and the DIR, the Dolby Digital decoder chip (YSS249) unpacks it into separate channels. The center channel (dialogue) goes through the sound-field processor to the center/LFE D/A converter, then through the master volume, tone control and center level trim to the center power amplifier, and finally to the CENTER speaker terminals (A or B, chosen by the center speaker switch). The optical DVD/VCR3 input joins the same route at the coax/optical switch.",
  "IC20 coax buffer → IC21/22/23 → IC24/25/27 → IC8 YM3436 → IC36 → IC5 YSS249 (SDO1 pin 46) → IC30 pins 5→7 → YSS214 SI1 (C/LFE per the pdfPage 56 input table) → IC2 YSS214 → IC11 AK4324 → IC33 → IC3 → IC12 → VR101 → IC15 → IC803 → VR801/802 → IC803 → IC19 switch → AUDIO MUTING → IC6 CENTER LEVEL → Q307 → CENTER OUT/IN → center power amp → RY302 → SW303.",
  branches=[["in-opt-dvd-vcr3", "opt-buf-dvd-vcr3", "dig-sw-dvd-vcr3"]],
  mode="Dolby Digital")

P("dolby-digital-optical-to-rear", "Dolby Digital via optical input → rear speakers", "RL",
  ["in-opt-tv-dbs", "opt-buf-tv-dbs", "dig-sw-tv-dbs", "dig-input-selector", "dir", "sw-ic36", "ac3-decoder", "sw-ic30-c", "dsp", "dac-rear", "dac-buf-rl", "sw-ext-rl"] + REAR_L_TAIL,
  "A satellite receiver or TV with an optical output sends Dolby Digital as light. After decoding, the two surround channels leave the Dolby chip together, pass the sound-field processor and the rear D/A converter, then the master volume, the rear level trim and the rear power amplifiers to the REAR speaker terminals.",
  branches=[["dac-rear", "dac-buf-rr", "sw-ext-rr"] + REAR_R_TAIL],
  mode="Dolby Digital")

P("ac3-rf-laserdisc-to-center", "Dolby Digital (AC-3 RF) from a laserdisc player → center speaker", "C",
  ["in-rf-ld", "rf-amp", "rf-demod", "dig-input-selector", "dir", "sw-ic36", "ac3-decoder", "sw-ic30-b", "dsp", "dac-center-lfe", "dac-buf-c", "sw-ext-c"] + CENTER_TAIL,
  "Laserdiscs carry Dolby Digital as a radio-frequency signal, not as ordinary digital audio. It enters at the DIGITAL RF socket, is amplified, and the demodulator chip (PM4007, with its own memory chip) turns it into a normal digital bitstream. From there it joins the same route as any other Dolby Digital source: input selector, DIR, Dolby decoder, sound-field processor, D/A converter and on to the speakers. If laserdisc Dolby Digital fails but DVD Dolby Digital works, the fault is in the RF amplifier or demodulator.",
  "Q1/Q2, IC17/18/23 RF amplifier → IC6 PM4007 demodulator (RAM IC7, crystal XL4) → IC24/25/27. SUB CPU pin 35 MUTO reads the demodulator status (DIAG pdfPage 22: 'DEM MUTO (\"0\" when AC-3 RF signal is input)').",
  mode="Dolby Digital (AC-3 RF)")

P("dts-to-rear", "DTS via optical input (DVD/VCR3) → rear left speaker", "RL",
  ["in-opt-dvd-vcr3", "opt-buf-dvd-vcr3", "dig-sw-dvd-vcr3", "dig-input-selector", "dir", "sw-ic36", "dts-decoder", "sw-ic30-c", "dsp", "dac-rear", "dac-buf-rl", "sw-ext-rl"] + REAR_L_TAIL,
  "DTS is a different surround format from Dolby Digital, so after the DIR the signal is sent to the separate DTS decoder (a Motorola DSP56009 with its own chips). The IC30 switches then take the decoded channels from the DTS decoder instead of the Dolby chip, and from the sound-field processor onwards the route is the same as for Dolby Digital. If Dolby Digital works but DTS does not, look at the DTS decoder board.",
  "IC36 → DTS DECODER DSPI56009 IC301~303 (input pin 57, outputs 45/46/47, crystal XL301) → IC30 (pin 3 inputs) → YSS214. Selection is by the SUB CPU (/RSEL 'RECIEVE SEL (L : DTS)', pdfPage 28).",
  branches=[["dts-decoder", "sw-ic30-a", "dsp"], ["dts-decoder", "sw-ic30-b", "dsp"]],
  mode="DTS")

P("pro-logic-analog", "Dolby Pro Logic from an analog source (laserdisc / VCR analog sound) → center and rear", "C",
  ["in-an-ld"] + AN_FRONT + ["adc", "sw-ic36", "ac3-decoder", "sw-ic30-b", "dsp", "dac-center-lfe", "dac-buf-c", "sw-ext-c"] + CENTER_TAIL,
  "Stereo soundtracks from video tapes and laserdiscs hide a center and a surround channel inside the left and right signals (Dolby Surround). The A/D converter digitises the analog signal and the YSS249 chip, working as a Pro Logic decoder, pulls out the center (dialogue) and surround channels. The center goes to the center speaker; the surround goes through the rear D/A converter to both rear speakers.",
  "AK5391 → IC36 → YSS249 (Pro Logic) → IC30 section 2 (pins 5→7) → YSS214 SI1, which carries C/S in Pro Logic (centre and the mono surround on one line, per the pdfPage 56 input table); SI2 carries the Lt/Rt pair → YSS214 → IC11 (C) and IC13 (RL/RR).",
  branches=[["ac3-decoder", "sw-ic30-b", "dsp", "dac-rear", "dac-buf-rl", "sw-ext-rl"] + REAR_L_TAIL],
  mode="Dolby Pro Logic")

P("lfe-subwoofer-output", "Subwoofer / LFE (Dolby Digital .1 channel) → SUB WOOFER MONO output", "LFE",
  ["dsp", "dac-center-lfe", "dac-buf-lfe", "sw-ext-lfe", "buf-ic12-lfe", "master-volume", "buf-ic15-lfe", "sum-swm", "lpf-swm", "mute-20db",
   "subwoofer-level", "muting", "out-sw-mono"],
  "The low-frequency-effects channel leaves the sound-field processor on the center/LFE D/A converter, passes the master volume, and is mixed with the bass taken from any speakers set to SMALL (main, center, rear). A low-pass filter keeps only the deep bass, then it passes the muting stage and the subwoofer level trim to the SUB WOOFER sockets. There is no subwoofer power amplifier inside, an active (powered) subwoofer connects here. The SPLIT L / SPLIT R sockets carry a left and right version of the same mix (branch) for two subwoofers; with no subwoofer (LFE/BASS set to MAIN) the bass is sent back into the main channels instead.",
  "LFE: IC11 AK4324 → IC33 → IC3 → IC12 → VR101 → IC15 → direct into the SW M summing point and via −4.5 dB pads into SW L / SW R → L.P.F. IC23/24 (SW M), IC25/26 (SW L/R) → AUDIO MUTING → SUBWOOFER LEVEL IC6/7 → Q309 (MONO), Q368 (SPLIT L), Q308 (SPLIT R). Bass return: IC25/26 output → switch → IC4 on main L/R before BASS EXTENSION.",
  branches=[["buf-ic15-lfe", "pad-lfe-swl", "sum-swl", "lpf-swl", "sw-swl-main", "mute-20db", "subwoofer-level", "muting", "out-sw-split-l"],
            ["buf-ic15-lfe", "pad-lfe-swr", "sum-swr", "lpf-swr", "sw-swr-main", "mute-20db", "subwoofer-level", "muting", "out-sw-split-r"],
            ["buf-ic802-l", "sw-bass-main-l", "sum-swm"],
            ["sw-swl-main", "sw-bassret-l", "bass-extension"]],
  mode="Dolby Digital 5.1 / bass management")

P("ext-decoder-6ch", "6-channel EXTERNAL DECODER input → speakers", "L",
  ["in-ext-main-l", "ext-buf-main-l", "sw-ext-l"] + MAIN_L_TAIL,
  "An external decoder (for example a DVD player with its own 5.1 outputs) connects to the six EXT. DECODER IN sockets. Each channel is buffered and then the six IC3 switches, all operated together, as the dashed 'EXT. DECODER' line shows; replace the internal decoder's outputs. The signals then share everything after that point: master volume, tone, level trims, muting, power amplifiers and speaker relays. There is no front-effect channel on this input.",
  "IC406/407/408 buffers → IC3 switch sections (the dashed EXT. DECODER control) → IC11/IC12/IC13 → VR101. Sub woofer input feeds the LFE line (bass management, L.P.F., SUBWOOFER LEVEL).",
  branches=[["in-ext-center", "ext-buf-center", "sw-ext-c"] + CENTER_TAIL,
            ["in-ext-main-r", "ext-buf-main-r", "sw-ext-r"] + MAIN_R_TAIL,
            ["in-ext-surround-l", "ext-buf-surround-l", "sw-ext-rl"] + REAR_L_TAIL,
            ["in-ext-surround-r", "ext-buf-surround-r", "sw-ext-rr"] + REAR_R_TAIL,
            ["in-ext-sub-woofer", "ext-buf-sub-woofer", "sw-ext-lfe", "buf-ic12-lfe", "master-volume", "buf-ic15-lfe", "sum-swm", "lpf-swm", "mute-20db", "subwoofer-level", "muting", "out-sw-mono"]],
  mode="EXT. DECODER")

P("rec-out", "REC OUT: selected source → recorders (analog and digital)", "L",
  ["in-an-tuner"] + AN_FRONT + ["tape1-rec-out-selector", "out-an-md-tape1-rec"],
  "Recording outputs carry the chosen source before any volume, tone or sound effect, so recordings are unaffected by those settings. The analog source picked by the input selector goes to MD/TAPE1 REC, TAPE2 REC, VCR1 REC and (unless inhibited) VCR2 and DVD/VCR3 REC. The VCR1 REC selector can also pick a different source of its own. Digital sources go to the optical MD/TAPE1 REC socket through their own digital record-out selector.",
  "Analog: IC403/405 → TAPE2 REC (taken before the tape-monitor switch IC404) and IC402 → TAPE1 REC selector IC404, VCR1 REC selector IC403/405, VCR2/VCR3 INHIBIT IC404. Digital: IC24/25/27 → REC OUT SELECTOR IC26 → IC24/27 optical driver.",
  branches=[["an-input-selector", "out-an-tape2-rec"],
            ["an-buf-ic402", "vcr1-rec-out-selector", "out-an-vcr1-rec"],
            ["an-buf-ic402", "vcr23-inhibit", "out-an-vcr2-rec"],
            ["vcr23-inhibit", "out-an-dvd-vcr3-rec"],
            ["in-coax-cd", "coax-buf-cd", "dig-sw-cd", "dig-input-selector", "dig-rec-out-selector", "opt-out-buf", "out-opt-md-tape1-rec"]],
  mode="recording")

P("headphones", "Main L/R → PHONES", "L",
  ["in-an-cd"] + AN_FRONT + ["sw-dsp-bypass-l", "sw-ext-l", "buf-ic11-l", "master-volume", "buf-ic14-l", "sw-bassret-l", "bass-extension", "buf-ic801-l",
                              "tone-control", "balance", "buf-ic802-l", "hp-mute-20db", "hp-mute", "hp-amp-l", "out-phones"],
  "The headphone signal is the main left/right signal taken after the volume, tone and balance controls. It passes two muting stages (one drops the level by 20 dB, one silences it) and a small headphone amplifier IC804 to the PHONES socket.",
  branches=[["buf-ic802-r", "hp-mute-20db", "hp-mute", "hp-amp-r", "out-phones"]], mode="headphones")

P("center-none-phantom", "Center speaker set to NONE: center mixed into main L/R", "C",
  ["buf-ic803-c-post", "pad-3db-center", "mute-main", "sum-main-l", "sum-frontmix-l", "buf-ic22-l", "main-level", "muting", "out-pre-main-l", "in-main-in-l", "pa-main-l", "speaker-relay", "sp-main-l"],
  "If there is no center speaker, the center channel is lowered by 3 dB and added equally into the main left and right channels, so dialogue still appears to come from the middle (a 'phantom' center). The block diagram draws this as a simple branch; on the real FUNCTION board the center signal is taken after the center level control and output stage, and the switching chip IC5 connects it into the main channels. So the center level setting also changes the phantom center, and a fault in the IC5 branch can lose the phantom center while a connected center speaker would still play normally.",
  "Block-diagram view only (pdfPage 40/41: −3 dB pad into the main summers). Service path from the FUNCTION schematic (pdfPage 57): centre level IC6 → IC28 → IC19 pins 6→7 (centre output) → C231 47 µF (R264 100 kΩ to ground) → two branches: R276 10 kΩ → C240 47 µF → R286 4.7 kΩ → IC5 LC78213 pin 5 → common pin 6 → IC22 pin 2 (main L summer); and R283 10 kΩ → C241 47 µF → R293 4.7 kΩ → IC5 pin 26 → common pin 25 → IC22 pin 6 (main R). Q105/Q106 (AUDIO MUTE) clamp the R276/C240 and R283/C241 nodes. FRONT MIX uses the other contacts of the same two IC5 changeovers (pins 4 and 27, from IC27 via R296/R301). IC5 is set over CEL2 (MAIN CPU pin 72).",
  branches=[["mute-main", "sum-main-r", "sum-frontmix-r"]], mode="CENTER NONE",
  servicePath={"text": "IC19-7 / C231 → R276 / R283 → C240 / C241 → R286 / R293 → IC5 pins 5→6 and 26→25 → IC22 pins 2 / 6",
               "refs": ["IC6", "IC28", "IC19", "C231", "R264", "R276", "R283", "C240", "C241", "R286", "R293", "Q105", "Q106", "IC5", "IC22"],
               "src": src(57, [5890, 1280, 1070, 1180]), "kind": "derived", "basis": "FUNCTION schematic pdfPage 57; the block diagram (pdfPage 40) shows only a simplified −3 dB branch from the IC803 output (astra-B-021)", "confidence": "high"})

P("front-mix", "FRONT MIX: front-effect signal mixed into the main speakers", "FL",
  ["dsp", "dac-front"] + FRONT_L_TAIL[:5] + ["buf-ic27-fl", "sw-front-mix", "sum-frontmix-l", "buf-ic22-l", "main-level", "muting", "out-pre-main-l", "in-main-in-l", "pa-main-l", "speaker-relay", "sp-main-l"],
  "If no front-effect speakers are used, the FRONT MIX switch (IC5) adds the front-effect signals into the main left and right channels after the front level trim, so the effect is still heard from the main speakers.",
  branches=[["front-level", "buf-ic27-fr", "sw-front-mix", "sum-frontmix-r"]], mode="FRONT MIX")

P("composite-video-osd", "Composite video with on-screen display → MONITOR OUT", None,
  ["in-cv-ld", "cv-input-selector", "cv-buf-ic2-in", "osd-out-sw", "cv-buf-ic2-out", "out-cv-mon"],
  "The video input selector picks the composite video from the chosen source and sends it to the monitor output. The sync detector finds the picture's timing so the on-screen-display chip (SUPERIMPOSE IC12) can draw menus and volume readouts exactly in step with the picture; the IC9 switch inserts those characters into the picture. With no video input, the display chip makes its own timing so the menus can still be shown on a blank screen.",
  "IC402 → IC2 (pins 5→7) → IC9 pin 12 → IC9 pin 14 → IC2 (3→1) → MON. OSD: IC402 → IC9 (1→15, source select for sync) → SYNC SIGNAL DETECTOR Q12~15, IC14 → SUPERIMPOSE IC12 (M35013, controlled by MAIN CPU pin 76 CES) → Q10 → IC9 pin 13.",
  branches=[["cv-input-selector", "osd-source-sw", "sync-detector", "superimpose", "osd-buf-q10", "osd-out-sw"]], mode="composite video")

P("s-video-osd", "S-video → S-video MONITOR OUT (with on-screen display)", None,
  ["in-sv-ld", "sv-input-selector", "sv-buf-ic1", "sv-osd-sw", "sv-buf-q3-6", "out-sv-mon"],
  "S-video keeps brightness (Y) and colour (C) on separate wires for a sharper picture. The S-video input selector picks the source; a buffer drives the monitor output. The on-screen display from the superimpose chip is added through the IC9 'C SIGNAL' switch. A signal detector tells the video circuits when an S-video signal is present, so the display is synchronised to the right picture.",
  "IC4/5 → IC1 → IC9 (C SIGNAL, pins 3/4/5) → Q3/6 → MON. SIGNAL DETECTOR IC13 (dashed lines) controls the composite-side IC9 switches and the sync detector.",
  branches=[["superimpose", "sv-osd-sw"], ["sv-buf-ic1", "sv-signal-detector"], ["sv-input-selector", "osd-source-sw", "sync-detector", "superimpose"]],
  mode="S-video")

P("power-on", "Mains → power relay → rails for the power amplifiers", None,
  ["ac-plug", "power-relay-contact", "fuse", "main-transformer", "rect-b", "rail-b1"],
  "With the mains plug in, the small standby transformer T101 is live (it powers the relay coil supply), and so is the unswitched rear AC outlet on models that have one (J, U, C, R, T). When you press POWER, the main microcomputer (pin PRY) turns on transistors Q101/Q102, the relay RY101 closes, and mains reaches the large main transformer through the fuse. Its windings feed the rectifiers that make the ±B1 rails (about ±47.7 V, for the main, centre and rear amplifiers) and ±B2 rails (about ±27.2 V, for the front effect amplifiers only) and the low-voltage rails for everything else. DANGER: the mains side and the large reservoir capacitors stay hazardous even in standby and after switch-off.",
  "Standby: plug → T101 → D101 → RY101 coil; IC1 PRY (MAIN CPU pin 69) → Q101/Q102 → RY101. Main: RY101 contact → fuse → main transformer → D101/D102 → ±B1, ±B2; → Q103 → −VP; → FAN CONTROL Q101/102; low windings → D201/IC201,202, D202/IC203~206 → ±5, +10, +5D, −5D, ±15 (block-diagram labels; service-sheet names on pdfPage 60: +5V IC203, −5V IC204, +5D2 IC205 5.0 V, +5D1 IC206 5.2 V, ±15 IC201/IC202; '+10' is the unregulated D202 feed, about 9.0 V); FL winding.",
  branches=[["ac-plug", "standby-transformer", "standby-rectifier", "power-relay", "power-relay-contact"],
            ["main-cpu", "relay-driver", "power-relay"],
            ["rect-b", "rail-b2"], ["rect-b", "reg-vp", "rail-vp"], ["rect-b", "fan-control", "fan"],
            ["main-transformer", "rect-low", "rail-15"], ["main-transformer", "rail-fl"]],
  mode="power", domain="power",
  safety="Mains-powered; ±B rails of several tens of volts and large reservoir capacitors. Work only with the plug pulled and the capacitors discharged.")

# --------------------------------------------------------------------------------------------
# Designators that the block diagram prints on more than one block (different boards).
import re as _re
def _split_refs(r):
    out, prefix = [], None
    for tok in [x.strip() for x in r.replace("~", ",").split(",") if x.strip()]:
        m = _re.match(r"^([A-Z]+)(.*)$", tok)
        if m:
            prefix = m.group(1); out.append(tok)
        else:
            out.append((prefix or "Q") + tok)
    return out
_byref = {}
for n in NODES:
    for r in n.get("refs", []):
        for part in _split_refs(r):
            _byref.setdefault(part, []).append(n)
DUPLICATES = []
for ref in sorted(_byref, key=lambda s: (_re.sub(r"[0-9].*", "", s), int(_re.sub(r"[^0-9].*", "", _re.sub(r"^[A-Z]+", "", s)) or 0), s)):
    ns = _byref[ref]
    groups = {}
    for n in ns:
        groups.setdefault(n.get("board") or ("(board not assigned) " + (n.get("ic") or n["label"])), []).append(n["id"])
    if len(groups) > 1:
        DUPLICATES.append({"ref": ref, "uses": [{"board": k, "nodes": v} for k, v in groups.items()]})
for ref, ids, note in [
        ("D101", ["standby-rectifier", "rect-b"], "Printed twice on sheet 41: the standby rectifier next to RY101/T101 and the main rectifier 'D101 / D102'. The parts lists have D101 on several boards (MAIN: RBV1306 and D15XB20 rows; VIDEO: S1NB20; FUNCTION: zener). Check the board before measuring or ordering."),
        ("Q101", ["relay-driver", "fan-control"], "'Q101,102' is printed twice on sheet 41: at the power-relay driver and in FAN CONTROL. Different physical parts on different boards."),
        ("Q102", ["relay-driver", "fan-control"], "As Q101.")]:
    ex = [d for d in DUPLICATES if d["ref"] == ref]
    if ex:
        ex[0]["note"] = note
    else:
        DUPLICATES.append({"ref": ref, "uses": [{"board": "(not printed; see note)", "nodes": [i]} for i in ids], "note": note})
DUPLICATES = [d for d in DUPLICATES if d["ref"] != "RY101"]   # coil and contact of the same relay
for d in DUPLICATES:
    if d["ref"] in ("Q301", "Q302", "Q303", "Q304", "Q305", "Q306", "Q307", "Q308", "Q309", "Q312", "Q313", "Q316"):
        d["note"] = "Used both for an output-muting transistor (P.C.B. MAIN, 2SD1915F) and inside a power-amplifier transistor list. Check the board before measuring or ordering."

DOUBTS = [
    {"text": "The brief names the A/D converter 'AK5340'; the block diagram, the DIAG drawings (pdfPage 14-19) and the parts list all print AK5391. AK5391 is used.", "nodes": ["adc"]},
    {"text": "Optical TAPE1 input → digital REC OUT SELECTOR: the TAPE1 line and the LD line are drawn joined by a curve at x≈1140 before the LD line enters IC26, so whether TAPE1 itself reaches IC26 (it should not normally be re-recorded to itself) cannot be settled from the drawing.", "edges": ["in-opt-tape1→dig-rec-out-selector"], "certain": False},
    {"text": "VCR1 PB analog input → VCR1 REC OUT SELECTOR: the bus junction is drawn ambiguously; a recorder would not normally be offered its own playback.", "edges": ["in-an-vcr1-pb→vcr1-rec-out-selector"], "certain": False},
    {"text": "Front and rear power-amplifier pre-out taps: the arrowheads are drawn pointing from the power-amplifier side onto the pre-out line. Signal flow is recorded as muting → power amplifier (the only physically sensible direction); arrowAsDrawn keeps what is printed. On the real unit the FRONT/REAR outputs are pre-outs only (no main-in jacks), so the power amplifiers are fed internally.", "edges": ["muting→pa-front-l", "muting→pa-front-r", "muting→pa-rear-l", "muting→pa-rear-r"]},
    {"text": "The three CENTER jacks carry no OUT/IN lettering; two pre-outs and one main-in are derived from the wiring and the rear-panel drawing (pdfPage 4).", "nodes": ["out-pre-center-1", "out-pre-center-2", "in-center-main-in"]},
    {"text": "The rear-left power amplifier's transistor list is printed without a leading 'Q' ('331~334,352~354,360, 366,364A/C,369A/C, 391'); kept as printed.", "nodes": ["pa-rear-l"]},
    {"text": "Front-effect power-amplifier transistors Q301-Q316 repeat the numbers of the MAIN-board muting transistors Q301-Q309; the parts list places them in the P.C.B. VIDEO section (which also holds power-supply parts). Board attribution is low confidence.", "nodes": ["pa-front-l", "pa-front-r", "muting"]},
    {"text": "The block diagram does not show which amplifier uses ±B1 and which ±B2. supplyLinks take the split from the schematics: ±B1 (+47.7/−47.6 V, pdfPage 61) → main L/R, centre, rear L/R; ±B2 (+27.2/−27.3 V, pdfPage 60) → front effect L/R only (astra-B-005; the earlier all-to-all low-confidence mapping was wrong).", "nodes": ["rail-b1", "rail-b2"]},
    {"text": "Low-voltage rail labels +10, +5D and −5D are kept as printed on the block diagram. The service schematic (pdfPage 60) shows '+10' as the unregulated D202 feed (about 9.0 V), the digital supplies as +5D1 (IC206, 5.2 V) and +5D2 (IC205, 5.0 V), and the negative 5 V supply as '−5V' (IC204, −4.8 V); there is no −5D test point (astra-B-020).", "nodes": ["rail-10", "rail-5d-pos", "rail-5d-neg"]},
    {"text": "Control sources: the block diagram draws most control inputs as short dashed arrows with no source (controlStubs). The controlLinks list fills them in from the MAIN/SUB CPU pin tables (pdfPage 25-28); several are medium/low confidence (noted per link).", "nodes": []},
    {"text": "IC30 channel assignment follows the YSS214 input table on the DSP (1) schematic (pdfPage 56): SI0 (IC30 pin 4) = L/R; SI1 (pin 7) = C/LFE for AC-3/DTS, C/S for Pro Logic; SI2 (pin 9) = SL/SR for AC-3/DTS, Lt/Rt for Pro Logic. The DTS sheet (pdfPage 55) agrees. The YSS249 pin table (pdfPage 33) gives the reverse for SDO1/SDO2; that conflict is in the manual and is kept as a discrepancy (astra-B-009, which corrected the earlier assignment).", "nodes": ["sw-ic30-a", "sw-ic30-b", "sw-ic30-c"]},
]

DOC = (
    "Signal-flow graph of the DSP-A1 block diagrams (pdfPage 40 = manual p.38-39, pdfPage 41 = manual p.40-41). "
    "`nodes` are the drawn blocks, IC sections, switches (circled ×), summing points (circled +), pads, filters and power-supply parts; "
    "`ioTerminals` are the jacks and rail stubs. Edges connect node and terminal ids (both share one id space). "
    "Each edge is one drawn line between two symbols, directed in the signal-flow direction: `arrow` says how it is drawn ('to' = arrowhead or unambiguous flow at the `to` end, 'none' = plain line, "
    "'both' = two-way), `style` 'solid' | 'dashed' (dashed = control or mechanical link), `certain` false where a crossing or junction could not be followed with confidence. "
    "Extra edge fields: fromPin/toPin (circled IC pin numbers), fromPinName/toPinName, fromPart/toPart (the transistor/relay within a multi-channel block that this line passes, e.g. Q303), "
    "label (text printed on the line), via, bundle/lines (one drawn line standing for several), crossSheet (line continues via an off-sheet label), mechanical, arrowAsDrawn (when the printed arrow disagrees with the recorded direction), directionInferred, mappingInferred, note. "
    "Channels use L, R, C, LFE, SW L, SW M, SW R, FL, FR, RL, RR (FL/FR = front effect; RL/RR = rear/surround). "
    "TRACING: to follow one channel, walk edges whose `channels` contain it or that have no `channels`; multi-channel blocks (master-volume, tone-control, muting, speaker-relay, level trims, AUDIO MUTING) carry every channel and are left only by the edge whose channels match. "
    "At summing points (legend: circle with +) and pads feeding them, the outgoing channel name is that of the destination line (e.g. center −3 dB enters sum-main-l and continues as L). "
    "Power: edges with domain 'power' form the supply graph; `supplyLinks` add rail→consumer relations that are only implied by labels. "
    "Node fields beyond the brief: lane (one of `lanes`), layout {region, col, row, rowSpan}, col/row are local to `layoutRegions[region]`, whose `place` gives the region's position in a clean redraw; "
    "typeNumber, pins {in/out}, symbol, diagName (the name used in the DIAG drawings, pdfPage 14-19), board + boardSrc (from the parts lists), crossRef (parts-list rows), explain (provenance of the beginner/technician text), "
    "labelAsPrinted / partsAsPrinted / rangeAsPrinted, switchPositions, perChannel (per-channel transistor/relay mapping inside a tall block), safety, uncertain, note. "
    "`sheetLinks`: the ten off-sheet labels that join sheet 40 (right edge) to sheet 41 (left edge); the edges crossing them are stored once as direct edges with crossSheet. "
    "`controlStubs`: dashed control arrows printed without a source. `controlLinks`: microcomputer → block control relations NOT drawn on the block diagram, derived from the CPU pin tables (pdfPage 25-28) with confidence per link; drawnOnBlockDiagram true where the block diagram also shows the line. "
    "`paths`: curated journeys; `nodes` is the main route and each list in `branches` is a further route; every consecutive pair is an edge of the graph. "
    "`notes`: printed text that is not a block or terminal. `legend`: drawing conventions (no legend is printed). `duplicateDesignators`: reference numbers printed on more than one block (different boards). `doubts`: open questions. "
    "Coordinates are 300-dpi page pixels (bbox [x,y,w,h], at [cx,cy]); every box and point was overlay-checked against the page image."
)

# --------------------------------------------------------------------------------------------
# path validation
_E = {(e["from"], e["to"]) for e in EDGES}
for p in PATHS:
    for seq in [p["nodes"]] + p.get("branches", []):
        for a in seq:
            assert a in IDS, ("path %s: unknown id %s" % (p["id"], a))
        for a, b in zip(seq, seq[1:]):
            assert (a, b) in _E, ("path %s: no edge %s -> %s" % (p["id"], a, b))
for s in SUPPLY_LINKS:
    assert s["from"] in IDS and s["to"] in IDS, s
