# pdfPage 43 (printed E-44/J-42): P.C.B. DSP (5) x2, DSP (2) x2, waveform Points 1-5
PL74 = 'electrical parts list, P.C.B. DSP (pdfPage 74)'
PL70 = 'electrical parts list, P.C.B. DSP (pdfPage 70)'
PL75 = 'electrical parts list, P.C.B. DSP (pdfPage 75)'
SCH54 = 'schematic diagram, DSP (5) section (pdfPage 54)'
MARKET = 'table "CIRCUIT CHANGES BY MARKET" on the schematic (pdfPage 54): rows s401–s407'
REAR = 'rear panel drawing (pdfPage 3)'

J = lambda label, x, y, jy=None, **kw: c.J(label, x, y, **({'jackAt': [1678, jy]} if jy else {}), **kw)

dsp5_a = c.view(
    'dsp5-a', 'DSP (5)', [498, 692, 1228, 1648], 'foil',
    'Left of two drawings of the audio input/selector board. Copper pattern seen from the foil (solder) side, with the parts '
    'that sit on the component side drawn through the board: connectors, the two SIP op-amp ICs, the three 28-pin switching/'
    'volume ICs, the four RCA jack blocks (shown end-on as white rectangles on the right edge, each with its rear-panel legend), '
    'electrolytic and film capacitors and leaded resistors. Evidence: IC403–IC405 pin numbers (1, 14, 15, 28) run clockwise, '
    'i.e. the ICs are seen from underneath. Because this is the solder side, the jack order top-to-bottom matches the rear '
    'panel but everything else is mirrored left-to-right compared with looking down on the parts.',
    'all (parts that differ by market are marked in the drawing)', labelBbox=[825, 431, 472, 84], zone='A2–C4',
    viewNoteSrc={'kind': 'derived', 'basis': 'pin-number direction of IC403–IC405; comparison with the second drawing; ' + REAR, 'confidence': 'medium'},
    connections=[
        c.C('FROM : FUNCTION', 'from', 'FUNCTION', 'CB404', 800, 815, labelAt=[1240, 585],
            pins=['CET2', 'SCK', 'SDT', '−15', '+15', 'XE', 'XSW', 'XC', 'XR', 'XL', 'XSR', 'XSL', 'XE', 'E', 'R', 'E', 'E', 'L', 'E'],
            pinsNote='19 names printed above the connector in two staggered rows, merged here left to right. Upper row: CET2, SDT, +15, XSW, XR, XSR, XE, R, E, E. '
                     'Lower row: SCK, −15, XE, XC, XL, XSL, E, E, L. The "−15" is printed as "−I5" style lettering. The schematic numbers this cable #5.',
            carries='±15 V supply, the serial control bus for the switching ICs (CET2, SCK, SDT), the six external-decoder channels '
                    '(XL, XR, XC, XSW, XSL, XSR with their ground XE) and the selected stereo signal L/R with grounds E',
            carriesSrc={'kind': 'derived', 'basis': SCH54 + ' and the printed pin names', 'confidence': 'medium'}),
        c.C('FROM : TONE CON (6)', 'from', 'TONE CON (6)', 'CB402', 1025, 800, labelAt=[1400, 645],
            pins=['AXR', 'AXE', 'AXL'], pinsNote='3-pin connector; names printed above it.',
            carries='the front-panel VIDEO AUX audio input, right and left with ground (AXR, AXE, AXL)',
            carriesSrc={'kind': 'derived', 'basis': SCH54 + '; TONE CON (6) carries the VIDEO AUX jacks (pdfPage 47)', 'confidence': 'medium'}),
        c.C('FROM : TONE CON (5)', 'from', 'TONE CON (5)', 'CB403', 1195, 1320, labelAt=[1375, 2400],
            pins=['E', 'TVR', 'V1RR', 'LDR', 'V1R', 'V2R', 'V3R', 'V2RR', 'V3RR', 'E'],
            pinsNote='10-pin connector, right-channel lines, names read top to bottom. The call-out line runs up the board from the arrow at the bottom and fans out to both CB403 and CB401.',
            carries='right-channel audio of the video sources (TV/DBS, LD, VCR 1, VCR 2, DVD/VCR 3) and the VCR record-out returns (V1RR, V2RR, V3RR), with grounds',
            carriesSrc={'kind': 'derived', 'basis': 'signal names and ' + SCH54, 'confidence': 'medium'}),
        c.C('FROM : TONE CON (5)', 'from', 'TONE CON (5)', 'CB401', 1195, 1697, labelAt=[1375, 2400],
            pins=['E', 'V1RL', 'TVL', 'LDL', 'V1L', 'V2L', 'V3L', 'V2RL', 'V3RL', 'E'],
            pinsNote='10-pin connector, left-channel lines, names read top to bottom.',
            carries='left-channel audio of the video sources and the VCR record-out returns, with grounds',
            carriesSrc={'kind': 'derived', 'basis': 'signal names and ' + SCH54, 'confidence': 'medium'}),
    ],
    landmarks=[
        c.L('CB404', '19-pin connector to the FUNCTION board', 800, 815, PL70 + ': CN.BS.PIN 19P'),
        c.L('CB402', '3-pin connector to TONE CON (6)', 1025, 800, PL70 + ': CN.BS.PIN 3P'),
        c.L('IC401', 'phono (MM) equaliser amplifier, dual op-amp NJM2068LD in a single-in-line package (pins 8…1 printed at its ends)', 1180, 830, PL74 + ': IC NJM2068LD; ' + SCH54 + ': PHONO MM EQ AMP'),
        c.L('IC402', 'dual op-amp NJM2068LD (single-in-line); the outline is marked 文字面 = "lettering side"', 780, 1938, PL74 + ': IC NJM2068LD', conf='medium'),
        c.L('IC403', 'electronic input-selector IC TC9273N-004, 28-pin DIP (pins 1, 14, 15, 28 printed)', 866, 1225, PL74 + ': IC TC9273N-004', pinsPrinted=['1', '14', '15', '28']),
        c.L('IC404', 'electronic input-selector IC TC9162AN, 28-pin DIP (pins 1, 14, 15, 28 printed)', 865, 1440, PL74 + ': IC TC9162AN', pinsPrinted=['1', '14', '15', '28']),
        c.L('IC405', 'electronic input-selector IC TC9273N-004, 28-pin DIP (pins 1, 14, 15, 28 printed)', 862, 1688, PL74 + ': IC TC9273N-004', pinsPrinted=['1', '14', '15', '28']),
        c.L('CB403', '10-pin connector to TONE CON (5): right-channel video-source audio', 1195, 1320, PL70 + ': CN.BS.PIN 10P'),
        c.L('CB401', '10-pin connector to TONE CON (5): left-channel video-source audio', 1195, 1697, PL70 + ': CN.BS.PIN 10P'),
        c.L('PJ401', 'RCA jack block, 4 jacks: PHONO and CD inputs', 1560, 935, PL74 + ': JACK.PIN 4P; legends beside the board', bbox=[1632, 852, 90, 288]),
        c.L('PJ402', 'RCA jack block, 6 jacks: TUNER input, MD/TAPE1 PLAY and REC', 1547, 1347, PL74 + ': JACK.PIN 6P; legends beside the board', bbox=[1632, 1140, 90, 425]),
        c.L('PJ403', 'RCA jack block, 4 jacks: TAPE2 PLAY and REC', 1557, 1707, PL74 + ': JACK.PIN 4P; legends beside the board', bbox=[1632, 1565, 90, 285]),
        c.L('PJ404', 'RCA jack block, 6 jacks, EXTERNAL DECODER INPUT: MAIN, SUB WOOFER/CENTER, SURROUND', 1555, 2015, PL74 + ': JACK.PIN 6P; legends beside the board; ' + REAR, bbox=[1612, 1855, 90, 440]),
        c.L('D401', 'input-protection diode at the phono amplifier (A, B, G models only)', 1135, 790, MARKET, models='A, B, G'),
        c.L('D402', 'input-protection diode at the phono amplifier (A, B, G models only)', 1230, 790, MARKET, models='A, B, G'),
        c.L('L401', 'RF-filter coil 220 µH in the phono R input (A, B, G models only)', 1430, 822, MARKET, models='A, B, G'),
        c.L('L402', 'RF-filter coil 220 µH in the phono L input (A, B, G models only)', 1430, 925, MARKET, models='A, B, G'),
        c.L('C405', 'phono input capacitor 100 pF (J, U, C, R, T models only)', 1530, 808, MARKET, models='J, U, C, R, T'),
        c.L('C407', 'phono input capacitor 100 pF (J, U, C, R, T models only)', 1425, 1032, MARKET, models='J, U, C, R, T'),
        c.L('C406', 'phono input load capacitor (220 pF on J/U/C/R/T, 390 pF on A/B/G)', 1340, 808, MARKET, conf='medium'),
    ],
    jackLabels=[
        J('AUDIO SIGNAL', 1890, 768, kind='rear-panel group heading'),
        J('Ⓡ', 1803, 828, kind='channel marker (right)'), J('Ⓛ', 1979, 828, kind='channel marker (left)'),
        J('PHONO', 1806, 925, 925, forRef='PJ401'), J('CD', 1762, 1066, 1067, forRef='PJ401'),
        J('TUNER', 1806, 1206, 1208, forRef='PJ402'),
        J('PLAY', 1782, 1351, 1352, forRef='PJ402', group='MD/TAPE1'), J('MD/TAPE1', 1876, 1421, kind='group legend for the PLAY/REC pair above and below it'),
        J('REC', 1772, 1493, 1495, forRef='PJ402', group='MD/TAPE1'),
        J('PLAY', 1780, 1632, 1638, forRef='PJ403', group='TAPE2'), J('TAPE2', 1846, 1707, kind='group legend for the PLAY/REC pair above and below it'),
        J('REC', 1771, 1776, 1778, forRef='PJ403', group='TAPE2'),
        J('MAIN', 1778, 1920, 1920, forRef='PJ404', group='EXTERNAL DECODER INPUT'),
        J('SUB WOOFER', 1822, 2060, 2063, forRef='PJ404', group='EXTERNAL DECODER INPUT', note='printed under the Ⓡ column: the sub-woofer jack sits in the right-channel position of this pair'),
        J('CENTER', 2049, 2064, 2063, forRef='PJ404', group='EXTERNAL DECODER INPUT', note='printed under the Ⓛ column: the centre jack sits in the left-channel position of this pair'),
        J('SURROUND', 1843, 2205, 2205, forRef='PJ404', group='EXTERNAL DECODER INPUT'),
        J('Ⓡ', 1845, 2286, kind='channel marker (right)'), J('Ⓛ', 2052, 2286, kind='channel marker (left)'),
    ],
    notes=[
        c.N('A, B, G only', 1215, 730, plain='Fitted only in the Australian, British and European models: diodes D401 and D402, and (inside the dashed box) coils L401/L402 with resistors R401/R406. '
            'These form a radio-interference filter and protection at the phono input.',
            targets=[{'ref': 'D401', 'at': [1135, 790]}, {'ref': 'D402', 'at': [1230, 790]}, {'ref': 'L401/R401 (dashed box, also L402/R406)', 'at': [1400, 778]}],
            plainSrc={'kind': 'derived', 'basis': MARKET, 'confidence': 'high'}),
        c.N('J, U, C, R, T only', 1540, 757, plain='Fitted only in the Japanese, U.S.A., Canadian, General and China models: capacitor C405.',
            targets=[{'ref': 'C405', 'at': [1530, 808]}], plainSrc={'kind': 'derived', 'basis': MARKET, 'confidence': 'high'}),
        c.N('J, U, C, R, T only', 1300, 1140, plain='Fitted only in the Japanese, U.S.A., Canadian, General and China models: three arrows point to the two resistors standing beside coils L401 and L402 '
            '(R455, R456 = 47 Ω, which take the place of the coils) and to capacitor C407.',
            targets=[{'ref': 'R455', 'at': [1402, 850], 'uncertain': True}, {'ref': 'R456', 'at': [1390, 968], 'uncertain': True}, {'ref': 'C407', 'at': [1392, 1050]}],
            uncertain=True, note='The designators of the two resistors are not legible in the scan; R455/R456 is inferred from the market table.',
            plainSrc={'kind': 'derived', 'basis': MARKET, 'confidence': 'medium'}),
        c.N('文字面', 790, 1940, plain='Japanese marking on the IC402 outline: "lettering side", the face of the single-in-line IC that carries the type number.', kind='derived', confidence='medium'),
    ],
)

