# pdfPage 47 (printed E-52/J-50): P.C.B. TONE CON (1) … (7)
PL78 = 'electrical parts list, P.C.B. TONE CONTROL (pdfPage 78)'
SCH59 = 'schematic diagram TONE CON (pdfPage 59)'
FP = 'front panel drawing (pdfPage 2)'
BAR1 = 'The lettering draws the digit 1 as a plain bar (so "+15" looks like "+I5", "+5D1" like "+5DI").'
ALLM = 'all (the parts list has one P.C.B. TONE CONTROL assembly, with no market-specific parts marked)'
THRU = ('Copper pattern seen from the foil (solder) side, with the parts mounted on the other (component) side drawn through the board. '
        'This board is drawn only once; it has no foil-side chip parts drawing.')
MIRROR = ('Because the board is seen from behind (from its solder side), left and right are reversed compared with looking at the front panel.')
VS = lambda basis, conf='medium': {'kind': 'derived', 'basis': basis, 'confidence': conf}

N18 = ['G', 'REC', 'E', 'CO2', 'CO1', 'C−', 'E', 'RO2', 'RO1', 'R−', 'R+2', 'R+1', 'E', 'LO2', 'LO1', 'L−', 'L+1', 'L+2']

# ------------------------------------------------------------------ TONE CON (1)
tc1 = c.view(
    'tonecon1', 'TONE CON (1)', [432, 653, 2480, 880], 'foil',
    THRU + ' The largest of the seven tone-control boards: it carries the tone amplifiers, the buffer stage and the headphone amplifier with its muting transistors. '
    'The long lower-left part holds the signal circuits; the raised section at the upper right holds the headphone amplifier and its four large supply capacitors. '
    'The heavy outline around it with the two small rectangular parts at the ends (near 620,1140 and 2830,1140) is the metal bracket the board is fixed to.',
    ALLM, labelBbox=[1365, 457, 622, 80],
    viewNoteSrc=VS('drawing; ' + SCH59 + ' block names TONE AMP, BUFFER, PHONES AMP, MUTE; ' + PL78),
    connections=[
        c.C('TO : VIDEO (3)', 'to', 'VIDEO (3)', 'W805', 1060, 962, labelAt=[670, 714], pins=['+15', '−15', '−5D', '+5D2', '+5D1'],
            plugLabel='#85', plugAt=[878, 722],
            pinsNote='W805 is a 5-wire lead soldered to this board; its free end carries plug #85 (drawn as a small box) that goes to VIDEO (3). '
                     'The five names are printed sideways above the solder points, left to right. ' + BAR1,
            carries='the supply voltages for this board, coming from the power-supply board VIDEO (3): +15 V and −15 V for the op-amps, and −5 V, +5 V (two digital rails) that are passed on to the FUNCTION board',
            carriesSrc=VS('signal names; the same five supply names reappear on connector CB801 to FUNCTION', 'low')),
        c.C('FROM : TONE CON (2)', 'from', 'TONE CON (2)', 'CB802', 1760, 1090, labelAt=[1232, 648], pins=N18,
            pinsNote='18-pin connector; the names are printed sideways above it, left to right. The other end is CB803 on TONE CON (2) (lower left of this page), which prints the same 18 names. '
                     'Names read from the zoomed scan; "C−", "R−", "L−" are printed with a minus sign, "R+1/R+2", "L+1/L+2" with a plus sign.',
            carries='the audio lines to and from the BASS, TREBLE and BALANCE controls on TONE CON (2) for the left, right and centre channels (inputs "+", feedback "−" and outputs "O"), '
                    'grounds (E, G) and the REC line of the REC OUT selector',
            carriesSrc=VS('signal names; ' + SCH59, 'low')),
        c.C('FROM : FUNCTION', 'from', 'FUNCTION', 'CB801', 700, 1340, labelAt=[795, 1600],
            pins=['+15', '−15', '+5D1', '+5D2', '−5D', 'E', 'TIL', 'TIR', 'TIC', 'E', 'TOL', 'TOR', 'TOC', 'E', 'AMT', 'G', '/HMT', '/HMT', 'REC'],
            pinsNote='19-pin connector on the left edge; the names are printed in two staggered columns to its left, merged here top to bottom (outer column: +15, +5D1, −5D, TIL, TIC, TOL, TOC, AMT, /HMT, REC; '
                     'inner column: −15, +5D2, E, TIR, E, TOR, E, G, /HMT). Both mute names are printed "/HMT" here; the FUNCTION schematic (pdfPage 57) names the two lines HMT and /HMT. '
                     'The other end is CB8 on FUNCTION (pdfPage 45). ' + BAR1,
            carries='audio to the tone circuits (TIL, TIR, TIC = tone in left/right/centre) and back (TOL, TOR, TOC = tone out), the mute commands from the microprocessor (AMT, HMT), '
                    'the REC OUT line, and the ±15 V / ±5 V supplies passed on to the FUNCTION board',
            carriesSrc=VS('signal names; schematic FUNCTION (pdfPage 57) cable #8', 'low')),
        c.C('TO : TONE CON (7)', 'to', 'TONE CON (7)', 'W804', 2835, 1265, labelAt=[2615, 1598], pins=['/HPI', 'HR', 'HE', 'HL'],
            plugLabel='#84', plugAt=[2882, 1612],
            pinsNote='W804 is a 4-wire lead soldered at the right-hand end of the board; its plug #84 goes to CB805 on TONE CON (7) (the PHONES jack board, right of this page). '
                     'Names printed beside the solder points, top to bottom. "/HPI" has a bar over it on the drawing.',
            carries='the headphone output left (HL), right (HR) and its ground (HE), plus the line from the switch inside the PHONES jack (/HPI) that tells the amplifier a headphone plug is inserted',
            carriesSrc=VS('signal names; TONE CON (7) drawing', 'medium')),
    ],
    landmarks=[
        c.L('CB801', '19-pin connector to FUNCTION', 700, 1340, PL78 + ': CN.BS.PIN 19P'),
        c.L('CB802', '18-pin connector to TONE CON (2)', 1760, 1090, PL78 + ': CN.BS.PIN 18P'),
        c.L('W805', 'solder points of the 5-wire supply lead to VIDEO (3)', 1060, 962, 'drawing'),
        c.L('W804', 'solder points of the 4-wire headphone lead to TONE CON (7)', 2835, 1265, 'drawing'),
        c.L('IC803', 'dual op-amp NJM2068LD (single-in-line package): tone amplifier', 1160, 1262, PL78 + ': IC NJM2068LD; ' + SCH59 + ' (IC801, 803 : NJM2068LD, block "TONE AMP")', conf='medium'),
        c.L('IC801', 'dual op-amp NJM2068LD (single-in-line package): tone amplifier', 1640, 1415, PL78 + ': IC NJM2068LD; ' + SCH59 + ' (block "TONE AMP")', conf='medium'),
        c.L('IC802', 'dual op-amp µPC4570HA (single-in-line package): buffer stage', 2350, 1400, PL78 + ': IC uPC4570HA; ' + SCH59 + ' (block "BUFFER")', conf='medium'),
        c.L('IC804', 'dual power op-amp NJM4556AL: the headphone amplifier', 2460, 985, PL78 + ': IC NJM4556AL; ' + SCH59 + ' (block "PHONES AMP")', conf='medium'),
        c.L('Q801', 'transistor 2SD1915F: muting transistor', 2318, 1175, PL78 + ': TR 2SD1915F S,T; ' + SCH59 + ' (block "MUTE")', conf='medium'),
        c.L('Q802', 'transistor 2SD1915F: muting transistor', 2250, 838, PL78 + ': TR 2SD1915F S,T; ' + SCH59 + ' (block "MUTE")', conf='medium'),
        c.L('Q803', 'transistor 2SD1915F: muting transistor', 2310, 1113, PL78 + ': TR 2SD1915F S,T; ' + SCH59 + ' (block "MUTE")', conf='medium'),
        c.L('Q804', 'transistor 2SD1915F: muting transistor', 2290, 990, PL78 + ': TR 2SD1915F S,T; ' + SCH59 + ' (block "MUTE")', conf='medium'),
        c.L('D801', 'diode 1SR139-400', 2545, 1135, PL78 + ': DIODE 1SR139-400'),
        c.L('D802', 'diode 1SR139-400', 2435, 1135, PL78 + ': DIODE 1SR139-400'),
        c.L('C843', 'electrolytic capacitor 470 µF 16 V (one of the four large supply capacitors of the headphone amplifier)', 2640, 965, PL78 + ': C.EL 470uF 16V'),
        c.L('C844', 'electrolytic capacitor 470 µF 16 V', 2640, 827, PL78 + ': C.EL 470uF 16V'),
        c.L('C857', 'electrolytic capacitor 470 µF 16 V', 2755, 965, PL78 + ': C.EL 470uF 16V'),
        c.L('C858', 'electrolytic capacitor 470 µF 16 V', 2755, 827, PL78 + ': C.EL 470uF 16V'),
    ],
    notes=[
        c.N('Heavy outline around the board with a keyhole-shaped loop at the top right', 2790, 700,
            plain='The thick line running around TONE CON (1) is not the board edge: it is the outline of the metal bracket/sub-chassis the board is mounted on. The page does not label it.',
            kind='derived', confidence='low', uncertain=True),
    ],
)

