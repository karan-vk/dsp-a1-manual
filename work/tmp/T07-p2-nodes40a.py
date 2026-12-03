# T07 builder, part 2a: sheet 40 nodes: digital front end, decoders, DSP, DACs, microcomputers.
def X(ref, typ, pdf, man, conf="high"):
    return {"ref": ref, "type": typ, "src": {"pdfPage": pdf, "manualPage": man}, "kind": "derived",
            "basis": "row of the electrical parts list, checked against the page image", "confidence": conf}

def BRD(name, basis, conf="medium"):
    return {"board": name, "boardSrc": {"kind": "derived", "basis": basis, "confidence": conf}}

B_DSP1 = BRD("P.C.B. DSP (schematic sheet DSP-1)", "designator is listed under P.C.B. DSP in the electrical parts list (pdfPage 73-74, manual p.85-86); the DSP-1 schematic is pdfPage 56")
B_DSP2 = BRD("P.C.B. DSP (schematic sheet DSP-2)", "IC301-304 are listed under P.C.B. DSP in the electrical parts list (pdfPage 74, manual p.86); the DSP-2 schematic (pdfPage 55) carries the IC301 legend")
B_DSP5 = BRD("P.C.B. DSP (schematic sheet DSP-5)", "IC401-408 are listed under P.C.B. DSP in the electrical parts list (pdfPage 74, manual p.86); the DSP-5 schematic (pdfPage 54) carries the IC404 TC9162AN legend", "medium")
B_DSPFL = BRD("P.C.B. DSP (display/key part)", "IC901, IC902 and V901 are listed under P.C.B. DSP in the electrical parts list (pdfPage 74, manual p.86); which DSP sub-board carries them was not checked", "low")
B_FUNC = BRD("P.C.B. FUNCTION", "designator is listed under P.C.B. FUNCTION in the electrical parts list (pdfPage 64-65, manual p.76-77); FUNCTION schematic is pdfPage 57")
B_TONE = BRD("P.C.B. TONE CONTROL", "designator is listed under P.C.B. TONE CONTROL in the electrical parts list (pdfPage 78, manual p.90-91); TONE CON schematic is pdfPage 59")
B_MAIN = BRD("P.C.B. MAIN", "designator range is listed under P.C.B. MAIN in the electrical parts list (pdfPage 65-69, manual p.77-81); MAIN schematic is pdfPage 61")
B_VIDEO = BRD("P.C.B. VIDEO", "designator is listed under P.C.B. VIDEO in the electrical parts list (pdfPage 76-77, manual p.88-89); VIDEO schematic is pdfPage 60")

ICDATA = lambda pdf, man, what: {"kind": "derived", "basis": "block diagram + IC data pdfPage %s (manual p.%s): %s" % (pdf, man, what), "confidence": "high"}

# ---------------------------------------------------------------- Dolby Digital RF input
N("rf-amp", "Q1,2 IC17,18,23", "amp", "digital-audio", 40, [1045, 535, 125, 97], "digital-in", 1, 0,
  "An amplifier for the tiny radio-frequency signal that comes from a laserdisc player's AC-3 RF socket. It lifts the signal to a level the demodulator can work with. If it fails, Dolby Digital from laserdisc stops working while every other input stays normal.",
  "RF input amplifier/limiter ahead of the AC-3 RF demodulator, drawn as one amplifier triangle labelled Q1,2 IC17,18,23. Parts list: IC17 MC14577CP, IC18 µPC4570G2, IC23 TC74HC00AF.",
  ic="Q1,2 IC17,18,23", refs=["Q1", "Q2", "IC17", "IC18", "IC23"], symbol="amplifier triangle", lane="source-digital", **B_DSP1,
  crossRef=[X("IC17", "MC14577CP", 73, "85"), X("IC18", "uPC4570G2", 73, "85"), X("IC23", "TC74HC00AF NAND", 73, "85")],
  note="IC23 is also named in the coax/optical switch group 'IC21,22,23' on this sheet.")
