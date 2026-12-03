# T07 builder, part 4: edges (every line traced on the two sheets), control stubs and derived control links.
DA, AA, VD, CT, PW = "digital-audio", "analog-audio", "video", "control", "power"

# =============================================================== SHEET 40, digital front end
E("in-rf-ld", "rf-amp", "AC-3 RF (Dolby Digital carried on a radio-frequency carrier from a laserdisc player)", DA, 40)
E("rf-amp", "rf-demod", "amplified AC-3 RF", DA, 40)
E("rf-demod", "rf-demod-ram", "demodulator work memory (address/data)", DA, 40, arrow="none", note="Plain line between DE-MODULATOR and RAM IC7; no arrowhead.")
E("rf-demod", "dig-input-selector", "demodulated AC-3 bitstream", DA, 40, toSide="top input of the selector")
for s, nm in [("cd", "CD"), ("tv-dbs", "TV/DBS"), ("dvd-vcr3", "DVD/VCR3")]:
    E("in-coax-" + s, "coax-buf-" + s, "S/PDIF (IEC958) coaxial digital audio, " + nm, DA, 40)
    E("coax-buf-" + s, "dig-sw-" + s, "S/PDIF, " + nm + " coaxial", DA, 40)
    E("in-opt-" + s, "opt-buf-" + s, "S/PDIF optical digital audio, " + nm, DA, 40)
    E("opt-buf-" + s, "dig-sw-" + s, "S/PDIF, " + nm + " optical", DA, 40,
      **({} if s == "cd" else {"toSide": "enters the switch from below"}))
    E("dig-sw-" + s, "dig-input-selector", "S/PDIF, " + nm + " (coaxial or optical)", DA, 40)
E("dig-sw-cd", "dig-rec-out-selector", "S/PDIF, CD (coaxial or optical)", DA, 40, arrow="none", directionInferred=True,
  note="A line drops from the CD digital line (x≈1384) to the top of REC OUT SELECTOR IC26 without an arrowhead; the direction (CD → record-out selector) is inferred.")
E("in-opt-tape1", "dig-input-selector", "S/PDIF optical digital audio, TAPE1", DA, 40, bundle="opt-tape1-ld", toSide="bottom input of the selector (arrow)",
  note="The TAPE1 line and a branch of the LD optical line merge into one line that enters the bottom of the INPUT SELECTOR.")
E("in-opt-ld", "dig-input-selector", "S/PDIF optical digital audio, LD", DA, 40, bundle="opt-tape1-ld",
  note="Branch of the LD optical line; it merges with the TAPE1 line before entering the bottom of the INPUT SELECTOR.")
E("in-opt-ld", "dig-rec-out-selector", "S/PDIF optical digital audio, LD", DA, 40, toSide="left side (arrow)")
E("in-opt-tape1", "dig-rec-out-selector", "S/PDIF optical digital audio, TAPE1", DA, 40, certain=False,
  note="Uncertain: the TAPE1 and LD lines are drawn merged, so the drawing does not show whether TAPE1 also reaches the REC OUT SELECTOR. Electrically it would be pointless to copy TAPE1's own output back to the MD/TAPE1 REC jack. Check schematic DSP-1 (pdfPage 56).")
E("dig-input-selector", "dig-rec-out-selector", "selected digital source", DA, 40, toSide="right side (arrow)", fromSide="bottom of the selector (x≈1593)")
E("dig-rec-out-selector", "opt-out-buf", "digital record-out signal", DA, 40)
E("opt-out-buf", "out-opt-md-tape1-rec", "S/PDIF optical digital audio out", DA, 40)
E("dig-input-selector", "dir", "selected digital source (S/PDIF PCM, AC-3 or DTS bitstream)", DA, 40)
E("dir", "sw-ic36", "received digital audio data (PCM, or an AC-3 / DTS bitstream)", DA, 40)
E("dir", "dsp", "received digital audio data, direct to the DSP", DA, 40, toPin=38, toPinName="SI3",
  note="A branch of the DIR output runs over the top of the decoder blocks straight to YSS214 pin 38.")
E("adc", "sw-ic36", "digitised analog source (PCM)", DA, 40, channels=["L", "R"], toSide="enters the switch from below")
E("sw-ic36", "ac3-decoder", "AC-3 bitstream or PCM", DA, 40, toPin=84, toPinName="SDI0")
E("sw-ic36", "dts-decoder", "DTS bitstream", DA, 40, toPin=57)
E("ac3-decoder", "sw-ic30-a", "decoded L/R (serial PCM)", DA, 40, channels=["L", "R"], fromPin=47, fromPinName="SDO0", toPin=2)
E("ac3-decoder", "sw-ic30-b", "decoded C/LFE (C/S in Pro Logic)", DA, 40, channels=["C", "LFE"], fromPin=46, fromPinName="SDO1", toPin=5,
  channelBasis="YSS214 input table, DSP (1) schematic pdfPage 56 [2460,3330,455,315]: SI1 = C/LFE (AC-3/DTS), C/S (Pro Logic). The YSS249 pin table (pdfPage 33) says SDO1 = LS/RS; manual discrepancy (astra-B-009).")
E("ac3-decoder", "sw-ic30-c", "decoded SL/SR (Lt/Rt in Pro Logic)", DA, 40, channels=["RL", "RR"], fromPin=45, fromPinName="SDO2", toPin=11,
  channelBasis="YSS214 input table, DSP (1) schematic pdfPage 56: SI2 = SL/SR (AC-3/DTS), Lt/Rt (Pro Logic). The YSS249 pin table (pdfPage 33) says SDO2 = C/LFE; manual discrepancy (astra-B-009).")
E("dts-decoder", "sw-ic30-a", "DTS-decoded serial data (taken as L/R)", DA, 40, channels=["L", "R"], fromPin=47, toPin=3)
E("dts-decoder", "sw-ic30-b", "DTS-decoded C/LFE (DTSO2)", DA, 40, channels=["C", "LFE"], fromPin=46, toPin=6)
E("dts-decoder", "sw-ic30-c", "DTS-decoded LS/RS (DTSO3)", DA, 40, channels=["RL", "RR"], fromPin=45, toPin=10,
  note="Channel assignment from the DTS sheet (pdfPage 55: DTSO1 = L/R, DTSO2 = C/LFE, DTSO3 = LS/RS, grey arrows) and the YSS214 input table on pdfPage 56; the block diagram itself prints no channel names here.")
E("sw-ic30-a", "dsp", "selected decoder output, L/R", DA, 40, channels=["L", "R"], fromPin=4, toPin=35, toPinName="SI0")
E("sw-ic30-b", "dsp", "selected decoder output, C/LFE (C/S in Pro Logic)", DA, 40, channels=["C", "LFE"], fromPin=7, toPin=36, toPinName="SI1")
E("sw-ic30-c", "dsp", "selected decoder output, SL/SR (Lt/Rt in Pro Logic)", DA, 40, channels=["RL", "RR"], fromPin=9, toPin=37, toPinName="SI2")
E("dsp", "dsp-ram", "delay memory (address/data)", DA, 40, arrow="none", note="Plain line between DSP YSS214 and RAM IC3,4,37.")
E("dsp", "sub-cpu", "DSP control bus", CT, 40, arrow="none", lines=2,
  note="Two parallel plain lines join the DSP block and the SUB CPU. The SUB CPU pin table (pdfPage 28) lists pins 46-64 as the CDSP address/data/control bus.")
