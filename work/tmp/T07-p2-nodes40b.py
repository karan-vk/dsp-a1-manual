# T07 builder, part 2b: sheet 40 nodes: analog inputs, record-out selectors, external decoder input,
# and the per-channel analog chain (switching, volume, tone, bass management, headphones).

def XF(ref, typ):
    """FUNCTION-board IC cross-reference: IC1-6 are on pdfPage 64 (manual p.76), IC7 onwards on pdfPage 65 (p.77)."""
    n = int(''.join(ch for ch in ref if ch.isdigit()))
    return X(ref, typ, 64 if n <= 6 else 65, "76" if n <= 6 else "77")

def XT(ref, typ):
    return X(ref, typ, 78, "90-91")

CHNAME = {"L": "main left", "R": "main right", "C": "center", "LFE": "LFE (low-frequency effects, the '.1' channel)",
          "FL": "front effect left", "FR": "front effect right", "RL": "rear left", "RR": "rear right"}
CHLANE = {"L": "main", "R": "main", "C": "center", "LFE": "sub", "FL": "front", "FR": "front", "RL": "rear", "RR": "rear",
          "SW L": "sub", "SW M": "sub", "SW R": "sub"}
CHROW = {"L": 0, "R": 1, "C": 2, "SW L": 3, "LFE": 4, "SW M": 4, "SW R": 5, "FL": 6, "FR": 7, "RL": 8, "RR": 9}

# ---------------------------------------------------------------- analog inputs and record outputs
N("phono-eq", "EQ IC401", "amp", "analog-audio", 40, [1087, 1642, 107, 53], "analog-in", 1, 0,
  "The phono equaliser. A record-player cartridge gives a very weak signal with too little bass and too much treble (records are cut that way on purpose). This stage amplifies it a lot and corrects the tone balance (the 'RIAA' curve) so it matches the other sources. Hum or one dead channel on PHONO only points here.",
  "Phono (RIAA) equaliser amplifier IC401, both halves drawn in one triangle: inputs pins 5 and 3, outputs pins 7 and 1. Parts list: IC401 NJM2068LD. Output goes to the analog INPUT SELECTOR.",
  ic="IC401", refs=["IC401"], symbol="amplifier triangle", channels=["L", "R"],
  pins={"in": [{"pin": 5}, {"pin": 3}], "out": [{"pin": 7}, {"pin": 1}]}, lane="source-analog", **B_DSP5,
  crossRef=[X("IC401", "NJM2068LD", 74, "86")],
  note="This IC401 is on the DSP board. The VIDEO board has its own, different IC401 (a video buffer).")
N("an-input-selector", "INPUT SELECTOR IC403,405", "selector", "analog-audio", 40, [1273, 1622, 139, 95], "analog-in", 2, 0,
  "The analog input selector: an electronic rotary switch. All the analog source sockets arrive here and it passes on the left/right pair from the one source you have chosen. A source that is silent on analog but fine on another amplifier input points to this switch or the microcomputer lines that control it.",
  "Analog source selector IC403, IC405 (parts list: TC9273N-004, two off). Inputs: PHONO via EQ IC401, and one merged bundle line carrying CD, TUNER, MD/TAPE1, LD, VCR1 PB, VCR2 PB, DVD/VCR3 PB and VIDEO AUX. Output: to TAPE2 MONITOR IC404 and to the TAPE2 REC jacks.",
  ic="IC403,405", refs=["IC403", "IC405"], channels=["L", "R"], lane="source-analog", **B_DSP5,
  crossRef=[X("IC403", "TC9273N-004", 74, "86"), X("IC405", "TC9273N-004", 74, "86")],
  note="IC403/IC405 here are on the DSP board. The VIDEO board has different parts with the numbers IC402-IC404.")
N("tape2-monitor", "TAPE2 MONITOR IC404", "selector", "analog-audio", 40, [1503, 1623, 120, 93], "analog-in", 3, 0,
  "The tape-monitor switch. Normally it passes on the selected source. With TAPE 2 MONITOR switched on it passes on the sound coming back from the TAPE2 recorder instead, so you can listen to a recording while it is being made.",
  "Tape-2 monitor changeover, a section of IC404 (parts list: TC9162AN). Inputs: analog INPUT SELECTOR output and the TAPE2 input jacks. Output to buffer IC402.",
  ic="IC404", refs=["IC404"], channels=["L", "R"], lane="source-analog", **B_DSP5, crossRef=[X("IC404", "TC9162AN", 74, "86")])
N("an-buf-ic402", "IC402", "buffer", "analog-audio", 40, [1651, 1642, 107, 53], "analog-in", 4, 0,
  "A buffer amplifier after the selector. A buffer does not change the sound; it gives the signal enough strength to feed several places at once, here the A/D converter, the direct (bypass) path to the volume control, and the record-out selectors.",
  "Selector output buffer IC402 (parts list: NJM2068LD): inputs pins 3 and 5, outputs pins 1 and 7. Its output splits three ways: up to AD AK5391, down the bypass line to the DSP/BYPASS switches (IC3), and to the TAPE1 / VCR1 record-out selectors and the VCR2,VCR3 INHIBIT switch.",
  ic="IC402", refs=["IC402"], symbol="amplifier triangle", channels=["L", "R"],
  pins={"in": [{"pin": 3}, {"pin": 5}], "out": [{"pin": 1}, {"pin": 7}]}, lane="source-analog", **B_DSP5,
  crossRef=[X("IC402", "NJM2068LD", 74, "86")])