# ------------------------------------------------------------------ TONE CON (6)
tc6 = c.view(
    'tonecon6', 'TONE CON (6)', [3085, 855, 670, 560], 'foil',
    THRU + ' The front-panel VIDEO AUX input board: three phono (RCA) jacks and one S-video socket, with three wire leads that take the signals to other boards. '
    'The jack barrels stick out below the board edge (included in this box). ' + MIRROR,
    ALLM, labelBbox=[3115, 315, 625, 80],
    viewNoteSrc=VS('drawing; ' + PL78 + '; ' + FP),
    connections=[
        c.C('TO : DSP (5)', 'to', 'DSP (5)', 'W803', 3310, 1030, labelAt=[3625, 522], pins=['AXR', 'AXE', 'AXL'],
            plugLabel='#83', plugAt=[3470, 525],
            pinsNote='W803 is a 3-wire lead soldered to this board; plug #83 goes to CB402 on DSP (5) (pdfPage 43), which prints the same three names. Names printed sideways above the solder points.',
            carries='the VIDEO AUX audio input: right (AXR), left (AXL) and their ground (AXE)',
            carriesSrc=VS('signal names; DSP (5) drawing (pdfPage 43)', 'medium')),
        c.C('TO : VIDEO (2)', 'to', 'VIDEO (2)', 'W802', 3510, 1030, labelAt=[3825, 648], pins=['VE', 'AVX'],
            plugLabel='#82', plugAt=[3655, 650],
            pinsNote='W802 is a 2-wire lead; plug #82 goes to VIDEO (2). Names printed sideways above the solder points.',
            carries='the VIDEO AUX composite-video input (AVX) and its ground (VE)',
            carriesSrc=VS('signal names; the lead leaves the board right above the VIDEO jack', 'low')),
        c.C('TO : VIDEO (1)', 'to', 'VIDEO (1)', 'W801', 3650, 1030, labelAt=[3962, 768], pins=['AXC', 'VE', 'AXY'],
            plugLabel='#81', plugAt=[3812, 770],
            pinsNote='W801 is a 3-wire lead; plug #81 goes to VIDEO (1). Names printed sideways above the solder points.',
            carries='the VIDEO AUX S-video input: brightness (AXY) and colour (AXC) signals with their ground (VE)',
            carriesSrc=VS('signal names (Y = luminance, C = chrominance); the lead leaves the board right above the S VIDEO socket', 'low')),
    ],
    landmarks=[
        c.L('PJ801', '3-way phono (RCA) jack block: audio R, audio L and composite video of the front VIDEO AUX input', 3345, 1250, PL78 + ': JACK.PIN 3P', bbox=[3137, 1185, 415, 130]),
        c.L('JK801', 'S-video socket (4-pin mini-DIN) of the front VIDEO AUX input', 3650, 1235, PL78 + ': CN.DIN 1P', bbox=[3605, 1165, 145, 190]),
        c.L('W803', 'solder points of the 3-wire audio lead to DSP (5)', 3310, 1030, 'drawing'),
        c.L('W802', 'solder points of the 2-wire video lead to VIDEO (2)', 3510, 1030, 'drawing'),
        c.L('W801', 'solder points of the 3-wire S-video lead to VIDEO (1)', 3650, 1030, 'drawing'),
    ],
    jackLabels=[
        c.J('R', 3205, 1440, jackAt=[3203, 1360], forRef='PJ801', group='VIDEO AUX: AUDIO', kind='front-panel jack legend'),
        c.J('L', 3345, 1440, jackAt=[3345, 1360], forRef='PJ801', group='VIDEO AUX: AUDIO', kind='front-panel jack legend'),
        c.J('AUDIO', 3275, 1492, forRef='PJ801', group='VIDEO AUX', kind='group legend for the R and L jacks'),
        c.J('VIDEO', 3490, 1495, jackAt=[3487, 1360], forRef='PJ801', group='VIDEO AUX', kind='front-panel jack legend'),
        c.J('S VIDEO', 3660, 1495, jackAt=[3648, 1340], forRef='JK801', group='VIDEO AUX', kind='front-panel jack legend'),
        c.J('VIDEO AUX', 3450, 1545, group='VIDEO AUX', kind='group legend (printed between two rules spanning all four jacks)'),
    ],
)