dsp5_b = c.view(
    'dsp5-b', 'DSP (5)', [2206, 688, 1140, 1652], 'foil',
    'Right-hand drawing of the same board: the identical copper pattern in the same orientation, with only the parts that are '
    'soldered on the foil side drawn in, chip resistors (R4xx in small boxes) and three 8-pin surface-mount op-amps '
    '(IC406, IC407, IC408). Their pin numbers 1/4/5/8 run counter-clockwise, i.e. these ICs are seen from above and so sit on '
    'this side. No connectors or jacks are labelled in this drawing.',
    'all (R402 and R405 marked A, B, G only)', labelBbox=[2527, 555, 468, 82], zone='D2–E4',
    viewNoteSrc={'kind': 'derived', 'basis': 'comparison of the two drawings; pin-number direction of IC406–IC408', 'confidence': 'high'},
    landmarks=[
        c.L('IC406', 'dual op-amp µPC4570G2 (8-pin surface-mount, on the foil side)', 2422, 2135, PL74 + ': IC uPC4570G2', pinsPrinted=['1', '4', '5', '8']),
        c.L('IC407', 'dual op-amp µPC4570G2 (8-pin surface-mount, on the foil side)', 2533, 2135, PL74 + ': IC uPC4570G2', pinsPrinted=['1', '4', '5', '8']),
        c.L('IC408', 'dual op-amp µPC4570G2 (8-pin surface-mount, on the foil side)', 2645, 2135, PL74 + ': IC uPC4570G2', pinsPrinted=['1', '4', '5', '8']),
    ],
    notes=[
        c.N('A, B, G only', 3290, 882, plain='Chip resistors R402 and R405 (47 Ω, in series with the phono-input coils) are fitted only in the Australian, British and European models.',
            targets=[{'ref': 'R402', 'at': [3062, 840]}, {'ref': 'R405', 'at': [3075, 960]}],
            plainSrc={'kind': 'derived', 'basis': MARKET, 'confidence': 'high'}),
    ],
)