N("rf-demod", "DE-MODULATOR PM4007 IC6", "demod", "digital-audio", 40, [1170, 565, 150, 118], "digital-in", 2, 0,
  "The demodulator turns the laserdisc's radio-frequency AC-3 signal back into an ordinary Dolby Digital data stream (a stream of numbers), the same kind of signal that arrives on the coaxial and optical digital inputs. It has its own crystal clock (XL4) and its own small memory chip.",
  "AC-3 RF demodulator PM4007 (parts list: PM4007A) with crystal XL4 and work RAM IC7. Output is an IEC958-type AC-3 bitstream fed to the top input of the digital INPUT SELECTOR. DIAG drawings call it 'DEM PM4007'; DIAG Menu No.10 STATUS(1) byte 2 bit 7 flags an RF/DEM fault (pdfPage 13).",
  ic="IC6 PM4007", refs=["IC6", "XL4"], typeNumber="PM4007", crystal="XL4", diagName="DEM PM4007", lane="source-digital", **B_DSP1,
  crossRef=[X("IC6", "PM4007A", 73, "85")])
N("rf-demod-ram", "RAM IC7", "memory", "digital-audio", 40, [1202, 724, 81, 66], "digital-in", 2, 1,
  "A small memory chip used only by the laserdisc RF demodulator as working space.",
  "Work RAM for the PM4007 demodulator. Parts list: IC7 UM61256FS-15Q SRAM.",
  ic="IC7", refs=["IC7"], lane="source-digital", **B_DSP1, crossRef=[X("IC7", "UM61256FS-15Q SRAM", 73, "85")])

# ---------------------------------------------------------------- coaxial / optical digital inputs
for i, (suffix, name, bb, row) in enumerate([("cd", "CD", [1077, 975, 59, 42], 2), ("tv-dbs", "TV/DBS", [1077, 1048, 59, 42], 3), ("dvd-vcr3", "DVD/VCR3", [1077, 1120, 59, 44], 4)]):
    N("coax-buf-" + suffix, "IC20", "buffer", "digital-audio", 40, bb, "digital-in", 1, row,
      "A receiver stage for the %s coaxial digital socket. It squares up the incoming digital pulses so the logic chips after it can read them. A dead stage here means 'no digital signal' on that one socket only." % name,
      "Coaxial S/PDIF input receiver for %s: one section of IC20 (parts list: TC74HCU04AF-TP1 unbuffered hex inverter, used as a linear input amplifier)." % name,
      ic="IC20", refs=["IC20"], symbol="amplifier triangle", lane="source-digital", **B_DSP1, crossRef=[X("IC20", "TC74HCU04AF-TP1", 73, "85")])
N("opt-buf-cd", "IC21", "buffer", "digital-audio", 40, [1077, 1312, 59, 42], "digital-in", 1, 5,
  "A buffer stage after the CD optical socket. (An optical socket contains a light receiver that already produces electrical pulses; this stage cleans them up.)",
  "Buffer after the CD optical receiver: one section of IC21 (parts list: TC74HCU04AF-TP1). Its output joins the CD coaxial path at the CD switch (IC21,22,23).",
  ic="IC21", refs=["IC21"], symbol="amplifier triangle", lane="source-digital", **B_DSP1, crossRef=[X("IC21", "TC74HCU04AF-TP1", 73, "85")])
for suffix, name, bb, row in [("tv-dbs", "TV/DBS", [1151, 1495, 59, 42], 9), ("dvd-vcr3", "DVD/VCR3", [1075, 1540, 59, 43], 10)]:
    N("opt-buf-" + suffix, "IC28", "buffer", "digital-audio", 40, bb, "digital-in", 1, row,
      "A buffer stage after the %s optical socket; it cleans up the digital pulses before they go to the coax/optical switch for that source." % name,
      "Buffer after the %s optical receiver: one section of IC28 (parts list: TC74HCU04AF-TP1)." % name,
      ic="IC28", refs=["IC28"], symbol="amplifier triangle", lane="source-digital", **B_DSP1, crossRef=[X("IC28", "TC74HCU04AF-TP1", 73, "85")])
