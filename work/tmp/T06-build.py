import runpy, os, json, sys
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(os.path.dirname(here))
ics = []
for f in ("T06-ic5.py", "T06-ic6.py", "T06-ic8.py", "T06-ic12.py"):
    path = os.path.join(here, f)
    if os.path.exists(path):
        ics.append(runpy.run_path(path)["IC"])
for ic in ics:
    for q in ic["pins"]:
        if q["activeLow"] and not q["name"].startswith("/") and ic["id"] != "video-ic12":
            q["activeLowBasis"] = "Inferred from the name suffix / function text; the manual prints no overbar or slash on this name."
doc = {
    "_doc": ("IC DATA, part B (manual pages 30-37 / pdfPage 32-39): four ICs - IC5 YSS249 (AC3PLav Dolby Digital / Pro Logic decoder, P.C.B. DSP), "
             "IC6 PM4007A (AC-3 RF demodulator), IC8 YM3436DK (DIR, digital format interface receiver, P.C.B. DSP) and IC12 M35013-076SP (Super Impose / "
             "on-screen display, P.C.B. VIDEO). Shape follows work/tasks/IC_SCHEMA.md: ics[] with id, ref, board, partNumber, title, role, package, pinColumns, "
             "pins[], ioLegend, blockDiagram, diagnostics, notes. Per pin: pin, name (exactly as printed in the pin TABLE), activeLow, io (as printed; "
             "empty string where the cell is blank), function (verbatim), explain, connectsTo, group, src = [pdfPage, x, y, w, h] of the table row "
             "(300-dpi page pixels). PROVENANCE: name / io / function / terminalName are transcriptions (kind manual). Every `explain`, `connectsTo`, "
             "`role`, `diagnostics[]`, `blockDiagram.description/plain/connections` and `schematicCrossRef` value is kind 'derived' (my reading/reasoning), "
             "written for readers with no electronics background; objects carry their own kind/basis/confidence where the schema has room. "
             "Fields added beyond the schema: heading + headingSrc (the printed heading), pages / manualPages, package.sideOrder and package.note, "
             "pins[].drawingAt = [x, y] centre of that pin's pad on the package drawing (same pdfPage as package.pdfPage; lets a viewer highlight the pin), "
             "pins[].nameOnDrawing / nameOnBlockDiagram / nameOnSchematic (only when the lettering differs from the table), pins[].note, "
             "pins[].ioOnDrawing (direction shown by the arrow on the package drawing, IC6 only: 'in' / 'out' / 'bidirectional' / 'none'), "
             "pins[].terminalName and pins[].ioDerived (IC12, whose table has a 'Terminal name' column and no I/O column), pins[].sharedRowWith (table rows that cover two pins), "
             "ioLegendNote / ioLegendExplain, blockDiagram.blocks (as lettered) / otherLabels / externalSignals / connections[] / plain / pinNumbersOnDiagram, "
             "schematicCrossRef (things read from the schematic sheets pdfPage 56 / 60 to make the diagnostics concrete: crystal frequencies, net names, "
             "the DC voltages printed beside the pins - medium confidence, the schematic task is the authority), "
             "diagnostics[].expect and diagnostics[].symptoms (tags for the troubleshooting guide), functionalOutline + blockDiagramNote (IC6, for which the manual prints no block diagram: its blockDiagram is null), pinTableLayout, boardPrinted / boardNote (IC6 heading prints no board name), pins[].functionLines (IC12: the function text line by line as printed), pins[].uncertain. pins[].activeLowBasis (where active-low is inferred rather than printed with an overbar or slash). "
             "Top-level signalChain (derived): how the four chips sit in the audio / video path, the reset net they share, and a symptom -> where-to-look map for the troubleshooting guide."),
    "_task": "T06",
    "_pages": [32, 33, 34, 35, 36, 37, 38, 39],
    "_manualPages": [30, 31, 32, 33, 34, 35, 36, 37],
    "signalChain": {
        "kind": "derived", "confidence": "medium",
        "basis": "Overall block diagram pdfPage 40; self-diagnosis signal-flow diagrams pdfPage 14-19; DSP schematic pdfPage 56; VIDEO schematic pdfPage 60; pin tables pdfPage 32-39.",
        "audio": [
            {"step": 1, "ic": "dsp-ic6", "text": "LaserDisc AC-3 RF jack -> RF amplifier -> IC6 PM4007A (with RAM IC7): turns the radio-frequency signal into an ordinary digital audio stream (DAOUT, pin 70). Only used for the LD RF input."},
            {"step": 2, "ic": None, "text": "Digital input selector (IC24, 25, 27 on the block diagram): picks one of the coaxial / optical inputs or the demodulator output."},
            {"step": 3, "ic": "dsp-ic8", "text": "IC8 YM3436DK (DIR): locks to the selected stream on DDIN (pin 37), recovers the clocks (MCA 256fs, MCC 64fs, WC fs) and outputs the data on DOUT (pin 3); reports sampling rate / error / channel status to the microprocessor. In crystal mode (KM1 low) it supplies clocks from its 12.288 MHz crystal for analog sources."},
            {"step": 4, "ic": None, "text": "IC36 gate: chooses between the DIR data and the A/D converter data (analog sources) and passes it on as DSIG."},
            {"step": 5, "ic": "dsp-ic5", "text": "IC5 YSS249 (AC3PLav): takes the stream on SDI0 (pin 84) and decodes Dolby Digital (AC-3) or Pro Logic, or passes PCM; outputs three channel pairs SDO0 / SDO1 / SDO2 (pins 47 / 46 / 45). A DTS decoder (DSPI56009) sits in parallel for DTS streams."},
            {"step": 6, "ic": None, "text": "Sound-field processor CDSP YSS214, then the D/A converters (AK4324) - outside these pages."}
        ],
        "video": [
            {"step": 1, "ic": "video-ic12", "text": "IC12 M35013-076SP sits in the composite video path to the monitor output: video in on CVIN (pin 10), out on CVIDEO (pin 8) with the on-screen display characters added; text is loaded by the microprocessor over /CS, SCK, SIN."}
        ],
        "sharedNets": [
            {"net": "/ICA (reset)", "pins": [{"ic": "dsp-ic5", "pin": 62}, {"ic": "dsp-ic6", "pin": 3}, {"ic": "dsp-ic8", "pin": 23}],
             "text": "One active-low reset line serves the decoder, the RF demodulator and the digital receiver. If all three look dead, check this line (it should be high, about 5 V) before suspecting the chips."}
        ],
        "symptomMap": [
            {"symptom": "No sound from any digital input (coaxial, optical, LD RF)", "checkFirst": ["dsp-ic8", "dsp-ic5"],
             "text": "Start at IC8: is the signal on DDIN (37), does it lock (pin 15 / ERR 40), are the clocks MCA / MCC / WC present and is there data on DOUT (3)? Then IC5: supply, reset (62), crystal (8/9), data in (84), data out (47)."},
            {"symptom": "PCM digital sound works but no Dolby Digital (AC-3)", "checkFirst": ["dsp-ic5", "dsp-ic8"],
             "text": "IC5 status flags AC3DATA (52) / CRC (53) / MUTE (54) and its control link (66-69); the channel-status link of IC8 (42-44), since the microprocessor must first learn that the stream is a coded bitstream. Use DIAG menu No.3 and No.10."},
            {"symptom": "No Dolby Digital from LaserDisc RF input only", "checkFirst": ["dsp-ic6"],
             "text": "IC6: RF on CPIN (82), comparator output DOUT (88), VCXO clock (55/56, C9M 90), MUTO (66) low when locked, data on DAOUT (70). DIAG menu No.10 STATUS (1), second byte bit 7 = 1 flags an RF input / demodulator fault."},
            {"symptom": "No on-screen display", "checkFirst": ["video-ic12"],
             "text": "IC12: +5 V on pins 20 and 7, /AC (6) high, 7 MHz on pins 1/2, crystal on 16/17, serial bursts on 3/4/5, video on CVIN (10) and CVIDEO (8)."}
        ]
    },
    "ics": ics,
}
out = os.path.join(root, "data", "manual", "ics-b.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(doc, fh, ensure_ascii=False, indent=2)
    fh.write("\n")
json.load(open(out, encoding="utf-8"))
for ic in ics:
    print(ic["id"], ic["partNumber"], "pins:", len(ic["pins"]), "of", ic["package"]["pinCount"])
print("wrote", out, os.path.getsize(out), "bytes")
