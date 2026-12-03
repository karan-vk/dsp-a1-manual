#!/usr/bin/env python3
"""T01: writes data/manual/rear-panels.json. All labels were read from 2x-6x crops of p-03.png / p-04.png.
The rear-panel drawings are tiny 1-bit line art: lettering is 6-9 px high, so every label carries a `read` grade."""
import json, os
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
OUT = os.path.join(ROOT, 'data', 'manual')


def src(page, mpage, bbox=None):
    s = {"pdfPage": page, "manualPage": mpage}
    if bbox:
        s["bbox"] = [int(v) for v in bbox]
    return s


GEN = {"kind": "general", "confidence": "high", "basis": "the jack/terminal names printed on the drawing plus ordinary AV-amplifier practice; the service manual does not describe the jacks in words"}


def F(fid, label, group, at, typ, direction, what, beginner, read="clear", jacks=None, **extra):
    """One labelled feature of the R,T drawing. read: clear | partial | poor (how legible the lettering is)."""
    d = {"id": fid, "label": label, "group": group, "at": at, "type": typ, "direction": direction,
         "what": what, "beginner": beginner, "beginnerSrc": GEN, "read": read}
    if jacks:
        d["jacks"] = jacks
    if read == "poor":
        d["uncertain"] = True
    d.update(extra)
    return d


# ---- column x positions (page px) on the R,T drawing, pdf page 3 ----
AR, AL = 541, 605          # audio-only column, R and L jacks
VR, VL, VV, VS = 680, 742, 859, 937   # audio/video column: audio R, audio L, composite video, S-video
ROWS = [2321, 2385, 2450, 2514, 2577, 2642, 2706, 2771, 2835]   # nine jack rows, top to bottom


def avrow(i):
    y = ROWS[i]
    return [{"signal": "audio R", "at": [VR, y]}, {"signal": "audio L", "at": [VL, y]}, {"signal": "video (composite)", "at": [VV, y]}, {"signal": "S video", "at": [VS, y]}]