dsp2_a = c.view(
    'dsp2-a', 'DSP (2)', [3826, 610, 692, 828], 'foil',
    'Upper of two drawings of the small DTS decoder board (it carries a "dts" logo in the copper, which appears mirrored here). '
    'Copper pattern seen from the foil side; the parts on the opposite side are drawn through the board: the 80-pin DSP IC, the '
    'program EPROM, the RAM, a 14-pin logic IC, the resonator, two electrolytic capacitors and the 20-pin connector. Evidence: '
    'the pin numbers of IC301 (1, 20, 21, 40, 41, 60, 61, 80) run clockwise, i.e. the IC is seen from underneath. The drawing '
    'shows lighter and darker copper areas, which suggests the patterns of both sides of a double-sided board are overlaid.',
    'all', labelBbox=[3916, 444, 472, 82], zone='G2',
    viewNoteSrc={'kind': 'derived', 'basis': 'pin-number direction of IC301–IC304; mirrored logo; comparison of the two drawings', 'confidence': 'medium'},
    connections=[
        c.C('FROM : DSP (1)', 'from', 'DSP (1)', 'CB301', 3940, 862, labelAt=[3713, 1210],
            pins=['DTS03', 'DTS02', 'DTS01', 'BCK', 'WCK', 'DTSI', 'GNDD', 'VCC', 'DTSBD', 'PINIT', 'MODC', 'MODB', 'MODA', '/DRST', '/HREQ', '/SS', 'SCLK', 'MISO', 'MOSI', 'DTS'],
            pinsNote='20 names printed to the left of the connector in two staggered columns, merged here top to bottom. Outer column: DTS03, DTS01, WCK, GNDD, DTSBD, MODC, MODA, /HREQ, SCLK, MOSI. '
                     'Inner column: DTS02, BCK, DTSI, VCC, PINIT, MODB, /DRST, /SS, MISO, DTS. The label "FROM : DSP (1)" is printed sideways.',
            carries='+5 V (VCC) and digital ground, the digital-audio input to the decoder (DTSI with bit clock BCK and word clock WCK), the decoded outputs (DTS01–DTS03), '
                    'reset and mode-select lines, and a serial host port to the main microprocessor (SCLK, MOSI, MISO, /SS, /HREQ)',
            carriesSrc={'kind': 'derived', 'basis': 'printed pin names; DSP56009 host-interface naming', 'confidence': 'medium'}),
    ],
    landmarks=[
        c.L('CB301', '20-pin connector to DSP (1); the board plugs onto the main DSP board', 3940, 862, PL70 + ': CN.BS.PIN 20P'),
        c.L('IC301', 'DTS decoder: 24-bit digital signal processor DSP56009 in an 80-pin flat package', 4270, 903, PL74 + ': IC DSPI56009FJ81 (printed so)', pinsPrinted=['1', '20', '21', '40', '41', '60', '61', '80']),
        c.L('IC302', 'program memory (EPROM) for the decoder, 32 pins; outline marked 文字面 "lettering side"', 4140, 1175, PL74 + ': IC EPROM CPU', pinsPrinted=['1', '16', '17', '32']),
        c.L('IC303', 'static RAM UM61256FS-15Q (32 K × 8), 28 pins', 4345, 1166, PL74 + ': IC UM61256FS-15Q SRAM', pinsPrinted=['1', '14', '15', '28']),
        c.L('IC304', 'hex inverter TC74HCU04AF (clock oscillator/buffer), 14 pins', 3982, 1094, PL74 + ': IC TC74HCU04AF-TP1', pinsPrinted=['1', '7', '8', '14']),
        c.L('XL301', 'ceramic resonator, 3-pin (the parts list prints "1MHz"; waveform Point ① shows a 1 µs period)', 4085, 985, PL75 + ': RESONATOR 1MHz DOC-49S1'),
        c.L('C317', 'electrolytic capacitor', 4080, 787, 'outline shape (circle with polarity bar)', conf='medium'),
        c.L('C309', 'electrolytic capacitor', 4080, 888, 'outline shape (circle with polarity bar)', conf='medium'),
        c.L('J302', 'jumper', 4025, 1032, 'designator prefix J', conf='medium'),
    ],
    notes=[
        c.N('dts', 3963, 1320, plain='"dts" logo in the copper pattern, drawn mirror-reversed. It identifies this as the DTS decoder board and reads the right way round from the other side of the board.',
            kind='derived', confidence='medium'),
    ],
)