# ------------------------------------------------------------------ TONE CON (7)
tc7 = c.view(
    'tonecon7', 'TONE CON (7)', [3985, 1135, 345, 510], 'foil',
    THRU + ' A very small board that carries only the front-panel PHONES (headphone) jack and its connector. The jack barrel sticks out below the board (included in this box).',
    ALLM, labelBbox=[3870, 895, 620, 80],
    viewNoteSrc=VS('drawing; ' + PL78),
    connections=[
        c.C('FROM : TONE CON (1)', 'from', 'TONE CON (1)', 'CB805', 4110, 1222, labelAt=[4500, 1077], pins=['HL', 'HE', 'HR', '/HPI'],
            pinsNote='4-pin connector at the top of the board; names printed sideways above it, left to right. It receives plug #84 of lead W804 from TONE CON (1), which prints the same names. "/HPI" has a bar over it on the drawing.',
            carries='headphone audio left (HL) and right (HR) with ground (HE), and the plug-detect switch line of the jack (/HPI)',
            carriesSrc=VS('signal names; TONE CON (1) drawing', 'medium')),
    ],
    landmarks=[
        c.L('CB805', '4-pin connector from TONE CON (1)', 4110, 1222, PL78 + ': CN.BS.PIN 4P'),
        c.L('JK802', 'PHONES jack (6.3 mm stereo headphone jack with built-in switch contacts)', 4100, 1400, PL78 + ': JACK.PHONE HLJ5307', bbox=[4005, 1273, 190, 370]),
    ],
    jackLabels=[c.J('PHONES', 4100, 1690, jackAt=[4105, 1580], forRef='JK802', kind='front-panel jack legend')],
)

