# pdfPage 42  (printed E-43/J-41): P.C.B. DSP (3) x2, DSP (4) x2, DSP (6)
PL74 = 'electrical parts list, P.C.B. DSP (pdfPage 74)'
PL70 = 'electrical parts list, P.C.B. DSP (pdfPage 70)'
SCH58 = 'schematic diagram DSP (3)/(4)/(6) (pdfPage 58)'
REARVIEW = ('The board is drawn from its foil (solder) side, which faces the inside of the amplifier, so left and right are '
            'reversed compared with looking at the front panel.')

dsp3_a = c.view(
    'dsp3-a', 'DSP (3)', [1368, 730, 2730, 548], 'foil',
    'Upper of two drawings of the same board. Both show the identical copper pattern seen from the foil (solder) side. '
    'This one carries the outlines and designators of the parts fitted on the opposite (component) side, drawn as if seen '
    'through the board: the FL display tube V901 with its pin numbers 1–138, the two FL driver ICs, connectors, the two tact '
    'switches, the remote sensor and the leaded capacitors/diodes. Evidence: IC and FL pin numbers run clockwise (parts seen '
    'from underneath), and the lower drawing places chip transistors inside the IC902 outline, so the IC cannot be on the foil '
    'side. ' + REARVIEW,
    'all', labelBbox=[2383, 422, 465, 80], zone='B2–F2',
    viewNoteSrc={'kind': 'derived', 'basis': 'pin-number direction of IC901/IC902/V901, comparison of the two drawings, front panel drawing on pdfPage 2', 'confidence': 'medium'},
    connections=[
        c.C('FROM : FUNCTION', 'from', 'FUNCTION', 'CB901', 1480, 822, labelAt=[1900, 565],
            pins=['CEL1', 'SCK', 'CEL2', 'SDT', '/FLR', 'PSW', 'REM', 'PRV1', 'KEY', '+5M', 'G', '+FL', 'FAN'],
            pinsNote='13 signal names printed above the connector, read left to right (they are printed in two staggered rows). '
                     'The lettering on these drawings draws the digit 1 as a plain bar, so CEL1 and PRV1 look like "CELI" and "PRVI". '
                     'The schematic (pdfPage 58) lists the same order for CB901 but prints +5V where this drawing prints +FL; '
                     'it also calls the mating board FUNCTION (1), cable #4.',
            carries='serial data/clock and chip-enables for the two FL driver ICs, FL reset, power-switch and key lines, remote-sensor output, +5 V supplies and ground, fan drive',
            carriesSrc={'kind': 'derived', 'basis': SCH58 + ' and the printed pin names', 'confidence': 'medium'}),
        c.C('TO : MAIN (3)', 'to', 'MAIN (3)', 'W901', 3690, 815, labelAt=[3341, 487],
            pins=['FAN', 'DG', 'PRV1', 'VP', 'FL1', 'FL2'], plugLabel='#91', plugAt=[3513, 475],
            pinsNote='6-wire lead W901 ending in a plug drawn as a box marked #91. Names read left to right at the board edge (the digit 1 is drawn as a bar, so PRV1/FL1 look like "PRVI"/"FLI").',
            carries='FL display filament supply (FL1, FL2), negative FL anode/grid supply (VP), ground (DG), protection/power-relay line (PRV1) and fan drive (FAN)',
            carriesSrc={'kind': 'derived', 'basis': SCH58, 'confidence': 'medium'}),
        c.C('FROM : DSP (4)', 'from', 'DSP (4)', 'CB902', 3605, 800, labelAt=[3305, 628],
            pins=['G', 'KEY'], pinsNote='2-pin connector; receives lead W902 (plug #92) from DSP (4).',
            carries='the analogue KEY line of the seven front-door keys and its ground',
            carriesSrc={'kind': 'derived', 'basis': SCH58, 'confidence': 'high'}),
    ],
    landmarks=[
        c.L('CB901', '13-pin connector to the FUNCTION board', 1480, 822, PL70 + ': CN.BS.PIN 13P'),
        c.L('SW908', 'tact switch: TAPE 2 MON / EXT. DECODER key', 1427, 1085, PL74 + ': SW.TACT SKHVAA; ' + SCH58 + ': TAPE2 MON.'),
        c.L('IC902', 'FL display driver IC (LC75710NE); pin 1 mark at lower right, pins 16/17, 32/33, 48/49, 64 printed at the corners', 1973, 1045, PL74 + ': IC LC75710NE FLD', pinsPrinted=['1', '16', '17', '32', '33', '48', '49', '64']),
        c.L('IC901', 'FL display driver IC (LC75710NE); second driver, same outline and corner pin numbers', 3232, 1048, PL74 + ': IC LC75710NE FLD', pinsPrinted=['1', '16', '17', '32', '33', '48', '49', '64']),
        c.L('V901', 'fluorescent (FL) display tube; pins 1–69 along the lower edge (numbered right to left) and 70–138 along the upper edge (left to right)', 2718, 898, PL74 + ': FL.DSPLY 32-BT-04G; display data on pdfPage 24',
            bbox=[1690, 825, 1850, 440], pinsPrinted=['6', '12', '15', '55', '58', '64', '69', '70', '75', '81', '84', '124', '127', '133', '138']),
        c.L('CB902', '2-pin connector for the key board DSP (4)', 3605, 800, PL70 + ': CN.BS.PIN 2P'),
        c.L('W901', '6-wire lead to MAIN (3), soldered to the board', 3690, 815, SCH58),
        c.L('D901', 'zener diode (5.1 V)', 3622, 875, 'electrical parts list pdfPage 73: DIODE.ZENR MTZJ5.1B', conf='medium'),
        c.L('C909', 'electrolytic capacitor', 3700, 892, 'outline shape (circle with polarity bar)', conf='medium'),
        c.L('C910', 'electrolytic capacitor 10 µF/16 V (supply decoupling of the remote sensor)', 3628, 987, 'electrical parts list pdfPage 73: C.EL 10uF 16V; ' + SCH58),
        c.L('U901', 'infrared remote-control sensor module (SPS-424-1)', 3673, 1130, PL74 + ': L.DTCT SPS-424-1; ' + SCH58, bbox=[3605, 1045, 137, 172]),
        c.L('SW909', 'tact switch: POWER (STANDBY/ON) key', 4029, 1118, PL74 + ': SW.TACT SKHVAA; ' + SCH58 + ': POWER SW'),
        c.L('R935', 'leaded resistor in the FL filament feed (100 Ω on the schematic)', 3990, 862, SCH58, conf='medium'),
        c.L('D902', 'zener diode (6.8 V) on the −VP display supply', 3962, 985, 'electrical parts list pdfPage 73: DIODE.ZENR MTZJ6.8B; ' + SCH58, conf='medium'),
    ],
    jackLabels=[
        c.J('TAPE 2 MON/ EXT. DECODER', 1497, 1332, forRef='SW908', kind='front-panel key legend'),
        c.J('POWER (STANDBY/ON)', 3990, 1332, forRef='SW909', kind='front-panel key legend'),
    ],
    notes=[
        c.N('文字向①', 1975, 1100, plain='Japanese marking inside the IC902 and IC901 outlines: "lettering direction" plus a circled 1. It shows which way the type on the IC package reads and where pin 1 is.',
            kind='derived', confidence='medium'),
        c.N('Row of leaded parts between the remote sensor and the POWER switch, left to right: C911, C912, C903, R936, C915, D902, C914 (designators printed upside-down below them).', 3950, 1010,
            kind='derived', basis='reading of the drawing at 2× (rotated 180°), cross-checked with the parts list (C903/C911/C912/C914/C915 tubular 0.1 µF) and the schematic', confidence='medium'),
        c.N('Unlabelled round outline in a rectangular frame at the top edge between W901 and the POWER switch (four pads round a centre hole in the lower drawing); no designator is printed for it.', 3845, 839,
            kind='derived', confidence='low', uncertain=True),
        c.N('An oval outline between C909/C910 and U901 carries a designator that reads like "D953"; the scan is too coarse to be sure.', 3715, 985, uncertain=True, kind='derived', confidence='low'),
    ],
)

