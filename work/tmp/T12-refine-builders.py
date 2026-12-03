from pathlib import Path

root = Path(__file__).parent

def edit(part, replacements):
    path = root / f"T12-build-{part}.py"
    source = path.read_text()
    for old, new in replacements:
        assert old in source, (part, old)
        source = source.replace(old, new)
    path.write_text(source)

edit("a", [
    ("Q105-Q108 (2SD1915F) shunt-mute the main L/R path and Q109 the centre.", "Q105/Q106 shunt the centre fold-down branches, Q107/Q108 shunt the main L/R feed, and Q109 switches the shared centre line in series."),
    ("Front effect L output, IC27 pin 1", "Front effect L output from IC30 pin 7; IC27 pin 1 separately buffers the FRONT MIX tap"),
    ("Front effect R output, IC27 pin 7", "Front effect R output from IC30 pin 8; IC27 pin 7 separately buffers the FRONT MIX tap"),
    ("The voltage that comes back on TH4 rises as", "The voltage that comes back on TH4 falls as"),
    ("Sensor return -> C11 0.1 µF, R1 470 Ω -> IC1 pin 34 (THM, 1.3 V printed); clamp", "Sensor return through R1 470 Ω to IC1 pin 34 (THM, reading 1.3 V); C11 shunts the connector side and C3 shunts the CPU side to ground. Clamp"),
    ('"pins": [],\n    "pinNote": "No pin names are printed. CB11 is joined pin-for-pin to CB12 by the 11-way jumper cable #100; see CB12 "\n               "for the signals (CB11 is the side that goes to the main/centre audio circuits of this board).",',
     '"pins": vpins(["E", "TIL", "TIR", "TIC", "E", "E", "E", "TOL", "TOR", "TOC", "E"], 5785, 907, 23.1),\n    "pinNote": "Signals traced horizontally through cable #100 to CB12 and then to CB8. The two outlined connector symbols have their filled circles at opposite ends.",'),
])
edit("b", [
    ("CB4 pin PRV1 (from the DSP board) joined to CB3 pin PRV2 (from the TONE CON board)", "CB4 PRV1 (MAIN (3) via DSP (3) W901 position 4 and CB901) joined to CB3 PRV2 (TONE CON (4))"),
    ("CB13 TH4 -> C11 0.1 µF -> R1 470 Ω; clamp R14 100 Ω + D4 1SS355 (0.7 V printed) with R2 100 kΩ to ground; C3 0.1 µF. The other end of the sensor (TH1) is on the +5V line of CB3.", "CB13 TH4 through R1 470 Ω. C11 0.1 µF shunts the connector side and C3 0.1 µF shunts the CPU side to ground. R14 100 Ω feeds the D4 clamp with R2 100 kΩ across D4. CB13 TH1 is tied to CB3 +5V."),
    ("protection=True),\n cl(35", 'protection=True, uncertain=True, note="The scan reads about 1.3 V. The middle digit shape in the tenths position may also read as 5. Use the DIAG range."),\n cl(35'),
    ("CB5 CET -> input-selector switch ICs on the DSP(5) board", "R43 470 Ω -> CB5 CET -> TC9273N / TC9162AN input-selector ICs on DSP (5)"),
    ("CE of IC6 and IC7 (LC7535) on this board; CB4 CEL1 and CB2 CEL1", "R44 470 Ω -> IC6 and IC7 CE pin 14, CB4 CEL1 for upper display IC902, CB2 CEL1 for VIDEO LC7824"),
    ("CE of IC3, IC4, IC5 (LC78211/LC78213) and IC8, IC9 (LC7535) on this board; CB4 CEL2", "R41 470 Ω -> CE pin 13 of IC3–IC5, CE pin 14 of IC8/IC9, and CB4 CEL2 for lower display IC901"),
    ("Serial clock bus: CL of IC3-IC9, CB2, CB4, CB5 (series resistors R39-R41 470 Ω sit on the bus above the CPU)", "R42 470 Ω -> SCK: CL pin 15 of IC3–IC5, CLK pin 12 of IC6–IC9, CB2, CB4 and CB5"),
    ("Serial data bus: DI of IC3-IC9, CB2, CB4, CB5", "R39 470 Ω -> SDT: DI pin 14 of IC3–IC5, DI pin 13 of IC6–IC9, CB2, CB4 and CB5"),
    ("CB2 CES -> on-screen-display IC on the VIDEO board", "R40 470 Ω -> CB2 CES -> M35013 on-screen-display IC on VIDEO (1)"),
    ('[5285, 4270, 195, 70]', '[5401, 4274, 165, 64]'),
    ('[5935, 4270, 130, 65]', '[5880, 4273, 165, 66]'),
    ('[6660, 4270, 130, 65]', '[6621, 4273, 165, 64]'),
    ('[4650, 3385, 250, 55]', '[4644, 3318, 253, 49]'),
    ('"CEL1", "S:Lo", "0", "IC28"', '"CEL1", "S:Lo", "5.1", "IC28"'),
    ('"CEL2", "S:Lo", "0", "IC30"', '"CEL2", "S:Lo", "5.1", "IC30"'),
    ('S is taken from the printed caption (Lo = 0 V, Hi = VDD).', 'S is tied to VCC (5.1 V) for S:Lo and to VDD (14.1 V) for S:Hi as drawn.'),
    ('Rear R: one of 9/10 = EXT (XSR via C117), the other = DSP (RR); common 11 -> IC13 pin 3", "uncertain": True,\n         "note": "Which of pins 9 and 10 carries EXT and which DSP was not traced."', 'Rear R: 9 = DSP (RR), 10 = EXT (XSR via C117), and common 11 feeds IC13 pin 3"'),
    ('Drives the base of centre mute transistor Q109 through R204 22 kΩ; pins 23/24 sit at -14.0 V", "uncertain": True', 'Pin 22 is directly on the Q109 base node (−13.9 V), also biased through R204 22 kΩ. Pins 23 and 24 are joined on the −14.0 V rail."'),
    ('"pins": swpins("14.1"),\n    "sections":', '"pins": swpins("0"),\n    "sections":'),
    ('[5815, 1420]', '[5820, 1408]'),
    ('[5815, 1710]', '[5820, 1716]'),
    ('{"pins": "26, 25 -> 27 (RCOM2)", "at": [6700, 1750], "use": "Same for main R"}', '{"pins": "26, 27 -> 25 (RCOM2)", "at": [6705, 1748], "use": "CENTER NONE via pin 26 (R293) and FRONT MIX from IC27 pin 7 via pin 27 (R301), summed at IC22 pin 6"}'),
    ('"at": [6700, 1385], "use": "FRONT MIX / CENTER NONE: adds the front-effect and/or centre signal into the main L output amplifier IC22"', '"at": [6705, 1388], "use": "FRONT MIX from IC27 pin 1 via pin 4 (R296) and CENTER NONE via pin 5 (R286), summed at IC22 pin 2"'),
    ('"at": [5610, 1235], "use": "AUDIO MUTE CONTROL: switched 5.0 V through R246 1 kΩ -> mute drive for Q105-Q108 and the AMT line to CB8", "voltage": "5.0"', '"at": [5554, 1230], "use": "AUDIO MUTE CONTROL: pin 21 is the 5.1 V feed and common pin 20 drives R246 (1 kΩ), the Q105–Q108 mute network and CB8 AMT", "voltage": "5.0"'),
    ("The S pin voltage is taken from the printed 'S:Hi' caption; the small figure beside the pin was not legible enough to confirm.", "Pin 17 is annotated 0 V, while the drawn wire ties it to VDD and the caption says S:Hi. Verify continuity to pin 19 and measure the actual board voltage."),
    ('"note": "Pin 17 is annotated', '"discrepancy": True, "note": "Pin 17 is annotated'),
    ('"Muting transistor (shunt to ground) in the main L path", [6260, 1555]', '"Left centre fold-down shunt via R277 (330 Ω), base driven through R279", [6260, 1530]'),
    ('"Muting transistor (shunt to ground) in the main R path", [6260, 1650]', '"Right centre fold-down shunt via R282 (330 Ω), base driven through R280", [6260, 1607]'),
    ('"Second muting transistor in the main L path", [6540, 1555], "audio-mute"', '"Main L audio shunt via R288 (91 Ω), base driven through R289", [6492, 1530], "audio-mute", voltages={"B": "-13.8"}'),
    ('"Second muting transistor in the main R path", [6540, 1650], "audio-mute"', '"Main R audio shunt via R291 (91 Ω), base driven through R290", [6492, 1607], "audio-mute", voltages={"B": "-13.8"}'),
    ('"Muting transistor on the centre line (base from switch IC4 through R204 22 kΩ)", [3930, 2760], "center-mute", voltages={"C": "0.1 / 0", "B": "-13.9"}', '"Series muting transistor on the centre line; base directly on IC4 pin 22 and biased through R204", [3932, 2762], "center-mute", voltages={"C": "0.1", "E": "0", "B": "-13.9"}'),
    ('for t in B["transistors"]:\n    if t["ref"] in ("Q105", "Q106", "Q107", "Q108"):\n        t["note"] = "Which of the four is in the L line and which in the R line is inferred from position (upper pair / lower pair, left pair / right pair) and is of low confidence."\n        t["uncertain"] = True\n', ''),
])
edit("c", [
    ("R39-R41 470 Ω on the serial bus above the chip", "R39–R44 (470 Ω each) on the six serial-control outputs above the chip"),
    ("THM: CB13 TH4 -> C11 0.1 µF -> R1 470 Ω -> pin 34 (1.3 V printed),", "THM: CB13 TH4 through R1 470 Ω to pin 34 (1.3 V reading). C11 0.1 µF shunts TH4 to ground,"),
    ("with C3 0.1 µF and a clamp of", "and the CPU side has C3 0.1 µF and a clamp of"),
    ("rising smoothly as the heat sinks warm. 0 V or close to 5 V at room temperature means the sensor circuit, not the amplifier, is at fault.", "falling as the heat sinks warm. DIAG menu 9 gives 6–40% (0.3–2.0 V on its 5 V scale) as normal and under 5% as the shutdown threshold. An out-of-range reading on a cool unit warrants checking the sensor and wiring."),
    ("[1315, 4560]", "[1316, 4568]"),
    ("[1315, 4640]", "[1316, 4638]"),
    ("Settings, tuner presets and speaker set-up", "Settings and speaker set-up"),
    ("With the set unplugged, +5BU on IC1 pin 8 should fall only slowly (still above 2 V after several minutes). If it collapses in seconds replace C21 (0.047 F, 5.5 V) and check D9. Old memory capacitors can leak electrolyte - inspect the board around C21 for corrosion.", "Check that +5BU reaches the printed 4.8 V with mains present. If a charged +5BU collapses when mains is removed and settings are lost, inspect C21, R31 and D9. Check C21, nearby IC5 and the intervening copper for leakage residue or corrosion."),
])