rt_features = [
    # ---------------- digital ----------------
    F("rf-ld", "[DD] DIGITAL RF SIGNAL: LD", "DOLBY DIGITAL RF SIGNAL", [334, 2321], "RCA jack", "in",
      "Dolby Digital (AC-3) RF input for a LaserDisc player's AC-3 RF output; feeds the AC-3 RF demodulator.",
      "A special input for LaserDisc players. LaserDiscs carried Dolby Digital sound as a radio-frequency signal, so it needs its own jack and its own decoder circuit inside the amplifier.",
      read="partial", labelNote="Heading is the Dolby double-D symbol followed by 'DIGITAL' over 'RF SIGNAL'; the jack is marked LD."),
    F("coax-cd", "CD (COAXIAL)", "DIGITAL SIGNAL / COAXIAL", [334, 2386], "RCA jack", "in",
      "Coaxial digital audio input assigned to CD.", "Digital sound input from a CD player, over an ordinary single RCA cable (the sound travels as numbers, not as an analogue wave).", read="partial"),
    F("coax-tvdbs", "TV/DBS (COAXIAL)", "DIGITAL SIGNAL / COAXIAL", [334, 2450], "RCA jack", "in",
      "Coaxial digital audio input assigned to TV/DBS.", "Digital sound input from a TV or satellite tuner, over a single RCA cable.", read="partial"),
    F("coax-dvd", "DVD/VCR 3 (COAXIAL)", "DIGITAL SIGNAL / COAXIAL", [334, 2514], "RCA jack", "in",
      "Coaxial digital audio input assigned to DVD/VCR 3.", "Digital sound input from a DVD player, over a single RCA cable. This is the usual way Dolby Digital or DTS film sound gets into the amplifier.", read="partial",
      labelNote="The word COAXIAL is printed under these three jacks and OPTICAL directly below it, with a dividing line between the two groups."),
    F("opt-cd", "CD (OPTICAL)", "DIGITAL SIGNAL / OPTICAL", [337, 2579], "optical (square) jack", "in",
      "Optical digital audio input assigned to CD.", "Digital sound input from a CD player over an optical (light-pipe) cable.", read="partial"),
    F("opt-md-play", "MD/TAPE 1: PLAY (OPTICAL)", "DIGITAL SIGNAL / OPTICAL", [337, 2643], "optical (square) jack", "in",
      "Optical digital input from an MD (or other digital) recorder's output.", "Digital sound coming back from a MiniDisc recorder when you play a disc.", read="partial"),
    F("opt-md-rec", "MD/TAPE 1: REC (OPTICAL)", "DIGITAL SIGNAL / OPTICAL", [337, 2707], "optical (square) jack", "out",
      "Optical digital output to an MD (or other digital) recorder's input.", "The one digital OUTPUT here: sends digital sound to a MiniDisc recorder for recording.", read="partial"),
    F("opt-ld", "LD (OPTICAL)", "DIGITAL SIGNAL / OPTICAL", [337, 2772], "optical (square) jack", "in",
      "Optical digital audio input assigned to LD.", "Digital (PCM) sound input from a LaserDisc player over an optical cable.", read="partial"),
    F("opt-tvdbs", "TV/DBS (OPTICAL)", "DIGITAL SIGNAL / OPTICAL", [338, 2836], "optical (square) jack", "in",
      "Optical digital audio input assigned to TV/DBS.", "Digital sound input from a TV or satellite tuner over an optical cable.", read="partial"),
    F("opt-dvd", "DVD/VCR 3 (OPTICAL)", "DIGITAL SIGNAL / OPTICAL", [338, 2900], "optical (square) jack", "in",
      "Optical digital audio input assigned to DVD/VCR 3.", "Digital sound input from a DVD player over an optical cable.", read="partial"),
    F("lbl-digital", "DIGITAL SIGNAL", "DIGITAL SIGNAL", [357, 2959], "section label", None,
      "Label printed under the whole digital-jack block (coaxial + optical).", "Names the left-hand block of jacks: everything in it carries digital sound.", read="clear"),
    # ---------------- analogue audio ----------------
    F("gnd", "GND", "AUDIO SIGNAL", [439, 2321], "screw terminal", None,
      "Ground terminal for the turntable's earth lead.", "A screw for the thin earth wire that comes with a record player. Connecting it stops the loud hum a turntable otherwise makes.", read="partial"),
    F("phono", "PHONO", "AUDIO SIGNAL", [573, 2321], "RCA jack pair (R, L)", "in",
      "Phono MM input (2.5 mV / 47 kΩ per the specification page) to the RIAA equaliser.", "Input for a record player with a moving-magnet cartridge. It is about 60 times as sensitive as an ordinary line input (2.5 mV against 150 mV for full output, per the specification page), never plug a CD player in here.",
      jacks=[{"signal": "R", "at": [AR, 2321]}, {"signal": "L", "at": [AL, 2321]}]),
    F("cd", "[1] CD", "AUDIO SIGNAL", [573, 2385], "RCA jack pair (R, L)", "in",
      "Analogue line input, CD (150 mV / 47 kΩ).", "Ordinary stereo sound input from a CD player.",
      jacks=[{"signal": "R", "at": [AR, 2385]}, {"signal": "L", "at": [AL, 2385]}], labelNote="The boxed numbers 1–4 beside the audio jacks are Yamaha's connection-guide numbers (matching numbers on its other components)."),
    F("tuner", "[2] TUNER", "AUDIO SIGNAL", [573, 2450], "RCA jack pair (R, L)", "in",
      "Analogue line input, TUNER.", "Stereo sound input from a radio tuner.",
      jacks=[{"signal": "R", "at": [AR, 2450]}, {"signal": "L", "at": [AL, 2450]}]),
    F("md-play", "[3] PLAY: MD/TAPE 1", "AUDIO SIGNAL", [573, 2514], "RCA jack pair (R, L)", "in",
      "Analogue line input from recorder 1 (MD/TAPE 1) playback.", "Sound coming back from the first tape deck or MiniDisc recorder when it plays.",
      jacks=[{"signal": "R", "at": [AR, 2514]}, {"signal": "L", "at": [AL, 2514]}]),
    F("md-rec", "[4] REC: MD/TAPE 1", "AUDIO SIGNAL", [573, 2577], "RCA jack pair (R, L)", "out",
      "Analogue REC OUT to recorder 1 (150 mV / 1 kΩ).", "Sound sent out to the first tape deck or MiniDisc recorder for recording.",
      jacks=[{"signal": "R", "at": [AR, 2577]}, {"signal": "L", "at": [AL, 2577]}]),
    F("tape2-play", "[3] PLAY: TAPE 2", "AUDIO SIGNAL", [573, 2642], "RCA jack pair (R, L)", "in",
      "Analogue line input from recorder 2 (TAPE 2) playback; selected with the TAPE 2 MON button.", "Sound coming back from a second tape deck. The front-panel TAPE 2 MON button lets you listen to it.",
      jacks=[{"signal": "R", "at": [AR, 2642]}, {"signal": "L", "at": [AL, 2642]}]),
    F("tape2-rec", "[4] REC: TAPE 2", "AUDIO SIGNAL", [573, 2706], "RCA jack pair (R, L)", "out",
      "Analogue REC OUT to recorder 2.", "Sound sent out to the second tape deck for recording.",
      jacks=[{"signal": "R", "at": [AR, 2706]}, {"signal": "L", "at": [AL, 2706]}]),
    F("ext-main", "EXTERNAL DECODER INPUT: MAIN", "EXTERNAL DECODER INPUT", [574, 2771], "RCA jack pair (R, L)", "in",
      "Discrete 6-channel input: main L/R.", "Part of a six-jack input for an outboard surround decoder: here its main left and right outputs. Selected with the TAPE 2 MON / EXT. DECODER button.",
      read="partial", jacks=[{"signal": "R", "at": [542, 2771]}, {"signal": "L", "at": [607, 2771]}]),
    F("ext-sub", "EXTERNAL DECODER INPUT: SUB WOOFER", "EXTERNAL DECODER INPUT", [542, 2835], "RCA jack", "in",
      "Discrete 6-channel input: subwoofer (LFE).", "The external decoder's subwoofer (deep bass) output goes here.", read="partial"),
    F("ext-center", "EXTERNAL DECODER INPUT: CENTER", "EXTERNAL DECODER INPUT", [607, 2835], "RCA jack", "in",
      "Discrete 6-channel input: center.", "The external decoder's center-speaker output goes here.", read="partial"),
    F("ext-surround", "EXTERNAL DECODER INPUT: SURROUND", "EXTERNAL DECODER INPUT", [574, 2899], "RCA jack pair (R, L)", "in",
      "Discrete 6-channel input: surround L/R.", "The external decoder's two surround (rear) outputs go here.",
      read="poor", jacks=[{"signal": "R", "at": [542, 2899]}, {"signal": "L", "at": [607, 2899]}],
      note="The word beside this pair is printed white-on-black and is too filled-in to read with certainty; 'SURROUND' fits its length and the layout (MAIN / SUB WOOFER + CENTER / surround)."),
    # ---------------- audio/video ----------------
    F("av-ld", "LD", "AUDIO SIGNAL + VIDEO SIGNAL", [800, 2321], "RCA pair + video + S-video", "in",
      "LaserDisc input: analogue audio R/L, composite video, S-video.", "Picture and sound input from a LaserDisc player. Each video source has four jacks in a row: right and left sound, ordinary (composite) video and the higher-quality S-video.", jacks=avrow(0)),
    F("av-tvdbs", "TV/DBS", "AUDIO SIGNAL + VIDEO SIGNAL", [800, 2385], "RCA pair + video + S-video", "in",
      "TV / satellite input: audio R/L, composite video, S-video.", "Picture and sound input from a TV tuner or satellite receiver.", jacks=avrow(1)),
    F("av-vcr1-in", "VCR 1: IN", "AUDIO SIGNAL + VIDEO SIGNAL", [800, 2450], "RCA pair + video + S-video", "in",
      "VCR 1 playback input.", "Picture and sound coming from the first video recorder.", jacks=avrow(2)),
    F("av-vcr1-out", "VCR 1: OUT", "AUDIO SIGNAL + VIDEO SIGNAL", [800, 2514], "RCA pair + video + S-video", "out",
      "VCR 1 record output.", "Picture and sound sent to the first video recorder for recording.", jacks=avrow(3)),
    F("av-vcr2-in", "VCR 2: IN", "AUDIO SIGNAL + VIDEO SIGNAL", [800, 2577], "RCA pair + video + S-video", "in",
      "VCR 2 playback input.", "Picture and sound coming from the second video recorder.", jacks=avrow(4)),
    F("av-vcr2-out", "VCR 2: OUT", "AUDIO SIGNAL + VIDEO SIGNAL", [800, 2642], "RCA pair + video + S-video", "out",
      "VCR 2 record output.", "Picture and sound sent to the second video recorder for recording.", jacks=avrow(5)),
    F("av-dvd-in", "DVD/VCR 3: IN", "AUDIO SIGNAL + VIDEO SIGNAL", [800, 2706], "RCA pair + video + S-video", "in",
      "DVD player / VCR 3 input.", "Picture and sound coming from a DVD player (or a third video recorder).", jacks=avrow(6)),
    F("av-dvd-out", "DVD/VCR 3: OUT", "AUDIO SIGNAL + VIDEO SIGNAL", [800, 2771], "RCA pair + video + S-video", "out",
      "VCR 3 record output; its video jacks can be re-assigned as a second monitor output (SET MENU 10, VCR3 VIDEO OUT).", "Picture and sound sent to a third video recorder, or, if you choose so in the SET MENU, a second picture output for another TV.", jacks=avrow(7)),
    F("monitor-out", "MONITOR OUT", "VIDEO SIGNAL", [898, 2835], "video + S-video", "out",
      "Monitor output to the TV: composite video and S-video (1 Vp-p / 75 Ω).", "The picture output that goes to your television. If there is no picture from any source, this path and the video board are where to look.",
      jacks=[{"signal": "video (composite)", "at": [860, 2835]}, {"signal": "S video", "at": [937, 2835]}]),
    F("note-vcr3", "DVD / VCR 3 OUT CAN BE USED AS A SECOND MONITOR OUT, IF SELECTED BY SET MENU.", "VIDEO SIGNAL", [1049, 2770], "printed note box", None,
      "Note box joined by a line to the DVD/VCR 3 OUT video jacks; refers to SET MENU item 10 (VCR3 VIDEO OUT: REC OUT / MONITOR).", "A reminder printed on the panel: the DVD/VCR 3 output can double as a second TV output; set in the SET MENU (item 10).",
      read="poor", bbox=[989, 2741, 121, 59],
      note="Only the first line ('DVD / VCR 3 OUT') is clearly legible; the remaining three lines are read from word shapes and agree with SET MENU item 10 on manual page 5. Treat the exact wording as uncertain."),
    F("pal-ntsc", "PAL / NTSC (switch)", "VIDEO SIGNAL", [1029, 2868], "slide switch", None,
      "TV-standard selector. Present on this R, T drawing; the specification page gives NTSC/PAL for R, T models only.", "Sets which television system the amplifier's on-screen display and video circuits work in: PAL or NTSC. Only the General and China models have it, because they are sold in countries using either system.",
      read="poor", note="Two short words over a small slide switch; they read as 'PAL' and 'NTSC'. This part of the panel is not shown on the other models' (cropped) drawings.",
      beginnerSrc={"kind": "derived", "confidence": "medium", "basis": "switch legend on the drawing + 'Video Signal Type (R, T models) NTSC/PAL' on the specification page"}),
    # ---------------- speakers ----------------
    F("spk-caution", "SPEAKERS, CAUTION: SEE INSTRUCTION MANUAL FOR CORRECT SETTING.", "SPEAKERS", [1327, 2285], "printed caution", None,
      "Caution line under the SPEAKERS heading, pointing the user to the impedance-selector instructions.", "A warning printed on the panel: read the instructions before connecting speakers, because the IMPEDANCE SELECTOR must suit them.",
      read="poor", bbox=[1190, 2252, 280, 46], note="'SPEAKERS' and 'CAUTION' are legible; the rest of the line is read from word shapes."),
    F("spk-main", "MAIN (R, L)", "SPEAKERS", [1116, 2410], "binding posts (+/–) ×2", "out",
      "Main right and left speaker terminals (110 W + 110 W, 8 Ω).", "Screw terminals for the two main (front left and right) speakers. Red is +, black is –. A stray strand of wire bridging + and – here is one of the commonest causes of a blown output stage.",
      jacks=[{"signal": "R +", "at": [1060, 2366]}, {"signal": "R –", "at": [1060, 2455]}, {"signal": "L +", "at": [1174, 2366]}, {"signal": "L –", "at": [1174, 2455]}]),
    F("spk-center", "CENTER (A, B)", "SPEAKERS", [1435, 2410], "binding posts (+/–) ×2", "out",
      "Two sets of center-speaker terminals, A and B, fed from the single center amplifier (110 W) through the A+B / A OR B switch.", "Terminals for the center speaker (dialogue). There are two sets, A and B, so that two center speakers, for example one above and one below the screen, can be used.",
      jacks=[{"signal": "A +", "at": [1377, 2366]}, {"signal": "A –", "at": [1377, 2455]}, {"signal": "B +", "at": [1492, 2366]}, {"signal": "B –", "at": [1492, 2455]}]),
    F("spk-center-sw", "A+B / A OR B (center speaker switch)", "SPEAKERS", [1576, 2365], "slide switch", None,
      "Slide switch beside the CENTER terminals, positions marked 'A+B' and 'A OR B'.", "Tells the amplifier whether two center speakers (A+B) or just one (A or B) are connected.",
      read="partial"),
    F("spk-front", "FRONT (R, L)", "SPEAKERS", [1116, 2585], "binding posts (+/–) ×2", "out",
      "Front-effect speaker terminals (35 W + 35 W, 8 Ω).", "Terminals for the two extra 'front effect' speakers that Yamaha's sound-field programs use. These channels are much less powerful (35 W) than the others.",
      jacks=[{"signal": "R +", "at": [1060, 2541]}, {"signal": "R –", "at": [1060, 2629]}, {"signal": "L +", "at": [1174, 2541]}, {"signal": "L –", "at": [1174, 2629]}]),
    F("spk-rear", "REAR (SURROUND) (R, L)", "SPEAKERS", [1435, 2585], "binding posts (+/–) ×2", "out",
      "Rear / surround speaker terminals (110 W + 110 W, 8 Ω). '(SURROUND)' is printed under the pair.", "Terminals for the two rear (surround) speakers.",
      read="partial", jacks=[{"signal": "R +", "at": [1377, 2541]}, {"signal": "R –", "at": [1377, 2629]}, {"signal": "L +", "at": [1492, 2541]}, {"signal": "L –", "at": [1492, 2629]}]),
    # ---------------- coupler / pre-out ----------------
    F("pre-main", "COUPLER, MAIN CH: PRE OUT / MAIN IN", "COUPLER", [1262, 2797], "RCA jacks ×4 (L upper, R lower)", "out + in",
      "Main-channel preamp outputs and power-amp inputs, normally bridged by U-shaped coupler bars. PRE OUT 1 V / 1.2 kΩ; MAIN IN 1.0 V / 47 kΩ (specification page).", "Two pairs of jacks joined by small metal jumpers. The jumpers carry the signal from the preamplifier half of the unit (PRE OUT) into its main power amplifiers (MAIN IN). If a jumper is missing or loose, that main channel is silent, a classic 'no sound' fault that needs no repair. For testing, pulling the jumpers lets you feed a signal straight into the power amplifier.",
      jacks=[{"signal": "PRE OUT L", "at": [1231, 2764]}, {"signal": "PRE OUT R", "at": [1231, 2829]}, {"signal": "MAIN IN L", "at": [1294, 2764]}, {"signal": "MAIN IN R", "at": [1294, 2829]}],
      note="'COUPLER' is the heading printed above this block."),
    F("pre-center", "CENTER: OUT / OUT + IN", "COUPLER", [1378, 2797], "RCA jacks ×3", "out + in",
      "Three jacks inside an L-shaped outline: an upper OUT (spare center pre-out) and a lower OUT/IN pair (center pre-out bridged to the center power-amp input). The block diagram (manual pages 40–41) confirms: Q307 → two CENTER output jacks in parallel, one of them coupled to the center power-amplifier input jack.", "The center channel has the same out-and-back-in jumper arrangement as the main channels (lower two jacks), plus one extra output jack (upper) for feeding another amplifier.",
      read="partial", jacks=[{"signal": "CENTER OUT (upper)", "at": [1357, 2764]}, {"signal": "CENTER OUT (lower, coupler)", "at": [1357, 2829]}, {"signal": "CENTER IN (lower, coupler)", "at": [1421, 2829]}],
      whatSrc={"kind": "derived", "confidence": "high", "basis": "partition lines and OUT/IN legends on the drawing, cross-checked with the block diagram on pdf page 41 (CENTER: two output jacks from Q307, one linked to the power-amplifier input jack)"}),
    F("pre-sub", "SUBWOOFER: MONO / SPLIT", "COUPLER", [1453, 2764], "RCA jacks ×3", "out",
      "Subwoofer line outputs: one MONO jack (4.0 V / 1.2 kΩ) and a SPLIT L/R pair (2.0 V / 1.2 kΩ), low-pass filtered at 90 Hz, 24 dB/oct.", "Outputs for powered subwoofers: one combined (MONO) jack, or a left/right pair (SPLIT) if you run two subwoofers. There is no subwoofer power amplifier inside the DSP-A1.",
      read="partial", jacks=[{"signal": "MONO", "at": [1421, 2764]}, {"signal": "SPLIT L", "at": [1485, 2764]}, {"signal": "SPLIT R", "at": [1485, 2829]}]),
    F("pre-front", "FRONT (pre out)", "COUPLER", [1550, 2797], "RCA jack pair (L upper, R lower)", "out",
      "Front-effect channel pre-outs (1 V / 1.2 kΩ).", "Line outputs of the two front-effect channels, for an external amplifier.",
      read="partial", jacks=[{"signal": "L", "at": [1550, 2764]}, {"signal": "R", "at": [1550, 2829]}]),
    F("pre-rear", "REAR (SURROUND) (pre out)", "COUPLER", [1615, 2797], "RCA jack pair (L upper, R lower)", "out",
      "Rear/surround channel pre-outs (1 V / 1.2 kΩ).", "Line outputs of the two rear (surround) channels, for an external amplifier.",
      read="partial", jacks=[{"signal": "L", "at": [1615, 2764]}, {"signal": "R", "at": [1615, 2829]}]),
    # ---------------- licence texts ----------------
    F("lic-dts", "MANUFACTURED UNDER LICENSE FROM DTS TECHNOLOGY LLC. ...", "printed text", [905, 2925], "printed licence text", None,
      "Five-line DTS licence statement printed on the panel under the video jacks (same wording as on the specification page).", "Legal small print about the DTS decoder.",
      read="poor", bbox=[718, 2888, 385, 76], note="Legible only in outline; the first line and the words 'DTS' and 'LLC. ALL RIGHTS RESERVED.' can be made out. Full wording is on the specification page (specs.json → legal)."),
    F("lic-dolby", "MANUFACTURED UNDER LICENSE FROM DOLBY LABORATORIES LICENSING CORPORATION. ...", "printed text", [1355, 2922], "printed licence text", None,
      "Four-line Dolby licence statement printed under the COUPLER jacks.", "Legal small print about the Dolby decoders.",
      read="poor", bbox=[1146, 2890, 420, 62], note="Legible only in outline. Full wording is on the specification page (specs.json → legal)."),
    # ---------------- mains side ----------------
    F("power-cord", "(power cord entry)", "mains", [1775, 2305], "captive mains lead + strain relief", "in",
      "Captive AC power cord and its strain-relief bushing; unlabelled on this drawing (marked 'MAINS' on the A, B and G drawings).", "Where the mains lead enters the amplifier. Everything connected to it inside is at mains voltage.", read="clear"),
    F("impedance-selector", "IMPEDANCE SELECTOR: SET BEFORE POWER ON", "IMPEDANCE SELECTOR", [2027, 2297], "slide switch", None,
      "Two-position slide switch that changes the power-amplifier operating condition for low- or normal-impedance speakers; two printed tables give the minimum speaker impedance for each position (see `impedanceSelector`).", "A switch that matches the amplifier to your speakers' impedance (how hard they are to drive). It must only be moved with the amplifier switched off; see the WARNING on manual page 2.",
      read="partial", bbox=[1929, 2257, 213, 245]),
    F("rating-plate", "YAMAHA MODEL NO. DSP-A1 / 110/120/220/240 VOLTS / 450 WATTS 50/60Hz ~ / YAMAHA CORPORATION / MADE IN JAPAN", "mains", [1797, 2560], "rating plate (printed)", None,
      "Rating legend printed on the panel. A square-in-square (double-insulation, Class II) symbol is drawn to its right.", "The electrical rating: which mains voltages this version accepts and how much power it draws.",
      read="partial", bbox=[1675, 2507, 290, 108], uncertain=True,
      note="The wattage reads '4?0 WATTS': first digit clearly a 4, middle digit 5, 6 or 8 (best reading 450). This does NOT match the specification page, which gives 500W for the R, T models. The model number is drawn as 'DSP-A' with the last character lost."),
    F("serial-plate", "(serial number plate)", "mains", [2044, 2599], "hatched plate", None,
      "Hatched rectangle with an illegible code (reads roughly 'V?91990-C R'), the position of the serial-number label.", "Where the serial-number label is stuck.", read="poor", bbox=[1944, 2581, 201, 37]),
    F("voltage-selector", "VOLTAGE SELECTOR", "VOLTAGE SELECTOR", [1774, 2732], "rotary voltage selector", None,
      "Mains-voltage selector (110 / 120 / 220 / 240 V per the rating plate and specification page). R, T models only.", "Sets the amplifier for the local mains voltage. ALWAYS check it before plugging in a General or China model: set to 110/120 V and plugged into 220–240 V, the amplifier will be destroyed at once. Change it only with the mains plug pulled out.",
      read="partial", note="The heading 'VOLTAGE SELECTOR' is legible; the numbers on the selector itself are not.",
      beginnerSrc={"kind": "general", "confidence": "high", "basis": "function of a mains voltage selector; voltages from the rating plate and specification page"}),
    F("outlets-switched", "AC OUTLETS: SWITCHED (×2), 100W MAX. TOTAL", "AC OUTLETS", [1956, 2732], "mains outlets, flat two-blade type ×2", "out",
      "Two switched convenience outlets, 100 W max. total (matches the specification page for C, R, T models).", "Two mains sockets for other equipment that switch on and off with the amplifier. Together they may supply at most 100 W.",
      read="partial", jacks=[{"signal": "switched outlet 1", "at": [1910, 2732]}, {"signal": "switched outlet 2", "at": [2002, 2732]}]),
    F("outlet-unswitched", "AC OUTLETS: UNSWITCHED (×1), 200W MAX.", "AC OUTLETS", [2095, 2732], "mains outlet, flat two-blade type", "out",
      "One unswitched convenience outlet. The specification page gives 200W max. total for R, T models.", "A mains socket that is live whenever the amplifier is plugged in, even in standby.",
      read="poor", note="The first digit of the wattage under this outlet is not legible on the drawing ('?00W MAX.'); 200 is taken from the specification page."),
]