E("sub-cpu", "main-cpu", "serial communication between the two microcomputers", CT, 40, arrow="both",
  note="Drawn as one line with an arrowhead at each end. MAIN CPU pins: 9 CLK, 10 STM, 11 MTS, 13 MRQ, 20 SRQ, 15 SBR (Sub CPU reset).")
E("main-cpu", "fl-driver", "display data", CT, 40)
E("fl-driver", "fl-display", "grid/segment drive", CT, 40)
E("key", "main-cpu", "key scan", CT, 40)
E("in-remote-ir", "remocon", "infra-red remote control code", CT, 40, style="zig-zag arrow")
E("remocon", "main-cpu", "demodulated remote control code", CT, 40)
E("protection", "main-cpu", "protection detect signals", CT, 40)
E("reset", "main-cpu", "reset", CT, 40, toPin=1, toPinName="RES", label="RES")
for d, chs in [("dac-main", "L/R"), ("dac-center-lfe", "C/LFE"), ("dac-front", "FL/FR"), ("dac-rear", "RL/RR")]:
    E("dsp", d, "processed serial audio data, " + chs, DA, 40, channels=chs.split("/"), toPin=7)

# =============================================================== SHEET 40, analog inputs and record outputs
E("in-an-phono", "phono-eq", "phono cartridge signal (very low level)", AA, 40, channels=["L", "R"])
E("phono-eq", "an-input-selector", "equalised phono, line level", AA, 40, channels=["L", "R"])
SRC8 = ["in-an-cd", "in-an-tuner", "in-an-md-tape1", "in-an-ld", "in-an-vcr1-pb", "in-an-vcr2-pb", "in-an-dvd-vcr3-pb", "in-an-video-aux"]
for t in SRC8:
    E(t, "an-input-selector", "line-level analog audio", AA, 40, channels=["L", "R"], bundle="analog-sources",
      note="Drawn as a bundle: the eight source lines merge (curved joins, no dots) into one line at x≈1237 that enters the INPUT SELECTOR.")
for t in SRC8:
    E(t, "vcr1-rec-out-selector", "line-level analog audio", AA, 40, channels=["L", "R"], bundle="analog-sources", certain=(t != "in-an-vcr1-pb"),
      note=("The same bundle line continues down and, by a Y-junction at y≈2080, into the VCR1 REC OUT SELECTOR. The drawing cannot show which members of the bundle are really wired to this selector."
            + (" VCR1 PB is part of the drawn bundle but would be VCR1's own output, so this member is marked uncertain." if t == "in-an-vcr1-pb" else "")))
E("in-an-cd", "tape1-rec-out-selector", "line-level analog audio, CD", AA, 40, channels=["L", "R"],
  note="As drawn, a branch taken from the CD input line only (x≈1152) runs to the TAPE1 REC OUT SELECTOR. The other sources reach this selector through the selected-source line from IC402.")
E("an-input-selector", "tape2-monitor", "selected analog source", AA, 40, channels=["L", "R"])
E("an-input-selector", "out-an-tape2-rec", "selected analog source to the TAPE2 recorder", AA, 40, channels=["L", "R"])
E("in-an-tape2", "tape2-monitor", "TAPE2 playback (tape monitor return)", AA, 40, channels=["L", "R"])
E("tape2-monitor", "an-buf-ic402", "selected analog source (or TAPE2 monitor)", AA, 40, channels=["L", "R"])
E("an-buf-ic402", "adc", "analog source to the A/D converter", AA, 40, channels=["L", "R"])
E("an-buf-ic402", "sw-dsp-bypass-l", "analog source, direct (bypass) path", AA, 40, channels=["L"], toSide="enters the switch from below", bundle="bypass")
E("an-buf-ic402", "sw-dsp-bypass-r", "analog source, direct (bypass) path", AA, 40, channels=["R"], toSide="enters the switch from below", bundle="bypass")
E("an-buf-ic402", "tape1-rec-out-selector", "selected analog source", AA, 40, channels=["L", "R"])
E("an-buf-ic402", "vcr1-rec-out-selector", "selected analog source", AA, 40, channels=["L", "R"])
E("an-buf-ic402", "vcr23-inhibit", "selected analog source", AA, 40, channels=["L", "R"])
E("tape1-rec-out-selector", "out-an-md-tape1-rec", "record-out audio", AA, 40, channels=["L", "R"])
E("vcr1-rec-out-selector", "out-an-vcr1-rec", "record-out audio", AA, 40, channels=["L", "R"])
E("vcr23-inhibit", "out-an-vcr2-rec", "record-out audio", AA, 40, channels=["L", "R"])
E("vcr23-inhibit", "out-an-dvd-vcr3-rec", "record-out audio", AA, 40, channels=["L", "R"])

# external decoder input
for jack, buf, sw, ch in [("in-ext-main-l", "ext-buf-main-l", "sw-ext-l", "L"), ("in-ext-center", "ext-buf-center", "sw-ext-c", "C"),
                          ("in-ext-main-r", "ext-buf-main-r", "sw-ext-r", "R"), ("in-ext-surround-l", "ext-buf-surround-l", "sw-ext-rl", "RL"),
                          ("in-ext-surround-r", "ext-buf-surround-r", "sw-ext-rr", "RR"), ("in-ext-sub-woofer", "ext-buf-sub-woofer", "sw-ext-lfe", "LFE")]:
    E(jack, buf, "external decoder analog output", AA, 40, channels=[ch])
    E(buf, sw, "external decoder channel", AA, 40, channels=[ch], bundle="ext-decoder", mappingInferred=True, via="EXT. DECODER",
      note="The six buffered lines merge into one bundle that runs right and up; diagonal arrows leave it into the six IC3 switches. Which jack reaches which switch is taken from the names (MAIN L→L, MAIN R→R, CENTER→C, SUB WOOFER→LFE, SURROUND L→RL, SURROUND R→RR); the drawing itself only shows the bundle.")

# =============================================================== SHEET 40: D/A outputs and per-channel chain
for dac, pin, buf, ch in [("dac-main", 19, "dac-buf-l", "L"), ("dac-main", 17, "dac-buf-r", "R"), ("dac-center-lfe", 19, "dac-buf-c", "C"), ("dac-center-lfe", 17, "dac-buf-lfe", "LFE"),
                          ("dac-front", 19, "dac-buf-fl", "FL"), ("dac-front", 17, "dac-buf-fr", "FR"), ("dac-rear", 19, "dac-buf-rl", "RL"), ("dac-rear", 17, "dac-buf-rr", "RR")]:
    E(dac, buf, "D/A converter analog output", AA, 40, channels=[ch], fromPin=pin)