# ------------------------------------------------------------------ TONE CON (3)
tc3 = c.view(
    'tonecon3', 'TONE CON (3)', [825, 2188, 495, 285], 'foil',
    THRU + ' A small board that carries only the REC OUT rotary selector switch and five resistors. It sits in the cut-out at the top of TONE CON (2) and is joined to it by four wire links '
    '(J881–J884) drawn as long lines running down into TONE CON (2); no connector or call-out is printed for it.',
    ALLM, labelBbox=[775, 1960, 620, 80],
    viewNoteSrc=VS('drawing; ' + PL78),
    landmarks=[
        c.L('SW803', 'REC OUT rotary selector switch (chooses which source is sent to the recording outputs)', 1118, 2322, PL78 + ': SW.RT SRRM17; ' + FP + ' control "REC OUT"'),
        c.L('J881', 'wire link from TONE CON (3) down to TONE CON (2) (left pair, with J882)', 858, 2440, 'drawing', conf='medium'),
        c.L('J882', 'wire link from TONE CON (3) down to TONE CON (2)', 883, 2440, 'drawing', conf='medium'),
        c.L('J883', 'wire link from TONE CON (3) down to TONE CON (2) (right pair, with J884)', 1258, 2440, 'drawing', conf='medium'),
        c.L('J884', 'wire link from TONE CON (3) down to TONE CON (2)', 1288, 2440, 'drawing', conf='medium'),
    ],
    jackLabels=[c.J('REC OUT', 1110, 2140, jackAt=[1118, 2322], forRef='SW803', kind='front-panel control legend')],
)

