#!/usr/bin/env python3
"""T21: geometry (page-pixel positions) for the remote schematic on pdfPage 85. Imported by T21-build.py; run
directly to dump overlay box files for checking with T21-rv.py --boxes."""
import json, os

# --- key matrix: K(n) sits at row (n-1)//8, column (n-1)%8 -------------------------------------------------
ROW_X = [771, 838, 907, 975, 1042, 1109, 1177, 1244]          # page x of the 8 rows (scan lines 45..52)
COL_Y = [3210, 3127, 3046, 2963, 2880, 2796, 2713, 2630]      # page y of the 8 columns (sense lines 3..10)
MISSING_KEYS = (27, 61, 63)                                    # not drawn on the schematic
def key_at(n):
    return [ROW_X[(n - 1) // 8], COL_Y[(n - 1) % 8]]
KEYS = {n: key_at(n) for n in range(1, 65) if n not in MISSING_KEYS}

# --- everything else: ref -> [x, y] ------------------------------------------------------------------------
AT = {
    # battery / supply
    'BAT': [575, 2633], 'C1': [575, 2526], 'R1': [497, 2473], 'C3': [575, 2417],
    # IR transmitter
    'R2': [440, 2242], 'D1': [512, 2242], 'Q1': [590, 2230], 'R4': [590, 2125],
    # reset / memory back-up
    'D6': [512, 1921], 'C2': [592, 1881], 'R9': [482, 1535], 'D7': [482, 1461], 'IC2': [538, 1347], 'C5': [594, 1417],
    'T4': [366, 1791], 'T5': [713, 1881],
    # microcontroller
    'IC1': [1081, 1921], 'C4': [1166, 2355], 'X1': [1687, 2050], 'T3': [1784, 1960], 'T6': [1482, 1761],
    # IR receiver (learning)
    'C9': [1737, 1517], 'C8': [1794, 1599], 'R8': [1792, 1431], 'D2': [1686, 1373], 'D8': [1737, 1327],
    'R7': [1684, 1282], 'R6': [1792, 1282],
    # indicator LEDs
    'R3': [742, 1140], 'D3': [742, 1049], 'RZ17': [786, 1140], 'LZ17': [786, 1049], 'RZ18': [834, 1140],
    'LZ18': [834, 1049], 'RZ19': [882, 1140], 'LZ19': [882, 1049],
    # backlight shift registers
    'IC3': [1125, 929], 'IC4': [1561, 929], 'C6': [1146, 1083], 'C7': [1581, 1069], 'Q2': [1847, 562], 'R5': [1847, 719],
    # slide switches and their isolating diodes
    'SW1': [1416, 2531], 'SW2': [1485, 2621], 'SW3': [1551, 2864], 'SW4': [1608, 3113],
    'D4(1/2)': [1416, 2468], 'D4(2/2)': [1485, 2468], 'D5(1/2)': [1551, 2468], 'D5(2/2)': [1619, 2468],
    'T1': [791, 3280], 'T2': [1300, 3280],
}
LZ_X = [987, 1027, 1066, 1106, 1146, 1186, 1225, 1265, 1421, 1461, 1502, 1542, 1582, 1621, 1660, 1700]
for i, x in enumerate(LZ_X):
    AT['LZ%d' % (i + 1)] = [x, 719]
    AT['RZ%d' % (i + 1)] = [x, 615]

BBOX = {
    'IC1': [780, 1562, 602, 718], 'IC2': [510, 1318, 56, 62], 'IC3': [950, 832, 350, 194], 'IC4': [1385, 832, 352, 194],
}
REGIONS = {
    'power-supply':   [330, 2380, 370, 330],
    'ir-transmitter': [330, 2060, 370, 300],
    'reset-backup':   [330, 1300, 420, 720],
    'mcu':            [690, 1380, 800, 1070],
    'clock':          [1600, 1930, 230, 250],
    'key-matrix':     [690, 2560, 600, 750],
    'slide-switches': [1290, 2420, 440, 760],
    'ir-receiver':    [1560, 1250, 300, 400],
    'indicator-leds': [640, 890, 280, 470],
    'backlight':      [930, 490, 960, 760],
}
NOTES = {
    'D4,D5 : 1SS184': [1686, 2430, 24, 140],
    'IC3,IC4 : 74HC164': [1785, 850, 30, 165],
    'RZXX/LZXX': [790, 518, 40, 244],
    'zone labels': [727, 797, 163, 122],
    'RESET drawing': [1870, 2840, 350, 380],
}

if __name__ == '__main__':
    out = '/Users/karan-vijayakumar/Downloads/dsp-a1/work/tmp/'
    pts = [{'label': k, 'at': v} for k, v in AT.items()] + [{'label': 'K%d' % n, 'at': v} for n, v in KEYS.items()]
    json.dump(pts, open(out + 'T21-ov85-points.json', 'w'))
    boxes = [{'label': k, 'bbox': v} for k, v in list(BBOX.items()) + list(REGIONS.items()) + list(NOTES.items())]
    json.dump(boxes, open(out + 'T21-ov85-boxes.json', 'w'))
    print(len(pts), 'points', len(boxes), 'boxes')