# main L / R
for ch in ("L", "R"):
    lo = ch.lower()
    E("dac-buf-" + lo, "sw-dsp-bypass-" + lo, "main %s from the DSP" % ch, AA, 40, channels=[ch], label="DA" + ch)
    E("sw-dsp-bypass-" + lo, "sw-ext-" + lo, "main " + ch, AA, 40, channels=[ch])
    E("sw-ext-" + lo, "buf-ic11-" + lo, "main " + ch, AA, 40, channels=[ch])
    E("buf-ic11-" + lo, "master-volume", "main %s, before volume" % ch, AA, 40, channels=[ch])
    E("master-volume", "buf-ic14-" + lo, "main %s, after volume" % ch, AA, 40, channels=[ch])
    E("buf-ic14-" + lo, "sw-bassret-" + lo, "main " + ch, AA, 40, channels=[ch])
    E("sw-bassret-" + lo, "bass-extension", "main " + ch, AA, 40, channels=[ch])
    E("bass-extension", "buf-ic801-" + lo, "main " + ch, AA, 40, channels=[ch])
    E("buf-ic801-" + lo, "tone-control", "main " + ch, AA, 40, channels=[ch])
    E("tone-control", "balance", "main " + ch, AA, 40, channels=[ch])
    E("balance", "buf-ic802-" + lo, "main " + ch, AA, 40, channels=[ch])
    E("buf-ic802-" + lo, "hp-mute-20db", "main %s to the headphone circuit" % ch, AA, 40, channels=[ch])
    E("hp-mute-20db", "hp-mute", "headphone feed " + ch, AA, 40, channels=[ch])
    E("hp-mute", "hp-amp-" + lo, "headphone feed " + ch, AA, 40, channels=[ch])
    E("hp-amp-" + lo, "out-phones", "headphone drive " + ch, AA, 40, channels=[ch])
    E("buf-ic802-" + lo, "hpf-main-" + lo, "main " + ch, AA, 40, channels=[ch])
    E("hpf-main-" + lo, "sw-hpf-main-" + lo, "main %s, bass removed (speaker SMALL)" % ch, AA, 40, channels=[ch])
    E("buf-ic802-" + lo, "sw-hpf-main-" + lo, "main %s, full range (filter bypass)" % ch, AA, 40, channels=[ch], toSide="enters the switch from above", role="bypass")
    E("buf-ic802-" + lo, "sw-bass-main-" + lo, "main %s, feed toward the subwoofer mix" % ch, AA, 40, channels=[ch])
    E("sw-hpf-main-" + lo, "mute-main", "main " + ch, AA, 40, channels=[ch], toPart="Q107" if ch == "L" else "Q108")
    E("mute-main", "sum-main-" + lo, "main " + ch, AA, 40, channels=[ch], fromPart="Q107" if ch == "L" else "Q108")
    E("mute-main", "sum-main-" + lo, "center signal (−3 dB) into main %s, used when there is no center speaker" % ch, AA, 40, channels=["C"], fromPart="Q105, Q106",
      note="One line leaves Q105/Q106 and splits, with arrowheads, to both the L and the R summing points.")
    E("sw-bass-main-" + lo, "sum-sw" + lo, "main %s bass feed" % ch, AA, 40, channels=[ch])
    E("sw-bass-main-" + lo, "sum-swm", "main %s bass feed (L and R bracketed together)" % ch, AA, 40, channels=[ch], bundle="main-to-swm",
      note="The outputs of the two IC4 switches (main L and main R) are joined by a brace whose single output goes down to the SW M summing point.")
# center
E("dac-buf-c", "sw-ext-c", "center from the DSP", AA, 40, channels=["C"], label="C")
E("sw-ext-c", "buf-ic12-c", "center", AA, 40, channels=["C"])
E("buf-ic12-c", "master-volume", "center, before volume", AA, 40, channels=["C"])
E("master-volume", "buf-ic15-c", "center, after volume", AA, 40, channels=["C"])
E("buf-ic15-c", "buf-ic803-c-pre", "center", AA, 40, channels=["C"])
E("buf-ic803-c-pre", "tone-control", "center", AA, 40, channels=["C"])
E("tone-control", "buf-ic803-c-post", "center", AA, 40, channels=["C"])
E("buf-ic803-c-post", "hpf-center", "center", AA, 40, channels=["C"])
E("hpf-center", "sw-hpf-center", "center, bass removed (speaker SMALL)", AA, 40, channels=["C"])
E("buf-ic803-c-post", "sw-hpf-center", "center, full range (filter bypass)", AA, 40, channels=["C"], toSide="enters the switch from above", role="bypass")
E("buf-ic803-c-post", "pad-3db-center", "center, toward the main channels", AA, 40, channels=["C"])
E("pad-3db-center", "mute-main", "center −3 dB", AA, 40, channels=["C"], toPart="Q105, Q106")
E("buf-ic803-c-post", "sw-center-bass", "center (after tone control), toward the subwoofer mix", AA, 40, channels=["C"], toSide="enters the switch from the left (arrow)")
E("buf-ic15-c", "sw-center-bass", "center (before tone control), toward the subwoofer mix", AA, 40, channels=["C"], toSide="enters the switch from the right (arrow)",
  note="Tap at the output of IC15 pin 1: the line drops at x≈3115, runs right along y≈2082 and rises at x≈4460 to the right-hand side of the switch. Traced at high zoom; the long run crosses several other lines.")
E("sw-center-bass", "pad-c-swl", "center bass feed", AA, 40, channels=["C"], bundle="center-to-sw")
E("sw-center-bass", "sum-swm", "center bass feed (direct)", AA, 40, channels=["C"], bundle="center-to-sw", toSide="enters the summing point from below")
E("sw-center-bass", "pad-c-swr", "center bass feed", AA, 40, channels=["C"], bundle="center-to-sw")
E("pad-c-swl", "sum-swl", "center bass feed −4.5 dB", AA, 40, channels=["C"], toSide="enters the summing point from below")
E("pad-c-swr", "sum-swr", "center bass feed −4.5 dB", AA, 40, channels=["C"], toSide="enters the summing point from below")
# LFE
E("dac-buf-lfe", "sw-ext-lfe", "LFE from the DSP", AA, 40, channels=["LFE"], label="LFE")
E("sw-ext-lfe", "buf-ic12-lfe", "LFE", AA, 40, channels=["LFE"])
E("buf-ic12-lfe", "master-volume", "LFE, before volume", AA, 40, channels=["LFE"])
E("master-volume", "buf-ic15-lfe", "LFE, after volume", AA, 40, channels=["LFE"])
E("buf-ic15-lfe", "pad-lfe-swl", "LFE", AA, 40, channels=["LFE"], bundle="lfe-split")
E("buf-ic15-lfe", "sum-swm", "LFE (direct)", AA, 40, channels=["LFE"], bundle="lfe-split")
E("buf-ic15-lfe", "pad-lfe-swr", "LFE", AA, 40, channels=["LFE"], bundle="lfe-split")
E("pad-lfe-swl", "sum-swl", "LFE −4.5 dB", AA, 40, channels=["LFE"])
E("pad-lfe-swr", "sum-swr", "LFE −4.5 dB", AA, 40, channels=["LFE"])
# subwoofer filters and the return to the main channels
E("sum-swl", "lpf-swl", "subwoofer mix, left", AA, 40, channels=["SW L"])
E("sum-swm", "lpf-swm", "subwoofer mix, mono", AA, 40, channels=["SW M"])
E("sum-swr", "lpf-swr", "subwoofer mix, right", AA, 40, channels=["SW R"])
E("lpf-swl", "sw-swl-main", "low-passed bass, left", AA, 40, channels=["SW L"])
E("lpf-swr", "sw-swr-main", "low-passed bass, right", AA, 40, channels=["SW R"])
E("sw-swl-main", "sw-bassret-l", "low-passed bass returned to main L", AA, 40, channels=["SW L"], toSide="enters the IC4 switch from below",
  note="Line leaves the switch upward, runs left along y≈1643 and rises into the IC4 switch on the main L line.")
