#!/usr/bin/env python3
"""T21: the proofread table data of pdfPages 86-89 (remote control transmitter). Imported by T21-build.py.
Every cell here was read from image crops at scale 1.5-2.0, not from OCR."""

# ---------------------------------------------------------------- names as printed in the tables (pp. 86-88)
NAME = {
    1: 'TAPE', 2: 'CD', 3: 'TUNER', 4: 'VCR 1', 5: 'LD', 6: 'TV/DBS', 7: 'VCR 2', 8: 'DVD/VCR 3', 9: 'V-AUX',
    10: 'TAPE 2 MON/EXTDEC', 11: 'PHONO', 12: 'EFFECT', 13: 'SYSTEM POWER', 14: 'POWER OFF', 15: 'TV POWER',
    16: 'VCR POWER', 17: '∧ PLAY ∧', 18: '+ ▷▷| +', 19: '- |◁◁ -', 20: '∨ PAUSE/STOP ∨', 21: 'VOLUME +',
    22: 'VOLUME -', 23: 'MUTE', 24: 'LEVEL', 25: 'TEST', 26: 'SLEEP', 27: 'ON SCREEN', 28: 'PLAY', 29: '▷▷',
    30: '◁◁', 31: 'STOP', 32: 'A/B', 33: 'REC/PAUSE', 34: 'DIR A', 35: 'DIR B', 36: 'PLAY', 37: '▷▷|',
    38: '|◁◁', 39: 'PAUSE/STOP', 40: 'DISC', 41: 'STOP', 42: '▷▷', 43: '◁◁', 44: 'A/B/C/D/E', 45: 'PRESET +',
    46: 'PRESET -', 47: '1', 48: '2', 49: '3', 50: '4', 51: '5', 52: '6', 53: '7', 54: '8', 55: '9', 56: '10',
    57: '11', 58: '12',
}
ND = '-'   # a dash cell = nothing

# ---------------------------------------------------------------- p.86  List of the fixed code
def _same(code): return [code] * 6
def _sp(a, b): return [a] * 3 + [b] * 3            # SET MENU x3, PARAMETER x3
def _abc(a, b, c): return [a, b, c, a, b, c]        # same in both SW1 positions
FIXED = {
    1: _same('7D-82-8B'), 2: _same('7D-82-87'), 3: _same('7D-82-89'), 4: _same('7D-82-81'), 5: _same('7D-82-83'),
    6: _same('7D-82-84'), 7: _same('7D-82-82'), 8: _same('7D-82-85'), 9: _same('7D-82-8A'), 10: _same('7D-82-8C'),
    11: _same('7D-82-88'), 12: _same('7D-82-C1'), 13: _same('7D-82-90'), 14: _same('7D-82-91'),
    15: _same(ND), 16: _same(ND),
    17: _sp('7D-82-9D', '7D-82-C5'), 18: _sp('7D-82-9E', '7D-82-C6'), 19: _sp('7D-82-9F', '7D-82-C7'),
    20: _sp('7D-82-9C', '7D-82-C4'),
    21: _same('7D-82-8D'), 22: _same('7D-82-8E'), 23: _same('7D-82-94'), 24: _same('7D-82-95'),
    25: _same('7D-82-CA'), 26: _same('7D-82-93'), 27: _same('7D-82-C2'),
    28: ['7A-85-00', ND, ND, '7D-82-00', ND, ND],      # PARAMETER/A printed 7D-82-00 (sic)
    29: _abc('7A-85-02', ND, ND), 30: _abc('7A-85-01', ND, ND),
    31: _abc('7A-85-03', ND, ND), 32: _abc('7A-85-06', ND, ND), 33: _abc('7A-85-04', ND, ND),
    34: _abc('7A-85-07', ND, ND), 35: _abc('7A-85-40', ND, ND),
    36: _abc('7A-85-08', '7C-83-05', ND), 37: _abc('7A-85-0A', '7C-83-03', ND), 38: _abc('7A-85-0B', '7C-83-02', ND),
    39: _abc('7A-85-09', '7C-83-04', ND), 40: _abc('7A-85-4F', ND, ND), 41: _abc(ND, '7C-83-5B', ND),
    42: _abc('7A-85-0C', '7C-83-07', ND), 43: _abc('7A-85-0D', '7C-83-06', ND),
    44: _abc('7A-85-12', ND, ND), 45: _abc('7A-85-10', ND, ND), 46: _abc('7A-85-11', ND, ND),
    47: _same('7D-82-D0'), 48: _same('7D-82-D1'), 49: _same('7D-82-D2'), 50: _same('7D-82-D3'),
    51: _same('7D-82-D4'), 52: _same('7D-82-D5'), 53: _same('7D-82-D6'), 54: _same('7D-82-D7'),
    55: _same('7D-82-D8'), 56: _same('7D-82-D9'), 57: _same('7D-82-DA'), 58: _same('7D-82-DB'),
}
FIXED_COLS = ['SET MENU/A', 'SET MENU/B', 'SET MENU/C', 'PARAMETER/A', 'PARAMETER/B', 'PARAMETER/C']