dsp3_b = c.view(
    'dsp3-b', 'DSP (3)', [1368, 1432, 2730, 545], 'foil',
    'Lower drawing of the same board: the same copper pattern in the same orientation, but with the surface-mount (chip) '
    'resistors, capacitors, diodes and transistors that are soldered directly on the foil side drawn in with their designators '
    '(for example R925–R934 beside the FL pins, Q901/Q908/Q909/Q910 underneath IC902, C905–C907 and R906 beside IC901). '
    'No connectors or large parts are labelled in this drawing. ' + REARVIEW,
    'all', zone='B3–F3',
    viewNoteSrc={'kind': 'derived', 'basis': 'comparison of the two drawings', 'confidence': 'high'},
    notes=[
        c.N('Chip transistors Q901, Q908, Q909 and Q910 sit directly under the outline of IC902 (designators printed sideways).', 1975, 1760,
            kind='derived', basis='5× zoom of the drawing; the parts list (pdfPage 74) lists Q901–Q916 as chip transistors 2SC2412K', confidence='medium'),
        c.N('Chip parts C905, C907, C906 and R906 beside the IC901 position.', 3080, 1725, kind='derived', confidence='medium'),
    ],
)

SW_BASIS = PL74 + ': SW.TACT SKHVAA; legend printed under the drawing; ' + SCH58
dsp4_a = c.view(
    'dsp4-a', 'DSP (4)', [915, 2428, 1578, 232], 'foil',
    'Upper of two drawings of the key board. Copper pattern seen from the foil side with the seven tact switches (which sit on '
    'the other side, facing the front panel) drawn through the board, and the key legends printed underneath. ' + REARVIEW +
    ' That is why the legends run INPUT MODE … SET MENU − from left to right, the reverse of the front panel, and why the two '
    'PROGRAM arrows point the opposite way to the arrows engraved on the panel.',
    'all', labelBbox=[1412, 2192, 470, 80], zone='A5–C5',
    viewNoteSrc={'kind': 'derived', 'basis': 'front panel drawing (pdfPage 2) compared with the legend order; ' + SCH58, 'confidence': 'medium'},
    connections=[
        c.C('TO : DSP (3)', 'to', 'DSP (3)', 'W902', 2431, 2485, labelAt=[1967, 2337], pins=['G', 'KEY'],
            plugLabel='#92', plugAt=[2137, 2333], pinsNote='2-wire lead W902 ending in a plug drawn as a box marked #92; it plugs into CB902 on DSP (3).',
            carries='one analogue KEY line (each key pulls it to ground through a different resistor) and ground',
            carriesSrc={'kind': 'derived', 'basis': SCH58 + ': resistor ladder R902–R909 across SW901–SW907', 'confidence': 'high'}),
    ],
    landmarks=[
        c.L('SW907', 'tact switch: INPUT MODE key', 992, 2580, SW_BASIS),
        c.L('SW906', 'tact switch: EFFECT key', 1200, 2580, SW_BASIS),
        c.L('SW905', 'tact switch, PROGRAM key drawn under "◄"; on the front panel this is the right-hand PROGRAM ▷ key (schematic: PROGRAM +)', 1343, 2556, SW_BASIS, conf='medium'),
        c.L('SW904', 'tact switch, PROGRAM key drawn under "►"; on the front panel this is the left-hand PROGRAM ◁ key (schematic: PROGRAM −)', 1676, 2557, SW_BASIS, conf='medium'),
        c.L('SW903', 'tact switch: NEXT key (the schematic labels it SET MENU)', 1883, 2584, SW_BASIS),
        c.L('SW902', 'tact switch: SET MENU + key (the schematic labels the pair INPUT TRIM +/−)', 2059, 2561, SW_BASIS),
        c.L('SW901', 'tact switch: SET MENU − key', 2391, 2562, SW_BASIS),
        c.L('W902', '2-wire lead (G, KEY) to DSP (3)', 2431, 2485, SCH58),
    ],
    jackLabels=[
        c.J('INPUT MODE', 993, 2749, forRef='SW907', kind='front-panel key legend'),
        c.J('EFFECT', 1206, 2736, forRef='SW906', kind='front-panel key legend'),
        c.J('◄', 1340, 2689, forRef='SW905', kind='front-panel key legend'),
        c.J('PROGRAM', 1519, 2736, forRef='SW905, SW904', kind='front-panel key legend'),
        c.J('►', 1681, 2689, forRef='SW904', kind='front-panel key legend'),
        c.J('NEXT', 1884, 2738, forRef='SW903', kind='front-panel key legend'),
        c.J('+', 2062, 2689, forRef='SW902', kind='front-panel key legend'),
        c.J('SET MENU', 2228, 2736, forRef='SW902, SW901', kind='front-panel key legend'),
        c.J('−', 2397, 2689, forRef='SW901', kind='front-panel key legend'),
    ],
)