E("sw-swr-main", "sw-bassret-r", "low-passed bass returned to main R", AA, 40, channels=["SW R"], toSide="enters the IC4 switch from below",
  note="Line leaves the switch upward, runs left along y≈1687 and rises into the IC4 switch on the main R line.")
# front effect (no switches, no filters)
for ch in ("FL", "FR"):
    lo = ch.lower()
    E("dac-buf-" + lo, "master-volume", "front effect %s, before volume" % ch, AA, 40, channels=[ch], label=ch)
    E("master-volume", "buf-ic16-" + lo, "front effect %s, after volume" % ch, AA, 40, channels=[ch])
# rear
for ch, s in (("RL", "l"), ("RR", "r")):
    lo = ch.lower()
    E("dac-buf-" + lo, "sw-ext-" + lo, "rear %s from the DSP" % ch, AA, 40, channels=[ch], label=ch)
    E("sw-ext-" + lo, "buf-ic13-" + lo, "rear " + ch, AA, 40, channels=[ch])
    E("buf-ic13-" + lo, "master-volume", "rear %s, before volume" % ch, AA, 40, channels=[ch])
    E("master-volume", "buf-ic17-" + lo, "rear %s, after volume" % ch, AA, 40, channels=[ch])
    E("buf-ic17-" + lo, "hpf-rear-" + s, "rear " + ch, AA, 40, channels=[ch])
    E("hpf-rear-" + s, "sw-hpf-rear-" + s, "rear %s, bass removed (speaker SMALL)" % ch, AA, 40, channels=[ch])
    E("buf-ic17-" + lo, "sw-hpf-rear-" + s, "rear %s, full range (filter bypass)" % ch, AA, 40, channels=[ch], role="bypass")
    E("buf-ic17-" + lo, "sw-bass-rear-" + s, "rear %s, feed toward the subwoofer mix" % ch, AA, 40, channels=[ch])
    E("sw-bass-rear-" + s, "sum-sw" + s, "rear %s bass feed" % ch, AA, 40, channels=[ch], toSide="enters the summing point from below")
    E("sw-bass-rear-" + s, "sum-swm", "rear %s bass feed (RL and RR bracketed together)" % ch, AA, 40, channels=[ch], bundle="rear-to-swm", toSide="enters the summing point from below")
# volume motor
E("motor-drive", "volume-motor", "motor drive current", CT, 40)
E("volume-motor", "master-volume", "mechanical coupling (the motor turns the volume control shaft)", CT, 40, style="dashed", mechanical=True)

# =============================================================== SHEET 40 → SHEET 41 (off-sheet labels)
E("sum-main-l", "sum-frontmix-l", "main L line signal", AA, 40, channels=["L"], via="L", label="L", crossSheet=True)
E("sum-main-r", "sum-frontmix-r", "main R line signal", AA, 40, channels=["R"], via="R", label="R", crossSheet=True)
E("sw-hpf-center", "mute-20db", "center line signal", AA, 40, channels=["C"], via="C", label="C", crossSheet=True)
E("sw-swl-main", "mute-20db", "subwoofer left line signal", AA, 40, channels=["SW L"], via="SW L", label="SW L", crossSheet=True)
E("lpf-swm", "mute-20db", "subwoofer mono line signal", AA, 40, channels=["SW M"], via="SW M", label="SW M", crossSheet=True)
E("sw-swr-main", "mute-20db", "subwoofer right line signal", AA, 40, channels=["SW R"], via="SW R", label="SW R", crossSheet=True)
E("buf-ic16-fl", "mute-20db", "front effect L line signal", AA, 40, channels=["FL"], via="FL", label="FL", crossSheet=True)
E("buf-ic16-fr", "mute-20db", "front effect R line signal", AA, 40, channels=["FR"], via="FR", label="FR", crossSheet=True)
E("sw-hpf-rear-l", "mute-20db", "rear L line signal", AA, 40, channels=["RL"], via="RL", label="RL", crossSheet=True)
E("sw-hpf-rear-r", "mute-20db", "rear R line signal", AA, 40, channels=["RR"], via="RR", label="RR", crossSheet=True)

# =============================================================== SHEET 41, output stage
for ch, jo, ji, pa, sp in [("L", "out-pre-main-l", "in-main-in-l", "pa-main-l", "sp-main-l"), ("R", "out-pre-main-r", "in-main-in-r", "pa-main-r", "sp-main-r")]:
    lo = ch.lower()
    E("sum-frontmix-" + lo, "buf-ic22-" + lo, "main %s (plus front effect when FRONT MIX is on)" % ch, AA, 41, channels=[ch])
    E("buf-ic22-" + lo, "main-level", "main " + ch, AA, 41, channels=[ch])
    E("main-level", "muting", "main " + ch, AA, 41, channels=[ch], toPart="Q301" if ch == "L" else "Q302")
    E("muting", jo, "main %s pre-out" % ch, AA, 41, channels=[ch], fromPart="Q301" if ch == "L" else "Q302")
    E(jo, ji, "pre-out to main-in link", AA, 41, channels=[ch],
      note="The signal line is drawn straight through the OUT jack and on to the IN jack. How the link is made on the unit (jumper or switch) is not shown on the block diagram.")
    E(ji, pa, "main %s power-amplifier input" % ch, AA, 41, channels=[ch])
    E(pa, "speaker-relay", "amplified main " + ch, AA, 41, channels=[ch], toPart="RY301")
    E("speaker-relay", sp, "speaker output, main " + ch, AA, 41, channels=[ch], fromPart="RY301")
# center
E("mute-20db", "center-level", "center", AA, 41, channels=["C"])
E("center-level", "muting", "center", AA, 41, channels=["C"], toPart="Q307")
E("muting", "out-pre-center-1", "center pre-out", AA, 41, channels=["C"], fromPart="Q307")
E("muting", "out-pre-center-2", "center pre-out (second jack, branch of the same line)", AA, 41, channels=["C"], fromPart="Q307")
E("out-pre-center-1", "in-center-main-in", "pre-out to main-in link", AA, 41, channels=["C"],
  note="The line is drawn straight through the left jack and on to the right jack, as on the main channels.")