# ---------------------------------------------------------------- p.87  Learning and macro key
def LEARN(n):
    if n in (15, 16): return '○'
    if n >= 28: return '●'
    return '×'
def MACRO(n):
    return '○' if (1 <= n <= 11 or n in (13, 14)) else '×'

# ---------------------------------------------------------------- p.87  The list of action when each key is pushed
ACT_COLS = ['OPEN/A', 'OPEN/B', 'OPEN/C', 'CLOSE/OFF', 'CLOSE/QUICK', 'CLOSE/SLOW']
ACTION = {}
for n in range(1, 12): ACTION[n] = ['AS', 'AS', 'AS', 'AS', 'MS', 'MS']
ACTION[12] = ['AS'] * 6
ACTION[13] = ['A', 'A', 'A', 'A', 'M', 'M']
ACTION[14] = ['A', 'A', 'A', 'A', 'M', 'M']
ACTION[15] = ['G'] * 6
ACTION[16] = ['G'] * 6
for n in (17, 18, 19, 20): ACTION[n] = ['A', 'A', 'A', 'CS', 'CS', 'CS']
for n in (21, 22, 23): ACTION[n] = ['A'] * 6
for n in (24, 25, 26, 27): ACTION[n] = ['A', 'A', 'A', ND, ND, ND]
for n in (28, 29, 30, 31, 32, 33, 34, 35): ACTION[n] = ['AS', 'GS', 'GS', ND, ND, ND]
for n in (36, 37, 38, 39): ACTION[n] = ['AS', 'BS', 'GS', ND, ND, ND]
ACTION[40] = ['AS', 'GS', 'GS', ND, ND, ND]
ACTION[41] = ['AS', 'BS', 'GS', ND, ND, ND]     # as printed (fixed-code table has no code for key 41 at A)
ACTION[42] = ['NS', 'BS', 'GS', ND, ND, ND]     # as printed (fixed-code table has 7A-85-0C for key 42 at A)
ACTION[43] = ['AS', 'BS', 'GS', ND, ND, ND]
for n in (44, 45, 46): ACTION[n] = ['AS', 'GS', 'GS', ND, ND, ND]
for n in range(47, 59): ACTION[n] = ['A', 'B', 'B', ND, ND, ND]
ACTION_LEGEND = [
    ('A',  'Transmit the fixed code (non-learning key)'),
    ('B',  'Transmit the fixed code or learn code'),
    ('AS', 'Transmit the fixed code (non-learning key) + lighting'),
    ('BS', 'Transmit the fixed code or learn code + lighting'),
    ('CS', 'Transmit the code of control mode + lighting'),
    ('G',  'Transmit the learn code (in case of the non-learning, transmits no code)'),
    ('GS', 'Transmit the learn code (in case of the non-learning, transmits no code) + lighting'),
    ('M',  'MACRO transmission'),
    ('MS', 'MACRO transmission + lighting'),
    ('NS', 'Lighting only'),
]