dsp2_b = c.view(
    'dsp2-b', 'DSP (2)', [3822, 1713, 692, 826], 'foil',
    'Lower drawing of the same board: the same pattern with the chip resistors and capacitors that are soldered on the foil '
    'side drawn in (R301–R332, C301–C318 as far as they are legible), plus the test point for waveform Point ①.',
    'all', labelBbox=[3924, 1567, 474, 82], zone='G3–G4',
    viewNoteSrc={'kind': 'derived', 'basis': 'comparison of the two drawings', 'confidence': 'high'},
    testPoints=[{'label': '①', 'at': [4117, 2055], 'labelAt': [3776, 1873], 'describes': 'waveform Point ① (Pin27 of IC301)',
                 'where': 'upper end of chip resistor R304, next to chip capacitor C312 and the resonator XL301',
                 'whereSrc': {'kind': 'derived', 'basis': '6× zoom of the leader-line end', 'confidence': 'medium'}, 'src': c.src()}],
    notes=[
        c.N('dts', 3965, 2420, plain='The mirrored "dts" logo in the copper again.', kind='derived', confidence='medium'),
    ],
)

SET = {'V': '0.2V/div', 'range': 'DC', 'probe': '1:1'}
PROBE_NOTE = (
    'The apparent amplitude read from the scan and the circuit levels do not agree. '
    'The caption specifies a 1 : 1 probe. The cause of the discrepancy is unconfirmed.'
)