dsp4_b = c.view(
    'dsp4-b', 'DSP (4)', [915, 2862, 1578, 240], 'foil',
    'Lower drawing of the key board: the same copper pattern with the chip resistors of the key ladder (R902–R909 on the '
    'schematic) drawn on the foil side. The seven labelled foil positions are R902–R905 and R907–R909.',
    'all', zone='A5–C5',
    viewNoteSrc={'kind': 'derived', 'basis': 'comparison of the two drawings; ' + SCH58, 'confidence': 'medium'},
    notes=[c.N('Seven chip-resistor outlines are visible at about x=1085, 1128, 1297, 1610, 1990, 2010 and 2340.', 1610, 2998, uncertain=True, kind='derived', confidence='low')],
)

dsp6 = c.view(
    'dsp6', 'DSP (6)', [3388, 2640, 515, 295], 'foil',
    'Single drawing of the small impedance-selector board (copper pattern from the foil side with the slide switch, the two '
    'wire-wrap terminal pairs and the two white leads drawn in). The long oval drawn across the board is the switch body/'
    'mounting outline. Fitted to the C (Canada) model only.',
    'C only', labelBbox=[3435, 2265, 472, 85], zone='F5',
    viewNoteSrc={'kind': 'derived', 'basis': 'drawing; ' + SCH58, 'confidence': 'medium'},
    connections=[
        c.C('TO : MAIN (3)', 'to', 'MAIN (3)', 'W701, W702', 3636, 2685, labelAt=[3905, 2437], pins=['WH (W701)', 'WH (W702)'],
            also=[[3636, 2882]], pinsNote='Two white (WH) leads: W701 leaves the top of the board, W702 the bottom; both are drawn joining the arrow to MAIN (3).',
            carries='the two AC feeds selected by the switch, on to the power-amplifier supply on MAIN (3)',
            carriesSrc={'kind': 'derived', 'basis': SCH58, 'confidence': 'medium'}),
        c.C('FROM : POWER TRANSFORMER', 'from', 'POWER TRANSFORMER', 'CB702, CB701', 3532, 2690, labelAt=[3540, 3068],
            pins=['BE', 'BE', 'RE', 'RE'], also=[[3770, 2690]],
            pinsNote='Four transformer leads wrapped on terminal posts: two marked BE on CB702 (left pair) and two marked RE on CB701 (right pair). '
                     'BE/RE/WH are wire colours (blue, red, white) in Yamaha\'s usual abbreviation.',
            carries='two pairs of power-transformer secondary taps (a higher-voltage and a lower-voltage winding tap for each half of the supply)',
            carriesSrc={'kind': 'derived', 'basis': SCH58 + ' (CB701/CB702 marked TRANS)', 'confidence': 'medium'}),
    ],
    landmarks=[
        c.L('SW701', 'slide switch: IMPEDANCE SELECTOR (MAIN 4Ω ↔ MAIN 8Ω)', 3648, 2791, PL74 + ': SW.SLIDE SL14-22AM5F (C)'),
        c.L('CB702', 'wire-wrap terminal, 2 posts: transformer leads marked BE', 3532, 2690, PL70 + ': TERM.WRAP 2P (C)'),
        c.L('CB701', 'wire-wrap terminal, 2 posts: transformer leads marked RE', 3770, 2690, PL70 + ': TERM.WRAP 2P (C)'),
        c.L('W701', 'white lead to MAIN (3)', 3636, 2685, SCH58),
        c.L('W702', 'white lead to MAIN (3)', 3636, 2882, SCH58),
    ],
    jackLabels=[
        c.J('IMPEDANCE SELECTOR', 4205, 2740, forRef='SW701', kind='rear-panel switch legend'),
        c.J('MAIN 4Ω ↔ MAIN 8Ω', 4205, 2877, forRef='SW701', kind='rear-panel switch legend (the two switch positions)'),
    ],
    notes=[
        c.N('● C model only', bbox=[3425, 2195, 395, 70], plain='This board exists only in the Canadian model. Other models have no impedance selector board here.'),
        c.N('Wire colour marks printed on the leads: BE, BE, W701 WH, RE, RE (top) and W702 WH (bottom).', 3640, 2580, kind='manual'),
    ],
)