for suffix, name, c, row in [("cd", "CD", (1210, 996), 2), ("tv-dbs", "TV/DBS", (1254, 1071), 3), ("dvd-vcr3", "DVD/VCR3", (1299, 1141), 4)]:
    N("dig-sw-" + suffix, "IC21,22,23", "selector", "digital-audio", 40, pt(*c), "digital-in", 2, row,
      "The %s source has two digital sockets, one coaxial and one optical. This switch merges them into a single %s digital line for the input selector." % (name, name),
      "Coaxial/optical combining switch for %s, drawn as a circled-X at the junction of the IC20 coax buffer and the optical buffer. The label IC21,22,23 is printed once, beside the CD switch, and is taken to cover all three switches (IC22/IC23: TC74HC00AF NAND gates; IC21: TC74HCU04AF). Which input has priority is not shown on the block diagram." % name,
      ic="IC21,22,23", refs=["IC21", "IC22", "IC23"], symbol="circled X (switch)", lane="source-digital", **B_DSP1,
      crossRef=[X("IC22", "TC74HC00AF NAND", 73, "85"), X("IC23", "TC74HC00AF NAND", 73, "85")],
      **({} if suffix == "cd" else {"note": "No label is printed at this switch; IC21,22,23 is printed only at the CD switch above it."}))
N("dig-input-selector", "INPUT SELECTOR IC24,25,27", "selector", "digital-audio", 40, [1504, 586, 133, 390], "digital-in", 3, 2,
  "The digital input selector. Seven digital signals arrive here (laserdisc RF, CD, TV/DBS, DVD/VCR3, and the optical-only TAPE1 and LD inputs) and it passes on just the one that belongs to the source you chose. Its output goes to the digital receiver (DIR) and to the optical record-out selector.",
  "Digital source selector, IC24, IC25, IC27. Inputs as drawn: demodulated AC-3 RF (top), CD, TV/DBS, DVD/VCR3 (left side, each already coax/optical-combined), and a merged line from the TAPE1 and LD optical jacks (bottom). Outputs: to DIR YM3436 (right) and to REC OUT SELECTOR IC26 (bottom). Parts list: IC25 TC74HC151AF (8-to-1 data selector), IC24 TC74HC00AF NAND, IC27 NJM2904M op-amp (on schematic DSP-1 IC24/IC27 work with signals RSEL/ISEL around the selector).",
  ic="IC24,25,27", refs=["IC24", "IC25", "IC27"], lane="source-digital", rowSpan=3, **B_DSP1,
  crossRef=[X("IC24", "TC74HC00AF NAND", 73, "85"), X("IC25", "TC74HC151AF", 73, "85"), X("IC27", "NJM2904M OP AMP", 73, "85")])
N("dig-rec-out-selector", "REC OUT SELECTOR IC26", "selector", "digital-audio", 40, [1338, 1409, 176, 90], "digital-in", 3, 7,
  "Chooses which digital signal is sent out of the optical MD/TAPE1 REC socket so that a digital recorder can copy it.",
  "Digital record-out selector IC26 (parts list: TC74HC153AF dual 4-to-1 selector). Lines drawn into it: the CD digital line (from above, no arrowhead), the LD optical line (arrow, left), and the INPUT SELECTOR output (arrow, right). Output goes through buffer IC24,27 to the MD/TAPE1 REC optical jack.",
  ic="IC26", refs=["IC26"], lane="rec-out", **B_DSP1, crossRef=[X("IC26", "TC74HC153AF", 73, "85")])
N("opt-out-buf", "IC24,27", "buffer", "digital-audio", 40, [1165, 1402, 61, 44], "digital-in", 1, 7,
  "The driver stage for the optical record output: it feeds the little light transmitter in the MD/TAPE1 REC socket.",
  "Output buffer between REC OUT SELECTOR IC26 and the MD/TAPE1 REC optical transmitter, labelled IC24,27 (triangle points left, toward the jack).",
  ic="IC24,27", refs=["IC24", "IC27"], symbol="amplifier triangle (pointing left)", lane="rec-out", **B_DSP1)
