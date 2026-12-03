# pdfPage 46 (printed E-51/J-49): P.C.B. FUNCTION, drawing 2 of 2 (chip parts on the foil side) + waveform Points 6 and 7
PL64 = 'electrical parts list, P.C.B. FUNCTION (pdfPage 64)'
PL65 = 'electrical parts list, P.C.B. FUNCTION (pdfPage 65)'
OP = 'dual op-amp µPC4570G2 (8-pin surface-mount, soldered on the foil side; pins 1, 4, 5, 8 printed)'

fn_b = c.view(
    'function-b', 'FUNCTION', [1183, 692, 3030, 1492], 'foil',
    'Second drawing of the FUNCTION board: the same copper pattern in the same orientation as on pdfPage 45 (it sits about 207 px '
    'further right and 275 px higher on this sheet), now showing only the parts soldered on the foil side, chip resistors and '
    'capacitors, small diodes, two market-option jumpers and thirteen surface-mount op-amps. Their pin numbers (1 and 4 along the '
    'top, 5 and 8 along the bottom, with pin 1 at the top right) run counter-clockwise, i.e. the ICs are seen from above and so sit '
    'on this side. Test points ⑥ and ⑦ are marked here; no connectors are labelled.',
    'all (J4: A, B, G only; J3: J, U, C, R, T only)', labelBbox=[2475, 556, 522, 84],
    viewNoteSrc={'kind': 'derived', 'basis': 'comparison with pdfPage 45 (board outline, notch and mounting holes match); pin-number direction of IC11–IC27', 'confidence': 'high'},
    landmarks=[
        c.L('IC11', OP, 1963, 1941, PL65 + ': IC uPC4570G2'),
        c.L('IC12', OP, 1900, 1941, PL65 + ': IC uPC4570G2'),
        c.L('IC13', OP, 2030, 1941, PL65 + ': IC uPC4570G2'),
        c.L('IC18', OP, 3643, 1875, PL65 + ': IC uPC4570G2'),
        c.L('IC19', OP, 3537, 1875, PL65 + ': IC uPC4570G2'),
        c.L('IC20', OP, 3477, 1577, PL65 + ': IC uPC4570G2'),
        c.L('IC21', OP, 1776, 1222, PL65 + ': IC uPC4570G2'),
        c.L('IC22', OP, 1473, 1222, PL65 + ': IC uPC4570G2'),
        c.L('IC23', OP, 3044, 1868, PL65 + ': IC uPC4570G2'),
        c.L('IC24', OP, 3047, 1609, PL65 + ': IC uPC4570G2'),
        c.L('IC25', OP, 2939, 2014, PL65 + ': IC uPC4570G2'),
        c.L('IC26', 'quad op-amp µPC4574G2 (14-pin surface-mount, on the foil side; pins 1, 7, 8, 14 printed, outline marked ①文字向)', 2579, 2018, PL65 + ': IC uPC4574G2', pinsPrinted=['1', '7', '8', '14']),
        c.L('IC27', OP, 2005, 1590, PL65 + ': IC uPC4570G2'),
        c.L('J4', 'chip jumper, fitted on A, B, G models only (market-setting link below the microprocessor)', 2812, 1180, 'note printed under the part', models='A, B, G'),
        c.L('J3', 'chip jumper, fitted on J, U, C, R, T models only (market-setting link below the microprocessor)', 2843, 1180, 'note printed under the part', models='J, U, C, R, T'),
    ],
    testPoints=[
        {'label': '⑥', 'at': [2832, 892], 'labelAt': [3398, 553], 'describes': 'waveform Point ⑥ (Pin2 of IC1)',
         'where': 'lower end of chip resistor R36, beside the position of resonator XL1 and the microprocessor IC1 (both on the other side of the board)',
         'whereSrc': {'kind': 'derived', 'basis': 'leader-line end at 2.4× zoom; XL1/IC1 positions transferred from pdfPage 45', 'confidence': 'medium'}, 'src': c.src()},
        {'label': '⑦', 'at': [2005, 1015], 'labelAt': [1860, 500], 'describes': 'waveform Point ⑦, CH1 : IN of IC2',
         'where': 'solder pad of the input pin of the 5 V regulator IC2 (right-hand of the two leader lines from the ⑦ label)',
         'whereSrc': {'kind': 'derived', 'basis': 'IC2 position transferred from pdfPage 45 falls on this pad group', 'confidence': 'medium'}, 'src': c.src()},
        {'label': '⑦', 'at': [1455, 985], 'labelAt': [1860, 500], 'describes': 'waveform Point ⑦, CH2 : Collector of Q3',
         'where': 'solder pad of transistor Q3 (left-hand of the two leader lines from the ⑦ label)',
         'whereSrc': {'kind': 'derived', 'basis': 'Q3 position transferred from pdfPage 45 falls on this pad group', 'confidence': 'medium'}, 'src': c.src()},
    ],
    notes=[
        c.N('A, B, G only', 2780, 1277, plain='Jumper J4 is fitted only on the Australian, British and European models.', targets=[{'ref': 'J4', 'at': [2812, 1180]}]),
        c.N('J, U, C, R, T only', 2975, 1277, plain='Jumper J3 is fitted only on the Japanese, U.S.A., Canadian, General and China models.', targets=[{'ref': 'J3', 'at': [2843, 1180]}]),
        c.N('J3/J4 sit directly under the microprocessor IC1, so they most likely tell the microprocessor which market version the set is. The manual does not say this.', 2828, 1150,
            kind='derived', basis='position under IC1; one of the two is fitted depending on market', confidence='low'),
    ],
)

