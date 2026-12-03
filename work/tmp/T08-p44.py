# pdfPage 44 (printed E-47/J-45): P.C.B. DSP (1) drawn twice
PL73 = 'electrical parts list, P.C.B. DSP (pdfPage 73)'
PL74 = 'electrical parts list, P.C.B. DSP (pdfPage 74)'
PL69 = 'electrical parts list, P.C.B. DSP (pdfPages 69–70)'
ICD = 'IC data pages (pdfPages 27–38)'
MARKET = 'table "CIRCUIT CHANGES BY MARKET" on the DSP (1) schematic (pdfPage 56): rows s3 (R261–268: 100 Ω on J, U, R, T, C; not used on A, B, G) and s4 (J8–15: used on A, B, G only)'
REAR = 'rear panel drawing (pdfPage 3)'


def ic(ref, what, x, y, basis, pins=None, **kw):
    if pins: kw['pinsPrinted'] = pins
    return c.L(ref, what, x, y, basis, **kw)


OPAMP = 'dual op-amp µPC4570G2 (8-pin small-outline package)'
DAC = 'stereo D/A converter AK4324 (24-pin; pins 1, 12, 13, 24 printed)'

dsp1_a = c.view(
    'dsp1-a', 'DSP (1)', [948, 660, 1634, 2270], 'foil',
    'Left of two drawings of the main digital board. Copper pattern seen from the foil (solder) side, with everything mounted '
    'on the opposite (component) side drawn through the board: the microprocessor in its socket, the big decoder/processor ICs, '
    'memories, converters, crystals, op-amps, electrolytic capacitors, connectors and the digital input jacks (drawn end-on along '
    'the bottom edge with their rear-panel legends). Evidence: pin numbers run clockwise (IC1: 1 at lower left, 32 upper left, '
    '33 upper right, 64 lower right; IC5: 1 at upper right running down the right-hand side), which is how parts look from underneath.',
    'all (market-dependent parts are marked JUCRT / ABG in the drawing)', labelBbox=[1488, 490, 470, 82], zone='B2–D5',
    viewNoteSrc={'kind': 'derived', 'basis': 'pin-number direction of IC1, IC5, IC10–IC13; comparison with the second drawing', 'confidence': 'medium'},
    connections=[
        c.C('FROM : FUNCTION', 'from', 'FUNCTION', 'CB10', 1035, 900, labelAt=[1150, 605],
            pins=['DAL', 'DAR', 'C', 'LFE', 'E', 'E', 'FL', 'FR', 'RL', 'RR', 'ADR', 'ADL'],
            pinsNote='12 names printed left of the connector in two staggered columns, merged here top to bottom (inner column: DAL, C, E, FL, RL, ADR; outer column: DAR, LFE, E, FR, RR, ADL).',
            carries='analogue audio between this board and the FUNCTION board: the stereo signal going to the A/D converter (ADL, ADR) and the decoded/processed outputs of the D/A converters: '
                    'main (DAL, DAR), centre (C), low-frequency effects (LFE), front effect (FL, FR), rear (RL, RR), with grounds (E)',
            carriesSrc={'kind': 'derived', 'basis': 'printed pin names; block diagram (pdfPage 40)', 'confidence': 'medium'}),
        c.C('FROM VIDEO (3)', 'from', 'VIDEO (3)', 'CB9', 1040, 1065, labelAt=[735, 1400],
            pins=['+5D1', '+5D1'], pinsNote='2-pin connector. The label is printed sideways and without a colon. The digit 1 is drawn as a bar in this lettering ("+5DI").',
            carries='+5 V digital supply (+5D1) from the power-supply section on VIDEO (3)',
            carriesSrc={'kind': 'derived', 'basis': 'printed pin names; schematic (pdfPage 56) shows CB9 beside VIDEO (3)', 'confidence': 'medium'}),
        c.C('FROM : FUNCTION', 'from', 'FUNCTION', 'CB8', 1035, 1250, labelAt=[800, 1620],
            pins=['−5V', '+5D2', '+5D1', '(no name printed)', '−15', '+15', '/SRO', '/SRO', '/MRO', 'MTS', 'STM', 'CLK'],
            pinsKind='foil lettering, verbatim',
            pinsNote='Foil lettering exactly as printed (the label text is a printed legend, not a verified electrical net name). 12 lines are drawn to the connector, 11 carry a name (merged top to bottom from two staggered columns); the fourth line has no name. '
                     '"/SRO" is printed on two adjacent lines and the artwork cannot distinguish the second from a different name. The label is printed sideways.',
            uncertain=True, note='Two lines both read "/SRO"; one line unnamed. See netMap for the electrical nets from the schematic.',
            netMap=[
                {'foilOrder': 1, 'foilText': '−5V', 'net': '−5V', 'schematicPin': 1, 'role': 'supply'},
                {'foilOrder': 2, 'foilText': '+5D2', 'net': '+5D2 (called +5A on the DSP schematic)', 'schematicPin': 2, 'role': 'supply'},
                {'foilOrder': 3, 'foilText': '+5D1', 'net': '+5D1', 'schematicPin': 3, 'role': 'supply'},
                {'foilOrder': 4, 'foilText': '(no name printed)', 'net': '+5D1 (unlabelled contact joined to the +5D1 contact on schematic pdfPage 56)', 'schematicPin': 4, 'role': 'supply'},
                {'foilOrder': 5, 'foilText': '−15', 'net': '−15', 'schematicPin': 5, 'role': 'supply'},
                {'foilOrder': 6, 'foilText': '+15', 'net': '+15', 'schematicPin': 6, 'role': 'supply'},
                {'foilOrder': 7, 'foilText': '/SRO', 'net': '/SRQ', 'schematicPin': 7, 'role': 'sub-CPU request to the main CPU (IC1 /OS pin 32)'},
                {'foilOrder': 8, 'foilText': '/SRO', 'net': '/SBR', 'schematicPin': 8, 'role': 'sub-CPU reset from the main CPU (IC1 /RES pin 8)'},
                {'foilOrder': 9, 'foilText': '/MRO', 'net': '/MRQ', 'schematicPin': 9, 'role': 'main-CPU request to the sub CPU (IC1 /IS pin 31)'},
                {'foilOrder': 10, 'foilText': 'MTS', 'net': 'MTS', 'schematicPin': 10, 'role': 'main to sub serial data (IC1 RXD1 pin 29)'},
                {'foilOrder': 11, 'foilText': 'STM', 'net': 'STM', 'schematicPin': 11, 'role': 'sub to main serial data (IC1 TXD1 pin 28)'},
                {'foilOrder': 12, 'foilText': 'CLK', 'net': 'CLK', 'schematicPin': 12, 'role': 'serial clock (IC1 SCK1 pin 30)'},
            ],
            netMapSrc={'kind': 'derived', 'confidence': 'medium',
                       'basis': 'Position-by-position match of the foil legend order to the electrical nets named for CB8 on the DSP schematic (pdfPage 56, data/manual/schematic-p56.json connectors[CB8]) and the FUNCTION CPU link (pdfPage 57: strobes /MRQ, /SRQ, /SBR). The foil reads /SRO, /SRO, /MRO where the schematic names /SRQ, /SBR, /MRQ; the match is by order, and the foil lettering is likely a misprint or a hard-to-read printing of the schematic names. Not confirmed by tracing the foil.'},
            endNumberingNote='The printed CB8 contact numbers differ between drawings: the DSP schematic numbers its own cable end -5V = 1 ... CLK = 12, and FUNCTION CB6 on pdfPage 57 numbers its end the other way round. No universal pin permutation is claimed; match the two ends by signal name, not by contact number, until checked on hardware (see astra-B-018, schematic-p56.json).',
            carries='supplies (−5 V, +5 V digital, ±15 V analogue) and the control link to the main microprocessor on FUNCTION: the strobes/reset /SRQ, /SBR, /MRQ (foil legends read /SRO, /SRO, /MRO) and the serial lines MTS, STM, CLK',
            carriesSrc={'kind': 'derived', 'basis': 'foil legends matched by order to the schematic nets of CB8 (pdfPage 56)', 'confidence': 'medium'}),
        c.C('FROM : DSP (2)', 'from', 'DSP (2)', 'CB7', 1450, 1780, labelAt=[878, 2320],
            pins=['DTS03', 'DTS02', 'DTS01', 'BCK', 'WCK', 'DTSI', 'GND', 'VCC', 'DTSBD', 'PINIT', 'MODC', 'MODB', 'MODA', '/DRST', '/HREQ', '/SS', 'SCLK', 'MISO', 'MOSI', 'DTS'],
            pinsNote='20 names printed in two columns either side of the connector (they overlap the copper pattern and are partly hard to read; they match the list printed beside CB301 on DSP (2), pdfPage 43, '
                     'except that the ground pin reads GND here and GNDD there). The label is printed sideways.',
            carries='everything the plug-in DTS decoder board needs: +5 V and ground, digital audio in (DTSI, BCK, WCK), decoded audio out (DTS01–DTS03), mode/reset lines and a serial control port',
            carriesSrc={'kind': 'derived', 'basis': 'printed pin names', 'confidence': 'medium'}),
    ],
    landmarks=[
        c.L('CB10', '12-pin connector to FUNCTION (audio signals)', 1035, 900, PL69 + ': CN.BS.PIN 12P'),
        c.L('CB9', '2-pin connector from VIDEO (3) (+5 V digital)', 1040, 1065, PL69 + ': CN.BS.PIN 2P'),
        c.L('CB8', '12-pin connector to FUNCTION (supplies and control)', 1035, 1250, PL69 + ': CN.BS.PIN 12P'),
        c.L('CB7', '20-pin connector for the DTS decoder board DSP (2)', 1450, 1700, PL69 + ': CN.BS.PIN 20P'),
        c.L('CB11', '64-pin IC socket holding IC1', 1392, 1440, PL69 + ': SOCKET.IC'),
        c.L('G1', 'ground lug; the drawing marks "BEND" with an arrow (the tab is bent over after fitting)', 1060, 755, 'drawing', conf='medium'),
        c.L('G2', 'ground lug marked "BEND"', 2150, 745, 'drawing', conf='medium'),
        ic('IC1', 'microprocessor of the DSP board (HD6473257P10), 64-pin, in socket CB11', 1268, 1675, ICD + ': IC1 : HD6473257P10 (P.C.B. DSP); ' + PL73 + ': IC CPU', ['1', '32', '33', '64']),
        ic('IC2', 'YSS214 "CDSP": Yamaha Cinema-DSP sound-field processor, 128-pin flat package', 1741, 1745, ICD + ': IC2 : YSS214 CDSP', ['1', '32', '33', '64', '65', '96', '97', '128']),
        ic('IC3', 'static RAM M5M51008BFP-55 (1 Mbit), 32-pin: delay memory', 2055, 1660, PL73 + ': IC M5M51008BFP-55 SRAM', ['1', '16', '17', '32']),
        ic('IC4', 'static RAM M5M51008BFP-55 (1 Mbit), 32-pin: delay memory', 2055, 1840, PL73 + ': IC M5M51008BFP-55 SRAM', ['1', '16', '17', '32']),
        ic('IC37', 'static RAM M5M51008BFP-55 (1 Mbit), 32-pin: delay memory', 2055, 2050, PL74 + ': IC M5M51008BFP-55 SRAM', ['1', '16', '17', '32']),
        ic('IC5', 'YSS249 "AC3PLav": Dolby Digital (AC-3) / Pro Logic decoder, 100-pin flat package', 1715, 2090, ICD + ': IC5 : YSS249 AC3PLav', ['1', '30', '31', '50', '51', '80', '81', '100']),
        ic('IC6', 'PM4007A: AC-3 RF demodulator (for the LaserDisc AC-3 RF input)', 1287, 2330, ICD + ': IC6 : PM4007A AC-3 RF Demodulator', ['30', '31', '50', '51', '80', '81', '100']),
        ic('IC7', 'static RAM UM61256FS-15Q (256 kbit), 28-pin', 1285, 2090, PL73 + ': IC UM61256FS-15Q SRAM', ['1', '14', '15', '28']),
        ic('IC8', 'YM3436DK: DIR, digital audio interface receiver (decodes the coaxial/optical inputs), 44-pin', 2290, 2070, ICD + ': IC8 : YM3436DK DIR (Digital Format Interface Receiver)', ['1', '12', '22', '23', '33', '34', '44']),
        ic('IC9', 'A/D converter AK5391 (analogue inputs to digital), 28-pin', 2350, 1810, PL73 + ': IC AK5391-VS-E2', ['14', '15', '28']),
        ic('IC10', DAC, 1490, 1290, PL73 + ': IC AK4324-VF-E2', ['12', '13', '24']),
        ic('IC11', DAC, 1755, 1290, PL73 + ': IC AK4324-VF-E2', ['1', '12', '13', '24']),
        ic('IC12', DAC, 2017, 1290, PL73 + ': IC AK4324-VF-E2', ['1', '12', '13', '24']),
        ic('IC13', DAC, 2280, 1287, PL73 + ': IC AK4324-VF-E2', ['1', '12', '13', '24']),
        ic('IC14', 'analogue multiplexer TC4052BF, 16-pin', 2440, 950, PL73 + ': IC TC4052BF MPX', ['1', '8', '9', '16']),
        ic('IC15', 'dual op-amp µPC4570G2, 8-pin', 2436, 1133, PL73 + ': IC uPC4570G2', ['1', '4', '5', '8']),
        ic('IC16', 'quad op-amp µPC4574G2, 14-pin', 2395, 1512, PL73 + ': IC uPC4574G2', ['1', '7', '8', '14']),
        ic('IC17', 'MC14577CP dual video amplifier used as coaxial-input buffer, 8-pin DIP', 1110, 2625, PL73 + ': IC MC14577CP', ['1', '4', '5', '8'], conf='medium'),
        ic('IC18', 'dual op-amp µPC4570G2, 8-pin', 1315, 2555, PL73 + ': IC uPC4570G2', ['1', '4', '5', '8']),
        ic('IC19', 'dual op-amp NJM2904M, 8-pin', 1450, 2355, PL73 + ': IC NJM2904M OP AMP', ['1', '4', '5', '8']),
        ic('IC20', 'hex inverter TC74HCU04AF, 14-pin', 1670, 2535, PL73 + ': IC TC74HCU04AF-TP1', ['1', '7', '8', '14']),
        ic('IC21', 'hex inverter TC74HCU04AF, 14-pin', 2020, 2512, PL73 + ': IC TC74HCU04AF-TP1', ['1', '7', '8', '14']),
        ic('IC22', 'quad NAND gate TC74HC00AF, 14-pin', 1560, 2535, PL73 + ': IC TC74HC00AF NAND', ['1', '7', '8', '14']),
        ic('IC23', 'quad NAND gate TC74HC00AF, 14-pin', 1450, 2530, PL73 + ': IC TC74HC00AF NAND', ['1', '7', '8', '14']),
        ic('IC24', 'quad NAND gate TC74HC00AF, 14-pin', 2035, 2320, PL73 + ': IC TC74HC00AF NAND', ['1', '7', '8', '14']),
        ic('IC25', '8-input data selector TC74HC151AF, 16-pin (digital input selection)', 2225, 2320, PL73 + ': IC TC74HC151AF', ['1', '8', '9', '16']),
        ic('IC26', 'dual 4-input data selector TC74HC153AF, 16-pin (digital input selection)', 2222, 2510, PL73 + ': IC TC74HC153AF', ['1', '8', '9', '16']),
        ic('IC27', 'dual op-amp NJM2904M, 8-pin', 1934, 2320, PL73 + ': IC NJM2904M OP AMP', ['1', '4', '5', '8']),
        ic('IC28', 'hex inverter TC74HCU04AF, 14-pin', 2405, 2407, PL73 + ': IC TC74HCU04AF-TP1', ['1', '7', '8', '14']),
        ic('IC32', OPAMP + ': D/A output filter/buffer', 1467, 1027, PL73 + ': IC uPC4570G2', ['1', '4', '5', '8'], conf='medium'),
        ic('IC33', OPAMP + ': D/A output filter/buffer', 1727, 1040, PL74 + ': IC uPC4570G2', ['1', '4', '5', '8'], conf='medium'),
        ic('IC34', OPAMP + ': D/A output filter/buffer', 1990, 1040, PL74 + ': IC uPC4570G2', ['1', '4', '5', '8'], conf='medium'),
        ic('IC35', OPAMP + ': D/A output filter/buffer', 2250, 1045, PL74 + ': IC uPC4570G2', ['1', '4', '5', '8'], conf='medium'),
        c.L('XL5', 'ceramic resonator 20 MHz: clock of IC1 (waveform Point ②)', 1108, 1790, PL74 + ': RSNR.CE 20MHz; waveform Point ② on pdfPage 43'),
        c.L('XL2', 'crystal 10.0 MHz: clock of IC5 (waveform Point ③)', 1900, 2050, PL74 + ': RSNR.CRYS 10.0MHz; waveform Point ③ on pdfPage 43'),
        c.L('XL4', 'crystal 18.432 MHz: clock of IC6 (waveform Point ④)', 1455, 2243, PL74 + ': RSNR.CRYS 18.432MHz; waveform Point ④ on pdfPage 43'),
        c.L('XL3', 'crystal 12.288 MHz: clock of IC8 (waveform Point ⑤)', 2455, 2065, PL74 + ': RSNR.CRYS 12.288MHz; waveform Point ⑤ on pdfPage 43'),
        c.L('L7', 'LC filter block SBP-4930 (AC-3 RF input band-pass); outline marked 文字面 "lettering side"', 1125, 2500, PL74 + ': FLTR.LC SBP-4930', conf='medium'),
        c.L('L6', 'coil', 1185, 2630, 'coil symbol in the outline', conf='medium'),
        c.L('L1', 'coil 68 µH (supply filter for optical module CB1)', 1722, 2650, PL74 + ': COIL 68µH (L2–L5 listed)', conf='medium'),
        c.L('L2', 'coil 68 µH (supply filter for optical module CB2)', 1865, 2650, PL74 + ': COIL 68µH', conf='medium'),
        c.L('L3', 'coil 68 µH (supply filter for optical module CB4)', 2150, 2650, PL74 + ': COIL 68µH', conf='medium'),
        c.L('L4', 'coil 68 µH (supply filter for optical module CB5)', 2290, 2650, PL74 + ': COIL 68µH', conf='medium'),
        c.L('L5', 'coil 68 µH (supply filter for optical module CB6)', 2433, 2650, PL74 + ': COIL 68µH', conf='medium'),
        c.L('PJ1', 'RCA jack block, 2 jacks: AC-3 RF (LD) input and CD coaxial digital input', 1209, 2764, PL74 + ': JACK.PIN 2P; legends under the board', bbox=[1069, 2699, 276, 215]),
        c.L('PJ2', 'RCA jack block, 2 jacks: TV/DBS and DVD/VCR3 coaxial digital inputs', 1493, 2763, PL74 + ': JACK.PIN 2P; legends under the board', bbox=[1354, 2699, 274, 215]),
        c.L('CB1', 'optical receiver module TORX178A: CD optical input', 1703, 2765, PL69 + ': L.DTCT TORX178A; legend under the board'),
        c.L('CB2', 'optical receiver module TORX178A: MD/TAPE1 PLAY optical input', 1846, 2765, PL69 + ': L.DTCT TORX178A; legend under the board'),
        c.L('CB3', 'optical transmitter module TOTX178: MD/TAPE1 REC optical output', 1990, 2765, PL69 + ': L.EMIT TOTX178; legend under the board'),
        c.L('CB4', 'optical receiver module TORX178A: LD optical input', 2129, 2765, PL69 + ': L.DTCT TORX178A; legend under the board'),
        c.L('CB5', 'optical receiver module TORX178A: TV/DBS optical input', 2270, 2765, PL69 + ': L.DTCT TORX178A; legend under the board'),
        c.L('CB6', 'optical receiver module TORX178A: DVD/VCR3 optical input', 2411, 2765, PL69 + ': L.DTCT TORX178A; legend under the board'),
    ],
    jackLabels=[
        c.J('AC-3 RF', 1048, 3008, forRef='PJ1', kind='rear-panel legend, first line of the "AC-3 RF / LD" jack name',
            note='Printed sideways beside "LD": together they name the Dolby Digital (AC-3) RF input for a LaserDisc player. This jack is outside the COAXIAL bracket.'),
        c.J('LD', 1132, 2957, jackAt=[1137, 2875], forRef='PJ1', group='AC-3 RF'),
        c.J('CD', 1277, 2950, jackAt=[1283, 2875], forRef='PJ1', group='COAXIAL'),
        c.J('TV/DBS', 1420, 3005, jackAt=[1424, 2875], forRef='PJ2', group='COAXIAL'),
        c.J('DVD/ VCR3', 1561, 2990, jackAt=[1563, 2875], forRef='PJ2', group='COAXIAL'),
        c.J('COAXIAL', 1418, 3122, kind='group legend with bracket', bracket=[1235, 1603]),
        c.J('CD', 1700, 2900, jackAt=[1705, 2840], forRef='CB1', group='OPTICAL'),
        c.J('PLAY', 1848, 2925, jackAt=[1846, 2840], forRef='CB2', group='OPTICAL / MD/TAPE1'),
        c.J('MD/TAPE1', 1918, 2968, kind='group legend printed between PLAY and REC'),
        c.J('REC', 1987, 2915, jackAt=[1986, 2840], forRef='CB3', group='OPTICAL / MD/TAPE1'),
        c.J('LD', 2130, 2895, jackAt=[2129, 2840], forRef='CB4', group='OPTICAL'),
        c.J('TV/DBS', 2272, 2945, jackAt=[2270, 2840], forRef='CB5', group='OPTICAL'),
        c.J('DVD/ VCR3', 2415, 2925, jackAt=[2410, 2840], forRef='CB6', group='OPTICAL'),
        c.J('OPTICAL', 2055, 3118, kind='group legend with bracket', bracket=[1645, 2465]),
    ],
    testPoints=[{'label': '②', 'at': [1165, 1810], 'labelAt': [706, 1964], 'describes': 'waveform Point ② (Pin9 of IC1): figure on pdfPage 43',
                 'where': 'the ninth pin up from the lower-left corner of IC1 (pin 1 is at the lower left in this view), next to resonator XL5',
                 'whereSrc': {'kind': 'derived', 'basis': 'leader-line end; pin count from the printed corner numbers', 'confidence': 'medium'}, 'src': c.src()}],
    notes=[
        c.N('ABG J9 J8 / JUCRT R263 R261', 2300, 1905, plain='Two positions beside the A/D converter IC9 are fitted differently by market: A, B, G models have wire jumpers J9 and J8; '
            'J, U, C, R, T models have resistors R263 and R261 (100 Ω) instead. A third box beside them is crossed out (nothing fitted).',
            targets=[{'ref': 'J9 / R263', 'at': [2292, 1953]}, {'ref': 'J8 / R261', 'at': [2311, 1953]}],
            plainSrc={'kind': 'derived', 'basis': MARKET, 'confidence': 'high'}),
        c.N('文字向①', 1560, 1385, plain='Japanese marking printed on most IC outlines: "lettering direction" with a circled 1; it shows which way the type on the IC reads and where pin 1 is. '
            'L7 and a few others carry 文字面, "lettering side".', kind='derived', confidence='medium'),
        c.N('BEND', 1050, 765, plain='Printed at the two ground lugs G1 and G2 with an arrow: the lug tab is bent over.', kind='derived', confidence='medium'),
        c.N('Many small circled-X marks (⊗) are scattered over this drawing. The page does not explain them.', 1680, 1485, uncertain=True, kind='derived', confidence='low'),
    ],
)