E("in-center-main-in", "pa-center", "center power-amplifier input", AA, 41, channels=["C"])
E("pa-center", "speaker-relay", "amplified center", AA, 41, channels=["C"], toPart="RY302")
E("speaker-relay", "center-speaker-sw", "amplified center", AA, 41, channels=["C"], fromPart="RY302")
E("center-speaker-sw", "sp-center-a", "speaker output, center A", AA, 41, channels=["C"])
E("center-speaker-sw", "sp-center-b", "speaker output, center B", AA, 41, channels=["C"])
# subwoofer
for ch, q, jack in [("SW L", "Q368", "out-sw-split-l"), ("SW M", "Q309", "out-sw-mono"), ("SW R", "Q308", "out-sw-split-r")]:
    E("mute-20db", "subwoofer-level", "subwoofer " + ch, AA, 41, channels=[ch])
    E("subwoofer-level", "muting", "subwoofer " + ch, AA, 41, channels=[ch], toPart=q)
    E("muting", jack, "subwoofer line output", AA, 41, channels=[ch], fromPart=q)
# front effect
for ch, q, jack, pa, sp, mix in [("FL", "Q303", "out-pre-front-l", "pa-front-l", "sp-front-l", "sum-frontmix-l"), ("FR", "Q304", "out-pre-front-r", "pa-front-r", "sp-front-r", "sum-frontmix-r")]:
    lo = ch.lower()
    E("mute-20db", "front-level", "front effect " + ch, AA, 41, channels=[ch])
    E("front-level", "muting", "front effect " + ch, AA, 41, channels=[ch], toPart=q)
    E("front-level", "buf-ic27-" + lo, "front effect %s, tap for FRONT MIX" % ch, AA, 41, channels=[ch])
    E("buf-ic27-" + lo, "sw-front-mix", "front effect " + ch, AA, 41, channels=[ch])
    E("sw-front-mix", mix, "front effect %s mixed into main %s (FRONT MIX on)" % (ch, ch[1]), AA, 41, channels=[ch])
    E("muting", jack, "front effect %s pre-out" % ch, AA, 41, channels=[ch], fromPart=q)
    E("muting", pa, "front effect %s power-amplifier input" % ch, AA, 41, channels=[ch], fromPart=q, arrowAsDrawn="arrowhead at the tap on the pre-out line, pointing away from the POWER AMP block",
      note="As printed, the line between the pre-out line and the POWER AMP block has its arrowhead at the pre-out end. The signal can only flow from the muting stage into the amplifier, so the edge is recorded in that direction.")
    E(pa, "speaker-relay", "amplified front effect " + ch, AA, 41, channels=[ch], toPart="RY303")
    E("speaker-relay", sp, "speaker output, front effect " + ch, AA, 41, channels=[ch], fromPart="RY303")
# rear
for ch, q, jack, pa, sp in [("RL", "Q305", "out-pre-rear-l", "pa-rear-l", "sp-rear-l"), ("RR", "Q306", "out-pre-rear-r", "pa-rear-r", "sp-rear-r")]:
    E("mute-20db", "rear-level", "rear " + ch, AA, 41, channels=[ch])
    E("rear-level", "muting", "rear " + ch, AA, 41, channels=[ch], toPart=q)
    E("muting", jack, "rear %s pre-out" % ch, AA, 41, channels=[ch], fromPart=q)
    E("muting", pa, "rear %s power-amplifier input" % ch, AA, 41, channels=[ch], fromPart=q, arrowAsDrawn="arrowhead at the tap on the pre-out line, pointing away from the POWER AMP block",
      note="Arrowhead printed at the pre-out end of the line; recorded in the direction the signal must flow (muting stage → amplifier).")
    E(pa, "speaker-relay", "amplified rear " + ch, AA, 41, channels=[ch], toPart="RY304")
    E("speaker-relay", sp, "speaker output, rear " + ch, AA, 41, channels=[ch], fromPart="RY304")

# =============================================================== SHEET 41, power supply
E("ac-plug", "ac-outlet-unswitched", "AC mains to the unswitched rear outlet (TE101 AC2)", PW, 41, arrow="none")
E("ac-plug", "standby-transformer", "AC mains, always connected", PW, 41, arrow="none",
  note="T101's primary is wired from the plug side of the relay contact (node at x≈4215) and back to the return conductor: it is live whenever the plug is in.")
E("ac-plug", "power-relay-contact", "AC mains", PW, 41, arrow="none")
E("power-relay-contact", "ac-outlet-switched", "switched AC mains to the switched rear outlets (TE101 AC4)", PW, 41, arrow="none")
E("power-relay-contact", "fuse", "switched AC mains", PW, 41, arrow="none")
E("fuse", "main-transformer", "fused AC mains to the primary", PW, 41, arrow="none")
E("standby-transformer", "standby-rectifier", "low-voltage AC (standby)", PW, 41, arrow="none")
E("standby-rectifier", "power-relay", "relay coil supply (DC)", PW, 41, arrow="none")
E("relay-driver", "power-relay", "relay coil current, switched to ground", CT, 41, arrow="none")
E("main-cpu", "relay-driver", "power relay on/off command", CT, 41, label="IC1 PRY", crossSheet=True, fromPin=69, fromPinName="PRY",
  note="Printed on sheet 41 only as the words 'IC1 PRY' with an arrow into the transistor base. The MAIN CPU itself is drawn on sheet 40; pin number 69 is from the IC data (pdfPage 26).")
E("power-relay", "power-relay-contact", "relay armature (mechanical link)", CT, 41, style="dashed", mechanical=True,
  note="Dashed line from RY101 up, across the top of the power section and down to the contact in the mains line.")
E("main-transformer", "rect-b", "high-voltage AC for the power amplifiers (four winding symbols)", PW, 41, arrow="none")
E("rect-b", "rail-b1", "±B1 DC rails", PW, 41, arrow="none", label="±B1")
E("rect-b", "rail-b2", "±B2 DC rails", PW, 41, arrow="none", label="±B2")
E("rect-b", "reg-vp", "supply for the −VP circuit", PW, 41, arrow="none", directionInferred=True)
E("reg-vp", "rail-vp", "−VP", PW, 41, label="-VP")
E("rect-b", "fan-control", "supply for the fan circuit", PW, 41, arrow="none", directionInferred=True)
E("fan-control", "fan", "fan motor drive", PW, 41)
E("main-transformer", "rect-low", "low-voltage AC (four winding symbols)", PW, 41, arrow="none")
for r, lab in [("rail-5", "±5"), ("rail-10", "+10"), ("rail-5d-pos", "+5D"), ("rail-5d-neg", "-5D"), ("rail-15", "±15")]:
    E("rect-low", r, lab + " regulated DC", PW, 41, arrow="none", label=lab)
E("main-transformer", "rail-fl", "AC for the fluorescent display filament (two wires straight from a winding)", PW, 41, arrow="none", label="FL")

# =============================================================== SHEET 41: S-video
for t in ["in-sv-aux", "in-sv-ld", "in-sv-tv", "in-sv-vcr1", "in-sv-vcr2", "in-sv-vcr3"]:
    E(t, "sv-input-selector", "S-video (Y and C)", VD, 41, bundle="sv-sources", note="The six input lines merge into one line (x≈1490) that enters the selector.")
for t in ["in-sv-aux", "in-sv-ld", "in-sv-tv", "in-sv-vcr2", "in-sv-vcr3"]:
    E(t, "sv-vcr1-rec-selector", "S-video (Y and C)", VD, 41, bundle="sv-sources-vcr1", note="Second merged line (x≈1330). VCR1 IN crosses it without joining.")