N("dir", "DIR YM3436 IC8", "dir", "digital-audio", 40, [1672, 555, 130, 103], "decode", 0, 0,
  "DIR means Digital audio Interface Receiver. It locks on to the incoming digital signal, recovers its clock (timing) and separates the audio data from the housekeeping bits. Without it no digital input works at all, while analog inputs still play.",
  "Digital audio interface receiver YM3436 (parts list: YM3436DK; IC data on pdfPage 38) with crystal XL3. Output goes to the IC36 source switch (and from there to the YSS249 and the DTS decoder) and also directly to YSS214 pin 38 (SI3). DIAG drawings call it 'DIR2 YM3436'; DIAG Menu No.10 reports its status.",
  ic="IC8 YM3436", refs=["IC8", "XL3"], typeNumber="YM3436", crystal="XL3", diagName="DIR2 YM3436", lane="decode", **B_DSP1,
  crossRef=[X("IC8", "YM3436DK", 73, "85")])
N("adc", "AD AK5391 IC9,15,16", "adc", "analog-audio", 40, [1857, 1088, 113, 93], "decode", 0, 2,
  "The analog-to-digital converter. Sound from an analog source (record player, tuner, tape, VCR…) is an electrical wave; this chip measures it many thousands of times a second and turns it into numbers so that the digital sound-field processor can work on it. If it fails, analog sources still play in the direct/bypass mode but have no surround or effect sound.",
  "Stereo A/D converter AK5391 (parts list: IC9 AK5391-VS-E2) with input buffers IC15 (µPC4570G2) and IC16 (µPC4574G2). Fed from the analog selector output after IC402; its output goes to the IC36 switch. DIAG drawings call it 'A/D AK5391'.",
  ic="IC9,15,16 AK5391", refs=["IC9", "IC15", "IC16"], typeNumber="AK5391", diagName="A/D AK5391", channels=["L", "R"], lane="decode", **B_DSP1,
  crossRef=[X("IC9", "AK5391-VS-E2", 73, "85"), X("IC15", "uPC4570G2", 73, "85"), X("IC16", "uPC4574G2", 73, "85")])
N("sw-ic36", "IC36", "selector", "digital-audio", 40, pt(1917, 609), "decode", 1, 0,
  "A switch that decides what the decoders listen to: the digital input (from the DIR) or the digitised analog input (from the A/D converter).",
  "Source switch IC36 (parts list: TC74HC00AF NAND gates): DIR output from the left, A/D output from below; its output feeds YSS249 pin 84 (SDI0) and DTS decoder pin 57. Service manual pdfPage 15 states the input is identified and switched in the priority order AC3 → DTS → PCM AUDIO → Analog (A/D).",
  ic="IC36", refs=["IC36"], symbol="circled X (switch)", lane="decode", **B_DSP1, crossRef=[X("IC36", "TC74HC00AF NAND", 74, "86")])
N("ac3-decoder", "DOLBY DIGITAL/ PRO LOGIC DECODER YSS249 IC5", "decoder", "digital-audio", 40, [2047, 582, 170, 185], "decode", 2, 0,
  "The Dolby decoder chip. A Dolby Digital (AC-3) disc carries all 5.1 channels squeezed into one data stream; this chip unpacks them into separate channels. For ordinary two-channel sound it can also do Dolby Pro Logic, which works out center and surround sound from a stereo signal, or simply pass the stereo sound through.",
  "Yamaha YSS249 AC-3 / Pro Logic decoder ('AC3PLav' in the DIAG drawings), crystal XL2. Pin 84 SDI0 = AC-3 bit stream (or PCM) data input. Outputs: pin 47 SDO0, pin 46 SDO1, pin 45 SDO2, each through one section of the IC30 selector to YSS214 pins 35/36/37 (SI0/SI1/SI2). Channel content per the YSS214 input table on the DSP (1) schematic (pdfPage 56): SI0 = L/R; SI1 = C/LFE (AC-3, DTS) or C/S (Pro Logic); SI2 = SL/SR (AC-3, DTS) or Lt/Rt (Pro Logic). Discrepancy: the YSS249 pin table (pdfPage 33) labels SDO1 'LS/RS / Lt/Rt' and SDO2 'C/LFE / C/S', the reverse of what the wiring and the YSS214 table give; the DTS sheet (pdfPage 55) also marks the line on IC30 section 2 as C/LFE. The schematic table is followed here.",
  ic="IC5 YSS249", refs=["IC5", "XL2"], typeNumber="YSS249", crystal="XL2", diagName="AC3PLav YSS249",
  pins={"in": [{"pin": 84, "name": "SDI0"}], "out": [{"pin": 47, "name": "SDO0"}, {"pin": 46, "name": "SDO1"}, {"pin": 45, "name": "SDO2"}]},
  lane="decode", **B_DSP1, crossRef=[X("IC5", "YSS249-F", 73, "85")],
  explain=ICDATA("33-34", "31-32", "YSS249 pin table, pins 45-47 (pdfPage 33) and pin 84 (pdfPage 34)"))