# ---------------------------------------------------------------- p.88  Lighting point, COVER OPEN  (printed cell text)
LIGHT_OPEN = {
    1: ['Z1,Z17', 'Z1', 'Z1'], 2: ['Z2, Z18', 'Z2', 'Z2'], 3: ['Z3,Z19', 'Z3', 'Z3'],
    4: ['Z4', 'Z4,Z17', 'Z4'], 5: ['Z5', 'Z5, Z18', 'Z5'], 6: ['Z6', 'Z6, Z19', 'Z6'],
    7: ['Z7', 'Z7', 'Z7,Z17'], 8: ['Z8', 'Z8', 'Z8,Z18'], 9: ['Z9', 'Z9', 'Z9, Z19'],
    10: ['Z10', 'Z10', 'Z10'], 11: ['Z11', 'Z11', 'Z11'], 12: ['Z12', 'Z12', 'Z12'],
}
for n in range(28, 36): LIGHT_OPEN[n] = ['Z1, Z17', 'Z4,Z17', 'Z7, Z17']
for n in range(36, 44): LIGHT_OPEN[n] = ['Z2, Z18', 'Z5, Z18', 'Z8, Z18']
for n in range(44, 47): LIGHT_OPEN[n] = ['Z3, Z19', 'Z6, Z19', 'Z9, Z19']
LIGHT_OPEN_ORDER = list(range(1, 13)) + list(range(28, 47))

# ---------------------------------------------------------------- p.88  Lighting point, COVER CLOSE (printed cell text)
LIGHT_CLOSE = {
    1: 'Z1 : ○, Z13 : ○, Z14 : ○, Z16 : ○, Z15 : ○',
    2: 'Z1 : ○, Z13 : ○, Z14 : ○, Z16 : ○, Z15 : ○',          # Z1 as printed (sic; Z2 expected)
    3: 'Z3 : ○, Z13 : ○, Z14 : ○, Z16 : ○',
    4: 'Z4 : ○, Z13 : K28-B, Z14 : K29-B, Z16 : K30-B, Z15 : K31-B',
    5: 'Z5 : ○, Z13 : ○, Z14 : ○, Z16 : ○, Z15 : ○',
    6: 'Z6 : ○, Z13 : K44-B, Z14 : K45-B, Z16 : K46-B',
    7: 'Z7 : ○, Z13 : K28-C, Z14 : K29-C, Z16 : K30-C, Z15 : K31-C',
    8: 'Z8 : ○, Z13 : K36-C, Z14 : K37-C, Z16 : K38-C, Z15 : K39-C',
    9: 'Z9 : ○, Z13 : K44-C, Z14 : K45-C, Z16 : K46-C',
    10: 'Z10 : ○', 11: 'Z11 : ○', 12: 'Z12 : ○',
}
LIGHT_CLOSE_MERGED = ('Same as the case of pushing the mode key of current mode. (In case of having set the mode '
                      'TAPE , the lighting is same as the case of pushing TAPE key.)')
LIGHT_CLOSE_ORDER = list(range(1, 13)) + [17, 18, 19, 20]

# ---------------------------------------------------------------- p.88  Control transmission
CT_COLS = ['TAPE', 'CD', 'TUNER', 'VCR 1', 'LD', 'TV/DBS', 'VCR 2', 'DVD/VCR3', 'V-AUX']
CT = {
    17: ['K28-A', 'K36-A', 'K44-A', 'K28-B', 'K36-B', 'K44-B', 'K28-C', 'K36-C', 'K44-C'],
    18: ['K29-A', 'K37-A', 'K45-A', 'K29-B', 'K37-B', 'K45-B', 'K29-C', 'K37-C', 'K45-C'],
    19: ['K30-A', 'K38-A', 'K46-A', 'K30-B', 'K38-B', 'K46-B', 'K30-C', 'K38-C', 'K46-C'],
    20: ['K31-A', 'K39-A', ND, 'K31-B', 'K39-B', ND, 'K31-C', 'K39-C', ND],
}