E("sv-vcr1-rec-selector", "sv-buf-ic3", "S-video for VCR1 recording", VD, 41, fromPin=3)
E("sv-buf-ic3", "out-sv-vcr1", "S-video out to VCR1", VD, 41)
E("sv-input-selector", "sv-buf-ic1", "selected S-video", VD, 41, fromPin=3)
E("sv-input-selector", "osd-source-sw", "selected S-video (for sync detection)", VD, 41, fromPin=3, toPin=2,
  note="Branch taken right after selector pin 3; it rises to y≈2360 and runs across the top of the video section to pin 2 of IC9 in the composite section.")
E("sv-buf-ic1", "sv-signal-detector", "selected S-video", VD, 41)
E("sv-buf-ic1", "sv-inhibit-vcr2", "selected S-video", VD, 41, toPin=1)
E("sv-buf-ic1", "sv-inhibit-vcr3", "selected S-video", VD, 41, toPin=3)
E("sv-buf-ic1", "sv-osd-sw", "selected S-video", VD, 41, toPin=5)
E("sv-inhibit-vcr2", "sv-buf-q7-9", "S-video for VCR2 recording", VD, 41, fromPin=15)
E("sv-buf-q7-9", "out-sv-vcr2", "S-video out to VCR2", VD, 41)
E("sv-inhibit-vcr3", "sv-rec-mon", "S-video for VCR3 recording", VD, 41, fromPin=4, toPin=13)
E("sv-rec-mon", "sv-buf-q5-8", "S-video for the VCR3 output", VD, 41, fromPin=14)
E("sv-buf-q5-8", "out-sv-vcr3", "S-video out to VCR3", VD, 41)
E("sv-osd-sw", "sv-buf-q3-6", "S-video monitor signal", VD, 41, fromPin=4)
E("sv-buf-q3-6", "out-sv-mon", "S-video monitor out", VD, 41)
E("sv-buf-q3-6", "sv-rec-mon", "copy of the S-video monitor output", VD, 41, toPin=12,
  note="Tap on the MON output line near the jack; it loops under the Q3,6 buffer and rises into pin 12 of the REC/MON switch.")
E("superimpose", "sv-osd-sw", "on-screen display signal for the S-video monitor output", VD, 41, toPin=3,
  note="The SUPERIMPOSE output line continues past Q10 to the right edge of the video section, down, and back left along the bottom (y≈3205) to pin 3 of the 'C SIGNAL' switch.")
# S-video detector control (dashed)
E("sv-signal-detector", "osd-source-sw", "S-video present (control)", CT, 41, style="dashed")
E("sv-signal-detector", "sync-detector", "S-video present (control)", CT, 41, style="dashed")
E("sv-signal-detector", "osd-out-sw", "S-video present (control)", CT, 41, style="dashed",
  note="The dashed line runs along the top (y≈2395), down the right-hand side and into the IC9 switch from the right.")

# =============================================================== SHEET 41, composite video
for t in ["in-cv-aux", "in-cv-ld", "in-cv-tv", "in-cv-vcr1", "in-cv-vcr2", "in-cv-vcr3"]:
    E(t, "cv-input-selector", "composite video", VD, 41, bundle="cv-sources")
for t in ["in-cv-aux", "in-cv-ld", "in-cv-tv", "in-cv-vcr2", "in-cv-vcr3"]:
    E(t, "cv-vcr1-rec-selector", "composite video", VD, 41, bundle="cv-sources-vcr1", note="Second merged line. VCR1 IN crosses it without joining.")
E("cv-vcr1-rec-selector", "cv-buf-ic401-vcr1", "composite video for VCR1 recording", VD, 41, fromPin=3, toPin=5)
E("cv-buf-ic401-vcr1", "out-cv-vcr1", "composite video out to VCR1", VD, 41, fromPin=7)
E("cv-input-selector", "osd-source-sw", "selected composite video (for sync detection)", VD, 41, fromPin=3, toPin=1)
E("cv-input-selector", "cv-buf-ic401", "selected composite video", VD, 41, fromPin=3, toPin=3)
E("cv-input-selector", "cv-buf-ic2-in", "selected composite video", VD, 41, fromPin=3, toPin=5)
E("cv-buf-ic401", "cv-inhibit-vcr2", "selected composite video", VD, 41, fromPin=1, toPin=1)
E("cv-buf-ic401", "cv-inhibit-vcr3", "selected composite video", VD, 41, fromPin=1, toPin=3)
E("cv-inhibit-vcr2", "cv-buf-q401", "composite video for VCR2 recording", VD, 41, fromPin=15)
E("cv-buf-q401", "out-cv-vcr2", "composite video out to VCR2", VD, 41)
E("cv-inhibit-vcr3", "cv-rec-mon", "composite video for VCR3 recording", VD, 41, fromPin=4, toPin=13)
E("cv-rec-mon", "cv-buf-q402", "composite video for the VCR3 output", VD, 41, fromPin=14)
E("cv-buf-q402", "out-cv-vcr3", "composite video out to VCR3", VD, 41)
E("cv-buf-ic2-in", "osd-out-sw", "selected composite video (picture without on-screen display)", VD, 41, fromPin=7, toPin=12)
E("osd-source-sw", "sync-detector", "video for sync detection (composite or S-video)", VD, 41, fromPin=15)
E("sync-detector", "superimpose", "sync timing for the on-screen display", VD, 41, lines=2, note="Two separate arrows rise from the SYNC SIGNAL DETECTOR into SUPERIMPOSE IC12.")
E("superimpose", "osd-buf-q10", "on-screen display signal", VD, 41)
E("osd-buf-q10", "osd-out-sw", "on-screen display signal", VD, 41, toPin=13)
E("osd-out-sw", "cv-buf-ic2-out", "monitor video (with or without on-screen display)", VD, 41, fromPin=14, toPin=3)
E("cv-buf-ic2-out", "out-cv-mon", "composite video monitor out", VD, 41, fromPin=1)
E("cv-buf-ic2-out", "cv-rec-mon", "copy of the composite monitor output", VD, 41, fromPin=1, toPin=12,
  note="Tap on the MON output line (bottom of the video section) rising into pin 12 of the REC/MON switch.")

# =============================================================== control stubs: dashed arrows whose source is not drawn
CONTROL_STUBS = []
def STUB(node, page, at, text):
    assert node in IDS
    CONTROL_STUBS.append({"node": node, "pdfPage": page, "at": [int(at[0]), int(at[1])], "asDrawn": text,
                          "src": {"pdfPage": page, "manualPage": MP[page], "at": [int(at[0]), int(at[1])]}})