N("dts-decoder", "DTS DECODER DSPI56009 IC301~303", "decoder", "digital-audio", 40, [2047, 803, 170, 168], "decode", 2, 2,
  "The DTS decoder. DTS is a rival to Dolby Digital that also packs 5.1 channels into one data stream. This small computer chip (with its own program memory and RAM) unpacks a DTS stream into separate channels. If it fails, DTS discs give silence or noise while Dolby Digital and stereo still work.",
  "DTS decoder built from a 56009-family audio DSP (printed 'DSPI56009'; parts list: IC301 DSPI56009FJ81) with IC302 program EPROM and IC303 SRAM, crystal XL301. Input pin 57 from the IC36 switch; outputs pins 47/46/45 go to the second inputs (pins 3, 6, 10) of the IC30 selector. DIAG drawings call it 'DTS DEC DSPI56009'.",
  ic="IC301~303 DSPI56009", refs=["IC301", "IC302", "IC303", "XL301"], typeNumber="DSPI56009", crystal="XL301", diagName="DTS DEC DSPI56009",
  pins={"in": [{"pin": 57}], "out": [{"pin": 47}, {"pin": 46}, {"pin": 45}]}, lane="decode", **B_DSP2,
  crossRef=[X("IC301", "DSPI56009FJ81", 74, "86"), X("IC302", "EPROM CPU", 74, "86"), X("IC303", "UM61256FS-15Q SRAM", 74, "86")],
  note="The manual spells the type 'DSPI56009' everywhere (block diagram, DIAG pages, parts list). Pin names for pins 45-47 and 57 are not given on the block diagram.")
for suf, c, pins, what, row in [("a", (2315, 610), (2, 3, 4), "L/R", 0), ("b", (2377, 666), (5, 6, 7), "C/LFE (C/S in Pro Logic)", 1), ("c", (2451, 726), (11, 10, 9), "SL/SR (Lt/Rt in Pro Logic)", 2)]:
    N("sw-ic30-" + suf, "IC30", "selector", "digital-audio", 40, pt(*c), "decode", 3, row,
      "One of three electronic change-over switches that pick which decoder feeds the sound-field processor: the Dolby chip or the DTS chip. This one carries the %s pair of channels." % what,
      "Section of IC30 (parts list: TC74HC157AF-TP1 quad 2-to-1 selector): pin %d from YSS249, pin %d from the DTS decoder, output pin %d to YSS214. Carries the %s serial data." % (pins[0], pins[1], pins[2], what),
      ic="IC30", refs=["IC30"], symbol="circled X (switch)", lane="decode",
      pins={"in": [{"pin": pins[0], "from": "YSS249"}, {"pin": pins[1], "from": "DTS decoder"}], "out": [{"pin": pins[2]}]}, **B_DSP1,
      crossRef=[X("IC30", "TC74HC157AF-TP1", 73, "85")],
      **({} if suf == "a" else {"note": "The label IC30 is printed once, beside the top switch; the pin numbers identify all three as sections of the same IC."}))