N("tape1-rec-out-selector", "TAPE1 REC OUT SELECTOR IC404", "selector", "analog-audio", 40, [1598, 1865, 137, 114], "analog-in", 4, 2,
  "Chooses what is sent to the MD/TAPE1 REC sockets for recording. It makes sure a recorder is never fed its own output (which would cause howling feedback).",
  "MD/TAPE1 record-out selector, a section of IC404 (TC9162AN). Lines drawn into it: the selected-source line from IC402 and a branch taken from the CD input line. Output to the MD/TAPE1 REC jacks.",
  ic="IC404", refs=["IC404"], channels=["L", "R"], lane="rec-out", **B_DSP5, crossRef=[X("IC404", "TC9162AN", 74, "86")])
N("vcr1-rec-out-selector", "VCR1 REC OUT SELECTOR IC403,405", "selector", "analog-audio", 40, [1598, 2024, 137, 115], "analog-in", 4, 3,
  "Chooses what sound is sent to the VCR1 REC sockets. VCR1 has its own selector so that it can record one source while you listen to another.",
  "VCR1 record-out selector, sections of IC403/IC405 (TC9273N-004). Lines drawn into it: the selected-source line from IC402 and the merged analog source bundle (the same bundle line that feeds the INPUT SELECTOR). Output to the VCR1 REC jacks.",
  ic="IC403,405", refs=["IC403", "IC405"], channels=["L", "R"], lane="rec-out", **B_DSP5,
  crossRef=[X("IC403", "TC9273N-004", 74, "86"), X("IC405", "TC9273N-004", 74, "86")])
N("vcr23-inhibit", "VCR2,VCR3 INHIBIT IC404", "selector", "analog-audio", 40, [1559, 2335, 174, 92], "analog-in", 4, 5,
  "A safety switch for the VCR2 and DVD/VCR3 record outputs. When VCR2 (or VCR3) is itself the selected source, the switch cuts off the signal going back to that same recorder, so that it is never fed its own output.",
  "Record-output inhibit switches for VCR2 REC and DVD/VCR3 REC, sections of IC404 (TC9162AN). Fed with the selected source from IC402.",
  ic="IC404", refs=["IC404"], channels=["L", "R"], lane="rec-out", **B_DSP5, crossRef=[X("IC404", "TC9162AN", 74, "86")],
  explain={"kind": "derived", "basis": "block name 'INHIBIT' + topology; the exact inhibit condition is not printed on the block diagram", "confidence": "medium"})

# ---------------------------------------------------------------- 6-channel external decoder input
for nid, ref, bb, ip, op, jack, ch, row, tname in [("ext-buf-main-l", "IC406", [1089, 2650, 61, 40], 5, 7, "MAIN L", "L", 0, "uPC4570G2"),
                                                 ("ext-buf-center", "IC407", [1089, 2724, 61, 42], 5, 7, "CENTER", "C", 1, "uPC4570G2"),
                                                 ("ext-buf-main-r", "IC406", [1089, 2804, 61, 40], 3, 1, "MAIN R", "R", 2, "uPC4570G2"),
                                                 ("ext-buf-surround-l", "IC408", [1089, 2881, 61, 41], 5, 7, "SURROUND L", "RL", 3, "uPC4570G2"),
                                                 ("ext-buf-surround-r", "IC408", [1089, 2958, 61, 42], 3, 1, "SURROUND R", "RR", 4, "uPC4570G2"),
                                                 ("ext-buf-sub-woofer", "IC407", [1089, 3037, 61, 40], 3, 1, "SUB WOOFER", "LFE", 5, "uPC4570G2")]:
    N(nid, ref, "buffer", "analog-audio", 40, bb, "ext-in", 1, row,
      "A buffer amplifier for the %s socket of the EXTERNAL DECODER input. These six sockets let you connect a separate decoder box (for a future surround format); its six already-decoded analog channels skip the amplifier's own digital section completely." % jack,
      "EXT. DECODER IN buffer for %s: half of %s (parts list: µPC4570G2), input pin %d, output pin %d. The six buffered signals run as one bundle to the 'EXT. DECODER' switches (IC3) just before the master volume." % (jack, ref, ip, op),
      ic=ref, refs=[ref], symbol="amplifier triangle", channels=[ch], pins={"in": [{"pin": ip}], "out": [{"pin": op}]},
      lane="ext-decoder", **B_DSP5, crossRef=[X(ref, tname, 74, "86")])

# ---------------------------------------------------------------- source switching in front of the volume control
for ch, c in [("L", (2476, 1312)), ("R", (2476, 1432))]:
    N("sw-dsp-bypass-" + ch.lower(), "DSP/BYPASS IC3", "selector", "analog-audio", 40, pt(*c), "channels", 0, CHROW[ch],
      "The DSP/BYPASS switch for the %s channel. In the normal position the channel takes its sound from the D/A converter (sound that has been through the digital processor). In BYPASS it takes the analog source directly, untouched by any digital circuitry, the purest path for stereo listening." % CHNAME[ch],
      "DSP/BYPASS changeover for %s, a section of IC3 on the FUNCTION board (parts list: LC78211 analog function switch). Inputs: DAC output buffer IC32 (signal DA%s) from the left and the analog bypass line from IC402 from below. The label 'DSP/BYPASS IC3' is printed once, above the L switch." % (ch, ch),
      ic="IC3", refs=["IC3"], symbol="circled X (switch)", channels=[ch], lane="main", **B_FUNC, crossRef=[XF("IC3", "LC78211")],
      switchPositions=["DSP", "BYPASS"],
      note="This IC3 is on the FUNCTION board; the DSP board has a different IC3 (an SRAM).")