dsp1_b = c.view(
    'dsp1-b', 'DSP (1)', [2950, 658, 1642, 2192], 'foil',
    'Right-hand drawing of the same board, same orientation, showing only what is soldered on the foil side: several hundred chip '
    'resistors and capacitors, chip transistors in the D/A output area, small diodes and four 14/16-pin surface-mount logic '
    'ICs (IC29, IC30, IC31, IC36). Their pin numbers run counter-clockwise (IC31: 1 upper left, 7 lower left, 8 lower right, 14 upper '
    'right), i.e. they are seen from above and therefore sit on this side. Test points ③, ④ and ⑤ are marked here. No connectors or '
    'jacks are labelled. Faint mirrored lettering near the top is print showing through from the other side of the sheet.',
    'all (market-dependent parts are marked JUCRT / ABG in the drawing)', labelBbox=[3532, 507, 468, 80], zone='E2–G5',
    viewNoteSrc={'kind': 'derived', 'basis': 'comparison of the two drawings; pin-number direction of IC31', 'confidence': 'high'},
    landmarks=[
        ic('IC31', 'quad NAND gate TC74HC00AF (surface-mount, foil side)', 3290, 1560, PL73 + ': IC TC74HC00AF NAND', ['1', '7', '8', '14']),
        ic('IC30', 'data selector TC74HC157AF per the parts list (surface-mount, foil side). The drawing prints corner pin numbers 1, 7, 8, 14, although a 74HC157 normally has 16 pins', 3690, 1630, PL73 + ': IC TC74HC157AF-TP1', ['1', '7', '8', '14'], discrepancy=True, note='Parts list type (16-pin device) and the 14-pin numbering printed on the drawing do not agree.'),
        ic('IC36', 'quad NAND gate TC74HC00AF (surface-mount, foil side)', 4090, 2060, PL74 + ': IC TC74HC00AF NAND', ['1', '7', '8', '14']),
        ic('IC29', 'quad NOR gate TC74HC02AF (surface-mount, foil side, under the position of IC8)', 4325, 2065, PL73 + ': IC TC74HC02AF-TP1 NOR', ['1', '7', '8', '14']),
    ],
    testPoints=[
        {'label': '③', 'at': [3882, 2076], 'labelAt': [4666, 2332], 'describes': 'waveform Point ③ (Pin9 of IC5): figure on pdfPage 43',
         'where': 'right-hand end of chip resistor R42 (beside C36, C37 and R43, at the 10 MHz crystal XL2)',
         'whereSrc': {'kind': 'derived', 'basis': 'leader-line end at 1.75× zoom', 'confidence': 'medium'}, 'src': c.src()},
        {'label': '④', 'at': [3432, 2275], 'labelAt': [2841, 2272], 'describes': 'waveform Point ④ (Pin56 of IC6): figure on pdfPage 43',
         'where': 'left-hand end of chip resistor R88 (below C75/C74/R89, at the 18.432 MHz crystal XL4)',
         'whereSrc': {'kind': 'derived', 'basis': 'leader-line end at 1.75× zoom', 'confidence': 'medium'}, 'src': c.src()},
        {'label': '⑤', 'at': [4443, 2029], 'labelAt': [4655, 1514], 'describes': 'waveform Point ⑤ (Pin13 of IC8): figure on pdfPage 43',
         'where': 'upper end of chip resistor R75 (beside R76, C66 and C67, at the 12.288 MHz crystal XL3)',
         'whereSrc': {'kind': 'derived', 'basis': 'leader-line end at 1.75× zoom', 'confidence': 'medium'}, 'src': c.src()},
    ],
    notes=[
        c.N('(ABG) J10, J11 / (JUCRT) R265, R267', 4322, 1810, plain='Two chip positions: jumpers J10 and J11 on A, B, G models; resistors R265 and R267 (100 Ω) on J, U, C, R, T models.',
            targets=[{'ref': 'J10 / R265', 'at': [4318, 1886]}, {'ref': 'J11 / R267', 'at': [4338, 1886]}],
            plainSrc={'kind': 'derived', 'basis': MARKET, 'confidence': 'high'}),
        c.N('(ABG) J15, J12, J14 / JUCRT R268, R262, R266', 4420, 1860, plain='Three chip positions: jumpers J15, J12 and J14 on A, B, G models; resistors R268, R262 and R266 (100 Ω) on J, U, C, R, T models.',
            targets=[{'ref': 'J15 / R268', 'at': [4399, 1923]}, {'ref': 'J12 / R262', 'at': [4420, 1923]}, {'ref': 'J14 / R266', 'at': [4440, 1923]}],
            uncertain=True, note='The jumper number of the middle position is smudged; J12 is read from the remaining shapes and from the schematic (J12 is in parallel with R262).',
            plainSrc={'kind': 'derived', 'basis': MARKET, 'confidence': 'medium'}),
        c.N('(JUCRT) R264 / (ABG) J13', 4330, 1953, plain='One chip position (lettering printed upside-down): resistor R264 (100 Ω) on J, U, C, R, T models; jumper J13 on A, B, G models.',
            targets=[{'ref': 'J13 / R264', 'at': [4316, 1978]}], plainSrc={'kind': 'derived', 'basis': MARKET, 'confidence': 'high'}),
        c.N('Why the jumpers: R261–R268 are 100 Ω resistors in series with the digital-audio clock lines (the schematic shows R261 in the WCK line and R262 in the BCK line, each with a jumper in parallel). '
            'A/B/G boards have plain links instead. The schematic table also lists J2–J3 (A, B, G only), C261–C263 (0.1 µF) and R269–R270 (2.2 Ω) (not on A, B, G); '
            'J3, J2, C263, R269/C261 and R270/C262 are drawn on this side near the left and top edges without a market note.', 3040, 1355,
            kind='derived', basis=MARKET + ' and rows s5–s7; schematic near IC9 (pdfPage 56)', confidence='medium'),
        
    ],
)