N("dsp", "DSP YSS214 IC2", "dsp", "digital-audio", 40, [2523, 594, 115, 142], "decode", 4, 0,
  "The sound-field processor: the heart of a Yamaha 'DSP' amplifier. It takes the decoded channels and creates the concert-hall and cinema effects by adding thousands of carefully timed echoes, producing the extra 'front effect' and rear channel signals. It also contains the test-tone noise generator. It needs its memory chips (RAM) to store the sound while it is being delayed.",
  "Yamaha YSS214 ('CDSP') sound-field DSP. Serial inputs: pin 35 SI0, 36 SI1, 37 SI2 (from the IC30 selector) and pin 38 SI3 (directly from the DIR). Four lines leave the bottom of the block to pin 7 of the four AK4324 DACs. Works with SRAM IC3, IC4, IC37 and is controlled by the SUB CPU. A CDSP fault is not detectable by DIAG (pdfPage 13): check signals before and after it; the test tone is generated inside it.",
  ic="IC2 YSS214", refs=["IC2"], typeNumber="YSS214", diagName="CDSP YSS214",
  pins={"in": [{"pin": 35, "name": "SI0"}, {"pin": 36, "name": "SI1"}, {"pin": 37, "name": "SI2"}, {"pin": 38, "name": "SI3"}]},
  lane="decode", **B_DSP1, crossRef=[X("IC2", "YSS214-F CDSP", 73, "85")],
  explain=ICDATA("30", "28", "YSS214 pin table, pins 35-40"))
N("dsp-ram", "RAM IC3,4,37", "memory", "digital-audio", 40, [2745, 576, 109, 66], "decode", 5, -1,
  "Memory chips for the sound-field processor. To make an echo you have to remember the sound for a moment and play it back later; these chips are where it is remembered. A bad RAM typically gives noisy, crackling or missing effect sound while plain stereo is fine.",
  "External delay memory for YSS214: IC3, IC4, IC37 (parts list: M5M51008BFP-55 SRAM, three off). The DIAG drawings label it '1M bit SRAM'; DIAG Menu No.2 offers signal paths with and without the SRAM to isolate it.",
  ic="IC3,4,37", refs=["IC3", "IC4", "IC37"], diagName="1M bit SRAM", lane="decode", **B_DSP1,
  crossRef=[X("IC3", "M5M51008BFP-55 SRAM", 73, "85"), X("IC4", "M5M51008BFP-55 SRAM", 73, "85"), X("IC37", "M5M51008BFP-55 SRAM", 74, "86")],
  note="This RAM IC3/IC4 is on the DSP board. The analog switches also labelled IC3, IC4, IC5 further along the audio path are different parts on the FUNCTION board.")

# ---------------------------------------------------------------- microcomputers, display, protection
N("sub-cpu", "SUB CPU IC1", "mcu", "control", 40, [2745, 665, 112, 124], "control", 1, 0,
  "A second small computer that lives on the digital board. The main microcomputer tells it what is wanted (which program, which input, which decoder), and it does the detailed job of setting up the decoder and sound-field chips.",
  "Sub microcomputer IC1 on the DSP board (IC data pdfPage 27-28: 'IC1 : HD6473257P10 (P.C.B. DSP)'), crystal XL5. Two lines join it to the YSS214; a double-headed arrow joins it to the MAIN CPU.",
  ic="IC1", refs=["IC1", "XL5"], crystal="XL5", lane="control", **B_DSP1,
  crossRef=[{"ref": "IC1", "type": "HD6473257P10", "src": {"pdfPage": 27, "manualPage": "25"}, "kind": "derived", "basis": "heading of the IC data page", "confidence": "high"}],
  note="Two different chips are called IC1: this SUB CPU (DSP board) and the MAIN CPU (FUNCTION board).")
N("main-cpu", "MAIN CPU IC1", "mcu", "control", 40, [2963, 665, 106, 158], "control", 2, 0,
  "The amplifier's main microcomputer: its 'brain'. It reads the front-panel keys and the remote control, drives the display, operates the input selectors, volume motor, muting and relays, and watches the protection circuit. If it sees a fault (for example DC voltage at a speaker output) it shuts the amplifier down.",
  "Main microcomputer IC1 (IC data pdfPage 25-26: 'IC1 : HD64F3337YF16 (P.C.B. FUNCTION)'), crystal XL1. Connected on the drawing to: SUB CPU (double arrow), FL DRIVER IC901,902, KEY SW901~907, REMOCON U901, PROTECTION block, and reset transistor Q3 at pin 1 (RES). Its output 'IC1 PRY' drives the power relay RY101 on the other sheet.",
  ic="IC1", refs=["IC1", "XL1"], crystal="XL1", pins={"in": [{"pin": 1, "name": "RES"}]}, lane="control", **B_FUNC,
  crossRef=[{"ref": "IC1", "type": "HD64F3337YF16", "src": {"pdfPage": 25, "manualPage": "23"}, "kind": "derived", "basis": "heading of the IC data page", "confidence": "high"}])