for ch, c in [("L", (2602, 1312)), ("R", (2602, 1432)), ("C", (2601, 1731)), ("LFE", (2601, 1849)), ("RL", (2599, 2297)), ("RR", (2598, 2418))]:
    N("sw-ext-" + ch.lower(), "IC3", "selector", "analog-audio", 40, pt(*c), "channels", 1, CHROW[ch],
      "The EXTERNAL DECODER switch for the %s channel. When you select the external decoder input, this switch disconnects the amplifier's own signal and connects the matching socket of the six-channel EXT. DECODER input instead." % CHNAME[ch],
      "EXT. DECODER changeover for %s, a section of IC3 (FUNCTION board, LC78211). Six such switches sit on a dashed vertical line labelled 'EXT. DECODER' (their common control). Inputs: the internal channel signal from the left and, by a diagonal arrow, the external-decoder bundle from below. Output to the pre-volume buffer." % ch,
      ic="IC3", refs=["IC3"], symbol="circled X (switch)", channels=[ch], lane=CHLANE[ch], **B_FUNC, crossRef=[XF("IC3", "LC78211")],
      switchPositions=["internal", "EXT. DECODER"])

for nid, ref, bb, ip, op, ch in [("buf-ic11-l", "IC11", [2687, 1290, 58, 43], 3, 1, "L"), ("buf-ic11-r", "IC11", [2687, 1411, 58, 43], 5, 7, "R"),
                                 ("buf-ic12-c", "IC12", [2687, 1710, 58, 42], 3, 1, "C"), ("buf-ic12-lfe", "IC12", [2687, 1829, 58, 42], 5, 7, "LFE"),
                                 ("buf-ic13-rl", "IC13", [2684, 2276, 59, 42], 5, 7, "RL"), ("buf-ic13-rr", "IC13", [2684, 2397, 59, 42], 3, 1, "RR")]:
    N(nid, ref, "buffer", "analog-audio", 40, bb, "channels", 2, CHROW[ch],
      "A buffer amplifier for the %s channel, just in front of the master volume control. It isolates the switches before it from the volume control after it." % CHNAME[ch],
      "Pre-volume buffer for %s: half of %s on the FUNCTION board (parts list: µPC4570G2), input pin %d, output pin %d, feeding MASTER VOLUME VR101." % (ch, ref, ip, op),
      ic=ref, refs=[ref], symbol="amplifier triangle", channels=[ch], pins={"in": [{"pin": ip}], "out": [{"pin": op}]},
      lane=CHLANE[ch], **B_FUNC, crossRef=[XF(ref, "uPC4570G2")],
      note="This %s is an op-amp on the FUNCTION board; the DSP board has a D/A converter with the same number." % ref)
N("master-volume", "MASTER VOLUME VR101", "volume", "analog-audio", 40, [2796, 1288, 63, 1156], "channels", 3, 0,
  "The master volume control: one knob that turns eight volume controls at once (main L and R, center, LFE, front effect L and R, rear L and R), so all channels get louder or quieter together. It is a real mechanical control turned by hand or, from the remote, by a small motor. Crackling when the knob is turned, or one channel fading in and out, points to this part.",
  "8-gang motor-driven potentiometer VR101, drawn as one tall block crossing the L, R, C, LFE, FL, FR, RL and RR lines. A dashed (mechanical) line links it to motor M, driven by MOTOR DRIVE IC302. The front effect channels FL/FR enter it straight from DAC buffer IC34 (no EXT. DECODER switch, no pre-volume buffer).",
  ic="VR101", refs=["VR101"], channels=["L", "R", "C", "LFE", "FL", "FR", "RL", "RR"], lane="main", rowSpan=10, **B_FUNC,
  explain={"kind": "derived", "basis": "block crosses eight signal lines on the drawing; 'motor-driven' from the dashed link to M / MOTOR DRIVE IC302", "confidence": "high"})
N("volume-motor", "M", "other", "control", 40, pt(2823, 2533, 30), "channels", 3, 11,
  "The small electric motor that turns the volume knob when you press volume up/down on the remote control.",
  "Volume motor (circle marked M) mechanically coupled (dashed line) to VR101; driven by MOTOR DRIVE IC302.",
  ic="M", refs=[], symbol="circle marked M", lane="control")
N("motor-drive", "MOTOR DRIVE IC302", "other", "control", 40, [2769, 2680, 106, 86], "channels", 3, 12,
  "The driver chip that supplies current to the volume motor, in either direction, when the microcomputer asks for volume up or down.",
  "Motor driver IC302 (parts list, P.C.B. TONE CONTROL: LB1641 bidirectional motor driver). No control line into it is drawn on the block diagram.",
  ic="IC302", refs=["IC302"], lane="control", **B_TONE, crossRef=[XT("IC302", "LB1641")],
  note="This IC302 (motor driver) is not the IC302 of the DTS decoder (an EPROM on the DSP board).")