# ---------------------------------------------------------------------------------------------------------------
IMP_ROWS = lambda a, ab, aorb, r, f, unc: [
    {"channel": "MAIN", "min": a, "asRead": f"MAIN : {a}MIN./SPEAKER"},
    {"channel": "CENTER A+B", "min": ab, "asRead": f"CENTER A+B : {ab}MIN./SPEAKER"},
    {"channel": "CENTER A OR B", "min": aorb, "asRead": f"A OR B : {aorb}MIN./SPEAKER"},
    {"channel": "REAR", "min": r, "asRead": f"REAR : {r}MIN./SPEAKER"},
    dict({"channel": "FRONT EFFECT", "min": f, "asRead": f"FRONT EFFECT : {f}MIN./SPEAKER"}, **unc),
]

impedance = {
    "label": "IMPEDANCE SELECTOR",
    "sublabel": "SET BEFORE POWER ON",
    "type": "two-position slide switch on the rear panel, top right (all models)",
    "tables": [
        {"position": "left (first table, drawn directly under the switch)", "bbox": [1937, 2337, 168, 69], "pdfPage": 3,
         "rows": IMP_ROWS("4Ω", "4Ω", "4Ω", "4Ω", "6Ω", {"asRead": "FRONT EFFECT : [6 or 8]ΩMIN./SPEAKER", "scanUncertain": True, "scanNote": "On the service-manual scan the first digit is a closed round shape (6 or 8), clearly different from the '4' of the four rows above; 6 and 8 cannot be told apart in this scan.", "minResolvedBy": {"kind": "external", "url": "https://data.yamaha.com/files/download/other_assets/6/313916/DSP-A1.pdf#page=22", "localCopy": "work/tmp/T22a-pages/om/DSP-A1_om.pdf", "confidence": "high", "text": "Yamaha's DSP-A1 owner's manual (printed page 20, impedance selector labels) prints FRONT EFFECT : 6ΩMIN. /SPEAKER for this switch position and 8ΩMIN. /SPEAKER for the other."}}),
         "meaning": "The low-impedance position: main, center and rear speakers of 4 Ω or more may be used."},
        {"position": "right (second table, joined to the switch by the longer line)", "bbox": [1964, 2419, 169, 69], "pdfPage": 3,
         "rows": IMP_ROWS("8Ω", "4Ω", "8Ω", "8Ω", "8Ω", {}),
         "meaning": "The normal position: main, single-center, rear and front-effect speakers of 8 Ω or more."},
    ],
    "uncertain": True,
    "note": ("The two tables are printed in lettering about 7 px high and are largely filled in by the 1-bit scan. What is certain: the row "
             "names (MAIN / CENTER A+B / A OR B / REAR / FRONT EFFECT), the form 'nΩMIN./SPEAKER', and, by the shape of the first digit, "
             "which rows start with a '4' (open, slanted top) and which with a closed round digit (6 or 8). The figures given here are that "
             "reading from the largest copy (R, T drawing, pdf page 3) at pixel level; the five other drawings carry the same label at lower "
             "resolution and do not contradict it. Treat every figure as needing confirmation against the label on a real unit or the "
             "owner's manual before relying on it. The one figure the scan could not settle (FRONT EFFECT in the left position, 6 or 8) is resolved "
             "as 6 Ω by Yamaha's owner's manual (printed page 20), which also confirms 8 Ω for the right position; the scan reading is kept in asRead / scanNote."),
    "beginner": ("Speakers are rated by impedance in ohms (Ω): the lower the number, the more current the amplifier must supply for the same "
                 "loudness. This switch tells the amplifier which kind of speaker it is driving so that it stays within safe limits; with the "
                 "wrong setting the amplifier can overheat or shut itself down to protect itself when played loud. The label gives the lowest "
                 "impedance allowed for each speaker position in each switch position. 'CENTER A+B' applies when two center speakers are "
                 "connected, 'A OR B' when only one is."),
    "beginnerSrc": {"kind": "general", "confidence": "medium", "basis": "general amplifier practice; the manual prints only the label and the WARNING"},
    "technician": "Changing the selector alters the power-amplifier supply/operating condition; it must not be switched with power applied (WARNING, manual page 2). For how the switch is wired see the main-amplifier/power-supply schematic.",
    "technicianSrc": {"kind": "derived", "confidence": "low", "basis": "function inferred from the label and the warning only; not traced on the schematic by this task"},
    "src": src(3, "1", [1929, 2257, 213, 245]),
}