PROBE_NOTE = (
    'The apparent amplitude read from the scan and the circuit levels do not agree. '
    'The caption specifies a 1 : 1 probe. The cause of the discrepancy is unconfirmed.'
)

WAVEFORMS = [
    {
        'id': 'Point ⑥', 'where': 'Pin2 of IC1', 'caption': 'Point ⑥ (Pin2 of IC1)',
        'settings': {'V': '0.2V/div', 'H': '50 nsec/div', 'range': 'DC', 'probe': '1:1'},
        'settingsText': 'V : 0.2V/div   H : 50 nsec/div   DC range   1 : 1 probe',
        'screenReadout': '0.2V  SAMPLE  50ns',
        'figureBbox': [1838, 2725, 641, 330], 'captionBbox': [1832, 2562, 520, 140], 'zeroVoltLabelAt': [1802, 2865],
        'description': 'Rounded square wave, roughly 50 % duty. The low level sits on the 0 V line with slight ripple; the high level is about 2.5 divisions above it. '
                       'One cycle takes about 2.5 divisions; four cycles are visible.',
        'measured': {'periodApprox': '≈125 ns', 'frequencyApprox': '≈8 MHz', 'kind': 'derived',
                     'basis': 'peak spacing measured on the figure against the 10-division screen width; agrees with resonator XL1 = 8MHz in the parts list (pdfPage 65)', 'confidence': 'medium'},
        'amplitudeNote': {'text': PROBE_NOTE, 'kind': 'derived', 'confidence': 'low'},
        'board': 'FUNCTION', 'source': {'ref': 'XL1', 'what': 'the system microprocessor IC1 (resonator XL1, 8 MHz)'},
        'beginner': 'This is the clock ("heartbeat") of the main control microprocessor. If you see this steady 8 MHz wave, the processor\'s oscillator is running. '
                    'A flat line means the processor cannot run at all: no display, no response to keys or the remote.',
        'src': c.src(bbox=[1790, 2562, 700, 500]),
    },
    {
        'id': 'Point ⑦', 'where': 'CH1 : IN of IC2 / CH2 : Collector of Q3', 'caption': 'Point ⑦',
        'channels': [{'ch': 'CH1', 'where': 'IN of IC2', 'V': '0.5V/div'}, {'ch': 'CH2', 'where': 'Collector of Q3', 'V': '2V/div'}],
        'settings': {'V': '0.5V/div (CH1), 2V/div (CH2)', 'H': '0.5 sec/div', 'range': 'DC', 'probe': '1:1'},
        'settingsText': 'CH1 : IN of IC2   CH2 : Collector of Q3   V : 0.5V/div (CH1)   V : 2V/div (CH2)   H : 0.5 sec/div   DC range   1 : 1 probe',
        'screenReadout': '0.5V  2V  SAMPLE  0.5s',
        'figureBbox': [3201, 2726, 650, 331], 'captionBbox': [3112, 2440, 945, 265],
        'channelLabels': [{'text': 'CH 1', 'at': [3155, 2803]}, {'text': '0V', 'at': [3165, 2867]}, {'text': 'CH 2', 'at': [3150, 2957]}, {'text': '0V', 'at': [3170, 3018]}],
        'conditionNotes': [
            {'text': '(This waveform is not available by pushing the power switch ON and OFF.)', 'bbox': [3112, 2665, 945, 40],
             'plain': 'You cannot produce this picture with the front-panel power switch. The mains plug has to be pulled out and put back, as described under the figure.'},
            {'text': 'With the POWER ON, disconnect the A/C power cord. Reconnect the A/C power cord and the above waveforms will start.', 'bbox': [3125, 3075, 385, 200], 'arrowAt': [3370, 3080],
             'plain': 'With the amplifier switched on, pull the mains plug out, then plug it back in. The traces start at the moment of reconnection (first arrow under the screen).'},
            {'text': 'Disconnect the power cord from the AC outlet.', 'bbox': [3550, 3080, 345, 90], 'arrowAt': [3613, 3080],
             'plain': 'The second arrow marks the moment the mains plug is pulled out again.'},
        ],
        'description': 'Two traces over 5 seconds. CH1 (input of the 5 V regulator IC2) lies on its 0 V line until the mains is reconnected (first arrow, about 2.6 divisions from the left), '
                       'then jumps up with a small overshoot to about 2 divisions and stays flat with slight ripple. When the plug is pulled (second arrow, about 3.6 divisions later) it drops by '
                       'about one division at once and then decays slowly. CH2 (collector of Q3) sits steadily about 2.7 divisions above its own 0 V line and shows one narrow pulse down to 0 V '
                       'exactly at the moment of reconnection.',
        'measured': {'ch2Pulse': 'single negative pulse at power-up, much shorter than one division (0.5 s)', 'onTimeApprox': '≈1.8 s between the two arrows',
                     'kind': 'derived', 'basis': 'positions measured on the figure against the 10-division screen width', 'confidence': 'medium'},
        'amplitudeNote': {'text': PROBE_NOTE, 'kind': 'derived', 'confidence': 'low'},
        'interpretation': {'text': 'CH2 is the power-on reset pulse: when standby power appears, Q3 pulls its collector low for a moment and releases it, which restarts the microprocessor IC1 cleanly. '
                                   'CH1 simply shows the standby supply arriving at, and disappearing from, the regulator input.',
                           'kind': 'derived', 'basis': 'shape and timing of the two traces; IC2 = AN78N05 regulator, IC1 = microprocessor on the same board', 'confidence': 'medium'},
        'board': 'FUNCTION', 'source': {'ref': 'IC2, Q3', 'what': 'the 5 V standby regulator and the reset transistor'},
        'beginner': 'This checks that the control microprocessor gets its power and its "start" pulse. When the mains plug goes in, the supply in front of the 5 V regulator must jump up (upper trace) '
                    'and the reset line must dip to zero once and come straight back (lower trace). No dip, or a line that stays low, means the processor never starts, a dead set even though power is present. '
                    'Safety: this test is done with the set connected to the mains; keep hands and probe away from the power-supply area.',
        'beginnerSrc': {'kind': 'derived', 'confidence': 'medium'},
        'src': c.src(bbox=[3112, 2440, 945, 840]),
    },
]

PAGE = {
    'pdfPage': 46, 'manualPage': MANUAL[46], 'manualPagePrinted': PRINTED[46],
    'title': 'PRINTED CIRCUIT BOARD (Foil side)／シート図（パターン側）', 'size': [4963, 3509],
    'titleBbox': [630, 280, 1810, 80],
    'views': [fn_b],
    'waveforms': WAVEFORMS,
    'notes': [
        c.N('DSP-A1', bbox=[4620, 190, 165, 45], plain='Model name printed in the page header.'),
        c.N('E-51/J-49', bbox=[4665, 3277, 190, 40], plain='Printed page number (English edition 51 / Japanese edition 49), on the right-hand half; the left half of the spread is manual page 50.'),
    ],
    'src': c.src(),
}