# ---------------------------------------------------------------- p.88  MACRO transmission (MACRO order 1..7)
def _m(*a): return list(a) + [ND] * (7 - len(a))
MT = {
    1: _m('K13', 'K1', 'K28-A'), 2: _m('K13', 'K2', 'K36-A'), 3: _m('K13', 'K3'),
    4: _m('K13', 'K4', 'K28-B'), 5: _m('K13', 'K5', 'K36-B'), 6: _m('K13', 'K6'),
    7: _m('K13', 'K7', 'K28-C'), 8: _m('K13', 'K8', 'K36-C'), 9: _m('K13', 'K9'),
    10: _m('K13', 'K10'), 11: _m('K13', 'K11'), 13: _m('K13', 'K15', 'K16'), 14: _m('K14'),
}
MT_ORDER = list(range(1, 12)) + [13, 14]

# ---------------------------------------------------------------- p.89  parts table
PARTS = [
    # ref, partNo, desc, descCol2, remarks, new, y-centre
    (None, 'VZ338400', 'REMOTE CONTROL TRANSMITTER', 'RRC4000-5452R', None,            True,  2571),
    ('1',  'CX680040', 'COVER, BATTERY',             None,            '103RRC11101R',  False, 2623),
    ('2',  'CX680610', 'LID',                        None,            '103RRC11202R',  True,  2672),
    ('3',  'CX680060', 'BRACKET',                    'A',             '503RRC00401R',  False, 2722),
    ('4',  'CX680070', 'BRACKET',                    'B',             '503RRC00501R',  False, 2772),
    ('5',  'CX680080', 'GUIDE PIN',                  None,            '522RRC00101R',  False, 2822),
    ('6',  'CX680090', 'PIN',                        None,            '524RRC00101R',  False, 2872),
    ('7',  'EX603910', 'SCREW',                      'M1.7x13.5',     'ABB1703321001', False, 2923),
]
BALLOONS = [('2', [1684, 808]), ('3', [843, 1073]), ('6', [1134, 1048]), ('5', [1336, 1137]), ('4', [1368, 1237]),
            ('7', [1106, 1488]), ('5', [593, 1630]), ('1', [771, 1858])]

# ---------------------------------------------------------------- row geometry (page px) --------------------
def lin(first_n, y_first, last_n, y_last):
    p = (y_last - y_first) / float(last_n - first_n)
    return lambda n: int(round(y_first + (n - first_n) * p))
Y86L = lin(1, 2343, 30, 3230); Y86R = lin(31, 2339, 58, 3142)
Y87LM_L = lin(1, 568, 30, 1436); Y87LM_R = lin(31, 570, 58, 1377)
Y87A_L = lin(1, 1833, 30, 2698); Y87A_R = lin(31, 1832, 58, 2642)
def _seq(order, y0, y1):
    f = lin(0, y0, len(order) - 1, y1)
    return {n: f(i) for i, n in enumerate(order)}
Y88LO = _seq(LIGHT_OPEN_ORDER, 629, 1526)
Y88LC = _seq(LIGHT_CLOSE_ORDER, 629, 1074)
Y88CT = {17: 2088, 18: 2118, 19: 2148, 20: 2177}
Y88MT = _seq(MT_ORDER, 2741, 3097)

X86L = (252, 1247); X86R = (1283, 2273)
X87LM_L = (238, 762); X87LM_R = (787, 1304)
X87A_L = (240, 1210); X87A_R = (1258, 2231)
X88LO = (266, 834); X88LC = (882, 1699)
X88CT = (265, 1321); X88MT = (1414, 2057)
def rowbox(xr, yc, h=30):
    return [xr[0], yc - h // 2, xr[1] - xr[0], h]