for nid, ref, bb, ip, op, ch in [("buf-ic14-l", "IC14", [2913, 1290, 58, 43], 5, 7, "L"), ("buf-ic14-r", "IC14", [2913, 1411, 58, 43], 3, 1, "R"),
                                 ("buf-ic15-c", "IC15", [2913, 1710, 58, 42], 3, 1, "C"), ("buf-ic15-lfe", "IC15", [2913, 1829, 58, 42], 5, 7, "LFE"),
                                 ("buf-ic16-fl", "IC16", [2911, 1992, 59, 42], 5, 7, "FL"), ("buf-ic16-fr", "IC16", [2911, 2112, 59, 42], 3, 1, "FR"),
                                 ("buf-ic17-rl", "IC17", [2911, 2276, 59, 42], 5, 7, "RL"), ("buf-ic17-rr", "IC17", [2911, 2396, 59, 42], 3, 1, "RR")]:
    N(nid, ref, "buffer", "analog-audio", 40, bb, "channels", 4, CHROW[ch],
      "A buffer amplifier for the %s channel, right after the master volume control. From here on the signal is at the loudness you have set." % CHNAME[ch],
      "Post-volume buffer for %s: half of %s on the FUNCTION board (parts list: NJM2068MD), input pin %d, output pin %d." % (ch, ref, ip, op),
      ic=ref, refs=[ref], symbol="amplifier triangle", channels=[ch], pins={"in": [{"pin": ip}], "out": [{"pin": op}]},
      lane=CHLANE[ch], **B_FUNC, crossRef=[XF(ref, "NJM2068MD")],
      note="This %s is an op-amp on the FUNCTION board; the DSP board has a different part with the same number." % ref)

# ---------------------------------------------------------------- main L/R: bass return, bass extension, tone, balance
for ch, c in [("L", (3033, 1312)), ("R", (3033, 1432))]:
    N("sw-bassret-" + ch.lower(), "IC4", "selector", "analog-audio", 40, pt(*c), "channels", 5, CHROW[ch],
      "A switch that can add the low bass of the other channels into the %s channel. It is used when you have told the amplifier (SET MENU '1D LFE/BASS OUT' = MAIN or BOTH) that the main speakers, not a subwoofer, should play the deep bass." % CHNAME[ch],
      "Bass-return switch on main %s, a section of IC4 (FUNCTION board; parts list: LC78213 analog function switch). Inputs: the main signal from post-volume buffer IC14 and, from below, the line coming back from the SW %s low-pass filter via the unlabelled switch at the filter output. Output to BASS EXTENSION SW801." % (ch, ch),
      ic="IC4", refs=["IC4"], symbol="circled X (switch)", channels=[ch], lane="main", **B_FUNC, crossRef=[XF("IC4", "LC78213")],
      explain={"kind": "derived", "basis": "topology on the block diagram + SET MENU item 1D LFE/BASS OUT (SUBWOOFER / MAIN / BOTH) on pdfPage 7; the diagram itself does not name the menu item", "confidence": "medium"},
      note="The circled-X has two inputs; whether it adds the bass to the main signal or switches between them is not stated. Adding is assumed because the main signal must keep playing.")
N("bass-extension", "BASS EXTENSION SW801", "tone", "analog-audio", 40, [3102, 1219, 64, 245], "channels", 6, 0,
  "The BASS EXTENSION button on the front panel. When it is pressed the main left and right channels get a boost in the deep bass, to make small speakers sound fuller.",
  "BASS EXTENSION switch SW801 (TONE CONTROL board) in the main L and R lines, between the IC4 bass-return switches and buffer IC801.",
  ic="SW801", refs=["SW801"], channels=["L", "R"], lane="main", rowSpan=2, **B_TONE)
for nid, bb, ip, op, ch in [("buf-ic801-l", [3220, 1291, 60, 40], 5, 7, "L"), ("buf-ic801-r", [3220, 1410, 60, 43], 3, 1, "R")]:
    N(nid, "IC801", "buffer", "analog-audio", 40, bb, "channels", 7, CHROW[ch],
      "An amplifier stage for the %s channel that works together with the BASS EXTENSION switch and feeds the tone controls." % CHNAME[ch],
      "Half of IC801 (TONE CONTROL board; parts list: NJM2068LD), input pin %d, output pin %d, between BASS EXTENSION SW801 and TONE CONTROL VR801,802." % (ip, op),
      ic="IC801", refs=["IC801"], symbol="amplifier triangle", channels=[ch], pins={"in": [{"pin": ip}], "out": [{"pin": op}]},
      lane="main", **B_TONE, crossRef=[XT("IC801", "NJM2068LD")])
N("tone-control", "TONE CONTROL VR801,802", "tone", "analog-audio", 40, [3325, 1270, 63, 507], "channels", 8, 0,
  "The BASS and TREBLE knobs. They act on three channels (main left, main right and center) so the front of the sound stage keeps the same tone. The front effect, rear and subwoofer channels are not affected.",
  "Tone control potentiometers VR801, VR802 (TONE CONTROL board), drawn as one block crossing the L, R and C lines: L/R between IC801 and BALANCE VR803, C between the two halves of IC803.",
  ic="VR801,802", refs=["VR801", "VR802"], channels=["L", "R", "C"], lane="main", rowSpan=3, **B_TONE)
N("balance", "BALANCE VR803", "volume", "analog-audio", 40, [3435, 1269, 63, 194], "channels", 9, 0,
  "The BALANCE knob: it shifts the loudness between the main left and main right speakers.",
  "Balance potentiometer VR803 (TONE CONTROL board) in the main L and R lines, between the tone control and buffer IC802.",
  ic="VR803", refs=["VR803"], channels=["L", "R"], lane="main", rowSpan=2, **B_TONE)
