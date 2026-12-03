# T14 part 1: sheet header, summary, tables, notes, symbols, IC diagrams, waveform
PG = 60
MP = "72"


def src(b=None, **kw):
    s = {"pdfPage": PG, "manualPage": MP}
    if b:
        s["bbox"] = b
    s.update(kw)
    return s


def part1():
    out = {}
    out["_doc"] = (
        "Schematic sheet 'SCHEMATIC DIAGRAM (VIDEO)' of the Yamaha DSP-A1 service manual (pdfPage 60, printed page "
        "E-72/J-70). Shape follows work/tasks/SCHEMATIC_SCHEMA.md: sheet, summary, regions[], ics[], transistors[], "
        "connectors[], jacks[], relays[], fuses[], trimmers[], switches[], crystals[], waveforms[], tables[], notes[], "
        "symbols[], signalPaths[], crossSheet[]. All coordinates are pixels in work/pages/full/p-60.png "
        "(8609x6063, 300 dpi), bbox = [x, y, w, h], at = [cx, cy]. Fields added beyond the schema: "
        "'rails[]' (every supply rail on the sheet: printed name, printed voltage, source winding / rectifier / "
        "regulator, protective parts, where it goes, how it is monitored); 'mainsPath' (ordered description of how "
        "mains power travels from the cord to each transformer, with the per-market jumper/fuse variants); "
        "'powerDetect[]' (the supply-monitor and protection signals this sheet sends to the microprocessor); "
        "'fusibleResistors[]' (resistors that act as fuses, with ratings from the parts list); "
        "'transformers[]' (sub and main power transformers with lead colours as printed); "
        "'wiringDrawings[]' (the three off-board wiring drawings printed on the sheet: main transformer primary and "
        "secondary leads, R-model voltage selector, A/B/G AC outlets); 'icDiagrams[]' (the IC internal block/pinout "
        "diagrams printed in the sheet margin, with their truth tables); 'jumpers[]' (market-option wire links "
        "J101-J106); 'thermistors[]'; 'groundLugs[]' (chassis earth points); 'variantMarks' (explains the s-numbers "
        "printed beside parts, which index the 'CIRCUIT CHANGES BY MARKET' table); 'boardsDetail[]' (each P.C.B. "
        "outline drawn on the sheet with its bbox and designator series). In regions, 'voltages[].value' is the DC "
        "figure exactly as printed (volts, measured with a 10 MΩ DC voltmeter per the sheet note). Every "
        "failureModes entry and every beginner/technician text is kind 'derived' (my reading of the schematic) "
        "unless stated; transcriptions carry src.bbox. 'uncertain': true marks readings I could not fully confirm "
        "from the scan."
    )
    out["_task"] = "T14"
    out["_pages"] = [60]

    out["sheet"] = {
        "pdfPage": 60,
        "manualPage": MP,
        "manualPagePrinted": "E-72/J-70",
        "manualPageNote": "The sheet prints its own page number bottom-right as 'E-72/J-70' (English edition page 72 / "
                          "Japanese edition page 70). Cross-references on all schematic sheets use this form, e.g. "
                          "'P-E73/J71' = the MAIN sheet, 'P-E71/J69' = the TONE CONTROL sheet, 'P-E69/J67' = the FUNCTION "
                          "sheet, 'P-E68/J66' = the DSP sheet.",
        "title": "SCHEMATIC DIAGRAM (VIDEO)",
        "titleBbox": [425, 228, 760, 62],
        "size": [8609, 6063],
        "boards": ["VIDEO(1)", "VIDEO(2)", "VIDEO(3)", "VIDEO(4)", "VIDEO(5)", "VIDEO(6)", "VIDEO(7)", "VIDEO(8)", "VIDEO(9)"],
        "designatorSeries": "VIDEO(1): 1-99 (IC1-14, Q1-15, JK1-5, CB1-3, W1, XL1, D1-11, L1); VIDEO(2): 401-420 "
                            "(IC401-404, Q401-402, PJ401-405, CB401-402); VIDEO(3): 201-224 (IC201-206, D201-209, "
                            "CB201-203, W201-204, G201-202); VIDEO(4): 501-526 (PJ501-503, CB503, CB506, CB507); "
                            "VIDEO(5): 301-356 (Q301-318, VR301-302, D301-305, CB301); VIDEO(6): 101-112 (T101, RY101, "
                            "D101-102, Q101-102, F101-102, CB101-109, J101-106, W101, W103A, W110A-112A, G101); "
                            "VIDEO(7): TE101, W110B-112B; VIDEO(8): Q103, Q104, D103, R103, C102, C108, W103B; "
                            "VIDEO(9): TH601, W601",
        "gridRefs": {
            "cols": "A-N (includes I)",
            "rows": "1-10",
            "colEdges": [242, 832, 1420, 2008, 2598, 3190, 3779, 4365, 4955, 5548, 6141, 6724, 7310, 7902, 8495],
            "rowEdges": [18, 606, 1187, 1774, 2364, 2953, 3540, 4130, 4718, 5304, 5894],
            "kind": "derived",
            "basis": "Margin letters (top) and numbers (left) located by OCR at a constant ~589 px pitch; edges placed "
                     "midway between labels. Checked against five printed cross-references that point back into this "
                     "sheet (J-3, J-4, K-3/4, L-7, K-9, D-6): every one lands on the right connector.",
            "confidence": "high"
        },
        "src": src([425, 228, 760, 62])
    }

    out["summary"] = {
        "beginner": (
            "This sheet is called the VIDEO schematic, but it covers nine separate circuit boards that Yamaha "
            "manufactures as one panel and then snaps apart, so it holds far more than video. In plain terms it "
            "shows: (1) where mains electricity enters the amplifier, the fuses, the small always-on 'standby' "
            "transformer and the relay (an electrically operated switch) that turns the big transformer on when "
            "you press POWER; (2) the low-voltage power supply that makes the steady ±15 V, ±5 V and two separate "
            "+5 V supplies that every small-signal and digital circuit in the amplifier runs on; (3) the two "
            "small power amplifiers for the FRONT effect speakers, including the two adjustment screws (VR301, "
            "VR302) that set their resting current; (4) all the video sockets on the back panel (yellow composite "
            "and round S-video), the electronic switches that pick which video source goes to the TV and to the "
            "recorders, and the chip that writes the on-screen menus over the picture; (5) the audio sockets for "
            "LD, TV/DBS and the three VCRs; (6) the AC outlets on the back; and (7) the heat sensor on the "
            "heat sink. If the amplifier is completely dead, will not come out of standby, shuts itself down "
            "with a power-supply error, shows no on-screen display or loses the picture, this is the sheet to "
            "work from. Parts of it carry mains voltage even when the amplifier looks switched off."
        ),
        "technician": (
            "Nine boards cut from one VIDEO panel. VIDEO(1): S-video selector (µPD4051BC x4 for C/Y input and C/Y "
            "REC OUT, MC14576CP dual video amps x3, µPD4053BC x3 routing switches, 2SC2603 emitter-follower "
            "drivers), LC7824 serial-controlled port driving the select lines, M35013-076SP OSD superimpose IC "
            "(14.318 MHz NTSC / 17.734 MHz PAL crystal, LC display oscillator), TC74HCU04AP-based S-signal "
            "detector and sync detector. VIDEO(2): composite selector (µPD4051BC x2 input/REC OUT, MC14576CP, "
            "µPD4053BC, 2SC2603 followers) and composite jacks. VIDEO(3): low-voltage regulators fed from one "
            "5-lead tapped secondary (GY-YE-BR-YE-GY: 31.5 VAC outer, 15.7 VAC inner, BR centre tap): S1NB20 bridge "
            "-> ±19 V -> NJM78M15FA / NJM79M15FA (±15); RBA-406B bridge -> +9.0/-9.8 V -> PQ05RF1 (+5V), "
            "NJM79M05FA (-5V), PQ05RF1 x2 (+5D2 5.0 V, +5D1 5.2 V with resistor bypass R223/R224); resistor "
            "summing network producing PRV2 for the CPU supply-voltage protection. VIDEO(4): LD/TV/VCR audio jacks "
            "to TONE CONTROL. VIDEO(5): FRONT (effect) L/R power amplifiers on ±27 V (+B2/-B2): 2SA970 LTP, 2SC2705 "
            "VAS, 2SC2240 Vbe multiplier with VR301/VR302, 2SC4488/2SA1708 drivers, 2SC4467/2SA1694 outputs, "
            "0.22 Ω x2 emitter resistors, 2SC2240 over-current detectors pulling PRI. VIDEO(6): mains input, sub "
            "transformer T101 (11.3 VAC) -> S1NB20 -> +SUB/+MB 11.3 V, power relay RY101 driven by PRY via "
            "DTC143XS + 2SC1740S, primary fuse F102, market-option fuse F101 and jumpers J101-J106. VIDEO(7): "
            "AC outlets TE101 (J/U/C/R/T). VIDEO(8): series regulator for +MB (R/T model only). VIDEO(9): heat-sink "
            "PTC thermistor TH601. Market-variant table, interchangeable-parts table, transformer/voltage-selector "
            "and AC-outlet wiring drawings and one waveform (IC12 pin 16) are printed on the sheet."
        ),
        "kind": "derived",
        "basis": "Full sweep of the sheet at 1.5-2x zoom; block captions printed on the sheet (VIDEO SELECTOR, VIDEO AMP, "
                 "FRONT POWER AMP, REGULATOR, POWER SUPPLY, SUB POWER SUPPLY, S-VIDEO SELECTOR, S-VIDEO AMP, "
                 "SUPERIMPOSE, SIGNAL DETECTOR).",
        "confidence": "high",
        "src": src()
    }

    # ---------------- market table ----------------
    cols = ["s", "Parts Number", "J", "U", "C", "R,T", "A", "B", "G"]
    X = "X"
    O = "O"
    rows = [
        ["1", "XL1", "14.3MHz VD98090", "14.3MHz VD98090", "14.3MHz VD98090", "14.3MHz VD98090", "17.7MHz VV94990", "17.7MHz VV94990", "17.7MHz VV94990"],
        ["2", "JK1", "VP59460", "VU24520", "VU24520", "VU24520", "VU24520", "VU24520", "VU24520"],
        ["3", "JK2~4", "VU14490", "VP11360", "VP11360", "VP11360", "VP11360", "VP11360", "VP11360"],
        ["4", "JK5", "VU14450", "VT97300", "VT97300", "VT97300", "VT97300", "VT97300", "VT97300"],
        ["5", "C37", "20P", "20P", "20P", "20P", "2.2P", "2.2P", "2.2P"],
        ["6", "C38", "15P", "15P", "15P", "15P", "3.3P", "3.3P", "3.3P"],
        ["", "", "", "", "", "", "", "", ""],
        ["401", "PJ401-404", "VL83460", "VR11010", "VR11010", "VR11010", "VR11010", "VR11010", "VR11010"],
        ["402", "PJ405", "VU14420", "VN13460", "VN13460", "VN13460", "VN13460", "VN13460", "VN13460"],
        ["", "", "", "", "", "", "", "", ""],
        ["501", "PJ501", "VU14460", "VM72590", "VM72590", "VM72590", "VM72590", "VM72590", "VM72590"],
        ["502", "PJ502, 503", "VU14480", "VM72600", "VM72600", "VM72600", "VM72600", "VM72600", "VM72600"],
        ["", "", "", "", "", "", "", "", ""],
        ["101", "CB101", X, "VG87990", "VG87990", "VG87990", "VG87990", "VG87990", "VG87990"],
        ["102", "CB102", "LA00387", X, X, X, X, X, X],
        ["103", "T101", "XC332", "XC116", "XC116", "XC115", "XC117", "XK354", "XK354"],
        ["104", "W103", X, X, X, "VQ60200", X, X, X],
        ["105", "CB109", X, X, X, "LA00214", "LA00214", "LA00214", "LA00214"],
        ["106", "CB104", "VS99610", "VS99610", "VS99610", "VS99610", X, X, X],
        ["107", "CB106", "VS99610", "VS99610", "VS99610", "VS99610", "VP20650", "VP20650", "VP20650"],
        ["108", "CB105", X, X, X, X, "VP20650", "VP20650", "VP20650"],
        ["109", "CB107, 108", X, X, X, "VP20650", X, X, "VP20650"],
        ["110", "F102", "VU23840 12A125V", "VU23830 12A250V", "VU23830 12A250V", "VU23830 12A250V", "KB00078 T5AL250V", "KB00078 T5AL250V", "KB00078 T5AL250V"],
        ["111", "F101", X, X, X, "KB00078 T5AL250V", X, X, "VT94290 T2.5AH250V"],
        ["112", "W110-112", "VZ88380", "VZ88380", "VZ88380", "VZ88380", X, X, X],
        ["113", "RY101", "VV95000", "VV95000", "VV95000", "VK53920", "VV95000", "VV95000", "VV95000"],
        ["114", "J101", O, O, O, X, O, O, O],
        ["115", "J103, 106", X, X, X, X, O, O, O],
        ["116", "J104", X, X, X, O, X, X, X],
        ["117", "J105", X, X, X, X, O, O, X],
        ["118", "", "", "", "", "", "", "", ""],
        ["119", "TE101", "VU10700", "VU10700", "VU10700", "VU10700", X, X, X],
        ["120", "", "", "", "", "", "", "", ""],
        ["121", "C102", X, X, X, "47/63", X, X, X],
        ["122", "C108", X, X, X, "10/16", X, X, X],
        ["123", "D103", X, X, X, "MTZ11B", X, X, X],
        ["124", "R103", X, X, X, "100", X, X, X],
        ["125", "Q103", X, X, X, "2SK246[Y]", X, X, X],
        ["126", "Q104", X, X, X, "2SD2396[J/K]", X, X, X],
        ["127", "W601", "VZ07580", "VZ07580", "VZ07580", "VQ60950", "VQ60950", "VQ60950", "VQ60950"],
        ["", "", "", "", "", "", "", "", ""],
        ["", "PWB", "XU339", "XU340", "XU340", "XU341", "XU342", "XU342", "XU343"],
        ["", "PCB", "VZ80190", "VZ80200", "VZ80200", "VZ80220", "VZ80230", "VZ80240", "VZ88480"],
    ]
    row_explain = {
        "1": "OSD sync-generator crystal: 14.318 MHz for NTSC markets, 17.734 MHz for PAL markets (full values from the parts list, pdfPage 77).",
        "2": "S-video jack JK1 (LD): different part for Japan.",
        "3": "S-video jacks JK2-JK4.",
        "4": "S-video jack JK5 (VCR3 OUT / MONITOR OUT, the type with a plug-detect switch).",
        "5": "Crystal load capacitor: 20 pF with the NTSC crystal, 2.2 pF with the PAL crystal.",
        "6": "Crystal load capacitor: 15 pF with the NTSC crystal, 3.3 pF with the PAL crystal.",
        "401": "Composite video pin jacks PJ401-PJ404.",
        "402": "Composite MONITOR OUT pin jack PJ405.",
        "501": "Audio pin-jack block PJ501 (LD, TV/DBS).",
        "502": "Audio pin-jack blocks PJ502, PJ503 (VCR1-3).",
        "101": "Mains-cord connector CB101: fitted on every model except Japan.",
        "102": "Mains-cord connector CB102: fitted on the Japan model only.",
        "103": "Standby (sub) transformer T101: a different part for each mains voltage.",
        "104": "Wire harness W103 to the VIDEO(8) standby regulator board: R and T models only.",
        "105": "Connector CB109 (AC5/AC6): R, T, A, B, G models. On A/B/G it feeds the switched AC outlet; on R/T it puts fuse F101 into the voltage-selector wiring.",
        "106": "Fuse clip CB104 (one end of F102): J, U, C, R, T (clip-type holder for the 6.35 mm fuse).",
        "107": "Fuse clip/holder CB106 (other end of F102): clip VS99610 on J/U/C/R/T, holder VP20650 on A/B/G.",
        "108": "Fuse holder CB105: A, B, G only (holder for the 5x20 mm fuse).",
        "109": "Fuse holders CB107, CB108 for F101: R, T and G only.",
        "110": "Primary fuse F102: 12 A 125 V (Japan), 12 A 250 V (U, C, R, T), T5 A L 250 V slow-blow (A, B, G).",
        "111": "Second fuse F101: T5 A L 250 V on R, T; T2.5 A H 250 V on G; not fitted elsewhere.",
        "112": "Wires W110-W112 to the AC-outlet board VIDEO(7): J, U, C, R, T.",
        "113": "Power relay RY101: a different part on R, T.",
        "114": "Jumper J101 links +SUB straight to +MB on every model except R, T (which use the VIDEO(8) regulator instead).",
        "115": "Jumpers J103 and J106: A, B, G only - they route switched mains to CB109 for the rear AC outlet.",
        "116": "Jumper J104: R, T only - puts F101 in series between AC5 and AC6.",
        "117": "Jumper J105: A, B only - bypasses the F101 position (no F101 fitted on A, B).",
        "119": "AC outlet block TE101 (VIDEO(7)): J, U, C, R, T.",
        "121": "VIDEO(8) part, R/T only: 47 µF 63 V.",
        "122": "VIDEO(8) part, R/T only: 10 µF 16 V.",
        "123": "VIDEO(8) part, R/T only: 11 V zener diode.",
        "124": "VIDEO(8) part, R/T only: 100 Ω (parts list: fusible resistor, 1/4 W).",
        "125": "VIDEO(8) part, R/T only: JFET used as a constant-current source.",
        "126": "VIDEO(8) part, R/T only: series-pass transistor.",
        "127": "Thermistor harness W601.",
        "PWB": "Bare printed wiring board number per market.",
        "PCB": "Assembled P.C.B. VIDEO part number per market (parts list pdfPage 75 prints these with a trailing 0: VZ802000 (UC), VZ802200 (RT), VZ802300 (A), VZ802400 (B), VZ884800 (G)).",
    }
    out["tables"] = [
        {
            "id": "circuit-changes-by-market",
            "title": "CIRCUIT CHANGES BY MARKET.",
            "bbox": [7105, 940, 1215, 2360],
            "legend": [{"mark": "X", "meaning": "NOT USED"}, {"mark": "O", "meaning": "USED"}],
            "legendBbox": [8095, 900, 230, 100],
            "columns": cols,
            "rows": rows,
            "rowNotes": row_explain,
            "explains": "Lists every part on the VIDEO boards that differs between market models. The first column 's' is "
                        "an index number that is also printed on the schematic next to the affected part as 's1', "
                        "'s101' and so on, so you can look a part up by its s-number. 'X' means the part is not fitted "
                        "on that model, 'O' means a wire jumper is fitted; otherwise the cell gives the Yamaha part "
                        "number or value. Rows printed blank (118, 120 and the unnumbered spacer rows) are kept so row "
                        "positions match the sheet.",
            "notes": [
                "Row 127 (W601): the J/U/C part number reads 'VZ07580'; the second character could be a '2' in the scan.",
                "Row 110 and 111 cells are printed on two lines (part number over rating).",
                "Row 1 cells are printed on two lines (frequency over part number)."
            ],
            "uncertain": True,
            "note": "Only doubt is row 127 J/U/C 'VZ07580' (Z vs 2). All other cells proofread against 2x crops.",
            "src": src([7105, 940, 1215, 2360])
        },
        {
            "id": "interchangeable-parts",
            "title": "Interchangeable Parts at Manufacture-Stage",
            "bbox": [7810, 3600, 615, 1040],
            "columns": ["Mark", "Reference Parts Number", "Parts Name"],
            "rows": [
                ["※1", "IC204", "NJM79M05FA / AN79M05F"],
                ["※2", "IC202", "NJM79M15FA / AN79M15F"],
                ["※3", "IC201", "NJM78M15FA / AN78M15F"],
                ["※4", "IC4-7, 402, 403", "UPD4051BC / TC4051BP"],
                ["※5", "IC9-11, 404", "UPD4053BC / TC4053BP"],
                ["※6", "IC13, 14", "TC74HCU04AP / SN74HCU04N / MC74HCU04N"],
                ["※7", "Q102", "2SC1740S(R/S) / 2SC2603(E/F) / 2SC3311(Q/R/S)"],
                ["※8", "Q13, 14, 317, 318", "2SC2240(GR/BL) / 2SC2909(S/T)"],
                ["※9", "Q2", "2SC2878(A, B) / 2SD1915F(S, T)"],
                ["※10", "D1-5, 7-11, 102, 206", "1SS133 / HSS104TD"],
                ["※11", "Q11", "DTC114ES / UN4211"]
            ],
            "explains": "Parts the factory fitted interchangeably. A small '※n' mark beside a part on the schematic "
                        "points to this table: any of the listed types may be found in a real unit and any may be "
                        "used as a replacement.",
            "note": "The mark column is a small reference-mark glyph followed by a number; rendered here as ※n. On the "
                    "schematic the IC201/IC202/IC204 marks appear as ※3/※2/※1 beside the regulators, and the 4051 "
                    "switch sections on VIDEO(2) carry ※2 at IC402/IC403 in the scan where ※4 would be expected "
                    "(small digits, hard to read).",
            "src": src([7810, 3600, 615, 1040])
        },
        {
            "id": "video-select-truth-table",
            "title": "(untitled truth table on VIDEO(1): select code vs. source)",
            "bbox": [885, 3458, 390, 286],
            "columns": ["C", "B", "A", "INPUT", "REC OUT"],
            "rows": [
                ["0", "0", "0", "V-AUX", "V-AUX"],
                ["0", "0", "1", "LD", "LD"],
                ["0", "1", "0", "TV/DBS", "TV/DBS"],
                ["0", "1", "1", "VCR2", "VCR2"],
                ["1", "0", "0", "---", "---"],
                ["1", "0", "1", "VCR3/DVD", "VCR3/DVD"],
                ["1", "1", "0", "---", "---"],
                ["1", "1", "1", "VCR1", "VCR1"]
            ],
            "explains": "Which video source the 8-way electronic switches (µPD4051BC: IC4-IC7 for S-video, IC402/IC403 "
                        "for composite) pass for each 3-bit code on their A/B/C control pins. One set of three lines "
                        "(VIA, VIB, VIC) picks the source you watch (INPUT); a second set (VRA, VRB, VRC) picks the "
                        "source sent to the recorders (REC OUT). Codes 100 and 110 select nothing. The DC voltages "
                        "printed on the sheet (A = 0, B = 0, C = 4.9 V on every 4051) correspond to code 100, i.e. the "
                        "readings were taken with no video source selected.",
            "src": src([885, 3458, 390, 286])
        }
    ]

    out["notes"] = [
        {"text": "* All voltages are measured with a 10MΩ/DC electric volt meter.",
         "plain": "Every DC voltage printed on this sheet was measured with a DC voltmeter whose input resistance is "
                  "10 MΩ - an ordinary digital multimeter gives the same readings.",
         "bbox": [7371, 5440, 1070, 40], "src": src([7371, 5440, 1070, 40])},
        {"text": "* Components having special characteristics are marked △ and must be replaced with parts having "
                 "specifications equal to those originally installed.",
         "plain": "Parts marked with the warning triangle are safety-critical (fuses, fusible resistors, regulators, "
                  "the relay, the transformers, output transistors). Replace them only with the exact specified part "
                  "- a substitute can cause fire or electric shock.",
         "bbox": [7371, 5478, 1070, 118], "src": src([7371, 5478, 1070, 118])},
        {"text": "* Schematic diagram is subject to change without notice.",
         "plain": "Yamaha may have revised the circuit during production, so a real unit can differ slightly from "
                  "this drawing.",
         "bbox": [7371, 5596, 1070, 40], "src": src([7371, 5596, 1070, 40])},
        {"text": "IDLING CURRENT ADJ. (FRONT L ch)",
         "plain": "Caption with a leader line to trimmer VR301: this is the idling-current adjustment for the FRONT "
                  "left effect amplifier (procedure on manual page 8 / pdfPage 10).",
         "bbox": [3345, 1995, 540, 55], "src": src([3345, 1995, 540, 55])},
        {"text": "IDLING CURRENT ADJ. (FRONT R ch)",
         "plain": "Caption with a leader line to trimmer VR302: idling-current adjustment for the FRONT right effect "
                  "amplifier.",
         "bbox": [3345, 2795, 550, 55], "src": src([3345, 2795, 550, 55])},
        {"text": "FRONT (L ch)",
         "plain": "Caption above the FRONT POWER AMP board pointing at the left-channel half.",
         "bbox": [2535, 1015, 340, 60], "src": src([2535, 1015, 340, 60])},
        {"text": "8ohm / 4ohm / Ex only",
         "plain": "Labels on the IMPEDANCE SELECTOR switch drawn in the main-transformer wiring: the switch picks the "
                  "higher-voltage (RE) or lower-voltage (BE) secondary taps for the main power amplifiers. 'Ex only' "
                  "is printed under '4ohm'; its exact meaning is not explained on the sheet (most likely: the switch "
                  "exists on certain models only).",
         "bbox": [6630, 1110, 180, 170], "uncertain": True,
         "note": "Meaning of 'Ex only' not stated on the sheet.", "src": src([6630, 1110, 180, 170])},
        {"text": "J, U, C, R, T MODEL", "plain": "Caption inside the VIDEO(7) outline: this AC-outlet board is fitted on "
                                                   "the J, U, C, R and T models only.",
         "bbox": [6120, 4560, 215, 35], "src": src([6120, 4560, 215, 35])},
        {"text": "R MODEL", "plain": "Caption inside the VIDEO(8) outline: this standby-supply regulator board is "
                                      "fitted on the R model (the market table lists its parts under the R,T column).",
         "bbox": [7170, 4055, 95, 30], "src": src([7170, 4055, 95, 30])},
        {"text": "(J, U, C, A, B, G MODEL)", "plain": "Caption on the first main-transformer wiring drawing (single-voltage "
                                                      "models).",
         "bbox": [6315, 1285, 40, 240], "src": src([6315, 1285, 40, 240])},
        {"text": "(R MODEL)", "plain": "Caption on the second main-transformer drawing (multi-voltage model with a "
                                        "VOLTAGE SELECTOR).",
         "bbox": [6315, 1825, 40, 100], "src": src([6315, 1825, 40, 100])},
        {"text": "S:Lo", "plain": "Signal-name caption in the SIGNAL DETECTOR block: this line goes LOW when an S-video "
                                   "picture signal is detected on the selected input.",
         "bbox": [4160, 4255, 40, 80], "src": src([4160, 4255, 40, 80])},
        {"text": "Int :Hi", "plain": "Signal-name caption: this line is HIGH when no incoming video sync is detected, "
                                      "telling the on-screen-display chip to generate its own ('internal') picture timing.",
         "bbox": [4025, 5200, 40, 90], "src": src([4025, 5200, 40, 90])},
        {"text": "S or Int :Hi", "plain": "Signal-name caption: this line is HIGH when either an S-video signal is "
                                           "present or the display is running on internal timing.",
         "bbox": [4248, 5170, 40, 150], "src": src([4248, 5170, 40, 150])}
    ]

    out["symbols"] = [
        {"symbol": "△ with ! (warning triangle)", "meaning": "Component having special (safety) characteristics; must be "
                                                             "replaced with a part of the originally specified type.",
         "src": src([7371, 5478, 1070, 118])},
        {"symbol": "RESISTOR: NO MARK", "meaning": "CARBON FILM RESISTOR (P=5)", "src": src([5912, 542, 630, 340])},
        {"symbol": "RESISTOR: square with a diagonal", "meaning": "CARBON FILM RESISTOR (P=10)", "src": src([5912, 542, 630, 340])},
        {"symbol": "RESISTOR: △ (small open triangle)", "meaning": "METAL OXIDE FILM RESISTOR", "src": src([5912, 542, 630, 340])},
        {"symbol": "RESISTOR: ▲ (small shaded triangle)", "meaning": "METAL FILM RESISTOR", "src": src([5912, 542, 630, 340])},
        {"symbol": "RESISTOR: ⊠ (crossed square)", "meaning": "METAL PLATE RESISTOR", "src": src([5912, 542, 630, 340])},
        {"symbol": "RESISTOR: half-shaded square", "meaning": "FIRE PROOF CARBON FILM RESISTOR", "src": src([5912, 542, 630, 340])},
        {"symbol": "RESISTOR: □ (open square)", "meaning": "CEMENT MOLDED RESISTOR", "src": src([5912, 542, 630, 340])},
        {"symbol": "RESISTOR: ⊘ (circle with a slash)", "meaning": "SEMI VARIABLE RESISTOR", "src": src([5912, 542, 630, 340])},
        {"symbol": "RESISTOR: ■ (solid square)", "meaning": "CHIP RESISTOR", "src": src([5912, 542, 630, 340])},
        {"symbol": "CAPACITOR: NO MARK (polarised symbol)", "meaning": "ELECTROLYTIC CAPACITOR", "src": src([6775, 536, 690, 330])},
        {"symbol": "CAPACITOR: ⊗", "meaning": "TANTALUM CAPACITOR", "src": src([6775, 536, 690, 330])},
        {"symbol": "CAPACITOR: NO MARK (non-polar symbol)", "meaning": "CERAMIC CAPACITOR", "src": src([6775, 536, 690, 330])},
        {"symbol": "CAPACITOR: ring with a centre dot", "meaning": "CERAMIC TUBULAR CAPACITOR", "src": src([6775, 536, 690, 330])},
        {"symbol": "CAPACITOR: ◎ (double ring)", "meaning": "POLYESTER FILM CAPACITOR", "src": src([6775, 536, 690, 330])},
        {"symbol": "CAPACITOR: ○ (open ring)", "meaning": "POLYSTYRENE FILM CAPACITOR", "src": src([6775, 536, 690, 330])},
        {"symbol": "CAPACITOR: ring with a vertical bar", "meaning": "MICA CAPACITOR", "src": src([6775, 536, 690, 330])},
        {"symbol": "CAPACITOR: Ⓟ", "meaning": "POLYPROPYLENE FILM CAPACITOR", "src": src([6775, 536, 690, 330])},
        {"symbol": "CAPACITOR: ● (solid dot)", "meaning": "SEMICONDUCTIVE CERAMIC CAPACITOR", "src": src([6775, 536, 690, 330])},
        {"symbol": "NOTICE (model): (J)", "meaning": "JAPANESE", "src": src([7667, 558, 310, 305])},
        {"symbol": "NOTICE (model): (U)", "meaning": "U.S.A", "src": src([7667, 558, 310, 305])},
        {"symbol": "NOTICE (model): (C)", "meaning": "CANADIAN", "src": src([7667, 558, 310, 305])},
        {"symbol": "NOTICE (model): (R)", "meaning": "GENERAL", "src": src([7667, 558, 310, 305])},
        {"symbol": "NOTICE (model): (A)", "meaning": "AUSTRALIAN", "src": src([7667, 558, 310, 305])},
        {"symbol": "NOTICE (model): (B)", "meaning": "BRITISH", "src": src([7667, 558, 310, 305])},
        {"symbol": "NOTICE (model): (G)", "meaning": "EUROPEAN", "src": src([7667, 558, 310, 305])},
        {"symbol": "NOTICE (model): (T)", "meaning": "CHINA", "src": src([7667, 558, 310, 305])},
        {"symbol": "NOTICE (model): (L)", "meaning": "SINGAPORE", "src": src([7667, 558, 310, 305])},
        {"symbol": "X / O (market table)", "meaning": "X : NOT USED, O : USED", "src": src([8095, 900, 230, 100])},
        {"symbol": "s + number beside a part (e.g. s1, s101, s112)", "meaning": "Index into the 'CIRCUIT CHANGES BY MARKET' "
                   "table: the part differs between market models.", "kind": "derived",
         "basis": "Every s-number on the schematic matches the 's' column of the market table for that part.",
         "confidence": "high", "src": src([7105, 940, 1215, 2360])},
        {"symbol": "※ + number beside a part", "meaning": "Index into the 'Interchangeable Parts at Manufacture-Stage' "
                   "table: alternative types may be fitted.", "kind": "derived",
         "basis": "Marks beside IC/transistor/diode refs match the table's Mark column.", "confidence": "high",
         "src": src([7810, 3600, 615, 1040])},
        {"symbol": "# + number at a connector (e.g. #2, #10, #21)", "meaning": "Harness / cable number joining two "
                   "connectors, usually printed with the destination board name and a boxed grid reference "
                   "(e.g. 'P-E72/J70  J-3' = page E-72, grid square J-3).", "kind": "derived",
         "basis": "Each # number appears at both ends of a harness; the boxed references were checked against this "
                  "sheet's own margin grid.", "confidence": "high", "src": src()},
        {"symbol": "Value notation '1P4.7', '2P27', '5P0.22X2', '1P10'", "meaning": "Power rating in watts, the letter P, "
                   "then ohms: 1 W 4.7 Ω, 2 W 27 Ω, 5 W 0.22 Ω x 2 (dual element), 1 W 10 Ω.", "kind": "derived",
         "basis": "Parts list pdfPage 77: R206/R207 4.7 Ω 1 W, R208/R209 1 Ω 1 W, R223 56 Ω 1 W, R224 27 Ω 2 W.",
         "confidence": "high", "src": src()},
        {"symbol": "Capacitor value 'n/v' (e.g. 4700/25, 0.027/100)", "meaning": "Capacitance in µF (or with P = pF) / "
                   "rated voltage in volts.", "kind": "general", "confidence": "high", "src": src()},
        {"symbol": "Wire colour codes: RE, BE, VI, BL, GY, YE, BR, OR, WH", "meaning": "Red, blue, violet, black, grey, "
                   "yellow, brown, orange, white (transformer and mains lead colours).", "kind": "general",
         "confidence": "medium", "src": src()}
    ]

    out["variantMarks"] = {
        "explain": "Small 's<number>' tags printed beside parts on this sheet index the 'CIRCUIT CHANGES BY MARKET' "
                   "table. Tags seen on the schematic and the parts they sit beside:",
        "marks": [
            {"mark": "s1", "part": "XL1", "at": [3525, 5235]},
            {"mark": "s2", "part": "JK1", "at": [877, 4090]},
            {"mark": "s3", "part": "JK2, JK3, JK4 (five jack positions)", "at": [880, 4270]},
            {"mark": "s4", "part": "JK5 (VCR3 OUT and MONITOR OUT)", "at": [888, 5425]},
            {"mark": "s5", "part": "C37", "at": [3560, 5230]},
            {"mark": "s6", "part": "C38", "at": [3560, 5290]},
            {"mark": "s401", "part": "PJ401-PJ404", "at": [690, 1440]},
            {"mark": "s402", "part": "PJ405", "at": [690, 2990]},
            {"mark": "s501", "part": "PJ501", "at": [4870, 3655]},
            {"mark": "s502", "part": "PJ502, PJ503", "at": [4885, 4680]},
            {"mark": "s101", "part": "CB101", "at": [5870, 3690]},
            {"mark": "s102", "part": "CB102", "at": [5870, 3830]},
            {"mark": "s103", "part": "T101", "at": [6110, 3575]},
            {"mark": "s104", "part": "W103B", "at": [7120, 3850]},
            {"mark": "s105", "part": "CB109", "at": [6840, 3800]},
            {"mark": "s106", "part": "CB104", "at": [6555, 3590]},
            {"mark": "s107", "part": "CB106", "at": [6690, 3590]},
            {"mark": "s108", "part": "CB105", "at": [6650, 3665]},
            {"mark": "s109", "part": "CB107, CB108", "at": [6600, 3850]},
            {"mark": "s111", "part": "F101", "at": [6655, 3770]},
            {"mark": "s112", "part": "W110A/B, W111A/B, W112A/B", "at": [6195, 4060]},
            {"mark": "s113", "part": "RY101", "at": [6730, 3260]},
            {"mark": "s114", "part": "J101", "at": [6235, 3085]},
            {"mark": "s115", "part": "J103, J106", "at": [6515, 3790]},
            {"mark": "s116", "part": "J104", "at": [6640, 3905]},
            {"mark": "s117", "part": "J105", "at": [6640, 3760]},
            {"mark": "s119", "part": "TE101", "at": [6375, 4465]},
            {"mark": "s121", "part": "C102", "at": [7305, 3870]},
            {"mark": "s122", "part": "C108", "at": [7435, 3960]},
            {"mark": "s123", "part": "D103", "at": [7592, 3950]},
            {"mark": "s124", "part": "R103", "at": [7590, 3845]},
            {"mark": "s125", "part": "Q103", "at": [7385, 3872]},
            {"mark": "s126", "part": "Q104", "at": [7607, 3762]},
            {"mark": "s127", "part": "W601", "at": [7487, 4483]}
        ],
        "note": "Tag positions are approximate (within ~40 px); the F102 tag (s110) was not legible beside the fuse.",
        "kind": "derived", "basis": "Tags read from 2x crops and matched to the table's s column.", "confidence": "medium",
        "src": src([7105, 940, 1215, 2360])
    }

    out["icDiagrams"] = [
        {"title": "IC1~3, 401 : MC14576CP", "subtitle": "Dual Video Amp", "bbox": [1950, 370, 380, 370],
         "package": "DIP8",
         "pins": [{"pin": 1, "label": "OUT1"}, {"pin": 2, "label": "-IN1"}, {"pin": 3, "label": "+IN1"},
                  {"pin": 4, "label": "-Vcc"}, {"pin": 5, "label": "+IN2"}, {"pin": 6, "label": "-IN2"},
                  {"pin": 7, "label": "OUT2"}, {"pin": 8, "label": "+Vcc"}],
         "explain": "Two wide-band amplifiers in one 8-pin package, used here as video buffers. The schematic shows the "
                    "feedback pins tied so each section has fixed gain set inside the IC.",
         "src": src([1950, 370, 380, 370])},
        {"title": "IC4~7, 402, 403 : µPD4051BC", "subtitle": "Analog Multiplexer/Demultiplexer",
         "titleAsPrinted": "IC4~7, 402, 403 : UPD4051BC", "bbox": [2465, 370, 1100, 650], "package": "DIP16",
         "pins": [{"pin": 13, "label": "X0"}, {"pin": 14, "label": "X1"}, {"pin": 15, "label": "X2"},
                  {"pin": 12, "label": "X3"}, {"pin": 1, "label": "X4"}, {"pin": 5, "label": "X5"},
                  {"pin": 2, "label": "X6"}, {"pin": 4, "label": "X7"}, {"pin": 3, "label": "X"},
                  {"pin": 6, "label": "INHIBIT"}, {"pin": 7, "label": "VEE"}, {"pin": 8, "label": "VSS"},
                  {"pin": 9, "label": "C"}, {"pin": 10, "label": "B"}, {"pin": 11, "label": "A"},
                  {"pin": 16, "label": "VDD"}],
         "blocks": ["LEVEL CONVERTER", "BINARY TO 1-OF-8 DECODER WITH INHIBIT", "SW x 8"],
         "truthTable": {"bbox": [3135, 522, 365, 305], "columns": ["INHIBIT", "C", "B", "A", "\"ON\" CHANNEL (S)"],
                        "rows": [["0", "0", "0", "0", "0"], ["0", "0", "0", "1", "1"], ["0", "0", "1", "0", "2"],
                                 ["0", "0", "1", "1", "3"], ["0", "1", "0", "0", "4"], ["0", "1", "0", "1", "5"],
                                 ["0", "1", "1", "0", "6"], ["0", "1", "1", "1", "7"], ["1", "X", "X", "X", "NONE"]]},
         "explain": "An electronic 8-position rotary switch: the 3-bit code on pins A, B, C connects one of the eight "
                    "X0-X7 pins to the common pin X (pin 3). INHIBIT high opens all switches. VDD/VEE are +5 V/-5 V "
                    "here so the switches can pass video that swings either side of ground.",
         "src": src([2465, 370, 1100, 650])},
        {"title": "IC8 : LC7824", "subtitle": "Analog Function Switch", "bbox": [3625, 370, 470, 745], "package": "DIP16",
         "pins": [{"pin": 1, "label": "IN1", "uncertain": True}, {"pin": 2, "label": "IN2", "uncertain": True},
                  {"pin": 3, "label": "IN3", "uncertain": True}, {"pin": 4, "label": "COM1"},
                  {"pin": 5, "label": "VEE"}, {"pin": 6, "label": "CE"}, {"pin": 7, "label": "DI"},
                  {"pin": 8, "label": "CL"}, {"pin": 9, "label": "VSS"}, {"pin": 10, "label": "S"},
                  {"pin": 11, "label": "VDD"}, {"pin": 12, "label": "IN4"}, {"pin": 13, "label": "IN5"},
                  {"pin": 14, "label": "COM2"}, {"pin": 15, "label": "IN6"}, {"pin": 16, "label": "COM3"}],
         "blocks": ["SW1-SW7", "LEVEL SHIFT", "LATCH", "SHIFT REGISTER", "CONTROL"],
         "explain": "Seven analog switches set by serial data (CE = chip enable, DI = data in, CL = clock) from the "
                    "main microprocessor. On this board it is used as a remote-controlled set of on/off switches that "
                    "produce the video select lines.",
         "note": "In the printed diagram the pin circles for IN1, IN2, IN3 and COM1 all show the digit 4 (a drafting "
                 "slip or scan damage); numbers 1-3 are inferred from their position. The DI pin is printed 'D1'.",
         "uncertain": True, "src": src([3625, 370, 470, 745])},
        {"title": "IC9~11, 404 : µPD4053BC", "subtitle": "Triple 2-Channel Multiplexers/Demultiplexers",
         "titleAsPrinted": "IC9~11, 404 : UPD4053BC", "bbox": [4205, 370, 1600, 650], "package": "DIP16",
         "pins": [{"pin": 12, "label": "0X"}, {"pin": 13, "label": "1X"}, {"pin": 14, "label": "X-COMMON"},
                  {"pin": 2, "label": "0Y"}, {"pin": 1, "label": "1Y"}, {"pin": 15, "label": "Y-COMMON"},
                  {"pin": 5, "label": "0Z"}, {"pin": 3, "label": "1Z"}, {"pin": 4, "label": "Z-COMMON"},
                  {"pin": 6, "label": "INH"}, {"pin": 7, "label": "VEE"}, {"pin": 8, "label": "VSS"},
                  {"pin": 9, "label": "C"}, {"pin": 10, "label": "B"}, {"pin": 11, "label": "A"},
                  {"pin": 16, "label": "VDD"}],
         "blocks": ["LOGIC LEVEL CONVERTER", "OUT/IN switch x 6"],
         "truthTable": {"bbox": [5062, 522, 620, 305],
                        "columns": ["INHIBIT (Pin 6)", "C (Pin 9)", "B (Pin 10)", "A (Pin 11)", "\"ON\" CHANNEL"],
                        "columnNote": "\"ON\" CHANNEL header continues: 0X (Pin 12), 0Y (Pin 2), 0Z (Pin 5) / "
                                      "1X (Pin 13), 1Y (Pin 1), 1Z (Pin 3)",
                        "rows": [["L", "L", "L", "L", "0X, 0Y, 0Z"], ["L", "L", "L", "H", "1X, 0Y, 0Z"],
                                 ["L", "L", "H", "L", "0X, 1Y, 0Z"], ["L", "L", "H", "H", "1X, 1Y, 0Z"],
                                 ["L", "H", "L", "L", "0X, 0Y, 1Z"], ["L", "H", "L", "H", "1X, 0Y, 1Z"],
                                 ["L", "H", "H", "L", "0X, 1Y, 1Z"], ["L", "H", "H", "H", "1X, 1Y, 1Z"],
                                 ["H", "*", "*", "*", "NOTE"]],
                        "footnote": "* Don't Care"},
         "explain": "Three independent 2-way (changeover) electronic switches: control pin A works switch X, B works "
                    "switch Y, C works switch Z. A low control level connects the '0' pin to the common, a high level "
                    "connects the '1' pin.",
         "src": src([4205, 370, 1600, 650])},
        {"title": "IC13, 14 : TC74HCU04AP", "subtitle": "Hex Inverters", "bbox": [3895, 2930, 330, 420],
         "package": "DIP14",
         "pins": [{"pin": 1, "label": "1A"}, {"pin": 2, "label": "1Y"}, {"pin": 3, "label": "2A"},
                  {"pin": 4, "label": "2Y"}, {"pin": 5, "label": "3A"}, {"pin": 6, "label": "3Y"},
                  {"pin": 7, "label": "Vss"}, {"pin": 8, "label": "4Y"}, {"pin": 9, "label": "4A"},
                  {"pin": 10, "label": "5Y"}, {"pin": 11, "label": "5A"}, {"pin": 12, "label": "6Y"},
                  {"pin": 13, "label": "6A"}, {"pin": 14, "label": "VDD"}],
         "explain": "Six unbuffered logic inverters. Biased with a feedback resistor an unbuffered inverter works as a "
                    "simple high-gain amplifier, which is how several of them are used in the signal and sync detectors.",
         "src": src([3895, 2930, 330, 440])}
    ]

    out["waveforms"] = [
        {"id": "Point ⑧", "where": "Pin16 of IC12", "wherePrinted": "Point ⑧ (Pin16 of IC12)",
         "at": [3317, 5335], "markerAt": [3315, 5655],
         "settings": {"V": "0.2V/div", "H": "50 nsec/div", "probe": "1 : 1 probe", "coupling": "DC range"},
         "captionBbox": [7375, 4770, 620, 140], "figureBbox": [7383, 4923, 650, 330],
         "description": "A clean, nearly sinusoidal oscillation, about 7 cycles across the 10-division screen "
                        "(period about 70 ns, i.e. about 14.3 MHz) riding wholly above the 0 V marker, roughly "
                        "0.45 V peak-to-peak. The scope read-out in the photo shows '0.2V', 'SAMPLE' and '50ns'.",
         "plain": "This is the crystal oscillator of the on-screen-display chip (pin 16, OSCOUT). If the menus have "
                  "vanished from the TV, put an oscilloscope probe here: a steady sine-like wave at the crystal "
                  "frequency (14.318 MHz on NTSC models, 17.734 MHz on PAL models) means the oscillator is running. "
                  "A flat line means crystal XL1, its two small capacitors C37/C38, or the chip's +5 V supply is at fault.",
         "note": "Amplitude and cycle count are my reading of the photo (kind derived, medium confidence). The marker "
                 "⑧ sits on a line dropping from pin 16 in the schematic.",
         "src": src([7375, 4770, 660, 490])}
    ]
    return out