N("reset", "RES Q3", "other", "control", 40, [3020, 850, 95, 125], "control", 2, 1,
  "The reset circuit. When power first arrives it holds the main microcomputer still for a moment, then lets it start cleanly, like pressing a reset button automatically at every switch-on.",
  "Reset transistor Q3 (emitter to ground) driving MAIN CPU pin 1, labelled RES.",
  ic="Q3", refs=["Q3"], symbol="transistor", lane="control")
N("fl-driver", "FL DRIVER IC901,902", "other", "control", 40, [2948, 565, 133, 65], "control", 2, -1,
  "The chips that light up the right segments of the display, under orders from the main microcomputer.",
  "Fluorescent display drivers IC901, IC902 (parts list: LC75710NE FLD, two off) between the MAIN CPU and FL DISPLAY V901.",
  ic="IC901,902", refs=["IC901", "IC902"], lane="control", **B_DSPFL, crossRef=[X("IC901", "LC75710NE FLD", 74, "86"), X("IC902", "LC75710NE FLD", 74, "86")])
N("fl-display", "FL DISPLAY V901", "output", "control", 40, [2948, 469, 133, 63], "control", 2, -2,
  "The blue-green front-panel display (a vacuum fluorescent tube). It needs three things to light: a heated filament (the 'FL' transformer winding), a negative supply (−VP) and drive signals from the FL driver.",
  "Fluorescent indicator tube V901, driven by IC901/IC902. Display data is on pdfPage 24.",
  ic="V901", refs=["V901"], lane="control", **B_DSPFL)
N("key", "KEY SW901~907", "input", "control", 40, [3126, 586, 156, 67], "control", 3, -1,
  "The front-panel push buttons.",
  "Key switches SW901~907 read by the MAIN CPU.",
  ic="SW901~907", refs=["SW901~907"], lane="control")
N("remocon", "REMOCON U901", "input", "control", 40, [3126, 712, 156, 67], "control", 3, 0,
  "The remote-control sensor: a small window on the front panel that receives the infra-red flashes from the handset and passes the code to the main microcomputer.",
  "Infra-red remote control receiver module U901, output to the MAIN CPU. A zig-zag arrow (incoming IR) points at the block.",
  ic="U901", refs=["U901"], lane="control")
N("protection", "PROTECTION Q317,318,339, 340,355,356, 375,376", "other", "control", 40, [3126, 854, 165, 124], "control", 3, 1,
  "The protection circuit. It watches the power amplifiers for trouble, too much current, or steady (DC) voltage on a speaker output, either of which can destroy speakers or the amplifier. When it trips, it signals the main microcomputer, which opens the speaker relays and shuts the set down.",
  "Protection detector transistors Q317, Q318, Q339, Q340, Q355, Q356, Q375, Q376, connected to the MAIN CPU. The block diagram does not show what each transistor senses. The MAIN CPU pin table (pdfPage 26) lists four protection inputs: pin 65 PRI 'Power amplifier excess current detect', pin 31 PRD 'Power amplifier output DC detect', pin 30 PRV 'Power supply error detect', pin 34 THM 'Radiator temperature detect'; DIAG shows them as I PROTECTION, DC PRT, PS PRT and TMP PRT (pdfPage 11).",
  ic="Q317,318,339,340,355,356,375,376", refs=["Q317", "Q318", "Q339", "Q340", "Q355", "Q356", "Q375", "Q376"], lane="control", **B_MAIN,
  crossRef=[{"ref": "MAIN CPU pins 30, 31, 34, 65", "type": "PRV / PRD / THM / PRI", "src": {"pdfPage": 26, "manualPage": "24"}, "kind": "derived", "basis": "IC1 HD64F3337YF16 pin table", "confidence": "high"},
            {"ref": "DIAG protection history", "type": "I PROTECTION / PS PRT / DC PRT / TMP PRT", "src": {"pdfPage": 11, "manualPage": "9"}, "kind": "derived", "basis": "self-diagnosis text", "confidence": "high"}],
  explain={"kind": "derived", "basis": "block name + MAIN CPU pin table (pdfPage 26) + DIAG protection description (pdfPage 11); which of the four protection types these eight transistors serve is not shown on the block diagram", "confidence": "medium"})