for nid, bb, ip, op, ch in [("buf-ic802-l", [3541, 1291, 59, 40], 4, 2, "L"), ("buf-ic802-r", [3541, 1410, 59, 43], 6, 8, "R")]:
    N(nid, "IC802", "buffer", "analog-audio", 40, bb, "channels", 10, CHROW[ch],
      "The output stage of the tone-control section for the %s channel. After it the signal splits: one branch goes to the headphone amplifier, the other continues to the speaker outputs." % CHNAME[ch],
      "Half of IC802 (TONE CONTROL board; parts list: µPC4570HA, a single-in-line package, hence pin numbers 4→2 and 6→8), input pin %d, output pin %d. Output feeds the headphone muting/amp chain, H.P.F. IC21 with its bypass, and the IC4 main-to-subwoofer switch." % (ip, op),
      ic="IC802", refs=["IC802"], symbol="amplifier triangle", channels=[ch], pins={"in": [{"pin": ip}], "out": [{"pin": op}]},
      lane="main", **B_TONE, crossRef=[XT("IC802", "uPC4570HA")])
N("buf-ic803-c-pre", "IC803", "buffer", "analog-audio", 40, [3220, 1710, 60, 40], "channels", 7, CHROW["C"],
  "An amplifier stage for the center channel in front of the tone controls.",
  "Half of IC803 (TONE CONTROL board; parts list: NJM2068LD), input pin 3, output pin 1, between post-volume buffer IC15 and TONE CONTROL VR801,802.",
  ic="IC803", refs=["IC803"], symbol="amplifier triangle", channels=["C"], pins={"in": [{"pin": 3}], "out": [{"pin": 1}]},
  lane="center", **B_TONE, crossRef=[XT("IC803", "NJM2068LD")])
N("buf-ic803-c-post", "IC803", "buffer", "analog-audio", 40, [3541, 1710, 59, 40], "channels", 10, CHROW["C"],
  "The amplifier stage for the center channel after the tone controls. After it the center signal can go three ways: to the center output, into the main speakers (if you have no center speaker), or its bass to the subwoofer.",
  "Second half of IC803 (NJM2068LD), input pin 5, output pin 7, after the tone control. Its output feeds H.P.F. IC19 with its bypass, the −3dB pad toward Q105/Q106, and the center-to-subwoofer switch.",
  ic="IC803", refs=["IC803"], symbol="amplifier triangle", channels=["C"], pins={"in": [{"pin": 5}], "out": [{"pin": 7}]},
  lane="center", **B_TONE, crossRef=[XT("IC803", "NJM2068LD")])

# ---------------------------------------------------------------- headphones
N("hp-mute-20db", "MUTING -20dB Q801,802", "other", "analog-audio", 40, [3728, 1029, 54, 177], "channels", 11, -2,
  "A muting stage in the headphone feed. '−20 dB' means it can turn the level down to one tenth, which is what the MUTE button does (it lowers the sound a lot rather than cutting it completely).",
  "Headphone-feed −20 dB muting transistors Q801, Q802 (TONE CONTROL board), fed from the IC802 outputs (after tone and balance).",
  ic="Q801,802", refs=["Q801", "Q802"], channels=["L", "R"], lane="phones", rowSpan=2, **B_TONE)
N("hp-mute", "MUTING Q803,804", "other", "analog-audio", 40, [3850, 1029, 55, 177], "channels", 12, -2,
  "A second muting stage for the headphones that silences them completely, for example for a few seconds at switch-on so you do not hear thumps.",
  "Full muting transistors Q803, Q804 (TONE CONTROL board) between the −20 dB mute and headphone amplifier IC804.",
  ic="Q803,804", refs=["Q803", "Q804"], channels=["L", "R"], lane="phones", rowSpan=2, **B_TONE)
for nid, bb, ch, row in [("hp-amp-l", [3982, 1069, 62, 42], "L", -2), ("hp-amp-r", [3982, 1127, 62, 42], "R", -1)]:
    N(nid, "IC804", "amp", "analog-audio", 40, bb, "channels", 13, row,
      "The headphone amplifier (%s side). Headphones are not driven from the big power amplifiers in this model; they have their own small amplifier chip. So headphones can work even when a power amplifier or speaker relay has failed, a useful clue when fault-finding." % ("left" if ch == "L" else "right"),
      "Headphone amplifier, half of IC804 (TONE CONTROL board; parts list: NJM4556AL high-current dual op-amp), driving the PHONES jack. The label IC804 is printed once, between the two triangles; which triangle is L and which is R is not printed (upper taken as L).",
      ic="IC804", refs=["IC804"], symbol="amplifier triangle", channels=[ch], lane="phones", **B_TONE, crossRef=[XT("IC804", "NJM4556AL")])