# ------------------------------------------------------------------ TONE CON (2)
tc2 = c.view(
    'tonecon2', 'TONE CON (2)', [415, 2095, 2215, 690], 'foil',
    THRU + ' The long front-panel control board behind the hinged door: BALANCE, TREBLE and BASS potentiometers and the BASS EXTENSION push switch, with the resistors and capacitors of the tone network. '
    'The control shafts are drawn sticking up above the board edge (included in this box; the TREBLE shaft is the long one). The board has a deep cut-out at the upper left in which TONE CON (3) '
    '(REC OUT switch) sits, so this box overlaps the TONE CON (3) box. ' + MIRROR + ' On the front panel the order from the left is BASS EXTENSION, BASS, TREBLE, BALANCE, REC OUT.',
    ALLM, labelBbox=[1965, 1920, 620, 80],
    viewNoteSrc=VS('drawing; ' + PL78 + '; ' + FP),
    connections=[
        c.C('FROM : TONE CON (1)', 'from', 'TONE CON (1)', 'CB803', 1500, 2715, labelAt=[2250, 2853], pins=N18,
            pinsNote='18-pin connector on the bottom edge; names printed sideways below it, left to right. The other end is CB802 on TONE CON (1) (top of this page) with the same 18 names.',
            carries='the audio lines between the tone amplifiers on TONE CON (1) and the BASS / TREBLE / BALANCE controls here, for left, right and centre, with grounds and the REC line of the REC OUT switch',
            carriesSrc=VS('signal names; ' + SCH59, 'low')),
    ],
    landmarks=[
        c.L('CB803', '18-pin connector to TONE CON (1)', 1500, 2715, PL78 + ': CN.BS.PIN 18P'),
        c.L('VR803', 'BALANCE control (potentiometer, MN-curve 30 kΩ)', 1450, 2470, PL78 + ': VR MN30KΩ; ' + FP, shaftAt=[1450, 2260]),
        c.L('VR802', 'TREBLE control (three-gang potentiometer 20 kΩ: left, right and centre channels)', 1965, 2540, PL78 + ': VR 20KΩ; ' + SCH59 + ' (20K ×3)', shaftAt=[1962, 2180]),
        c.L('VR801', 'BASS control (three-gang potentiometer 16 kΩ: left, right and centre channels)', 2125, 2510, PL78 + ': VR 16KΩ; ' + SCH59 + ' (16K ×3)', shaftAt=[2125, 2275]),
        c.L('SW801', 'BASS EXTENSION push switch', 2420, 2590, PL78 + ': SW.PUSH SPUN12; ' + FP, shaftAt=[2423, 2330]),
    ],
    jackLabels=[
        c.J('BALANCE', 1455, 2240, forRef='VR803', kind='front-panel control legend'),
        c.J('TREBLE', 1975, 2025, forRef='VR802', kind='front-panel control legend'),
        c.J('BASS', 2125, 2240, forRef='VR801', kind='front-panel control legend'),
        c.J('BASS EXTENSION', 2425, 2225, forRef='SW801', kind='front-panel control legend (printed on two lines)'),
    ],
    notes=[
        c.N('➡ (black arrow pointing at a ringed pad inside a small box)', 553, 2447,
            plain='An arrow marks one pad at the left-hand end of the board. The page gives no explanation; the same mark appears on TONE CON (4). It is probably the point where the board is earthed to the chassis by its fixing screw.',
            kind='derived', confidence='low', uncertain=True),
    ],
)