# ---------------------------------------------------------------------------------------------------------------
CAPTION_BBOX = {"RT": [222, 2105, 296, 53], "U": [240, 399, 262, 46], "B": [1322, 406, 264, 46], "C": [234, 1308, 264, 46],
                "G": [1316, 1312, 264, 46], "A": [234, 2240, 262, 46]}


def P(pid, models, caption, page, mpage, bbox, coverage, differences, plate, features, **extra):
    d = {"id": pid, "models": models, "caption": caption, "captionBbox": CAPTION_BBOX[pid], "pdfPage": page, "manualPage": mpage, "bbox": bbox,
         "coverage": coverage, "differences": differences,
         "differencesSrc": {"kind": "derived", "confidence": "high", "basis": "comparison of the six rear-panel drawings with each other and with the Power Supply / AC Outlets lines of the specification page"},
         "ratingPlate": plate, "features": features, "src": src(page, mpage, bbox)}
    d.update(extra)
    return d


def f4(label, at, what, beginner=None, read="partial", **extra):
    d = {"label": label, "at": at, "what": what, "read": read}
    if beginner:
        d["beginner"] = beginner
        d["beginnerSrc"] = {"kind": "general", "confidence": "high"}
    if read == "poor":
        d["uncertain"] = True
    d.update(extra)
    return d