# ---------------------------------------------------------------- main L/R speaker-size switching, feed to subwoofer, muting, center mix
for ch, bb, c5, c4 in [("L", [3900, 1293, 92, 36], (4034, 1314), (3935, 1380)), ("R", [3711, 1412, 93, 36], (3842, 1432), (3765, 1499))]:
    lo = ch.lower()
    N("hpf-main-" + lo, "H.P.F. IC21", "filter", "analog-audio", 40, bb, "channels", 11, CHROW[ch],
      "A high-pass filter for the %s channel. 'High-pass' means it lets the higher notes through and holds back the deep bass. It is switched in when you set the main speakers to SMALL, so that small speakers are not asked to play bass they cannot handle (that bass is sent to the subwoofer instead)." % CHNAME[ch],
      "High-pass filter on main %s, half of IC21 (FUNCTION board; parts list: µPC4570G2). A bypass line runs over the filter into the same IC5 switch, so the switch selects filtered or full-range. Corresponds to SET MENU '1C MAIN SPEAKER' LARGE/SMALL (pdfPage 7)." % ch,
      ic="IC21", refs=["IC21"], channels=[ch], lane="main", **B_FUNC, crossRef=[XF("IC21", "uPC4570G2")],
      explain={"kind": "derived", "basis": "topology (filter with bypass into a changeover switch) + SET MENU item 1C MAIN SPEAKER on pdfPage 7", "confidence": "medium"},
      note="This IC21 is on the FUNCTION board; the DSP board has a logic IC with the same number.")
    N("sw-hpf-main-" + lo, "IC5", "selector", "analog-audio", 40, pt(*c5), "channels", 12, CHROW[ch],
      "The switch that chooses between the full-range signal and the bass-reduced (high-pass filtered) signal for the %s speaker, the electronic form of the LARGE/SMALL speaker setting." % CHNAME[ch],
      "Changeover for main %s, a section of IC5 (FUNCTION board; parts list: LC78213): inputs = H.P.F. IC21 output (from the left) and the filter bypass (arrow from above). Output to the Q10%s section of AUDIO MUTING −20dB." % (ch, "7" if ch == "L" else "8"),
      ic="IC5", refs=["IC5"], symbol="circled X (switch)", channels=[ch], lane="main", **B_FUNC, crossRef=[XF("IC5", "LC78213")],
      switchPositions=["H.P.F. (speaker SMALL)", "bypass (speaker LARGE)"],
      note="This IC5 is on the FUNCTION board; the DSP board's IC5 is the YSS249 decoder.")
    N("sw-bass-main-" + lo, "IC4", "selector", "analog-audio", 40, pt(*c4), "channels", 11, 3 if ch == "L" else 5,
      "A switch that sends a copy of the %s channel toward the subwoofer outputs. It is closed when the main speakers are set to SMALL, so that their deep bass is played by the subwoofer." % CHNAME[ch],
      "On/off switch (one input), a section of IC4 (FUNCTION board, LC78213), taking main %s after IC802 and feeding summing point SW %s directly and, bracketed together with the other channel, summing point SW M." % (ch, ch),
      ic="IC4", refs=["IC4"], symbol="circled X (switch)", channels=[ch], lane="sub", **B_FUNC, crossRef=[XF("IC4", "LC78213")],
      explain={"kind": "derived", "basis": "topology + SET MENU items 1C MAIN SPEAKER and 1D LFE/BASS OUT on pdfPage 7", "confidence": "medium"})
N("mute-main", "AUDIO MUTING −20dB (Q107, Q105 Q106, Q108)", "other", "analog-audio", 40, [4411, 1269, 85, 195], "channels", 15, 0,
  "A block of four transistor switches at the end of the main-channel processing. Q107 and Q108 are the '−20 dB' mute for main left and right (the MUTE button turns the sound down to one tenth). Q105 and Q106 switch the center signal into the left and right channels when you have told the amplifier there is no center speaker.",
  "Block headed 'AUDIO MUTING −20dB' on the FUNCTION board containing Q107 (in the L line), Q108 (in the R line) and, between them, Q105/Q106, which pass the center signal (after the −3dB pad) to both the L and R summing points. Q105/Q106 correspond to SET MENU '1A CENTER SPEAKER' = NONE (pdfPage 7).",
  ic="Q105,106,107,108", refs=["Q105", "Q106", "Q107", "Q108"], channels=["L", "R", "C"], lane="main", rowSpan=2, **B_FUNC,
  labelAsPrinted="AUDIO MUTING −20dB / Q107 / Q105 Q106 / Q108",
  explain={"kind": "derived", "basis": "block heading + topology; that Q105/Q106 are switches (not attenuators) and the link to the CENTER SPEAKER = NONE setting are inferred", "confidence": "medium"},
  note="The heading '−20dB' is printed over the whole block; whether it applies to Q105/Q106 as well as Q107/Q108 is not stated.")
for ch, c in [("L", (4556, 1311)), ("R", (4556, 1431))]:
    N("sum-main-" + ch.lower(), "(summing point, no text)", "other", "analog-audio", 40, pt(*c), "channels", 16, CHROW[ch],
      "A mixing point: the %s signal and (when there is no center speaker) the center signal are added together here. The result is the finished %s line signal that goes on to the output stage." % (CHNAME[ch], CHNAME[ch]),
      "Summing point (circle with cross) on main %s: inputs from Q10%s and from Q105/Q106 (center, −3 dB). Output leaves the sheet as '%s'." % (ch, "7" if ch == "L" else "8", ch),
      ic="", refs=[], symbol="circle with + (summing point)", channels=[ch], lane="main")
N("pad-3db-center", "−3dB", "other", "analog-audio", 40, [4320, 1518, 93, 37], "channels", 14, 2,
  "An attenuator that lowers the center signal by 3 dB before it is shared between the left and right speakers. Two speakers playing the same sound add up louder than one, so the level is reduced to keep dialogue at the right loudness.",
  "−3 dB pad in the feed from the center channel (after IC803, before H.P.F. IC19) to Q105/Q106 and on to the L and R summing points ('phantom center').",
  ic="", refs=[], channels=["C"], lane="center",
  explain={"kind": "derived", "basis": "topology + general practice (a phantom center is fed to L and R at −3 dB)", "confidence": "medium"})