PAGE = {
    'pdfPage': 42, 'manualPage': MANUAL[42], 'manualPagePrinted': PRINTED[42],
    'title': 'PRINTED CIRCUIT BOARD (Foil side)／シート図（パターン側）', 'size': [4963, 3509],
    'titleBbox': [618, 285, 1820, 85],
    'grid': {'cols': {'A': [535, 1053], 'B': [1053, 1638], 'C': [1638, 2223], 'D': [2223, 2806], 'E': [2806, 3396], 'F': [3396, 3981], 'G': [3981, 4574], 'H': [4574, 4963]},
             'rows': {'1': [155, 674], '2': [674, 1264], '3': [1264, 1854], '4': [1854, 2444], '5': [2444, 3037], '6': [3037, 3509]}},
    'views': [dsp3_a, dsp3_b, dsp4_a, dsp4_b, dsp6],
    'waveforms': [],
    'notes': [
        c.N('DSP-A1', bbox=[4595, 185, 165, 45], plain='Model name printed in the page header.'),
        c.N('E-43/J-41', bbox=[4660, 3270, 200, 45], plain='Printed page number: page 43 of the English edition numbering, page 41 of the Japanese. It is printed on the right-hand half only; the left half of this spread is manual page 42.'),
    ],
    'src': c.src(),
}