COMMON4 = "The left part of the panel (all signal jacks and the MAIN/FRONT speaker terminals) is cut off in this drawing; only the right-hand part is shown, from the CENTER/REAR speaker terminals and the COUPLER jacks to the right edge. The visible jacks are the same as on the R, T drawing."
PLATE_NOTE_450 = "Wattage reads '4?0 WATTS' (first digit a 4; middle digit 5, 6 or 8; best reading 450). The specification page gives 500W for this model: unresolved discrepancy between the drawing and the table."

panels = [
    P("RT", ["R", "T"], "▼ R, T models", 3, "1", [222, 2195, 1990, 845],
      "Complete rear panel: the only drawing that shows every jack.",
      "General (R) and China (T) models. Multi-voltage: a rotary VOLTAGE SELECTOR (110/120/220/240 V) sits to the left of the AC outlets, no other model has one. Three flat-blade AC OUTLETS: two SWITCHED (100W MAX. TOTAL) and one UNSWITCHED (200 W per the specification page). A PAL/NTSC slide switch beside the video jacks (these models handle both TV standards). Rating legend '110/120/220/240 VOLTS … 50/60Hz' with the double-insulation symbol. No safety-agency caution labels and no interference-compliance notice. The power cord is not marked 'MAINS'.",
      {"lines": ["YAMAHA  MODEL NO. DSP-A1", "110/120/220/240 VOLTS", "450 WATTS  50/60Hz ~", "YAMAHA CORPORATION", "MADE IN JAPAN"], "symbols": ["square-in-square (Class II, double insulation)"],
       "bbox": [1675, 2507, 290, 108], "uncertain": True, "note": PLATE_NOTE_450 + " The model number is drawn as 'DSP-A' with the final character lost."},
      rt_features,
      technician="Jack complement (analogue): PHONO (MM) + GND, CD, TUNER, MD/TAPE 1 PLAY/REC, TAPE 2 PLAY/REC; A/V: LD, TV/DBS, VCR 1 IN/OUT, VCR 2 IN/OUT, DVD/VCR 3 IN/OUT, MONITOR OUT, each with composite and S-video; 6-ch EXTERNAL DECODER INPUT. Digital: AC-3 RF (LD); coaxial CD, TV/DBS, DVD/VCR 3; optical CD, MD/TAPE 1 PLAY, MD/TAPE 1 REC (out), LD, TV/DBS, DVD/VCR 3. Speakers: MAIN L/R, CENTER A/B (A+B / A OR B switch), FRONT (effect) L/R, REAR L/R. Line level: MAIN PRE OUT/MAIN IN couplers, CENTER OUT + OUT/IN coupler, SUBWOOFER MONO + SPLIT L/R, FRONT and REAR pre-outs.",
      technicianSrc={"kind": "derived", "confidence": "medium", "basis": "labels read from the R, T drawing (see each feature's `read` grade)"}),

    P("U", ["U"], "▼ U model", 4, "2", [345, 478, 840, 745], COMMON4,
      "U.S.A. model. Single voltage, 120 V 60 Hz: NO voltage selector. A 'CAUTION: RISK OF ELECTRIC SHOCK, DO NOT OPEN' label with lightning-flash and exclamation triangles under the power cord; French 'ATTENTION' and English 'WARNING' (rain or moisture) texts to the left of the outlets; a round approval mark (UL listing position) under the impedance selector. Three flat-blade AC OUTLETS marked 120V 60Hz: two SWITCHED, 120W MAX. TOTAL, and one UNSWITCHED, 180W MAX. An FCC Part 15 compliance notice is boxed under the outlets. Rating plate: 120 VOLTS, 500 WATTS, 60 Hz (no double-insulation symbol drawn).",
      {"lines": ["YAMAHA  MODEL NO. DSP-A1", "120 VOLTS  500 WATTS", "60 Hz", "YAMAHA CORPORATION", "MADE IN JAPAN"], "bbox": [729, 740, 201, 89], "note": "Agrees with the specification page (AC 120V, 60Hz; 500W)."},
      [
          f4("IMPEDANCE SELECTOR: SET BEFORE POWER ON", [1030, 636], "Impedance selector switch and its two tables (same label as R, T).", bbox=[942, 533, 176, 207]),
          f4("(power cord entry)", [824, 558], "Captive mains lead; no 'MAINS' marking on this model.", read="clear"),
          f4("CAUTION: RISK OF ELECTRIC SHOCK, DO NOT OPEN", [845, 665], "Caution label: lightning-flash triangle and exclamation-mark triangle above the word CAUTION and two small lines.", "The standard North American shock warning: there are dangerous voltages inside and no parts a user should touch.", read="poor", bbox=[789, 615, 113, 100], note="'CAUTION' is legible; the two small lines are read from word shapes (standard wording)."),
          f4("ATTENTION: RISQUE DE CHOC ELECTRIQUE, NE PAS OUVRIR / WARNING: TO REDUCE THE RISK OF FIRE OR ELECTRIC SHOCK, DO NOT EXPOSE THIS APPLIANCE TO RAIN OR MOISTURE.", [790, 942], "Block of warning text left of the outlets: a French ATTENTION paragraph followed by an English WARNING paragraph.", "Do not open (shock risk) and keep the amplifier away from rain and damp.", read="poor", bbox=[729, 886, 140, 112], note="'ATTENTION', 'WARNING', 'TO REDUCE THE RISK', 'SHOCK', 'THIS APPLIANCE TO RAIN OR MOISTURE' are legible; the rest is read from word shapes."),
          f4("(approval mark)", [993, 775], "Hatched round mark under the impedance selector: the position of the safety-listing (UL) mark.", read="poor"),
          f4("(serial number plate)", [1036, 821], "Hatched rectangle with an illegible code.", read="poor", bbox=[955, 806, 163, 31]),
          f4("AC OUTLETS, SWITCHED (×2): 120V 60Hz, 120W MAX. TOTAL", [963, 931], "Two switched flat-blade outlets.", "Two mains sockets that switch with the amplifier; 120 W in total.", jacks=[{"signal": "switched outlet 1", "at": [925, 931]}, {"signal": "switched outlet 2", "at": [1001, 931]}], note="Wattage digits are small; '120W' agrees with the specification page (U model: 120W max. total)."),
          f4("AC OUTLETS, UNSWITCHED (×1): 120V 60Hz, 180W MAX.", [1078, 931], "One unswitched flat-blade outlet.", "A mains socket that is always live while the amplifier is plugged in; 180 W.", note="'180W' agrees with the specification page (U, C models: 180W max. total)."),
          f4("THIS DEVICE COMPLIES WITH PART 15 OF THE FCC RULES. OPERATION IS SUBJECT TO THE FOLLOWING TWO CONDITIONS: (1) THIS DEVICE MAY NOT CAUSE HARMFUL INTERFERENCE, AND (2) THIS DEVICE MUST ACCEPT ANY INTERFERENCE RECEIVED, INCLUDING INTERFERENCE THAT MAY CAUSE UNDESIRED OPERATION.", [975, 1060], "Boxed five-line FCC compliance statement under the outlets.", "A legal statement that the amplifier's digital circuits meet the U.S. radio-interference rules.", read="poor", bbox=[833, 1028, 283, 63], note="Five lines, legible only in outline ('PART 15 OF THE FCC RULES', '(1)', '(2)' can be made out); the wording given is the standard FCC Part 15 statement that the word shapes fit."),
          f4("SPEAKERS: CENTER A / B, REAR (SURROUND); A+B / A OR B switch", [540, 700], "Center and rear speaker terminals and the center-speaker switch, as on R, T.", bbox=[425, 560, 300, 330]),
          f4("COUPLER: MAIN CH PRE OUT / MAIN IN, CENTER OUT / OUT+IN, SUBWOOFER MONO / SPLIT, FRONT, REAR (SURROUND)", [530, 965], "Pre-out / main-in jack block, as on R, T (left edge cut off).", bbox=[345, 882, 380, 165]),
      ]),

    P("B", ["B"], "▼ B model", 4, "2", [1425, 487, 815, 735], COMMON4,
      "British model. Single voltage, 230 V 50 Hz: no voltage selector. Power cord marked 'MAINS'. Only ONE AC outlet, SWITCHED, 100W MAX., drawn as a stylised socket outline (two small rectangular slots either side of a larger one), in a large box headed 'AC OUTLET' (singular). The mechanical parts list gives this outlet for B as ref 13 VJ775000 AC OUTLET 2P (two-pole); the drawing does not establish a third (earth) contact or compatibility with a British mains plug. No unswitched outlet. One hatched round approval mark to the left of the outlet box. No caution triangles, no warning texts, no compliance notice. Rating plate: 230 VOLTS, 50 Hz, with the double-insulation symbol.",
      {"lines": ["YAMAHA  MODEL NO. DSP-A1", "230 VOLTS  450 WATTS", "50 Hz", "YAMAHA CORPORATION", "MADE IN JAPAN"], "symbols": ["square-in-square (Class II, double insulation)"], "bbox": [1792, 744, 240, 90], "uncertain": True, "note": PLATE_NOTE_450},
      [
          f4("IMPEDANCE SELECTOR: SET BEFORE POWER ON", [2096, 640], "Impedance selector switch and its two tables (same label as R, T).", bbox=[2007, 537, 180, 207]),
          f4("MAINS", [1878, 631], "Word printed under the power-cord entry.", "British/European wording for the mains (AC power) lead.", read="partial"),
          f4("(serial number plate)", [2102, 825], "Hatched rectangle with an illegible code.", read="poor", bbox=[2019, 810, 168, 31]),
          f4("AC OUTLET, SWITCHED (×1): 100W MAX.", [2051, 936], "Single switched two-pole convenience outlet (mechanical parts list ref 13, VJ775000 AC OUTLET 2P, (B)); 100 W maximum.", "One mains socket that switches with the amplifier; 100 W at most. Do not assume it is a standard British socket or that it has an earth contact.", bbox=[1951, 849, 235, 213], note="'100W MAX.' agrees with the specification page (A, B, G models: 100W max. total). Outlet type from the mechanical parts list (pdfPage 82, ref 13: VJ775000 AC OUTLET 2P (B)); the stylised panel drawing shows no connector standard."),
          f4("(approval mark)", [1869, 1031], "Hatched round mark between the COUPLER jacks and the outlet box.", read="poor"),
          f4("SPEAKERS: CENTER A / B, REAR (SURROUND); A+B / A OR B switch", [1600, 700], "Center and rear speaker terminals and the center-speaker switch, as on R, T.", bbox=[1488, 560, 300, 330]),
          f4("COUPLER: MAIN CH PRE OUT / MAIN IN, CENTER OUT / OUT+IN, SUBWOOFER MONO / SPLIT, FRONT, REAR (SURROUND)", [1600, 965], "Pre-out / main-in jack block, as on R, T (left edge cut off).", bbox=[1428, 885, 360, 165]),
      ]),

    P("C", ["C"], "▼ C model", 4, "2", [345, 1397, 838, 735], COMMON4,
      "Canadian model. Like the U model (120 V 60 Hz, no voltage selector, caution triangles, ATTENTION/WARNING texts, three flat-blade outlets) but bilingual: the speaker caution line is printed in English and French ('ATTENTION …'), and 'SELECTEUR D'IMPEDANCE' is printed under the impedance-selector box. Rating plate adds a VA figure: 120 VOLTS, 500 WATTS, 650 VA, 60 Hz. Outlets: two SWITCHED, 100W MAX. TOTAL, and one UNSWITCHED, 180W MAX., each with a third line that appears to give a current limit. A round approval mark (CSA position) under the impedance selector. Instead of the FCC notice, a boxed bilingual Canadian 'Class B digital apparatus' interference notice.",
      {"lines": ["YAMAHA  MODEL NO. DSP-A1", "120 VOLTS  500 WATTS", "650 VA  60 Hz", "YAMAHA CORPORATION", "MADE IN JAPAN"], "bbox": [719, 1651, 200, 88], "note": "Agrees with the specification page (AC 120V, 60Hz; 500W, 650VA)."},
      [
          f4("IMPEDANCE SELECTOR: SET BEFORE POWER ON / SELECTEUR D'IMPEDANCE", [1018, 1546], "Impedance selector switch and tables, with the French name printed under the box.", bbox=[930, 1445, 176, 210], note="'SELECTEUR D'IMPEDANCE' is legible under the box."),
          f4("CAUTION: SEE INSTRUCTION MANUAL … / ATTENTION: … (French)", [476, 1464], "Bilingual speaker caution line under the SPEAKERS heading.", read="poor", bbox=[346, 1455, 262, 20], note="Only 'ATTENTION' is legible; the French sentence is not readable."),
          f4("(power cord entry)", [816, 1468], "Captive mains lead; no 'MAINS' marking.", read="clear"),
          f4("CAUTION: RISK OF ELECTRIC SHOCK, DO NOT OPEN", [833, 1575], "Caution label with lightning-flash and exclamation triangles, as on the U model.", "The standard North American shock warning.", read="poor", bbox=[777, 1525, 113, 100]),
          f4("ATTENTION: RISQUE DE CHOC ELECTRIQUE, NE PAS OUVRIR / WARNING: TO REDUCE THE RISK OF FIRE OR ELECTRIC SHOCK, DO NOT EXPOSE THIS APPLIANCE TO RAIN OR MOISTURE.", [786, 1850], "French ATTENTION and English WARNING texts left of the outlets, as on the U model.", "Do not open (shock risk) and keep the amplifier away from rain and damp.", read="poor", bbox=[719, 1794, 134, 113]),
          f4("(approval mark)", [980, 1683], "Hatched round mark under the impedance selector: the position of the Canadian safety-approval (CSA) mark.", read="poor"),
          f4("(serial number plate)", [1024, 1730], "Hatched rectangle with an illegible code.", read="poor", bbox=[943, 1715, 162, 30]),
          f4("AC OUTLETS, SWITCHED (×2): 120V 60Hz, 100W MAX. TOTAL (+ a third line, probably a current limit)", [952, 1834], "Two switched flat-blade outlets with a three-line rating.", "Two mains sockets that switch with the amplifier; 100 W in total.", read="poor", jacks=[{"signal": "switched outlet 1", "at": [914, 1834]}, {"signal": "switched outlet 2", "at": [990, 1834]}], note="Three tiny lines under the outlets; '100W MAX. TOTAL' is taken with the specification page (C, R, T models: 100W max. total). The third line is illegible (it has the shape of '?.?A MAX. TOTAL')."),
          f4("AC OUTLETS, UNSWITCHED (×1): 120V 60Hz, 180W MAX. (+ a third line, probably a current limit)", [1066, 1834], "One unswitched flat-blade outlet with a three-line rating.", "A mains socket that is always live; 180 W.", read="poor", note="'180W' is taken with the specification page (U, C models: 180W max. total); the third line is illegible."),
          f4("THIS CLASS B DIGITAL APPARATUS MEETS ALL REQUIREMENTS OF THE CANADIAN INTERFERENCE-CAUSING EQUIPMENT REGULATIONS. / CET APPAREIL NUMERIQUE DE LA CLASSE B RESPECTE TOUTES LES EXIGENCES DU REGLEMENT SUR LE MATERIEL BROUILLEUR DU CANADA.", [919, 1971], "Boxed four-line bilingual Canadian interference notice under the outlets.", "A legal statement (English and French) that the amplifier meets Canada's radio-interference rules.", read="poor", bbox=[716, 1945, 407, 53], note="Partly legible ('THIS CLASS B DIGITAL APPARATUS MEETS ALL REQUIREMENTS OF THE CANADIAN INTERFERENCE-CAUSING EQUIPMENT REGULATIONS.' and 'DU CANADA.' can be made out); the French lines are read from word shapes and are the standard wording."),
          f4("SPEAKERS: CENTER A / B, REAR (SURROUND); A+B / A OR B switch", [530, 1610], "Center and rear speaker terminals and the center-speaker switch, as on R, T.", bbox=[415, 1470, 300, 330]),
          f4("COUPLER: MAIN CH PRE OUT / MAIN IN, CENTER OUT / OUT+IN, SUBWOOFER MONO / SPLIT, FRONT, REAR (SURROUND)", [530, 1873], "Pre-out / main-in jack block, as on R, T (left edge cut off).", bbox=[345, 1792, 370, 170]),
      ]),

    P("G", ["G"], "▼ G model", 4, "2", [1405, 1400, 835, 735], COMMON4,
      "European model. Single voltage, 230 V 50 Hz: no voltage selector. Power cord marked 'MAINS'. A wide cross-hatched label is drawn between the cord and the rating plate (its content is not legible). Only ONE AC outlet, SWITCHED, 100W MAX., drawn as a continental two-round-pin socket in a box headed 'AC OUTLET'. A cluster of hatched round approval marks left of the outlet box. No unswitched outlet, no warning texts, no compliance notice. Rating plate: 230 VOLTS, 50 Hz, with the double-insulation symbol.",
      {"lines": ["YAMAHA  MODEL NO. DSP-A1", "230 VOLTS  450 WATTS", "50 Hz", "YAMAHA CORPORATION", "MADE IN JAPAN"], "symbols": ["square-in-square (Class II, double insulation)"], "bbox": [1785, 1663, 240, 90], "uncertain": True, "note": PLATE_NOTE_450},
      [
          f4("IMPEDANCE SELECTOR: SET BEFORE POWER ON", [2088, 1559], "Impedance selector switch and its two tables (same label as R, T).", bbox=[1999, 1457, 180, 205]),
          f4("MAINS", [1937, 1479], "Word printed beside the power-cord entry.", "The mains (AC power) lead.", read="partial"),
          f4("(cross-hatched label)", [1888, 1576], "Wide cross-hatched rectangle under the power cord; some marking is drawn inside it but nothing can be read.", read="poor", bbox=[1779, 1534, 218, 85], note="Content illegible: possibly a caution/approval label specific to the European model."),
          f4("(serial number plate)", [2094, 1741], "Hatched rectangle with an illegible code.", read="poor", bbox=[2010, 1726, 170, 31]),
          f4("AC OUTLET, SWITCHED (×1): 100W MAX.", [2043, 1851], "Single switched outlet, two round pins (continental European pattern).", "One mains socket that switches with the amplifier; 100 W at most.", bbox=[1942, 1766, 235, 215], note="'100W MAX.' agrees with the specification page (A, B, G models: 100W max. total)."),
          f4("(approval marks)", [1852, 1930], "Group of hatched round marks between the COUPLER jacks and the outlet box (positions of national safety-approval marks).", read="poor", bbox=[1820, 1868, 66, 124]),
          f4("SPEAKERS: CENTER A / B, REAR (SURROUND); A+B / A OR B switch", [1600, 1610], "Center and rear speaker terminals and the center-speaker switch, as on R, T.", bbox=[1480, 1478, 300, 330]),
          f4("COUPLER: MAIN CH PRE OUT / MAIN IN, CENTER OUT / OUT+IN, SUBWOOFER MONO / SPLIT, FRONT, REAR (SURROUND)", [1595, 1885], "Pre-out / main-in jack block, as on R, T (left edge cut off).", bbox=[1408, 1803, 370, 172]),
      ]),

    P("A", ["A"], "▼ A model", 4, "2", [333, 2320, 840, 750], COMMON4,
      "Australian model. Single voltage, 240 V 50 Hz: no voltage selector. Power cord marked 'MAINS'. Only ONE AC outlet, SWITCHED, 100W MAX., drawn as a large round Australian socket with two slanted flat pins, in a box headed 'AC OUTLET'. A small label with a tick-in-circle mark and 'N89' (Australian compliance mark and supplier code) sits left of the outlet; the serial-number plate is directly above it, under the rating plate. No unswitched outlet, no warning texts. Rating plate: 240 VOLTS, 50 Hz, with the double-insulation symbol.",
      {"lines": ["YAMAHA  MODEL NO. DSP-A1", "240 VOLTS  450 WATTS", "50 Hz", "YAMAHA CORPORATION", "MADE IN JAPAN"], "symbols": ["square-in-square (Class II, double insulation)"], "bbox": [709, 2571, 235, 90], "uncertain": True, "note": PLATE_NOTE_450},
      [
          f4("IMPEDANCE SELECTOR: SET BEFORE POWER ON", [1008, 2480], "Impedance selector switch and its two tables (same label as R, T).", bbox=[921, 2376, 175, 208]),
          f4("MAINS", [794, 2471], "Word printed under the power-cord entry.", "The mains (AC power) lead.", read="partial"),
          f4("(serial number plate)", [783, 2683], "Hatched rectangle with an illegible code, under the rating plate.", read="poor", bbox=[702, 2667, 163, 32]),
          f4("N89 (compliance mark)", [765, 2725], "Small framed label: a tick inside a circle followed by 'N89'.", "The Australian regulatory compliance mark with the supplier's code number.", read="partial", bbox=[721, 2706, 89, 40],
             beginnerSrc={"kind": "general", "confidence": "medium"}),
          f4("AC OUTLET, SWITCHED (×1): 100W MAX.", [966, 2771], "Single switched outlet, Australian pattern (two slanted flat pins drawn).", "One mains socket that switches with the amplifier; 100 W at most.", bbox=[866, 2655, 230, 247], note="'100W MAX.' agrees with the specification page (A, B, G models: 100W max. total)."),
          f4("SPEAKERS: CENTER A / B, REAR (SURROUND); A+B / A OR B switch", [520, 2530], "Center and rear speaker terminals and the center-speaker switch, as on R, T.", bbox=[400, 2395, 300, 325]),
          f4("COUPLER: MAIN CH PRE OUT / MAIN IN, CENTER OUT / OUT+IN, SUBWOOFER MONO / SPLIT, FRONT, REAR (SURROUND)", [520, 2815], "Pre-out / main-in jack block, as on R, T (left edge cut off).", bbox=[335, 2730, 365, 172]),
      ]),
]