N("hpf-center", "H.P.F. IC19", "filter", "analog-audio", 40, [4366, 1714, 95, 37], "channels", 11, CHROW["C"],
  "A high-pass filter for the center channel: it removes the deep bass when the center speaker is set to SMALL, protecting a small center speaker.",
  "High-pass filter on the center channel, IC19 (FUNCTION board; parts list: µPC4570G2), with a bypass line over it into the unlabelled changeover switch that follows. Corresponds to SET MENU '1A CENTER SPEAKER' LARGE/SMALL.",
  ic="IC19", refs=["IC19"], channels=["C"], lane="center", **B_FUNC, crossRef=[XF("IC19", "uPC4570G2")],
  explain={"kind": "derived", "basis": "topology + SET MENU item 1A CENTER SPEAKER on pdfPage 7", "confidence": "medium"})
N("sw-hpf-center", "(switch, no text)", "selector", "analog-audio", 40, pt(4502, 1730), "channels", 12, CHROW["C"],
  "The switch that chooses between the full-range and the bass-reduced center signal (center speaker LARGE or SMALL).",
  "Changeover switch on the center line: inputs = H.P.F. IC19 output and the filter bypass (arrow from above). Output leaves the sheet as 'C'. No IC number is printed beside it.",
  ic="", refs=[], symbol="circled X (switch)", channels=["C"], lane="center", uncertain=True,
  note="No IC designator is printed at this switch. By analogy with the main and rear channels it is probably a section of IC4 or IC5 (LC78213), but that is not shown.",
  switchPositions=["H.P.F. (speaker SMALL)", "bypass (speaker LARGE)"])
N("sw-center-bass", "(switch, no text)", "selector", "analog-audio", 40, pt(4400, 1778), "channels", 11, 3,
  "A switch that sends the center channel toward the subwoofer outputs, used when the center speaker is SMALL so that its deep bass is played by the subwoofer.",
  "Switch with two arrowed inputs and one output: (1) from the left, a branch of the center line after IC803 pin 7 (post-tone, before H.P.F. IC19); (2) from the right, a line that comes from the output of post-volume buffer IC15 (pre-tone). Its output runs down to a brace that feeds SW M directly and SW L / SW R each through a −4.5dB pad. No IC number is printed beside it.",
  ic="", refs=[], symbol="circled X (switch)", channels=["C"], lane="sub", uncertain=True,
  note="No IC designator is printed. Why the switch has two center inputs (before and after the tone control) is not explained on the block diagram; check the FUNCTION schematic (pdfPage 57) before relying on this.",
  explain={"kind": "derived", "basis": "line tracing at high zoom; purpose inferred from SET MENU items 1A CENTER SPEAKER and 1D LFE/BASS OUT", "confidence": "low"})

# ---------------------------------------------------------------- subwoofer mixing (bass management)
for nid, bb, tgt, row in [("pad-lfe-swl", [3526, 1785, 95, 36], "SW L", 3), ("pad-lfe-swr", [3526, 1886, 95, 37], "SW R", 5)]:
    N(nid, "-4.5dB", "other", "analog-audio", 40, bb, "channels", 11, row,
      "An attenuator that lowers the LFE signal by 4.5 dB on its way to the %s output. The mono LFE signal is shared between the left and right subwoofer outputs; lowering each share keeps the total bass correct when two subwoofers play together." % tgt,
      "−4.5 dB pad between the LFE line (after post-volume buffer IC15 pin 7) and summing point %s. The LFE line splits three ways at a brace: this pad, its twin, and a direct feed to SW M." % tgt,
      ic="", refs=[], channels=["LFE"], lane="sub",
      explain={"kind": "derived", "basis": "topology; the reason for the 4.5 dB figure is general practice, not stated in the manual", "confidence": "medium"})
for nid, bb, tgt, row in [("pad-c-swl", [3988, 1936, 93, 37], "SW L", 3), ("pad-c-swr", [3988, 2032, 93, 36], "SW R", 5)]:
    N(nid, "−4.5dB", "other", "analog-audio", 40, bb, "channels", 12, row,
      "An attenuator that lowers the center channel's contribution by 4.5 dB on its way to the %s subwoofer output, for the same reason as the LFE pads: a mono signal shared between two outputs." % tgt,
      "−4.5 dB pad between the center-to-subwoofer switch output and summing point %s (entering the summing point from below)." % tgt,
      ic="", refs=[], channels=["C"], lane="sub",
      explain={"kind": "derived", "basis": "topology; reason for 4.5 dB is general practice", "confidence": "medium"})
for nid, c, name, row, what in [("sum-swl", (3933, 1802), "SW L", 3, "LFE (−4.5 dB), main L (via IC4), rear L (via IC4) and center (−4.5 dB)"),
                                ("sum-swm", (3839, 1851), "SW M", 4, "LFE (direct), main L+R (via IC4), rear L+R (via IC4) and center (direct)"),
                                ("sum-swr", (3765, 1905), "SW R", 5, "LFE (−4.5 dB), main R (via IC4), rear R (via IC4) and center (−4.5 dB)")]:
    N(nid, "(summing point, no text)", "other", "analog-audio", 40, pt(*c), "channels", 13, row,
      "A mixing point for the %s subwoofer output. Bass from several places is added together here: the LFE channel of the film soundtrack and the deep bass taken away from any speakers you have set to SMALL." % {"SW L": "left ('split L')", "SW M": "mono", "SW R": "right ('split R')"}[name],
      "Summing point for %s. Inputs as drawn: %s. Output to the low-pass filter for %s." % (name, what, name),
      ic="", refs=[], symbol="circle with + (summing point)", channels=[name], lane="sub")
