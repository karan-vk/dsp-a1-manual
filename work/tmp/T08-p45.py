# pdfPage 45 (printed E-48/J-46): P.C.B. FUNCTION, drawing 1 of 2 (parts of the component side drawn through the foil pattern)
PL63 = 'electrical parts list, P.C.B. FUNCTION (pdfPage 63)'
PL64 = 'electrical parts list, P.C.B. FUNCTION (pdfPage 64)'
PL65 = 'electrical parts list, P.C.B. FUNCTION (pdfPage 65)'
BAR1 = 'The lettering on these drawings draws the digit 1 as a plain bar (so "CEL1" looks like "CELI", "+5D1" like "+5DI", "-15" like "-I5").'

OP70 = 'dual op-amp NJM2068MD (8-pin; pins 1, 4, 5, 8 printed)'
VOL = 'electronic volume IC LC7535 (22-pin DIP; pin 22 printed at its lower corner)'
QUAD = 'quad op-amp µPC4574G2 (14-pin; outline marked 文字向①, pins 14/8 and 7 printed)'

fn_a = c.view(
    'function-a', 'FUNCTION', [975, 962, 3235, 1505], 'foil',
    'First of two drawings of the FUNCTION board (the second is on the next spread, pdfPage 46). Copper pattern seen from the foil '
    '(solder) side, with the parts mounted on the opposite (component) side drawn through the board: all connectors with their '
    'signal names, the system microprocessor, the electronic-volume and analogue-switch ICs, the 5 V regulator, the electrolytic and '
    'film capacitors, leaded resistors/diodes/transistors and the motor-driven VOLUME control, whose shaft sticks out of the right-hand '
    'edge (included in this box). Evidence: IC pin numbers run clockwise (IC1: 80/1 at upper left, 20/21 at upper right, 40/41 lower '
    'right, 60/61 lower left), which is how a part looks from underneath. The sheet title says "Foil side".',
    'all (the parts list has separate FUNCTION board assemblies per market, e.g. "FUNCTION (ABG)")', labelBbox=[2320, 540, 522, 82],
    viewNoteSrc={'kind': 'derived', 'basis': 'pin-number direction of IC1, IC3, IC5; comparison with the drawing on pdfPage 46', 'confidence': 'medium'},
    connections=[
        c.C('FROM : VIDEO (9)', 'from', 'VIDEO (9)', 'CB13', 1185, 1040, labelAt=[1500, 667], pins=['TH1', 'TH4'],
            pinsNote='2-pin connector; names printed above it. ' + BAR1,
            carries='two lines named TH1 and TH4, most likely temperature-sensor (thermistor) signals for the protection circuit',
            carriesSrc={'kind': 'derived', 'basis': 'signal names only', 'confidence': 'low'}),
        c.C('FROM : VIDEO (1)', 'from', 'VIDEO (1)', 'CB2', 1290, 1030, labelAt=[1650, 742], pins=['CEL1', 'SDT', 'SCK', 'CE5', 'E/I', 'VSY'],
            pinsNote='6-pin connector; names printed above it, left to right. The first name is printed "CELI" (bar-shaped 1).',
            carries='serial control bus to the video board (data SDT, clock SCK, chip-enable lines) and a sync signal back (VSY)',
            carriesSrc={'kind': 'derived', 'basis': 'signal names only', 'confidence': 'low'}),
        c.C('FROM : DSP (1)', 'from', 'DSP (1)', 'CB6', 1470, 1045, labelAt=[1835, 815],
            pins=['CLK', 'STM', 'MTS', '/MRQ', '/SBR', '/SRQ', '+15', '−15', '+5D1', '+5D1', '+5D2', '−5V'],
            pinsNote='12-pin connector; names printed above it in two staggered rows, merged here left to right (upper row: CLK, MTS, /SBR, +15, +5D1, +5D2; lower row: STM, /MRQ, /SRQ, −15, +5D1, −5V). '
                     'This is the other end of CB8 on DSP (1) (pdfPage 44), where the same names appear in reverse order.',
            carries='supplies for the digital board (+5 V digital ×2 rails, −5 V, ±15 V) and the serial link between the system microprocessor here and the DSP-board microprocessor '
                    '(clock CLK, data each way STM/MTS, request lines /MRQ, /SRQ, /SBR)',
            carriesSrc={'kind': 'derived', 'basis': 'signal names (STM/MTS read as "sub to main / main to sub")', 'confidence': 'low'}),
        c.C('FROM : VIDEO (6)', 'from', 'VIDEO (6)', 'CB9', 1690, 1040, labelAt=[2020, 893], pins=['MG', '+MB', 'PRY'],
            pinsNote='3-pin connector; names printed above it.',
            carries='a supply (+MB) with its ground (MG) and the power-relay control line (PRY)',
            carriesSrc={'kind': 'derived', 'basis': 'signal names only', 'confidence': 'low'}),
        c.C('FROM : MAIN (1)', 'from', 'MAIN (1)', 'CB1', 1115, 1375, labelAt=[905, 945],
            pins=['+5M', 'PRD', 'P/N', 'SRY', '/FMT', 'PRI', 'MLV', 'E', 'E', 'E', 'E', 'RR', 'RL', 'FR', 'FL', 'SWR', 'SWM', 'SWL', 'C', 'R', 'L'],
            pinsNote='21-pin connector on the left edge; names printed in two staggered columns, merged here top to bottom (outer column: +5M, P/N, /FMT, MLV, E, E, RL, FL, SWM, C, L; '
                     'inner column: PRD, SRY, PRI, E, E, RR, FR, SWR, SWL, R). The inner column overlaps the copper and is harder to read. The label is printed sideways.',
            carries='the line-level audio for every power-amplifier channel (L, R, C, RL, RR, FL, FR and the sub-woofer outputs SWL/SWR/SWM) with grounds (E), plus control and protection lines '
                    '(speaker relay SRY, protection detect PRD/PRI, mute /FMT, +5 V standby supply +5M)',
            carriesSrc={'kind': 'derived', 'basis': 'signal names; block diagram (pdfPage 41)', 'confidence': 'low'}),
        c.C('FROM : DSP (5)', 'from', 'DSP (5)', 'CB5', 1092, 1950, labelAt=[893, 2340],
            pins=['E', 'L', 'E', 'E', 'R', 'E', 'XE', 'XSL', 'XSR', 'XL', 'XR', 'XC', 'XSW', 'XE', '+15', '−15', 'SDT', 'SCK', 'CET'],
            pinsNote='19-pin connector on the left edge; two staggered columns merged top to bottom (outer: L, E, E, XSL, XL, XC, XE, −15, SCK; inner: E, E, R, XE, XSR, XR, XSW, +15, SDT, CET). '
                     'It is the other end of CB404 on DSP (5) (pdfPage 43), which prints the last name as CET2. The label is printed sideways.',
            carries='the selected stereo source (L, R), the six external-decoder channels (XL, XR, XC, XSW, XSL, XSR), ±15 V and the serial control bus for the input-selector ICs',
            carriesSrc={'kind': 'derived', 'basis': 'signal names; DSP (5) drawing', 'confidence': 'medium'}),
        c.C('FROM : DSP (1)', 'from', 'DSP (1)', 'CB7', 1755, 2315, labelAt=[2125, 2518],
            pins=['DAL', 'DAR', 'C', 'LFE', 'E', 'E', 'FL', 'FR', 'RL', 'RR', 'ADR', 'ADL'],
            pinsNote='12-pin connector on the bottom edge; names printed below it in two staggered rows, merged left to right. Other end of CB10 on DSP (1) (pdfPage 44).',
            carries='analogue audio to and from the digital board: ADL/ADR go to its A/D converter; DAL/DAR, C, LFE, FL/FR, RL/RR come back from its D/A converters',
            carriesSrc={'kind': 'derived', 'basis': 'signal names; block diagram (pdfPage 40)', 'confidence': 'medium'}),
        c.C('FROM : DSP (3)', 'from', 'DSP (3)', 'CB4', 3380, 1140, labelAt=[3010, 895],
            pins=['SCK', 'CEL1', 'SDT', 'CEL2', 'PSW', '/FLR', 'PRV1', 'REM', '+5M', 'KEY', '+FL', 'G', 'FAN'],
            pinsNote='13-pin connector; names printed in two columns (left: SCK, SDT, PSW, PRV1, +5M, +FL; right: CEL1, CEL2, /FLR, REM, KEY, G, FAN), merged top to bottom. '
                     'Other end of CB901 on DSP (3) (pdfPage 42). The lowest names overlap the copper pattern.',
            carries='display data/clock and chip-enables for the FL drivers, FL reset, the key and power-switch lines, the remote-sensor signal, +5 V and ground, fan drive',
            carriesSrc={'kind': 'derived', 'basis': 'signal names; DSP (3) schematic (pdfPage 58)', 'confidence': 'medium'}),
        c.C('FROM : TONE CON (4)', 'from', 'TONE CON (4)', 'CB3', 3605, 1040, labelAt=[3200, 832],
            pins=['IPB', '+10', 'PRV2', 'IPA', 'VUP', 'G', 'VUO', 'VDN', '+5V', 'VDO', 'VIND'],
            pinsNote='Connector at the top edge. Eleven lines with eleven names are printed above it in two staggered rows, merged here left to right '
                     '(lower row: IPB, PRV2, VUP, VUO, +5V, VIND; upper row: +10, IPA, G, VDN, VDO). The designator inside the outline reads "CB3". '
                     'The schematic (pdfPage 57) and the parts list (pdfPage 63) give CB3 only 10 pins, in the order +10, IPB, IPA, PRV2, G, VUP, VDN, VUO, VDO, +5V, joined by cable #3 to CB301 on TONE CON (4) '
                     '(pdfPage 47), which also prints 10 names. The eleventh printed name, VIND, is a signal of microprocessor IC1 (pin 26 on the schematic); why it is listed at this connector is not explained.',
            uncertain=True, note='11 names printed at a connector that the schematic and parts list give as 10-pin; the extra name is VIND. True pin order should be taken from the schematic, not from this merged list.',
            cable='#3', cableSrc={'kind': 'derived', 'basis': 'schematic FUNCTION (pdfPage 57)', 'confidence': 'medium'},
            carries='the INPUT SELECTOR knob pulses (IPA, IPB), the volume-motor up/down commands (VUP, VDN) and the motor-driver outputs coming back (VUO, VDO), with +10 V, +5 V, ground and a protection line (PRV2)',
            carriesSrc={'kind': 'derived', 'basis': 'signal names; TONE CON (4) drawing (pdfPage 47) and schematic (pdfPage 59)', 'confidence': 'low'}),
        c.C('FROM : TONE CON (1)', 'from', 'TONE CON (1)', 'CB8', 3655, 1160, labelAt=[3410, 752],
            pins=['REC', '/HMT', 'HMT', 'G', 'AMT', 'E', 'TOC', 'TOR', 'TOL', 'E', 'TIC', 'TIR', 'TIL', 'E', '−5V', '+5D2', '+5D1', '−15', '+15'],
            pinsNote='19-pin connector (designator "CB8" printed just above its row of pads). The 19 names are printed sideways to the right of it in two columns, merged here in order '
                     '(first column: REC, HMT, AMT, TOC, TOL, TIC, TIL, −5V, +5D1, +15; second column: /HMT, G, E, TOR, E, TIR, E, +5D2, −15). The small lettering overlaps the copper here; '
                     'the two mute names and one name hidden by a ⊗ mark were settled with the schematic (pdfPage 57), which lists the same 19 signals for CB8. '
                     'The other end is CB801 on TONE CON (1) (pdfPage 47), where the two mute names are both printed "/HMT". The heavy call-out line from "FROM : TONE CON (1)" runs down from the label and bends into the comb of this connector.',
            cable='#8', cableSrc={'kind': 'derived', 'basis': 'schematic FUNCTION (pdfPage 57)', 'confidence': 'medium'},
            carries='the tone-control send and return for left, centre and right (TIL/TIC/TIR to the tone board, TOL/TOC/TOR back), mute lines for the audio and headphone outputs, the REC OUT control line, and the ±15 V, −5 V and +5 V supplies',
            carriesSrc={'kind': 'derived', 'basis': 'signal names; TONE CONTROL schematic (pdfPage 59)', 'confidence': 'low'}),
    ],
    landmarks=[
        c.L('CB13', '2-pin connector to VIDEO (9) (schematic: cable #61, signals TH1 and TH4)', 1185, 1040, PL63 + ': CN.BS.PIN 2P; schematic FUNCTION (pdfPage 57)'),
        c.L('CB2', '6-pin connector to VIDEO (1)', 1290, 1030, PL63 + ': CN.BS.PIN 6P'),
        c.L('CB6', '12-pin connector to DSP (1) (supplies and control)', 1470, 1045, PL63 + ': CN.BS.PIN 12P'),
        c.L('CB9', '3-pin connector to VIDEO (6)', 1690, 1040, PL63 + ': CN.BS.PIN 3P'),
        c.L('CB1', '21-pin connector to MAIN (1)', 1115, 1375, PL63 + ': CN.BS.PIN 21P'),
        c.L('CB5', '19-pin connector to DSP (5)', 1092, 1950, PL63 + ': CN.BS.PIN 19P'),
        c.L('CB7', '12-pin connector to DSP (1) (audio)', 1755, 2315, PL63 + ': CN.BS.PIN 12P'),
        c.L('CB10', '8-pin connector at the top edge beside the microprocessor. No call-out is printed for it on this page: nothing is plugged into it in normal use', 2700, 1040,
            PL63 + ': CN.BS.PIN 8P; schematic FUNCTION (pdfPage 57) marks CB10 "NON-CONECTED" with pins G, TXD, RXD, /RES, +5M, FVPP, MD1, G',
            note='The pin names (serial TXD/RXD, reset, FVPP programming voltage, mode pin MD1) are those of the on-board programming port of the flash-memory microprocessor IC1 (HD64F3337). '
                 'It is a factory/service connector for writing the firmware, not part of the signal path.', noteSrc={'kind': 'derived', 'basis': 'pin names on the schematic (pdfPage 57) and the IC type', 'confidence': 'medium'}),
        c.L('CB4', '13-pin connector to DSP (3) (front-panel display, keys, remote sensor)', 3380, 1140, PL63 + ': CN.BS.PIN 13P'),
        c.L('CB3', '10-pin connector to TONE CON (4) (INPUT SELECTOR encoder and volume-motor driver); the drawing prints 11 signal names above it', 3605, 1040,
            PL63 + ': CN.BS.PIN 10P; schematic FUNCTION (pdfPage 57)', conf='medium', uncertain=True,
            note='Designator read as "CB3" inside the outline (small and partly filled-in).'),
        c.L('CB8', '19-pin connector to TONE CON (1)', 3655, 1160, PL63 + ': CN.BS.PIN 19P'),
        c.L('CB12', '11-pin connector. It is not a board-to-board connector: a short flat cable (drawn as a comb of 11 lines merging into one heavy line that runs down the drawing) '
            'links it to the matching 11-pin connector near the lower right of this same board', 3770, 1262,
            PL63 + ': CN.BS.PIN 11P; schematic FUNCTION (pdfPage 57) shows CB11 and CB12 joined by the 11-conductor flat cable #100', conf='medium',
            linkTo=[3775, 2085], linkPath=[[3770, 1335], [3770, 1420], [3765, 2000]]),
        c.L('CB11', '11-pin connector near the lower right, the other end of the on-board flat cable from CB12 (it carries signals across the board over the top of the volume control area)', 3775, 2085,
            PL63 + ': CN.BS.PIN 11P; schematic FUNCTION (pdfPage 57)', conf='medium', uncertain=True,
            note='The designator printed beside this connector is too small to read with certainty; CB11 follows from the schematic (CB11 and CB12 are the two ends of cable #100) and from CB12 being legible at the other end.'),
        c.L('IC1', 'system microprocessor HD64F3337YF16, 80-pin flat package (pins 1, 20, 21, 40, 41, 60, 61, 80 printed)', 2738, 1335,
            'IC data (pdfPage 25): IC1 : HD64F3337YF16 (P.C.B. FUNCTION); ' + PL64 + ': IC CPU', pinsPrinted=['1', '20', '21', '40', '41', '60', '61', '80']),
        c.L('XL1', 'ceramic resonator 8 MHz: clock of IC1 (waveform Point ⑥ on pdfPage 46)', 2690, 1140, PL65 + ': RSNR.CE 8MHz'),
        c.L('IC2', '+5 V regulator AN78N05 (its input is CH1 of waveform Point ⑦ on pdfPage 46)', 1828, 1285, PL64 + ': IC AN78N05'),
        c.L('IC3', 'analogue switch IC LC78211, 30-pin (pins 1, 15, 16, 30 printed)', 1475, 2210, PL64 + ': IC LC78211', pinsPrinted=['1', '15', '16', '30']),
        c.L('IC4', 'analogue switch IC LC78213, 30-pin (pins 15, 16, 30 printed)', 2985, 1590, PL64 + ': IC LC78213', pinsPrinted=['15', '16', '30']),
        c.L('IC5', 'analogue switch IC LC78213, 30-pin (pins 1, 15, 16, 30 printed)', 2008, 1458, PL64 + ': IC LC78213', pinsPrinted=['1', '15', '16', '30']),
        c.L('IC6', VOL, 2705, 1690, PL64 + ': IC LC7535'),
        c.L('IC7', VOL, 2512, 1690, PL65 + ': IC LC7535'),
        c.L('IC8', VOL, 2313, 1690, PL65 + ': IC LC7535'),
        c.L('IC9', VOL, 2118, 1690, PL65 + ': IC LC7535'),
        c.L('IC14', OP70, 3647, 1850, PL65 + ': IC NJM2068MD'),
        c.L('IC15', OP70, 3810, 1842, PL65 + ': IC NJM2068MD'),
        c.L('IC16', OP70, 3434, 1855, PL65 + ': IC NJM2068MD'),
        c.L('IC17', OP70, 3547, 1850, PL65 + ': IC NJM2068MD'),
        c.L('IC28', QUAD, 2675, 2100, PL65 + ': IC uPC4574G2'),
        c.L('IC29', QUAD, 2495, 2100, PL65 + ': IC uPC4574G2'),
        c.L('IC30', QUAD, 2310, 2100, PL65 + ': IC uPC4574G2'),
        c.L('IC31', QUAD, 2130, 2100, PL65 + ': IC uPC4574G2'),
        c.L('VR101', 'motor-driven master VOLUME control (multi-gang potentiometer RK16Y18MCL): the motor (circled M) is at the inner end, the resistor sections are drawn as zig-zag symbols, '
            'and the shaft leaves the board on the right', 4045, 1490, PL65 + ': VR.MTR RK16Y18MCL', bbox=[3250, 1390, 960, 290], motorAt=[3225, 1600]),
        c.L('C21', 'large round capacitor outline with a stepped symbol inside (drawn differently from the ordinary electrolytics)', 2125, 1305, 'drawing', conf='low'),
    ],
    jackLabels=[c.J('VOLUME', 4245, 1480, forRef='VR101', kind='front-panel control legend (printed sideways)')],
    notes=[
        c.N('Small circled-X marks (⊗) appear all over this drawing. The page does not explain them.', 1105, 1125, uncertain=True, kind='derived', confidence='low'),
        c.N('文字向①', 2305, 2090, plain='Japanese marking on IC outlines: "lettering direction" with a circled 1, showing which way the type on the IC reads and where pin 1 is.', kind='derived', confidence='medium'),
    ],
)

PAGE = {
    'pdfPage': 45, 'manualPage': MANUAL[45], 'manualPagePrinted': PRINTED[45],
    'title': 'PRINTED CIRCUIT BOARD (Foil side)／シート図（パターン側）', 'size': [4963, 3509],
    'titleBbox': [425, 295, 1810, 75],
    'views': [fn_a],
    'waveforms': [],
    'notes': [
        c.N('DSP-A1', bbox=[415, 178, 165, 45], plain='Model name printed in the page header.'),
        c.N('E-48/J-46', bbox=[335, 3268, 200, 45], plain='Printed page number (English edition 48 / Japanese edition 46), on the left-hand half; the right half of the spread is manual page 49.'),
    ],
    'src': c.src(),
}