# ---- post-processing: every feature gets a `src` (page + box) and, on the cropped drawings, a plain one-liner ----
DEFAULT_BEGINNER = [
    ("IMPEDANCE SELECTOR", "The switch that matches the amplifier to the speakers' impedance. Move it only with the amplifier switched off."),
    ("(power cord entry)", "Where the mains lead enters the amplifier; everything connected to it inside is at mains voltage."),
    ("(approval mark", "Where the safety-approval symbols for this market are printed; they have no function in the circuit."),
    ("(serial number plate)", "Where the serial-number label is stuck; quote it when ordering parts."),
    ("(cross-hatched label)", "A label area whose wording cannot be read in the scan; it has no function in the circuit."),
    ("CAUTION: SEE INSTRUCTION MANUAL", "The speaker caution line, here printed in both English and French: check the impedance selector before connecting speakers."),
    ("SPEAKERS:", "The screw terminals for the center and rear speakers, identical on every market version."),
    ("COUPLER:", "The line-level output jacks and the jumper-linked PRE OUT / MAIN IN jacks, identical on every market version."),
]


def _box(f):
    if f.get("bbox"):
        return f["bbox"]
    pts = [j["at"] for j in f.get("jacks", [])] or [f["at"]]
    xs = [q[0] for q in pts]
    ys = [q[1] for q in pts]
    m = 34
    return [min(xs) - m, min(ys) - m, max(xs) - min(xs) + 2 * m, max(ys) - min(ys) + 2 * m]