PAGE = {
    'pdfPage': 44, 'manualPage': MANUAL[44], 'manualPagePrinted': PRINTED[44],
    'title': 'PRINTED CIRCUIT BOARD (Foil side)／シート図（パターン側）', 'size': [4963, 3509],
    'titleBbox': [612, 295, 1820, 85],
    'grid': {'cols': {'A': [535, 1047], 'B': [1047, 1634], 'C': [1634, 2219], 'D': [2219, 2803], 'E': [2803, 3391], 'F': [3391, 3976], 'G': [3976, 4569], 'H': [4569, 4963]},
             'rows': {'1': [155, 678], '2': [678, 1268], '3': [1268, 1858], '4': [1858, 2450], '5': [2450, 3040], '6': [3040, 3400]}},
    'views': [dsp1_a, dsp1_b],
    'waveforms': [],
    'notes': [
        c.N('DSP-A1', bbox=[4595, 180, 165, 45], plain='Model name printed in the page header.'),
        c.N('E-47/J-45', bbox=[4660, 3268, 200, 45], plain='Printed page number (English edition 47 / Japanese edition 45), on the right-hand half; the left half of the spread is manual page 46.'),
        c.N('The oscilloscope pictures for test points ②, ③, ④ and ⑤ marked on this page are printed on the previous spread (pdfPage 43).', bbox=[650, 1930, 120, 70],
            kind='derived', basis='waveform captions on pdfPage 43', confidence='high'),
    ],
    'src': c.src(),
}