def wf(n, where, h, fig, cap, desc, period, freq, board, osc):
    return {
        'id': 'Point ' + n, 'where': where, 'caption': f'Point {n} ({where})',
        'settings': dict(SET, H=h), 'settingsText': f'V : 0.2V/div   H : {h}   DC range   1 : 1 probe',
        'screenReadout': '0.2V  SAMPLE  ' + ('0.5µs' if 'µ' in h else '50ns'),
        'figureBbox': fig, 'captionBbox': cap, 'zeroVoltLabelAt': [fig[0] - 45, 3022],
        'description': desc,
        'measured': {'periodApprox': period, 'frequencyApprox': freq, 'kind': 'derived',
                     'basis': 'edge/peak spacing measured on the figure against the 10-division screen width', 'confidence': 'medium'},
        'amplitudeNote': {'text': PROBE_NOTE, 'kind': 'derived', 'confidence': 'low'},
        'board': board, 'source': osc,
        'beginner': 'This is the "heartbeat" clock of ' + osc['what'] + '. If the oscilloscope shows a steady, regular wave like this at the stated pin, the clock is running; '
                    'a flat line means the oscillator (crystal/resonator or the IC) is not working and that part of the digital circuit cannot run.',
        'src': c.src(bbox=[fig[0] - 60, cap[1], fig[2] + 70, fig[1] + fig[3] - cap[1]]),
    }