for _p in panels:
    for _f in _p["features"]:
        if "beginner" not in _f:
            for key, txt in DEFAULT_BEGINNER:
                if _f["label"].startswith(key):
                    _f["beginner"] = txt
                    _f["beginnerSrc"] = {"kind": "general", "confidence": "high"}
                    break
        assert "beginner" in _f, _f["label"]
        _f["src"] = src(_p["pdfPage"], _p["manualPage"], _box(_f))

rear = {
    "_doc": ("The six rear-panel drawings on manual pages 1–2 (pdf pages 3–4) and the IMPEDANCE SELECTOR warning box. `panels` has one "
             "entry per drawing. The R, T drawing (pdf page 3) is the only one that shows the whole panel, so its `features` list every "
             "labelled jack group, terminal, switch and outlet: `label` is the legend as printed (rows and section names joined with '; '; "
             "text in round brackets and lower case is my description of something unlabelled), `group` the printed section heading, `at` "
             "the centre of the group and `jacks[]` the centre of each individual jack/terminal, `type`, `direction` (in/out as seen from the "
             "amplifier), `what` (technician one-liner) and `beginner` (plain one-liner; not printed in the manual; see `beginnerSrc`). The "
             "five drawings on pdf page 4 are cropped to the right-hand part of the panel; their `features` list what differs or is "
             "market-specific plus the visible speaker/coupler blocks, and `differences` says in words how each variant differs. "
             "IMPORTANT legibility note: the drawings are small 1-bit line art whose lettering is only 6–9 px high in the 300-dpi scan. "
             "Every feature therefore carries `read`: 'clear' (legible), 'partial' (legible with care at 4–6× enlargement, confirmed by "
             "context such as the front-panel input names) or 'poor' (read from word shapes only → also `uncertain: true` with a `note`). "
             "`ratingPlate.lines` is the rating legend as drawn. `impedanceSelector` holds the two minimum-impedance tables printed beside "
             "the switch (uncertain digits flagged). `impedanceSelectorWarning` is the WARNING box on manual page 2, verbatim, with its "
             "figure. Each panel also has `captionBbox` (the printed '▼ X model' caption), `coverage` (how much of the panel the drawing "
             "shows) and `ratingPlate`; each feature has `src` whose bbox is the feature's own `bbox` when it has one, otherwise a box "
             "drawn around its jack points (a locating region, not a printed frame). `marketSummary` restates the variant differences as "
             "a table (derived). Coordinates are page pixels; bbox = [x, y, w, h], at = [cx, cy]."),
    "_task": "T01",
    "_pages": [3, 4],
    "heading": {"text": "REAR PANELS", "src": src(3, "1", [215, 1985, 495, 56])},
    "orientation": {
        "note": "All drawings show the amplifier from behind, so the RIGHT-channel jacks and terminals are drawn on the LEFT of each pair (legends read 'R … L').",
        "kind": "derived", "basis": "R/L markers over the jack columns and beside the speaker terminals", "confidence": "high"},
    "panels": panels,
    "impedanceSelector": impedance,
    "impedanceSelectorWarning": {
        "heading": "WARNING",
        "text": "Do not change the IMPEDANCE SELECTOR switch setting while the power to this unit is on, otherwise this unit may be damaged.",
        "plain": "Never move the IMPEDANCE SELECTOR switch while the amplifier is switched on. Doing so can damage the amplifier. Switch the amplifier off first (the label beside the switch says 'SET BEFORE POWER ON').",
        "beginner": "The switch changes how the power amplifiers are supplied. Moving it with the power on makes that change while large currents are flowing, which can destroy output transistors or other parts. For a repairer: if a unit arrives with blown output stages, ask whether this switch was moved while it was playing, and always set it for the bench load before applying power.",
        "beginnerSrc": {"kind": "general", "confidence": "medium", "basis": "the warning text and the 'SET BEFORE POWER ON' label; the failure mechanism is general amplifier knowledge, not stated in the manual"},
        "bbox": [1345, 2230, 950, 972],
        "textBbox": [1370, 2258, 905, 170],
        "figure": {
            "bbox": [1575, 2478, 505, 655],
            "description": "Enlarged corner of the rear panel (the R, T version: the '…/220/240 VOLTS' rating legend, the VOLTAGE SELECTOR and three AC outlets are visible) with a shaded circle highlighting the IMPEDANCE SELECTOR block at the top right, the slide switch, the 'SET BEFORE POWER ON' line and the two minimum-impedance tables. A leader line runs from the caption 'IMPEDANCE SELECTOR' to the circle.",
            "callouts": [
                {"text": "IMPEDANCE SELECTOR", "at": [1867, 2501], "bbox": [1658, 2484, 418, 38], "leaderEndsAt": [1878, 2606], "pointsTo": [1858, 2699], "pointsToWhat": "the IMPEDANCE SELECTOR slide switch inside the shaded circle"},
            ],
            "highlight": {"shape": "circle", "center": [1882, 2775], "radius": 165},
        },
        "src": src(4, "2", [1345, 2230, 950, 972]),
    },
    "marketSummary": [
        {"models": ["R", "T"], "voltageSelector": True, "mains": "110/120/220/240 V, 50/60 Hz", "outlets": "2 switched (100 W max. total) + 1 unswitched (200 W max.)", "outletType": "flat two-blade", "cordMarkedMains": False, "palNtscSwitch": True, "extraLabels": "none"},
        {"models": ["U"], "voltageSelector": False, "mains": "120 V, 60 Hz", "outlets": "2 switched (120 W max. total) + 1 unswitched (180 W max.)", "outletType": "flat two-blade", "cordMarkedMains": False, "palNtscSwitch": None, "extraLabels": "CAUTION triangles, ATTENTION/WARNING texts, approval mark, FCC Part 15 notice"},
        {"models": ["C"], "voltageSelector": False, "mains": "120 V, 60 Hz (650 VA)", "outlets": "2 switched (100 W max. total) + 1 unswitched (180 W max.)", "outletType": "flat two-blade", "cordMarkedMains": False, "palNtscSwitch": None, "extraLabels": "CAUTION triangles, ATTENTION/WARNING texts, bilingual speaker caution, SELECTEUR D'IMPEDANCE, approval mark, Canadian Class B notice"},
        {"models": ["A"], "voltageSelector": False, "mains": "240 V, 50 Hz", "outlets": "1 switched (100 W max.)", "outletType": "Australian (slanted flat pins)", "cordMarkedMains": True, "palNtscSwitch": None, "extraLabels": "tick-mark 'N89' compliance label"},
        {"models": ["B"], "voltageSelector": False, "mains": "230 V, 50 Hz", "outlets": "1 switched (100 W max.)", "outletType": "two-pole AC OUTLET 2P, VJ775000 (mechanical parts list ref 13); connector standard not documented", "cordMarkedMains": True, "palNtscSwitch": None, "extraLabels": "one round approval mark"},
        {"models": ["G"], "voltageSelector": False, "mains": "230 V, 50 Hz", "outlets": "1 switched (100 W max.)", "outletType": "continental European (two round pins)", "cordMarkedMains": True, "palNtscSwitch": None, "extraLabels": "cross-hatched label under the cord, group of round approval marks"},
    ],
    "marketSummaryNote": {
        "text": "`palNtscSwitch: null` means that part of the panel is not shown on that model's cropped drawing, so the drawing neither confirms nor excludes the switch; the specification page lists a single TV standard for U, C (NTSC) and A, B, G (PAL), and NTSC/PAL only for R, T.",
        "kind": "derived", "confidence": "high", "basis": "the six drawings + Power Supply, Video Signal Type and AC Outlets lines of the specification page"},
    "beginner": ("How to use these drawings: first identify which market version is on the bench (the model code is on the rating plate and "
                 "the carton; the mains voltage, the number and shape of the AC outlets and the presence of a voltage selector give it away "
                 "at a glance). The version decides the power transformer, the mains wiring and the fuses, so it decides which parts you "
                 "order. Then use the R, T drawing as the map of every jack when tracing a 'no sound from input X' or 'no output at jack Y' "
                 "complaint."),
    "beginnerSrc": {"kind": "general", "confidence": "high"},
}
rear["_counts"] = {"panels": len(panels), "featuresRT": len(rt_features), "featuresOther": sum(len(p["features"]) for p in panels[1:]),
                   "individualJackPointsRT": sum(len(f.get("jacks", [])) for f in rt_features)}
p = os.path.join(OUT, 'rear-panels.json')
with open(p, 'w', encoding='utf-8') as fh:
    json.dump(rear, fh, ensure_ascii=False, indent=2)
    fh.write('\n')
json.load(open(p, encoding='utf-8'))
print('wrote', p, os.path.getsize(p), 'bytes', rear["_counts"])