# ------------------------------------------------------------------ TONE CON (4)
tc4 = c.view(
    'tonecon4', 'TONE CON (4)', [2850, 2165, 665, 830], 'foil',
    THRU + ' The board behind the INPUT SELECTOR knob: it carries the rotary encoder that the knob turns and the driver IC for the motor of the master VOLUME control. '
    'The encoder shaft is drawn sticking out below the board (included in this box).',
    ALLM, labelBbox=[2800, 1915, 620, 80],
    viewNoteSrc=VS('drawing; ' + PL78 + '; ' + SCH59),
    connections=[
        c.C('FROM : FUNCTION', 'from', 'FUNCTION', 'CB301', 2925, 2365, labelAt=[3030, 2095],
            pins=['+10', 'IPB', 'IPA', 'PRV2', 'G', 'VUP', 'VDN', 'VUD', 'VDD', '+5V'],
            pinsNote='10-pin connector on the left edge; names printed in two staggered columns to its left, merged here top to bottom (inner column: +10, IPA, G, VDN, VDD; outer column: IPB, PRV2, VUP, VUD, +5V). '
                     'The last letter of "VUD"/"VDD" is read as D here; the FUNCTION schematic (pdfPage 57) and the FUNCTION board drawing (pdfPage 45) print VUO and VDO for the same lines, so O is probably intended. '
                     'The other end is CB3 on FUNCTION (cable #3 on the schematic).',
            uncertain=True, note='VUD/VDD versus VUO/VDO: the small lettering does not let D and O be told apart with certainty.',
            carries='the two pulse outputs of the INPUT SELECTOR encoder (IPA, IPB) going to the microprocessor, the volume-motor commands coming from it (VUP = up, VDN = down) and the motor-drive outputs going back '
                    'to the motor on the FUNCTION board (VUO, VDO), with +10 V, +5 V, ground and the protection line PRV2',
            carriesSrc=VS('signal names; ' + SCH59 + ' (IC302 LB1641 "MOTOR" driver); schematic FUNCTION (pdfPage 57)', 'low')),
        c.C('FROM : VIDEO (3)', 'from', 'VIDEO (3)', 'CB302', 2925, 2490, labelAt=[3040, 2832], pins=['+5V', 'G', '+10', 'PRV2'],
            pinsNote='4-pin connector on the left edge below CB301; names printed to its left, top to bottom.',
            carries='supplies from the power-supply board VIDEO (3): +5 V, +10 V (for the volume motor driver) and ground, plus the protection line PRV2',
            carriesSrc=VS('signal names', 'low')),
    ],
    landmarks=[
        c.L('CB301', '10-pin connector to FUNCTION', 2925, 2365, PL78 + ': CN.BS.PIN 10P'),
        c.L('CB302', '4-pin connector to VIDEO (3)', 2925, 2490, PL78 + ': CN.BS.PIN 4P'),
        c.L('IC302', 'motor driver IC LB1641 (single-in-line, pins 1 and 10 printed, marked 文字面): drives the motor of the master VOLUME control up or down', 3170, 2492,
            PL78 + ': IC LB1641; ' + SCH59 + ' (IC302 : LB1641)', conf='medium', pinsPrinted=['1', '10']),
        c.L('D302', 'zener diode MTZJ5.1B (5.1 V)', 3090, 2455, PL78 + ': DIODE.ZENR MTZJ5.1B 5.1V'),
        c.L('SW301', 'INPUT SELECTOR rotary encoder (the knob turns endlessly and sends pulses; the microprocessor does the actual switching)', 3380, 2770,
            PL78 + ': SW.RT.ENC EC16B12202; ' + FP + ' control "INPUT SELECTOR"', shaftAt=[3380, 2900]),
    ],
    jackLabels=[c.J('INPUT SELECTOR', 3380, 3037, jackAt=[3380, 2900], forRef='SW301', kind='front-panel control legend (printed on two lines)')],
    notes=[
        c.N('➡ (black arrow pointing at a ringed pad inside a small box)', 2915, 2218,
            plain='An arrow marks one pad at the top left corner of the board. The page gives no explanation; the same mark appears on TONE CON (2). Probably the chassis-earth fixing point.',
            kind='derived', confidence='low', uncertain=True),
        c.N('文字面', 3215, 2535, plain='Japanese marking beside IC302: "lettering side", the face of the single-in-line IC that carries the type number.', kind='derived', confidence='medium'),
    ],
)