WAVEFORMS = [
    wf('①', 'Pin27 of IC301', '0.5 µsec/div', [655, 2878, 655, 342], [650, 2722, 520, 150],
       'Clean rectangular wave, about 50 % duty. Low level sits on the 0 V line; high level is about 2.7 divisions above it. One cycle takes about 2 divisions.',
       '≈1.0 µs', '≈1 MHz', 'DSP (2)', {'ref': 'XL301', 'what': 'the DTS decoder (IC301, resonator XL301; parts list: 1MHz)'}),
    wf('②', 'Pin9 of IC1', '50 nsec/div', [1453, 2878, 650, 342], [1448, 2722, 480, 150],
       'Sine-like wave. Troughs touch the 0 V line, peaks are about 2.3 divisions above it. About ten cycles across the screen (one cycle ≈ 1 division).',
       '≈50 ns', '≈20 MHz', 'DSP (1)', {'ref': 'XL5', 'what': 'the main microprocessor (IC1, resonator XL5; parts list: 20MHz)'}),
    wf('③', 'Pin9 of IC5', '50 nsec/div', [2297, 2880, 650, 342], [2290, 2722, 480, 150],
       'Square wave with rounded corners, about 50 % duty. Low level on the 0 V line with slight ripple; high level about 2.5 divisions above it. One cycle takes about 2 divisions.',
       '≈100 ns', '≈10 MHz', 'DSP (1)', {'ref': 'XL2', 'what': 'the YSS249-F sound-field processor (IC5, crystal XL2; parts list: 10.0MHz)'}),
    wf('④', 'Pin56 of IC6', '50 nsec/div', [3095, 2880, 650, 342], [3088, 2722, 480, 150],
       'Sine-like wave. Troughs sit on the 0 V line, peaks about 2.3 divisions above it. One cycle takes slightly more than 1 division.',
       '≈54 ns', '≈18.4 MHz', 'DSP (1)', {'ref': 'XL4', 'what': 'the PM4007A decoder IC (IC6, crystal XL4; parts list: 18.432MHz)'}),
    wf('⑤', 'Pin13 of IC8', '50 nsec/div', [3922, 2880, 654, 334], [3915, 2722, 480, 150],
       'Rounded square wave. Low level on the 0 V line with small ripple; high level about 2.6 divisions above it. One cycle takes about 1.6 divisions.',
       '≈81 ns', '≈12.3 MHz', 'DSP (1)', {'ref': 'XL3', 'what': 'the YM3436DK digital-audio receiver (IC8, crystal XL3; parts list: 12.288MHz)'}),
]

PAGE = {
    'pdfPage': 43, 'manualPage': MANUAL[43], 'manualPagePrinted': PRINTED[43],
    'title': 'PRINTED CIRCUIT BOARD (Foil side)／シート図（パターン側）', 'size': [4963, 3509],
    'titleBbox': [415, 290, 1820, 85],
    'grid': {'cols': {'A': [317, 829], 'B': [829, 1416], 'C': [1416, 2001], 'D': [2001, 2585], 'E': [2585, 3171], 'F': [3171, 3760], 'G': [3760, 4347], 'H': [4347, 4934]},
             'rows': {'1': [158, 676], '2': [676, 1266], '3': [1266, 1855], '4': [1855, 2447], '5': [2447, 3037], '6': [3037, 3400]}},
    'views': [dsp5_a, dsp5_b, dsp2_a, dsp2_b],
    'waveforms': WAVEFORMS,
    'notes': [
        c.N('DSP-A1', bbox=[415, 185, 165, 45], plain='Model name printed in the page header.'),
        c.N('E-44/J-42', bbox=[340, 3272, 200, 45], plain='Printed page number (English edition 44 / Japanese edition 42), on the left-hand half; the right half of the spread is manual page 45.'),
        c.N('Waveform Points ②–⑤ printed on this page are measured on P.C.B. DSP (1), which is drawn on the next spread (pdfPage 44). Only Point ① is on a board shown here (DSP (2)).',
            bbox=[560, 2700, 4050, 540], kind='derived', basis='IC1, IC5, IC6 and IC8 are DSP (1) parts (parts list pdfPage 73); circled numbers on pdfPage 44', confidence='high'),
    ],
    'src': c.src(),
}