STUB("muting", 41, (2092, 440), "short dashed arrow pointing down into the top of the MUTING block; no source drawn")
STUB("speaker-relay", 41, (2812, 440), "short dashed arrow pointing down into the top of the SPEAKER RELAY block; no source drawn")
STUB("sv-input-selector", 41, (1650, 2500), "short dashed arrow into the top of the block; no source drawn")
STUB("sv-vcr1-rec-selector", 41, (1648, 2685), "short dashed arrow into the top of the block; no source drawn")
STUB("sv-inhibit-vcr2", 41, (1743, 2955), "short dashed arrow into the switch from above; no source drawn")
STUB("sv-inhibit-vcr3", 41, (1817, 3095), "short dashed arrow into the switch from above; no source drawn")
STUB("sv-rec-mon", 41, (1669, 3092), "short dashed arrow into the switch from above; no source drawn")
STUB("cv-input-selector", 41, (3272, 2440), "short dashed arrow into the top of the block; no source drawn")
STUB("cv-vcr1-rec-selector", 41, (3272, 2620), "short dashed arrow into the top of the block; no source drawn")
STUB("cv-inhibit-vcr2", 41, (3270, 2895), "short dashed arrow into the switch from above; no source drawn")
STUB("cv-inhibit-vcr3", 41, (3345, 3030), "short dashed arrow into the switch from above; no source drawn")
STUB("cv-rec-mon", 41, (3195, 3030), "short dashed arrow into the switch from above; no source drawn")
STUB("superimpose", 41, (3948, 2480), "short dashed arrow into the top of the block; no source drawn")
for ch in ("l", "r", "c", "lfe", "rl", "rr"):
    STUB("sw-ext-" + ch, 40, (2596, 2700), "dashed vertical line labelled 'EXT. DECODER' passing through all six IC3 switches (their common control); no source drawn")

# =============================================================== control links NOT drawn on the block diagram (from the IC data pin tables)
CONTROL_LINKS = []
def CL(frm, to, signal, pins, pdf, man, conf="medium", **kw):
    assert frm in IDS and to in IDS, (frm, to)
    d = {"from": frm, "to": to, "signal": signal, "pins": pins, "drawnOnBlockDiagram": False,
         "kind": "derived", "basis": "pin table of the %s (function text quoted in 'pins'); the destination block is inferred from the function text and the part types in the parts list" % ("MAIN CPU IC1 HD64F3337YF16" if frm == "main-cpu" or to == "main-cpu" else "SUB CPU IC1 HD6473257P10"),
         "confidence": conf, "src": {"pdfPage": pdf, "manualPage": man}}
    d.update(kw)
    d = dict([("id", "c%03d" % (len(CONTROL_LINKS) + 1))] + list(d.items()))
    CONTROL_LINKS.append(d)
M1, M2 = (25, "23"), (26, "24")
S1, S2 = (27, "25"), (28, "26")
CL("main-cpu", "relay-driver", "power relay on/off", [{"pin": 69, "name": "PRY", "function": "Power relay"}], *M2, conf="high", drawnOnBlockDiagram=True)
CL("main-cpu", "speaker-relay", "speaker relays on/off", [{"pin": 68, "name": "SRY", "function": "Speaker relay"}], *M2, conf="high")
CL("main-cpu", "muting", "full mute of all line outputs", [{"pin": 66, "name": "FMT", "function": "Full mute"}], *M2)
CL("main-cpu", "main-level", "main level 0 / −10 dB", [{"pin": 67, "name": "MLV", "function": "Main level : 0dB/-10dB(H/L)"}], *M2, conf="high")
CL("main-cpu", "hp-mute", "headphone mute", [{"pin": 39, "name": "HMT", "function": "Head phones mute"}], *M2)
CL("main-cpu", "motor-drive", "volume motor up / down", [{"pin": 24, "name": "VUP(volume)", "function": "Stop : HI, Up : LO, Down : HI"}, {"pin": 25, "name": "VDN(volume)", "function": "Stop : HI, Up : HI, Down : LO"}], *M1, conf="high")
CL("main-cpu", "fan-control", "fan speed", [{"pin": 37, "name": "FAN", "function": "DAC output for Fan drive"}], *M2, conf="high")
CL("protection", "main-cpu", "protection inputs", [{"pin": 65, "name": "PRI", "function": "Power amplifier excess current detect"}, {"pin": 31, "name": "PRD", "function": "Power amplifier output DC detect"},
                                                 {"pin": 30, "name": "PRV", "function": "Power supply error detect"}, {"pin": 34, "name": "THM", "function": "Radiator temperature detect"}], *M2, conf="medium", drawnOnBlockDiagram=True)
CL("remocon", "main-cpu", "remote control code", [{"pin": 19, "name": "REM", "function": "Remocon in"}], *M1, conf="high", drawnOnBlockDiagram=True)
CL("key", "main-cpu", "front-panel keys", [{"pin": 32, "name": "KEY", "function": "Key scan"}], *M2, conf="high", drawnOnBlockDiagram=True)
CL("main-cpu", "fl-driver", "display driver reset and chip enables", [{"pin": 16, "name": "FLR", "function": "FL driver reset"}, {"pin": 71, "name": "CEL1", "function": "CE: LC7824/LC75710NE/LC7535"},
                                                                     {"pin": 72, "name": "CEL2", "function": "CE: LC75710NE/LC78213...."}, {"pin": 74, "name": "SCK", "function": "External clock"}, {"pin": 75, "name": "SDT", "function": "External data"}], *M2, conf="high", drawnOnBlockDiagram=True)
CL("main-cpu", "sub-cpu", "inter-microcomputer serial link and sub-CPU reset", [{"pin": 9, "name": "CLK", "function": "COM: CLOCK"}, {"pin": 10, "name": "STM", "function": "COM: RXD"}, {"pin": 11, "name": "MTS", "function": "COM: TXD"},
                                                                                {"pin": 13, "name": "MRQ", "function": "COM: O-STROBE"}, {"pin": 20, "name": "SRQ", "function": "Strobe from Sub CPU"}, {"pin": 15, "name": "SBR", "function": "Sub CPU reset"}], *M1, conf="high", drawnOnBlockDiagram=True)
for n in ("an-input-selector", "tape2-monitor", "tape1-rec-out-selector", "vcr1-rec-out-selector", "vcr23-inhibit"):
    CL("main-cpu", n, "serial control of the analog audio selector ICs", [{"pin": 70, "name": "CET", "function": "CE: TC9273N/TC9162AN"}, {"pin": 74, "name": "SCK", "function": "External clock"}, {"pin": 75, "name": "SDT", "function": "External data"}], *M2)
for n in ("center-level", "subwoofer-level"):
    CL("main-cpu", n, "serial control of the electronic level controls (IC6/IC7, CEL1)", [{"pin": 71, "name": "CEL1", "function": "CE: LC7824/LC75710NE/LC7535"}, {"pin": 74, "name": "SCK", "function": "External clock"}, {"pin": 75, "name": "SDT", "function": "External data"}], *M2,
       note="FUNCTION schematic (pdfPage 57) prints CEL1 beside IC6/IC7 pin 14.")
for n in ("front-level", "rear-level"):
    CL("main-cpu", n, "serial control of the electronic level controls (IC8/IC9, CEL2)", [{"pin": 72, "name": "CEL2", "function": "CE: LC75710NE/LC78213...."}, {"pin": 74, "name": "SCK", "function": "External clock"}, {"pin": 75, "name": "SDT", "function": "External data"}], *M2, conf="high",
       note="FUNCTION schematic (pdfPage 57 [4370,3120,740,420] and [4430,3870,700,408]) prints CEL2 beside IC8/IC9 pin 14; the CPU pin table's 'LC7535' under CEL1 refers to IC6/IC7 only (astra-B-010).")
