#!/usr/bin/env python3
"""T21: key arrangement geometry on pdfPage 86 (page pixels). Run directly to dump overlay files."""
import json

# no: (name as used in the manual's tables, at in key-number drawing, at in cover-open view, at in cover-closed view, legend printed on the remote drawing)
K = {
    1:  ('TAPE',              [1988, 561],  [1096, 567],  [566, 570],  'MD/TAPE 1'),
    2:  ('CD',                [1988, 623],  [1096, 628],  [566, 632],  'CD'),
    3:  ('TUNER',             [1988, 685],  [1096, 690],  [566, 694],  'TUNER'),
    4:  ('VCR 1',             [1988, 747],  [1096, 754],  [566, 757],  'VCR 1'),
    5:  ('LD',                [1988, 809],  [1096, 815],  [566, 819],  'LD'),
    6:  ('TV/DBS',            [1988, 871],  [1096, 876],  [566, 881],  'TV/DBS'),
    7:  ('VCR 2',             [1988, 933],  [1096, 939],  [566, 943],  'VCR 2'),
    8:  ('DVD/VCR 3',         [1988, 995],  [1096, 1000], [566, 1004], 'DVD/VCR 3'),
    9:  ('V-AUX',             [1988, 1057], [1096, 1062], [566, 1066], 'V-AUX'),
    10: ('TAPE 2 MON/EXTDEC', [1988, 1119], [1096, 1131], [566, 1133], 'TAPE 2 MON (/EXT. DECODER)'),
    11: ('PHONO',             [1988, 1182], [1096, 1189], [566, 1192], 'PHONO'),
    12: ('EFFECT',            [1988, 1244], [1096, 1249], [566, 1252], 'EFFECT (ON/OFF)'),
    13: ('SYSTEM POWER',      [1837, 1593], [957, 1590],  [422, 1595], 'SYSTEM POWER ON'),
    14: ('POWER OFF',         [1837, 1670], [957, 1662],  [422, 1668], 'STANDBY'),
    15: ('TV POWER',          [1773, 1593], [888, 1590],  [356, 1595], 'TV'),
    16: ('VCR POWER',         [1774, 1670], [888, 1662],  [356, 1668], 'VCR'),
    17: ('∧ PLAY ∧',          [1987, 1350], [1096, 1350], [565, 1349], '▷ / ∧ (top of the OPERATION CONTROL ring)'),
    18: ('+ ▷▷| +',           [2045, 1398], [1149, 1400], [617, 1400], '▷▷| / + (right of the ring)'),
    19: ('− |◁◁ −',           [1932, 1398], [1045, 1400], [512, 1400], '|◁◁ / − (left of the ring)'),
    20: ('∨ PAUSE/STOP ∨',    [1986, 1444], [1096, 1450], [565, 1452], '▯▯/□ / ∨ (bottom of the ring)'),
    21: ('VOLUME +',          [2054, 1632], [1164, 1628], [638, 1631], 'MASTER VOLUME ∧ (right half of the volume ring)'),
    22: ('VOLUME −',          [1909, 1632], [1025, 1628], [494, 1631], 'MASTER VOLUME ∨ (left half of the volume ring)'),
    23: ('MUTE',              [1982, 1632], [1095, 1628], [565, 1631], 'MUTE'),
    24: ('LEVEL',             [1755, 1366], [871, 1370],  None, 'LEVEL'),
    25: ('TEST',              [1755, 1425], [871, 1426],  None, 'TEST'),
    26: ('SLEEP',             [1755, 1483], [871, 1482],  None, 'SLEEP'),
    27: ('ON SCREEN',         [1822, 1484], [936, 1482],  None, 'ON SCREEN'),
    28: ('PLAY',              [1828, 607],  [939, 615],   None, '▷ (top of the upper ring, tape section)'),
    29: ('▷▷',                [1884, 655],  [992, 661],   None, '▷▷ (right of the upper ring)'),
    30: ('◁◁',                [1773, 655],  [882, 661],   None, '◁◁ (left of the upper ring)'),
    31: ('STOP',              [1827, 702],  [937, 707],   None, '□ (bottom of the upper ring)'),
    32: ('A/B',               [1898, 561],  [1008, 567],  None, 'A/B'),
    33: ('REC/PAUSE',         [1761, 561],  [866, 567],   None, 'REC/PAUSE'),
    34: ('DIR A',             [1760, 749],  [866, 752],   None, 'A (DIR)'),
    35: ('DIR B',             [1898, 749],  [1008, 752],  None, 'B (DIR)'),
    36: ('PLAY',              [1828, 857],  [939, 857],   None, '▷ (top of the lower ring, disc section)'),
    37: ('▷▷|',               [1884, 904],  [990, 908],   None, '▷▷| (right of the lower ring)'),
    38: ('|◁◁',               [1773, 904],  [884, 908],   None, '|◁◁ (left of the lower ring)'),
    39: ('PAUSE/STOP',        [1827, 951],  [937, 951],   None, '▯▯/□ (bottom of the lower ring)'),
    40: ('DISC',              [1898, 810],  [1008, 815],  None, 'DISC'),
    41: ('STOP',              [1760, 810],  [866, 815],   None, 'STOP'),
    42: ('▷▷',                [1898, 998],  [1008, 1000], None, '▷▷ (below the lower ring, right)'),
    43: ('◁◁',                [1760, 998],  [866, 1000],  None, '◁◁ (below the lower ring, left)'),
    44: ('A/B/C/D/E',         [1898, 1057], [1007, 1062], None, 'A/B/C/D/E (∧)'),
    45: ('PRESET +',          [1828, 1057], [936, 1062],  None, 'PRESET +'),
    46: ('PRESET −',          [1766, 1057], [871, 1062],  None, 'PRESET −'),
    47: ('1',                 [1766, 1121], [871, 1131],  None, '1 HALL 1'),
    48: ('2',                 [1828, 1121], [936, 1131],  None, '2 HALL 2'),
    49: ('3',                 [1891, 1121], [1001, 1131], None, '3 CHURCH'),
    50: ('4',                 [1766, 1183], [871, 1190],  None, '4 JAZZ CLUB'),
    51: ('5',                 [1828, 1183], [936, 1190],  None, '5 ROCK CONCERT'),
    52: ('6',                 [1891, 1183], [1001, 1190], None, '6 ENTERTAINMENT'),
    53: ('7',                 [1766, 1244], [871, 1249],  None, '7 CONCERT VIDEO 1'),
    54: ('8',                 [1828, 1244], [936, 1249],  None, '8 CONCERT VIDEO 2'),
    55: ('9',                 [1891, 1244], [1001, 1249], None, '9 TV THEATER'),
    56: ('10',                [1766, 1306], [871, 1309],  None, '10 MOVIE THEATER 1'),
    57: ('11',                [1828, 1306], [936, 1309],  None, '11 MOVIE THEATER 2'),
    58: ('12',                [1897, 1306], [1006, 1309], None, '12 (Dolby Digital symbol)/DTS SURROUND'),
    59: ('MACRO',             [1897, 499],  [1004, 506],  None, 'MACRO'),
    60: ('LEARN',             [1828, 499],  [937, 506],   None, 'LEARN'),
    62: ('LIGHT',             [2114, 1354], None,         None, 'LIGHT (on the right-hand side of the case)'),
    64: ('CLEAR',             [1761, 499],  [870, 506],   None, 'CLEAR'),
}
# LED points Zxx as lettered on the key-number drawing: label -> at
Z = {
    'Z1': [1986, 533], 'Z2': [1988, 594], 'Z3': [1988, 657], 'Z4': [1989, 719], 'Z5': [1988, 781], 'Z6': [1988, 843],
    'Z7': [1988, 905], 'Z8': [1988, 968], 'Z9': [1988, 1029], 'Z10': [1988, 1156], 'Z12': [1986, 1218],
    'Z13': [1986, 1296], 'Z14': [2075, 1322], 'Z15': [1987, 1497], 'Z16': [1874, 1399],
    'Z17': [1828, 550], 'Z18': [1828, 800], 'Z19': [1828, 1024],
}
SW = {
    'SW 1': {'label_at': [1584, 1356], 'at': [1823, 1391], 'atOpen': [936, 1395]},
    'SW 2': {'label_at': [2145, 774], 'at': [2072, 810], 'atOpen': [1180, 815], 'atSide': [1383, 810]},
    'SW 3': {'label_at': [2184, 1505], 'atSide': [1380, 1540]},
    'SW 4': {'label_at': [1870, 1770], 'at': [1730, 1694]},
}
OTHER = {
    'TRANSMIT INDICATOR': [1989, 489], 'TRANSMIT/LEARN (open view)': [1096, 495], 'TRANSMIT (closed view)': [566, 500],
    'LIGHT (side view)': [1383, 1348], 'A': [2072, 624], 'B': [2072, 810], 'C': [2072, 995],
    'ZXX : LED point': [1909, 2015],
}
VIEWS = {
    'front, cover closed': [270, 410, 450, 1560],
    'front, cover open': [790, 410, 460, 1570],
    'right side': [1300, 410, 150, 1560],
    'key numbers': [1500, 410, 760, 1570],
}
if __name__ == '__main__':
    out = '/Users/karan-vijayakumar/Downloads/dsp-a1/work/tmp/'
    a = []; b = []; c = []
    for n, (nm, at, ao, ac, lg) in K.items():
        a.append({'label': str(n), 'at': at})
        if ao: b.append({'label': str(n), 'at': ao})
        if ac: c.append({'label': str(n), 'at': ac})
    for z, at in Z.items(): a.append({'label': z, 'at': at, 'color': '#008080'})
    for s, d in SW.items():
        if 'at' in d: a.append({'label': s, 'at': d['at'], 'color': '#911eb4'})
        a.append({'label': s + ' lbl', 'at': d['label_at'], 'color': '#911eb4'})
        if 'atOpen' in d: b.append({'label': s, 'at': d['atOpen'], 'color': '#911eb4'})
        if 'atSide' in d: b.append({'label': s, 'at': d['atSide'], 'color': '#911eb4'})
    for s, at in OTHER.items(): (a if at[0] > 1500 else b).append({'label': s, 'at': at, 'color': '#9a6324'})
    v = [{'label': k, 'bbox': bb} for k, bb in VIEWS.items()]
    json.dump(a, open(out + 'T21-ov86-num.json', 'w')); json.dump(b + c, open(out + 'T21-ov86-pic.json', 'w')); json.dump(v, open(out + 'T21-ov86-views.json', 'w'))
    print(len(a), len(b), len(c))