# ------------------------------------------------------------------ TONE CON (5)
tc5 = c.view(
    'tonecon5', 'TONE CON (5)', [3595, 2168, 750, 590], 'foil',
    THRU + ' An interconnection board with no active parts: four 10-pin connectors and seventeen wire jumpers (J501–J517). It regroups the audio lines of the video sources (TV/DBS, LD, VCR 1–3) '
    'between the audio jack board DSP (5) and the video board VIDEO (4). The layout and parts list identify CB501, CB502, CB504 and CB505.',
    ALLM, labelBbox=[3670, 1905, 620, 80],
    viewNoteSrc=VS('drawing; ' + PL78 + ' (CB501, CB502, CB504, CB505: CN.BS.PIN 10P; no semiconductors with 5xx numbers)'),
    connections=[
        c.C('FROM : DSP (5)', 'from', 'DSP (5)', 'CB501', 3785, 2222, labelAt=[4562, 2057],
            pins=['E', 'TVR', 'V1RR', 'LDR', 'V1R', 'V2R', 'V3R', 'V2RR', 'V3RR', 'E'],
            also=[[4155, 2228]], alsoRefs=['CB504'],
            alsoPins={'CB504': ['E', 'V1RL', 'TVL', 'LDL', 'V1L', 'V2L', 'V3L', 'V2RL', 'V3RL', 'E']},
            pinsNote='One call-out serves both top connectors: CB501 (left, right-channel lines, listed in "pins") and CB504 (right, left-channel lines, listed in "alsoPins"). '
                     'Names are printed sideways above each connector in two staggered rows and are merged here left to right; the true pin order should be checked on the schematic. '
                     'They mate with CB403 and CB401 on DSP (5) (pdfPage 43).',
            carries='line-level audio of the video sources, right channel on CB501 and left channel on CB504: TV/DBS (TVR/TVL), LD (LDR/LDL), VCR 1–3 playback (V1R…V3R, V1L…V3L) and VCR 1–3 record outputs (V1RR…V3RR, V1RL…V3RL), with grounds (E)',
            carriesSrc=VS('signal names; rear panel legends on DSP (5) drawing (pdfPage 43)', 'medium')),
        c.C('FROM : VIDEO (4)', 'from', 'VIDEO (4)', 'CB502', 3775, 2718, labelAt=[4585, 2867],
            pins=['E', 'TVR', 'TVL', 'LDR', 'V1R', 'V2R', 'V3R', 'V1RR', 'V1RL', 'E'],
            also=[[4190, 2718]], alsoRefs=['CB505'],
            alsoPins={'CB505': ['E', 'LDL', 'V1L', 'V2L', 'V3L', 'V2RR', 'V2RL', 'V3RR', 'V3RL', 'E']},
            pinsNote='One call-out serves both bottom connectors: CB502 (left, listed in "pins") and CB505 (right, listed in "alsoPins"). Names are printed sideways below each connector in two staggered rows, merged here left to right. '
                     'Unlike the top pair, the left and right channels are mixed on each connector.',
            carries='the same video-source audio lines (TV/DBS, LD, VCR 1–3 play and record, left and right) regrouped for the video board VIDEO (4), which carries the audio jacks that sit beside the video jacks',
            carriesSrc=VS('signal names', 'low')),
    ],
    landmarks=[
        c.L('CB501', '10-pin connector to DSP (5): right-channel lines', 3785, 2222, PL78 + ': CN.BS.PIN 10P'),
        c.L('CB504', '10-pin connector to DSP (5): left-channel lines', 4155, 2228, PL78 + ': CN.BS.PIN 10P'),
        c.L('CB502', '10-pin connector to VIDEO (4)', 3775, 2718, PL78 + ': CN.BS.PIN 10P'),
        c.L('CB505', '10-pin connector to VIDEO (4)', 4190, 2718, PL78 + ': CN.BS.PIN 10P'),
    ],
)

PAGE = {
    'pdfPage': 47, 'manualPage': MANUAL[47], 'manualPagePrinted': PRINTED[47],
    'title': 'PRINTED CIRCUIT BOARD (Foil side)／シート図（パターン側）', 'size': [4963, 3509],
    'titleBbox': [415, 300, 1815, 85],
    'views': [tc1, tc6, tc7, tc3, tc2, tc4, tc5],
    'waveforms': [],
    'notes': [
        c.N('DSP-A1', bbox=[413, 198, 165, 45], plain='Model name printed in the page header.'),
        c.N('E-52/J-50', bbox=[335, 3288, 200, 45], plain='Printed page number (English edition 52 / Japanese edition 50), on the left-hand half; the right half of the spread is manual page 53.'),
    ],
    'src': c.src(),
}