for nid, bb, ref, name, row in [("lpf-swl", [3987, 1786, 94, 35], "IC25,26", "SW L", 3), ("lpf-swm", [3987, 1832, 94, 36], "IC23,24", "SW M", 4), ("lpf-swr", [3987, 1886, 94, 36], "IC25,26", "SW R", 5)]:
    N(nid, "L.P.F. " + ref, "filter", "analog-audio", 40, bb, "channels", 14, row,
      "A low-pass filter for the %s subwoofer signal. 'Low-pass' means only the deep bass gets through; everything higher is removed, because a subwoofer should only play the lowest notes." % name,
      "Low-pass filter for %s, built on %s (FUNCTION board; parts list: IC23-25 µPC4570G2, IC26 µPC4574G2). The label '%s' is printed to the right of the box." % (name, ref, ref),
      ic=ref, refs=["IC" + r for r in ref.replace("IC", "").split(",")], channels=[name], lane="sub", **B_FUNC,
      crossRef=[XF("IC23", "uPC4570G2"), XF("IC24", "uPC4570G2")] if name == "SW M" else [XF("IC25", "uPC4570G2"), XF("IC26", "uPC4574G2")],
      note="These IC23-26 are op-amps on the FUNCTION board; the DSP board has logic ICs with the same numbers.")
for nid, c, name, ch, y in [("sw-swl-main", (4264, 1802), "SW L", "L", 1643), ("sw-swr-main", (4202, 1904), "SW R", "R", 1687)]:
    N(nid, "(switch, no text)", "selector", "analog-audio", 40, pt(*c), "channels", 15, CHROW[name],
      "A switch at the output of the %s bass filter. It can send the filtered bass back into the main %s channel, for systems that have no subwoofer and rely on the main speakers for deep bass (SET MENU '1D LFE/BASS OUT' = MAIN or BOTH)." % (name, "left" if ch == "L" else "right"),
      "Switch after L.P.F. IC25,26 on the %s line. The %s line continues through it to the sheet edge, and a second line leaves it upward, runs left along y≈%d and enters the IC4 bass-return switch on main %s from below. No IC number is printed beside it." % (name, name, y, ch),
      ic="", refs=[], symbol="circled X (switch)", channels=[name], lane="sub", uncertain=True,
      note="No IC designator is printed. The symbol has one arrowed input (from the L.P.F.) and two lines leaving; it is read here as a routing switch that feeds the low-passed bass to the subwoofer output and/or back to the main channel. Exact switching is not shown.",
      explain={"kind": "derived", "basis": "line tracing at high zoom + SET MENU item 1D LFE/BASS OUT (SUBWOOFER / MAIN / BOTH) on pdfPage 7", "confidence": "medium"})

# ---------------------------------------------------------------- rear channels: speaker-size switching and feed to subwoofer
for ch, bb, csel, cbass in [("RL", [3885, 2280, 93, 37], (4043, 2296), (3932, 2226)), ("RR", [3716, 2399, 92, 37], (3872, 2417), (3764, 2345))]:
    lo = ch.lower()
    side = "L" if ch == "RL" else "R"
    N("sw-bass-rear-" + side.lower(), "IC4", "selector", "analog-audio", 40, pt(*cbass), "channels", 11, CHROW[ch] if False else (3 if side == "L" else 5),
      "A switch that sends a copy of the %s channel toward the subwoofer outputs, used when the rear speakers are set to SMALL so that their deep bass is played by the subwoofer." % CHNAME[ch],
      "On/off switch, a section of IC4 (FUNCTION board, LC78213), taking %s after post-volume buffer IC17 and feeding summing point SW %s directly and, bracketed with the other rear channel, summing point SW M." % (ch, side),
      ic="IC4", refs=["IC4"], symbol="circled X (switch)", channels=[ch], lane="sub", **B_FUNC, crossRef=[XF("IC4", "LC78213")],
      explain={"kind": "derived", "basis": "topology + SET MENU item 1B REAR SPEAKER LARGE/SMALL on pdfPage 7", "confidence": "medium"})
    N("hpf-rear-" + side.lower(), "H.P.F. IC20", "filter", "analog-audio", 40, bb, "channels", 11, CHROW[ch],
      "A high-pass filter for the %s channel: it removes the deep bass when the rear speakers are set to SMALL." % CHNAME[ch],
      "High-pass filter on %s, half of IC20 (FUNCTION board; parts list: µPC4570G2), with a bypass into the IC4 changeover switch that follows. Corresponds to SET MENU '1B REAR SPEAKER' LARGE/SMALL." % ch,
      ic="IC20", refs=["IC20"], channels=[ch], lane="rear", **B_FUNC, crossRef=[XF("IC20", "uPC4570G2")],
      explain={"kind": "derived", "basis": "topology + SET MENU item 1B REAR SPEAKER on pdfPage 7", "confidence": "medium"},
      note="This IC20 is on the FUNCTION board; the DSP board has a logic IC with the same number (the coaxial input receiver).")
    N("sw-hpf-rear-" + side.lower(), "IC4", "selector", "analog-audio", 40, pt(*csel), "channels", 12, CHROW[ch],
      "The switch that chooses between the full-range and the bass-reduced signal for the %s speaker (rear speakers LARGE or SMALL)." % CHNAME[ch],
      "Changeover for %s, a section of IC4 (FUNCTION board, LC78213): inputs = H.P.F. IC20 output and the filter bypass. Output leaves the sheet as '%s'." % (ch, ch),
      ic="IC4", refs=["IC4"], symbol="circled X (switch)", channels=[ch], lane="rear", **B_FUNC, crossRef=[XF("IC4", "LC78213")],
      switchPositions=["H.P.F. (speaker SMALL)", "bypass (speaker LARGE)"])