# ---------------------------------------------------------------- D/A converters and their buffers
for nid, ref, bb, chs, row, what in [("dac-main", "IC10", [2191, 1330, 99, 90], ["L", "R"], 0, "main left and right"),
                                     ("dac-center-lfe", "IC11", [2191, 1749, 99, 87], ["C", "LFE"], 2, "center and LFE (the low-frequency effects channel)"),
                                     ("dac-front", "IC12", [2189, 2032, 100, 88], ["FL", "FR"], 6, "front effect left and right"),
                                     ("dac-rear", "IC13", [2189, 2315, 98, 89], ["RL", "RR"], 8, "rear (surround) left and right")]:
    N(nid, "DAC AK4324 " + ref, "dac", "analog-audio", 40, bb, "decode", 5, row,
      "A digital-to-analog converter: it turns the processor's numbers back into a smooth electrical sound wave. Each of the four DAC chips makes two channels; this one makes %s. If one DAC fails, exactly its two channels go silent or noisy." % what,
      "Stereo D/A converter AK4324 (parts list: AK4324-VF-E2). Pin 7 = serial data in from YSS214; pin 19 → %s output, pin 17 → %s output, each through an op-amp stage. A DAC fault is not detectable by DIAG (pdfPage 13): compare the signal before and after it." % (chs[0], chs[1]),
      ic=ref + " AK4324", refs=[ref], typeNumber="AK4324", diagName="D/A AK4324", channels=chs,
      pins={"in": [{"pin": 7}], "out": [{"pin": 19, "channel": chs[0]}, {"pin": 17, "channel": chs[1]}]},
      lane={"dac-main": "main", "dac-center-lfe": "center", "dac-front": "front", "dac-rear": "rear"}[nid], **B_DSP1,
      crossRef=[X(ref, "AK4324-VF-E2", 73, "85")], rowSpan=2,
      **({"note": "IC11, IC12 and IC13 are also the names of three op-amps further along the audio path; those are different parts on the FUNCTION board."} if ref != "IC10" else {}))
for nid, ref, bb, ch, row, lab, lane, pg in [("dac-buf-l", "IC32", [2357, 1288, 59, 45], "L", 0, "DAL", "main", 73), ("dac-buf-r", "IC32", [2357, 1411, 59, 43], "R", 1, "DAR", "main", 73),
                                            ("dac-buf-c", "IC33", [2357, 1710, 59, 42], "C", 2, "C", "center", 74), ("dac-buf-lfe", "IC33", [2357, 1829, 59, 44], "LFE", 4, "LFE", "sub", 74),
                                            ("dac-buf-fl", "IC34", [2356, 1992, 59, 42], "FL", 6, "FL", "front", 74), ("dac-buf-fr", "IC34", [2356, 2112, 59, 42], "FR", 7, "FR", "front", 74),
                                            ("dac-buf-rl", "IC35", [2356, 2274, 59, 44], "RL", 8, "RL", "rear", 74), ("dac-buf-rr", "IC35", [2356, 2396, 59, 43], "RR", 9, "RR", "rear", 74)]:
    N(nid, ref, "filter", "analog-audio", 40, bb, "decode", 6, row,
      "The stage right after the D/A converter for the %s channel. It smooths away the ultrasonic 'steps' left over from the conversion and gives a clean signal at normal line level." % ch,
      "DAC output stage (post-filter/buffer), half of %s (parts list: µPC4570G2 dual op-amp). The line leaving it is labelled %s." % (ref, lab),
      ic=ref, refs=[ref], symbol="amplifier triangle", channels=[ch], signalLabel=lab, lane=lane, **B_DSP1,
      crossRef=[X(ref, "uPC4570G2", pg, "85" if pg == 73 else "86")])
