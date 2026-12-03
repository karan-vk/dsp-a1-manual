from pathlib import Path
p54 = Path("work/tmp/T10-build-p54.py")
p55 = Path("work/tmp/T10-build-p55.py")

def revise(path, edits):
    original = path.read_text()
    updated = original
    for before, after in edits:
        assert before in updated, before
        updated = updated.replace(before, after)
    path.write_text(updated)

revise(p55, [
    ("diagnostics[] (cross-references to the self-diagnosis pages).", "diagnostics[] (cross-references to the self-diagnosis pages); netNames[] (signal glossary); partsListDifferences[] (rating conflicts with the electrical parts list)."),
    ("Nothing on this board carries dangerous voltage - it runs on 5 V only - but the amplifier around it does, so ", "This board runs on 5 V inside a mains-powered amplifier, so "),
    ("(RAM permanently selected)", "(RAM selected at the printed reading)"),
    ("(deselected in normal running: ", "(deselected at the printed reading). "),

    ('''"the ROM is only read while the program is being loaded). /OE''', '''"/OE'''),
    ("[2135, 1732]", "ic301_at(27)"),
    ("ic301_volts + [{\"where\": \"IC304 pin 9 (SCLK input of the inverter)\", \"value\": \"3.2\", \"unit\": \"V\", \"at\": [2302, 1778]}]", "ic301_volts"),
    ('''{"where": "IC304 spare gate inputs (five gates, tied to GND)", "value": "0", "unit": "V", "at": [2295, 2180]}],''', '''{"where": "IC304 pin 8 / IC301 pin 26 (SCK/SCL)", "value": "1.9", "unit": "V", "at": ic301_at(26)}] +
             [{"where": f"IC304 spare gate input ({position} from top, unnumbered)", "value": "0", "unit": "V", "at": [2294, y]}
              for position, y in enumerate([2180, 2240, 2301, 2363, 2423], 1)],'''),
    ("[2237, 2135]", "[2235, 2137]"),
    ("[2243, 2470]", "[2244, 2471]"),
    ("[2635, 555]", "[2635, 550]"),
    ("'TC74HCUO4AF' (letter O for zero)", "'TC74HCUO4AF' (the character looks like O)"),
    ('''"bbox": [2180, 2130, 250, 430], "region": "dsp2-ic304-inverters"''', '''"bbox": [2180, 2130, 250, 430], "bboxes": [[2180, 2130, 250, 430], [2195, 1760, 120, 90]], "region": "dsp2-ic304-inverters"'''),
    ('''"pins": [{"pin": 7, "label": "(VSS)", "net": "GND", "voltage": "0"}, {"pin": 8, "label": "(4Y)", "net": "IC301 pin 26 SCK/SCL"}, {"pin": 9, "label": "(4A)", "net": "SCLK from CB301 pin 4", "voltage": "3.2"},
           {"pin": 14, "label": "(VDD)", "net": "VCC, C311 0.1/25 to GND", "voltage": "5.1"}],
  "pinsNote": "Only pins 7, 8, 9 and 14 are numbered on the schematic; the names in brackets come from the pin-out figure on the same sheet. The five spare gates are drawn without pin numbers, inputs to GND.",''', '''"pins": sorted([
      {"pin": 7, "label": "VSS", "net": "GND", "voltage": "0", "at": [2283, 2478]},
      {"pin": 8, "label": "4Y", "net": "IC301 pin 26 SCK/SCL", "voltage": "1.9", "at": [2228, 1798]},
      {"pin": 9, "label": "4A", "net": "SCLK from CB301 pin 4", "voltage": "3.2", "at": [2282, 1798]},
      {"pin": 14, "label": "VDD", "net": "VCC, C311 0.1/25 to GND", "voltage": "5.1", "at": [2267, 2148]},
  ] + [
      {"pin": n, "label": label, "net": "GND" if label.endswith("A") else "open",
       **({"voltage": "0"} if label.endswith("A") else {}),
       "pinNumberSource": "package figure", "src": src([6290, 650, 380, 490])}
      for n, label in [(1, "1A"), (2, "1Y"), (3, "2A"), (4, "2Y"), (5, "3A"),
                       (6, "3Y"), (10, "5Y"), (11, "5A"), (12, "6Y"), (13, "6A")]
  ], key=lambda p: p["pin"]),
  "pinsNote": "The pin names come from the package figure. The schematic numbers pins 7, 8, 9 and 14. It shows five spare gates with grounded inputs and open outputs, without mapping individual spare pins to the symbols.",'''),
    ('"pinCount": 20, "typeCode": "52044"', '"pinCount": 20, "typeCode": "52044", "partNo": "VQ045000"'),
    ('{"pin": 3, "label": "", "net": "output, via R304', '{"pin": 3, "label": "O", "net": "output, via R304'),
    ("; ±5 % at best, so this could be 16.9344 MHz or 18.432 MHz - read the crystal on the board", ""),
    ("; probably a 12.288 MHz audio master clock (256 x 48 kHz), ±5 % measurement", ""),
    ("The figures are printed on this sheet only because there was room; only Point ① (IC301 pin 27) is on the DTS decoder board.", "Only Point ① (IC301 pin 27) is on the DTS decoder board."),
    ("The screen read-out was almost certainly taken through a 10:1 probe without the scope being told, so expect roughly ten times the printed height: about 5 V peak-to-peak on a real board.", "The printed setup and the annotated DC voltage do not establish a reliable amplitude target. Use the trace for its shape and period. The probe setup that produced the scan is unresolved."),
    ("A low pulse followed by a dead decoder points to the ROM contents or a bus line.", "If ROM_CS and /RD are active, check the bus connections and the PROM contents."),
    ("and stays low while the decoder runs.", "at the manual’s printed measurement."),
    ("then raises /DRST.", "with /DRST shown high at the printed reading."),
])