for n in ("sw-dsp-bypass-l", "sw-dsp-bypass-r", "sw-ext-l", "sw-ext-r", "sw-ext-c", "sw-ext-lfe", "sw-ext-rl", "sw-ext-rr", "sw-bassret-l", "sw-bassret-r", "sw-hpf-main-l", "sw-hpf-main-r",
          "sw-bass-main-l", "sw-bass-main-r", "sw-bass-rear-l", "sw-bass-rear-r", "sw-hpf-rear-l", "sw-hpf-rear-r", "sw-front-mix"):
    CL("main-cpu", n, "serial control of the analog function switches (IC3 LC78211, IC4/IC5 LC78213)", [{"pin": 72, "name": "CEL2", "function": "CE: LC75710NE/LC78213...."}, {"pin": 74, "name": "SCK", "function": "External clock"}, {"pin": 75, "name": "SDT", "function": "External data"}], *M2, conf="high",
       note="The FUNCTION schematic (pdfPage 57 [5180,4120,1020,450]) prints CEL2 beside pin 13 of IC3 LC78211 and IC4/IC5 LC78213, so they share this chip-enable with the IC8/IC9 level controls; on DSP (3) (pdfPage 58) R926 also takes CEL2 to the display driver IC901 CELB. The CPU pin-table text names only LC78213 and ends in '....'.")
CL("main-cpu", "superimpose", "serial control of the on-screen display IC", [{"pin": 76, "name": "CES", "function": "CE: M35013"}, {"pin": 74, "name": "SCK", "function": "External clock"}, {"pin": 75, "name": "SDT", "function": "External data"}], *M2, conf="high")
CL("sync-detector", "main-cpu", "vertical sync detect / sync source select", [{"pin": 80, "name": "VSY", "function": "V-sync detect"}, {"pin": 77, "name": "E/I", "function": "Video Sync : External/Internal(H/L)"}], *M2)
CL("reset", "main-cpu", "reset", [{"pin": 1, "name": "RES", "function": "Reset"}], *M1, conf="high", drawnOnBlockDiagram=True)
CL("sub-cpu", "dir", "DIR control and status", [{"pin": 1, "name": "KM1", "function": "DIR forcible mode (L : ANALOG)"}, {"pin": 2, "name": "CLD", "function": "DIR CE"}, {"pin": 3, "name": "CCK", "function": "DIR CLK"},
                                                {"pin": 4, "name": "CD0", "function": "DIR data"}, {"pin": 5, "name": "/DIRER", "function": "DIR ERR detect interrupt"}, {"pin": 17, "name": "/ICA", "function": "DIR/AC3PLav IC"}], *S1, conf="high")
CL("sub-cpu", "adc", "A/D converter control", [{"pin": 18, "name": "/AD", "function": "A/D"}, {"pin": 19, "name": "ADSEL", "function": "SOURCE/MIC Normal : \"H\" (SOURCE)"}], *S1)
CL("sub-cpu", "ac3-decoder", "decoder serial interface and mute status", [{"pin": 21, "name": "AC3MT", "function": "AC3PL MUTE"}, {"pin": 24, "name": "/CE", "function": "AC3PLav/DTS I/F"}, {"pin": 25, "name": "TXDO", "function": "AC3PLav/DTS I/F"},
                                                                          {"pin": 26, "name": "RXDO", "function": "AC3PLav/DTS I/F"}, {"pin": 27, "name": "SCKO", "function": "AC3PLav/DTS I/F"}], *S2, conf="high",
   note="Pin 17 /ICA 'DIR/AC3PLav IC' (pdfPage 27) also belongs to this decoder.")
CL("sub-cpu", "dts-decoder", "DTS decoder interface, mode and reset", [{"pin": 6, "name": "DTS", "function": "DTS decoder"}, {"pin": 22, "name": "/RSEL", "function": "RECIEVE SEL (L : DTS)"}, {"pin": 23, "name": "/HREQ", "function": "DTS HOST REQUEST"},
                                                                       {"pin": 40, "name": "/DTSB", "function": "DTS BOARD (Low active)"}, {"pin": 41, "name": "MODC", "function": "DTS MODE"}, {"pin": 42, "name": "MODB", "function": "DTS MODE"},
                                                                       {"pin": 43, "name": "MODA", "function": "DTS MODE"}, {"pin": 44, "name": "PINIT", "function": "DTS PLL INITIALIZE"}, {"pin": 45, "name": "/DTSRST", "function": "DTS RESET"}], *S2, conf="high", srcAlso=[{"pdfPage": 27, "manualPage": "25", "what": "pin 6"}],
   note="Function texts are quoted with the manual's spelling ('RECIEVE'). Whether /RSEL also operates the IC30 decoder-output selector is not stated.")
CL("sub-cpu", "dsp", "CDSP bus, interrupt and input mute", [{"pin": 7, "name": "/IRQ", "function": "CDSP interrrupt request"}, {"pin": 46, "name": "/ICB", "function": "CDSP IC"}, {"pin": 47, "name": "/MUI", "function": "CDSP INPUT MUTE"},
                                                            {"pin": 49, "name": "/WAIT", "function": "CDSP Wait"}, {"pin": 50, "name": "/MOE", "function": "CDSP OE (Output enable)"}, {"pin": 51, "name": "/MWE", "function": "CDSP WE (Write enable)"},
                                                            {"pin": 52, "name": "/MCE", "function": "CDSP CE (Chip enable)"}, {"pin": "53-56", "name": "MA3-MA0", "function": "CDSP address"}, {"pin": "57-64", "name": "MD0-MD7", "function": "CDSP data bus"}], *S2, conf="high", drawnOnBlockDiagram=True, srcAlso=[{"pdfPage": 27, "manualPage": "25", "what": "pin 7"}])
for d in ("dac-main", "dac-center-lfe", "dac-front", "dac-rear"):
    CL("sub-cpu", d, "D/A converter mute", [{"pin": 33, "name": "DMT", "function": "DAC MUTE (H : MUTE)"}], *S2, conf="medium", note="The pin table does not say which of the four DACs the signal reaches; all four are assumed.")
CL("rf-demod", "sub-cpu", "demodulator mute/lock status", [{"pin": 35, "name": "MUTO", "function": "DEM MUTO"}], *S2, conf="high",
   note="DIAG status text (pdfPage 22): 'DEM MUTO (\"0\" when AC-3 RF signal is input)'.")
for n, pin, nm, fn in [("dig-sw-dvd-vcr3", 36, "DVOPT", "DVD/VCR3 OPTICAL"), ("dig-sw-tv-dbs", 37, "TVOPT", "TV/DBS OPTICAL"), ("dig-sw-cd", 38, "CDOPT", "CD OPTICAL")]:
    CL(n, "sub-cpu", "optical-input status for this source", [{"pin": pin, "name": nm, "function": fn}], *S2, conf="low",
       note="The SUB CPU has an input named after each source that has both a coaxial and an optical jack. It is assumed to tell the microcomputer whether the optical input is in use; the exact circuit is on schematic DSP-1 (pdfPage 56).")
