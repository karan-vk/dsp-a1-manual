#!/usr/bin/env python3
"""T21: assemble data/manual/remote.json from the proofread tables (T21-tables.py), the key-arrangement
geometry (T21-keys.py) and the schematic geometry (T21-geom.py). Re-run after any correction."""
import json, os, sys, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    spec = importlib.util.spec_from_file_location(name.replace('-', '_'), os.path.join(HERE, name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
T = load('T21-tables'); KA = load('T21-keys'); G = load('T21-geom'); X = load('T21-text')

MP = {84: 98, 85: 99, 86: 100, 87: 101, 88: 102, 89: 103}
def src(page, bbox=None):
    s = {'pdfPage': page, 'manualPage': MP[page]}
    if bbox: s['bbox'] = [int(v) for v in bbox]
    return s
def D(basis, confidence='high', kind='derived'):
    return {'kind': kind, 'basis': basis, 'confidence': confidence}

# =============================================================================================== model
model = {
    'partNo': 'VZ338400',
    'name': 'REMOTE CONTROL TRANSMITTER',
    'type': 'RAV160',
    'typeSrc': {'pdfPage': 84, 'manualPage': 98, 'bbox': [300, 2168, 1150, 48],
                'note': 'The type RAV160 is printed in the mechanical parts list (ACCESSORIES), not on the remote-control pages.'},
    'makerCode': 'RRC4000-5452R',
    'makerCodeNote': {'text': 'Printed in the description column of the assembly row on pdfPage 89. The seven sub-part rows carry codes of the same family (…RRC…R) in the Remarks column, so this looks like the remote manufacturer\'s own drawing/model number.',
                      'kind': 'derived', 'basis': 'pdfPage 89 parts table', 'confidence': 'medium'},
    'new': True,
    'batteries': {'text': '1.5V x 2', 'type': 'LR6, AA (BATTERY, ALKALINE MANGANESE)',
                  'src': src(85, [540, 2590, 60, 200]),
                  'typeSrc': {'pdfPage': 84, 'manualPage': 98, 'bbox': [690, 2275, 720, 42]}},
    'src': src(89, [300, 2546, 1860, 50]),
}

# =============================================================================================== schematic
pins = X.IC1_PINS
ic1 = {'ref': 'IC1', 'type': 'S-1820CF-027', 'function': 'Remote-control microcontroller with learning (key scan, IR code generation, IR code capture, LED control)',
       'typeNote': {'text': 'Type exactly as printed. The schematic draws 54 pins and gives no package or program-memory specification.',
                    'kind': 'derived', 'basis': 'pin count and numbering on the drawing', 'confidence': 'medium'},
       'bbox': G.BBOX['IC1'], 'at': G.AT['IC1'], 'region': 'mcu', 'pins': pins}
ic2 = {'ref': 'IC2', 'type': '2.1V', 'function': 'Three-terminal 2.1 V voltage detector (reset IC): holds IC1 in reset while the supply is below about 2.1 V',
       'typeNote': {'text': 'Only "2.1V" is printed in the symbol; no type number is given. Identified as a voltage detector because pin 2 goes to VDD, pin 3 to ground and pin 1 drives the RESET line with a pull-up resistor.',
                    'kind': 'derived', 'basis': 'wiring on the sheet', 'confidence': 'high'},
       'package': '3-pin', 'bbox': G.BBOX['IC2'], 'at': G.AT['IC2'], 'region': 'reset-backup',
       'pins': [{'pin': 1, 'label': '', 'net': 'RESET line: IC1 pin 42, R9, D7 anode, C5, test point T4'},
                {'pin': 2, 'label': '', 'net': 'VDD rail'}, {'pin': 3, 'label': '', 'net': 'GND'}]}
def hc164(ref, a_net, leds, labels):
    q = ['QA', 'QB', 'QC', 'QD', 'QE', 'QF', 'QG', 'QH']; qp = [3, 4, 5, 6, 10, 11, 12, 13]
    p = [{'pin': 1, 'label': 'A', 'net': a_net}, {'pin': 2, 'label': 'B', 'net': 'PA5 (IC1 pin 31)'}]
    for i in range(8):
        net = 'LZ%d anode → RZ%d 1.5KΩ → Q2 collector (output label %s)' % (leds[i], leds[i], labels[i])
        if ref == 'IC3' and i == 7: net += '; also IC4 pin 1 (A)'
        p.append({'pin': qp[i], 'label': q[i], 'net': net})
    p += [{'pin': 7, 'label': 'VSS', 'net': 'GND'}, {'pin': 8, 'label': 'CK', 'net': 'SCK (IC1 pin 24, PB2)'},
          {'pin': 9, 'label': 'RESET (overbar)', 'net': 'PA4 (IC1 pin 30)'},
          {'pin': 14, 'label': 'VDD', 'net': 'BAT (battery positive, unfiltered); 0.1µF decoupling %s to VSS' % ('C6' if ref == 'IC3' else 'C7')}]
    p.sort(key=lambda d: d['pin'])
    return {'ref': ref, 'type': '74HC164', 'function': '8-bit serial-in / parallel-out shift register driving eight key-illumination LEDs',
            'typeSrc': 'note "IC3,IC4 : 74HC164" printed under IC4', 'package': '14-pin', 'bbox': G.BBOX[ref], 'at': G.AT[ref],
            'region': 'backlight', 'pins': p}
ic3 = hc164('IC3', 'SO (IC1 pin 23, PB1)', list(range(1, 9)), ['I-%d' % i for i in range(1, 9)])
ic4 = hc164('IC4', 'IC3 pin 13 (QH)', list(range(9, 17)), ['I-9', 'I-10', 'I-11', 'I-12', 'TC-17', 'TC-18', 'TC-20', 'TC-19'])

# ---- components: every part drawn on the sheet -------------------------------------------------------
C = []
def comp(ref, typ, value=None, role=None, region=None, at=None, **kw):
    d = {'ref': ref, 'type': typ}
    if value: d['value'] = value
    if role: d['role'] = role
    d['region'] = region; d['at'] = at or G.AT[ref]
    d.update(kw); C.append(d)
comp('BAT', 'battery', '1.5V x 2', 'two 1.5 V cells in series: about 3 V', 'power-supply', label='BAT / 1.5V x 2')
comp('C1', 'electrolytic capacitor', '47µF', 'reservoir directly across the battery; supplies the short, heavy current pulses of the IR LED', 'power-supply')
comp('R1', 'resistor', '47Ω', 'separates the logic rail VDD from the raw battery rail', 'power-supply')
comp('C3', 'electrolytic capacitor', '220µF', 'smooths VDD (with R1) so IR pulses do not disturb IC1', 'power-supply')
comp('R2', 'resistor', '2.0Ω (1/4W)', 'limits the IR LED peak current', 'ir-transmitter')
comp('D1', 'infrared LED', 'SID303C-1', 'the infrared transmitter', 'ir-transmitter')
comp('Q1', 'NPN transistor', '2SC3265', 'switches the IR LED current (emitter to ground)', 'ir-transmitter')
comp('R4', 'resistor', '220Ω', 'base resistor of Q1 from IC1 RMOUT (pin 44)', 'ir-transmitter')
comp('D6', 'diode', 'RLS-73', 'feeds VDDR (IC1 pin 41) from the battery and stops C2 discharging back into the battery rail', 'reset-backup')
comp('C2', 'electrolytic capacitor', '100µF', 'hold-up capacitor on VDDR: keeps the memory supply alive for a while without batteries', 'reset-backup')
comp('R9', 'resistor', '100KΩ', 'pull-up of the RESET line to VDD', 'reset-backup')
comp('D7', 'diode', 'RLS-73', 'discharges C5 into VDD when the supply collapses, so the next power-up starts with a clean reset', 'reset-backup')
comp('C5', 'capacitor', '0.1µF', 'reset delay / noise filter on the RESET line', 'reset-backup')
comp('IC2', 'voltage detector IC', '2.1V', 'reset generator', 'reset-backup')
comp('T4', 'test point', None, 'on the RESET line (IC1 pin 42)', 'reset-backup')
comp('T5', 'test point', None, 'on IC1 pin 40 (ENV)', 'mcu')
comp('IC1', 'microcontroller', 'S-1820CF-027', 'the brain of the remote', 'mcu')
comp('C4', 'capacitor', '0.1µF', 'supply decoupling at IC1 pin 1 (VDD1)', 'mcu')
comp('X1', 'ceramic resonator with built-in capacitors (3-terminal, drawn in a dashed box)', '4MHz', 'clock for IC1 (XIN pin 12 / XOUT pin 13, centre terminal to ground)', 'clock')
comp('T3', 'test point', None, 'on XOUT (IC1 pin 13)', 'clock')
comp('T6', 'test point', None, 'on CHKOUT/CHKIN (IC1 pins 18 and 19, tied together)', 'mcu')
comp('D2', 'photodiode', 'SPS-503C-3', 'the infrared "eye" used for learning; cathode to VDD, anode to the signal node', 'ir-receiver')
comp('R8', 'resistor', '33KΩ', 'load resistor of the photodiode (signal node to REN)', 'ir-receiver')
comp('D8', 'diode', 'RLS-73', 'limits the positive swing of the signal node relative to the R7/R6 divider', 'ir-receiver')
comp('R7', 'resistor', '8.2KΩ', 'upper half of the clamp-level divider (VDD side)', 'ir-receiver')
comp('R6', 'resistor', '4.7KΩ', 'lower half of the clamp-level divider (REN side)', 'ir-receiver')
comp('C9', 'capacitor', '100pF', 'couples the received pulses into RMIN (IC1 pin 16)', 'ir-receiver')
comp('C8', 'capacitor', '22pF', 'from RMIN to REN', 'ir-receiver')
comp('R3', 'resistor', '560Ω', 'series resistor of the TRANSMIT INDICATOR LED', 'indicator-leds')
comp('D3', 'LED', 'TLR208', 'TRANSMIT INDICATOR (anode to BAT, cathode via R3 to IC1 PA0 pin 34)', 'indicator-leds')
for n, zone, pa, pin in ((17, 'TAPE ZONE', 'PA1', 35), (18, 'CD ZONE', 'PA2', 36), (19, 'TUNER ZONE', 'PA3', 37)):
    comp('RZ%d' % n, 'resistor', '1.5KΩ', 'series resistor of LZ%d' % n, 'indicator-leds')
    comp('LZ%d' % n, 'LED', 'CL230HR-CD-TD', '%s illumination = LED point Z%d (anode to BAT, cathode via RZ%d to IC1 %s pin %d)' % (zone, n, n, pa, pin), 'indicator-leds', printedLabel=zone)
comp('IC3', 'shift register IC', '74HC164', 'drives LZ1-LZ8', 'backlight')
comp('IC4', 'shift register IC', '74HC164', 'drives LZ9-LZ16', 'backlight')
comp('C6', 'capacitor', '0.1µF', 'supply decoupling of IC3', 'backlight')
comp('C7', 'capacitor', '0.1µF', 'supply decoupling of IC4', 'backlight')
OUTLAB = ['I-%d' % i for i in range(1, 13)] + ['TC-17', 'TC-18', 'TC-20', 'TC-19']
QN = ['QA', 'QB', 'QC', 'QD', 'QE', 'QF', 'QG', 'QH']
for i in range(16):
    n = i + 1; ic = 'IC3' if i < 8 else 'IC4'
    comp('LZ%d' % n, 'LED', 'CL230HR-CD-TD', 'key illumination = LED point Z%d (anode from %s %s, cathode to RZ%d)' % (n, ic, QN[i % 8], n), 'backlight', printedLabel=OUTLAB[i])
    comp('RZ%d' % n, 'resistor', '1.5KΩ', 'series resistor of LZ%d, to the common return (Q2 collector)' % n, 'backlight')
comp('Q2', 'NPN transistor', '2SC3265', 'master switch in the common return of LZ1-LZ16 (emitter to ground)', 'backlight')
comp('R5', 'resistor', '510Ω', 'base resistor of Q2 from IC1 PA6 (pin 32)', 'backlight')
SWD = X.SWITCH_WIRING
for s in ('SW1', 'SW2', 'SW3', 'SW4'):
    comp(s, 'slide switch' if s != 'SW4' else 'cover-detect switch', None, SWD[s]['role'], 'slide-switches', contacts=SWD[s]['contacts'], common=SWD[s]['common'])
for dref, sw in (('D4(1/2)', 'SW1'), ('D4(2/2)', 'SW2'), ('D5(1/2)', 'SW3'), ('D5(2/2)', 'SW4')):
    comp(dref, 'diode (half of a dual diode)', '1SS184', 'isolates %s from the key matrix: anode to the switch common, cathode to the shared line to IC1 PA7 (pin 33)' % sw, 'slide-switches')
comp('T1', 'test point', None, 'on scan line 45 (IC1 pin 45, SCN0)', 'key-matrix')
comp('T2', 'test point', None, 'on sense line 3 (IC1 pin 3, SEN0)', 'key-matrix')
for n in sorted(G.KEYS):
    r, c = (n - 1) // 8, (n - 1) % 8
    nm = T.NAME.get(n) or KA.K[n][0]
    comp('K%d' % n, 'key contact', None, 'key No. %d (%s)' % (n, nm), 'key-matrix', at=G.KEYS[n],
         scan={'line': 'SCN%d' % r, 'pin': 45 + r}, sense={'line': 'SEN%d' % c, 'pin': 3 + c})

key_matrix = {
    'note': 'The keys are wired as an 8 x 8 grid. Each key connects one "scan" line (driven by IC1) to one "sense" line (read by IC1). On the drawing the lines are lettered with the IC1 pin number they go to (45-52 and 3-10) and merge into a drawn bus.',
    'scanLines': [{'line': 'SCN%d' % r, 'pin': 45 + r, 'printedLabel': str(45 + r),
                   'keys': [n for n in range(r * 8 + 1, r * 8 + 9) if n in G.KEYS]} for r in range(8)],
    'senseLines': [{'line': 'SEN%d' % c, 'pin': 3 + c, 'printedLabel': str(3 + c),
                    'keys': [n for n in range(c + 1, 65, 8) if n in G.KEYS],
                    'switchContact': X.SENSE_SWITCH[c]} for c in range(8)],
    'switchScanLine': {'line': 'PA7', 'pin': 33, 'via': 'D4, D5 (1SS184)',
                       'note': 'The four slide switches are a ninth "row": IC1 pulls PA7 low and reads which sense lines follow.'},
    'testPoints': [{'ref': 'T1', 'on': 'SCN0 (pin 45)', 'at': G.AT['T1']}, {'ref': 'T2', 'on': 'SEN0 (pin 3)', 'at': G.AT['T2']}],
    'positionsNotDrawn': [{'key': 27, 'note': 'Row SCN3 / column SEN2 is empty on the drawing, yet key No. 27 (ON SCREEN) exists in the key arrangement and has a fixed code. Treat as a drawing omission; a contact K27 between pin 48 and pin 5 is the natural place for it.', 'uncertain': True},
                          {'key': 61, 'note': 'The key arrangement also skips No. 61.'},
                          {'key': 63, 'note': 'The key arrangement also skips No. 63.'}],
    'unusedScanPins': [{'pin': 53, 'label': 'SCN8'}, {'pin': 54, 'label': 'SCN9'}],
    'kind': 'derived', 'basis': 'traced on the schematic, pdfPage 85', 'confidence': 'high',
}

regions = []
for rid, rr in X.REGIONS.items():
    d = {'id': rid, 'name': rr['name'], 'bbox': G.REGIONS[rid], 'category': rr['category'],
         'beginner': rr['beginner'], 'technician': rr['technician'],
         'kind': 'derived', 'basis': 'read from the schematic, pdfPage 85', 'confidence': rr.get('confidence', 'high'),
         'keyComponents': [{'ref': r, 'type': t, 'role': ro, 'at': (G.AT.get(r) or G.KEYS.get(int(r[1:])))} for r, t, ro in rr['key']],
         'src': src(85, G.REGIONS[rid])}
    if rr.get('printedLabel'): d['printedLabel'] = rr['printedLabel']
    regions.append(d)

schematic = {
    'pdfPage': 85, 'manualPage': 99, 'title': 'REMOTE CONTROL TRANSMITTER ■ SCHEMATIC DIAGRAM', 'titleBbox': [225, 290, 1820, 190],
    'size': [2480, 3509],
    'orientation': 'The circuit is printed sideways on the portrait page: turn the page 90° clockwise to read it (the key matrix is then on the left, IC1 in the middle, the LED drivers on the right). All coordinates in this file are still un-rotated page pixels.',
    'gridRefs': {'cols': 'A-E', 'rows': '1-7', 'colEdges': [132, 530, 1005, 1473, 1941, 2416], 'rowEdges': [154, 553, 1026, 1499, 1970, 2441, 2914, 3390]},
    'summary': X.SUMMARY,
    'rails': X.RAILS,
    'ics': [ic1, ic2, ic3, ic4],
    'regions': regions,
    'keyMatrix': key_matrix,
    'switchWiring': [dict(ref=s, at=G.AT[s], src=src(85), **SWD[s]) for s in ('SW1', 'SW2', 'SW3', 'SW4')],
    'components': C,
    'testPoints': [{'ref': r, 'on': o, 'at': G.AT[r]} for r, o in (('T1', 'key scan line SCN0, IC1 pin 45'), ('T2', 'key sense line SEN0, IC1 pin 3'), ('T3', 'XOUT, IC1 pin 13 (4 MHz oscillator output)'), ('T4', 'RESET line, IC1 pin 42'), ('T5', 'ENV, IC1 pin 40'), ('T6', 'CHKOUT/CHKIN, IC1 pins 18+19'))],
    'ledMap': X.led_map(G),
    'notes': X.SCH_NOTES(G),
    'figures': [{'id': 'reset-drawing', 'bbox': G.NOTES['RESET drawing'], 'labels': ['RESET'], 'text': 'RESET', 'at': [2116, 2977],
                 'description': 'Small drawing in the corner of the sheet: the opened battery compartment with two cells side by side and, above them, a small round point with a leader lettered RESET.',
                 'plain': 'Look inside the battery compartment for the point marked RESET.',
                 'note': {'text': 'No reset switch is drawn in the circuit itself. The only parts on the RESET line (IC1 pin 42) are the 2.1 V detector IC2, R9, C5, D7 and test point T4, so how the RESET point of the drawing is connected is not shown. Do not assume what a reset erases: the manual does not say.',
                          'kind': 'derived', 'basis': 'comparison of the drawing with the circuit on the same sheet', 'confidence': 'medium'},
                 'src': src(85, G.NOTES['RESET drawing'])}],
    'signalPaths': X.SIGNAL_PATHS,
    'failureModes': X.FAILURE_MODES,
    'src': src(85, [300, 470, 1950, 2850]),
}

# =============================================================================================== key arrangement
keys = []
for n in sorted(KA.K):
    nm, at, ao, ac, lg = KA.K[n]
    d = {'no': n, 'name': nm, 'at': at}
    if ao: d['atOpenView'] = ao
    if ac: d['atClosedView'] = ac
    if n == 62: d['atSideView'] = KA.OTHER['LIGHT (side view)']
    d['legendOnRemote'] = lg
    d['underCover'] = (ac is None and n != 62)
    if n in (59, 60, 62, 64):
        d['nameSrc'] = 'lettered beside the number on the key-number drawing; this key is not in the code tables'
    keys.append(d)
key_arr = {
    'pdfPage': 86, 'manualPage': 100, 'title': 'Key arrangement', 'titleBbox': [1700, 300, 480, 60],
    'bbox': [255, 300, 2010, 1760],
    'description': X.KEYARR_DESC,
    'views': [{'id': 'closed', 'name': 'Front view, cover closed', 'bbox': [262, 405, 462, 1570]},
              {'id': 'open', 'name': 'Front view, cover open', 'bbox': [755, 405, 520, 1600]},
              {'id': 'side', 'name': 'Right-hand side view', 'bbox': [1300, 410, 150, 1560]},
              {'id': 'numbers', 'name': 'Key-number drawing (cover open) with LED points and switch names', 'bbox': [1500, 405, 770, 1640]}],
    'keys': keys,
    'keyNumbersNotUsed': [61, 63],
    'switches': X.switches(KA),
    'ledPoints': X.led_points(KA),
    'indicator': {'name': 'TRANSMIT INDICATOR', 'at': KA.OTHER['TRANSMIT INDICATOR'], 'atOpenView': KA.OTHER['TRANSMIT/LEARN (open view)'],
                  'atClosedView': KA.OTHER['TRANSMIT (closed view)'],
                  'legendOnRemote': 'TRANSMIT (cover closed) / TRANSMIT /LEARN (cover open)'},
    'notes': [{'src': src(86, [1770, 1990, 360, 50]), 'text': 'ZXX : LED point', 'plain': 'Every label that starts with Z on the key-number drawing (Z1 to Z19) marks a place where a small lamp (LED) lights the keys from behind.', 'bbox': [1770, 1990, 360, 50]}],
    'annotations': X.KEYARR_ANN,
    'src': src(86, [255, 300, 2010, 1760]),
}

# =============================================================================================== fixed codes
rows = []
for n in range(1, 59):
    left = n <= 30
    y = (T.Y86L if left else T.Y86R)(n)
    r = {'key': n, 'name': T.NAME[n], 'codes': dict(zip(T.FIXED_COLS, T.FIXED[n])), 'src': src(86, T.rowbox(T.X86L if left else T.X86R, y))}
    if n == 28:
        r['uncertain'] = True
        r['note'] = 'PARAMETER/A is printed 7D-82-00, while SET MENU/A is 7A-85-00. Every other key from 28 to 46 has the same code in both SW 1 positions and 7A-85-00 fits the tape-deck series 7A-85-00…07, so 7D-82-00 is very probably a misprint for 7A-85-00. The cell is transcribed as printed.'
    rows.append(r)
fixed = {
    'pdfPage': 86, 'manualPage': 100, 'title': 'List of the fixed code', 'titleBbox': [250, 2180, 520, 55],
    'columns': ['Key No.', 'SW 1 / SW 2 (key name)'] + T.FIXED_COLS,
    'columnHeads': {'row1': ['Key No.', 'SW 1', 'SET MENU', 'PARAMETER'], 'row2': ['', 'SW 2', 'A', 'B', 'C', 'A', 'B', 'C']},
    'columnDefs': [{'id': c, 'sw1': c.split('/')[0], 'sw2': c.split('/')[1]} for c in T.FIXED_COLS],
    'layout': 'Two tables side by side: keys 1-30 on the left, keys 31-58 on the right, with identical column heads.',
    'tableBboxes': [[252, 2262, 995, 985], [1283, 2262, 990, 895]],
    'rows': rows,
    'legend': [{'code': '-', 'meaning': 'No fixed code for this key in this switch position (the key sends something here only if a code has been learned).', 'kind': 'derived', 'basis': 'comparison with the LEARN column on pdfPage 87 and the action list', 'confidence': 'high'}],
    'codeFormat': X.CODE_FORMAT,
    'codeFamilies': X.CODE_FAMILIES,
    'notes': X.FIXED_NOTES,
    'src': src(86, [245, 2180, 2035, 1075]),
}

# =============================================================================================== learning / macro
rows = []
for n in range(1, 59):
    left = n <= 30
    y = (T.Y87LM_L if left else T.Y87LM_R)(n)
    rows.append({'key': n, 'name': T.NAME[n], 'learn': T.LEARN(n), 'macro': T.MACRO(n), 'src': src(87, T.rowbox(T.X87LM_L if left else T.X87LM_R, y))})
learning = {
    'pdfPage': 87, 'manualPage': 101, 'title': 'Learning and macro key', 'titleBbox': [228, 415, 600, 55],
    'columns': ['Key No.', 'NAME', 'LEARN', 'MACRO'],
    'layout': 'Two tables side by side: keys 1-30 on the left, keys 31-58 on the right (the right table ends with two empty rows).',
    'tableBboxes': [[238, 497, 524, 955], [787, 497, 517, 955]],
    'rows': rows,
    'legend': X.LEARN_LEGEND,
    'legendBbox': [1350, 490, 920, 530],
    'summary': X.LEARN_SUMMARY,
    'src': src(87, [228, 415, 2050, 1045]),
}

# =============================================================================================== key actions
rows = []
for n in range(1, 59):
    left = n <= 30
    y = (T.Y87A_L if left else T.Y87A_R)(n)
    r = {'key': n, 'name': T.NAME[n], 'cells': dict(zip(T.ACT_COLS, T.ACTION[n])), 'src': src(87, T.rowbox(T.X87A_L if left else T.X87A_R, y))}
    if n == 41:
        r['uncertain'] = True
        r['note'] = 'OPEN/A is printed AS (fixed code + lighting), but the fixed-code list (pdfPage 86) has no code for key 41 in position A. The neighbouring row 42 is printed NS; the two cells look exchanged. Transcribed as printed.'
    if n == 42:
        r['uncertain'] = True
        r['note'] = 'OPEN/A is printed NS (lighting only), but the fixed-code list (pdfPage 86) gives key 42 the code 7A-85-0C in position A. The neighbouring row 41 is printed AS; the two cells look exchanged. Transcribed as printed.'
    rows.append(r)
actions = {
    'pdfPage': 87, 'manualPage': 101, 'title': 'The list of action when each key is pushed.', 'titleBbox': [226, 1628, 1020, 55],
    'columns': ['Key No.', 'SW 1 / SW 2 / SW 3 (key name)'] + T.ACT_COLS,
    'columnHeads': {'row1': ['', '', 'Cover OPEN', 'Cover CLOSE'], 'row2': ['', 'SW 1', "Don't care", "Don't care"],
                    'row3': ['Key No.', 'SW 2', 'A', 'B', 'C', "Don't care"], 'row4': ['', 'SW 3', "Don't care", 'OFF', 'QUICK', 'SLOW']},
    'columnDefs': [{'id': 'OPEN/A', 'cover': 'OPEN', 'sw1': "Don't care", 'sw2': 'A', 'sw3': "Don't care"},
                   {'id': 'OPEN/B', 'cover': 'OPEN', 'sw1': "Don't care", 'sw2': 'B', 'sw3': "Don't care"},
                   {'id': 'OPEN/C', 'cover': 'OPEN', 'sw1': "Don't care", 'sw2': 'C', 'sw3': "Don't care"},
                   {'id': 'CLOSE/OFF', 'cover': 'CLOSE', 'sw1': "Don't care", 'sw2': "Don't care", 'sw3': 'OFF'},
                   {'id': 'CLOSE/QUICK', 'cover': 'CLOSE', 'sw1': "Don't care", 'sw2': "Don't care", 'sw3': 'QUICK'},
                   {'id': 'CLOSE/SLOW', 'cover': 'CLOSE', 'sw1': "Don't care", 'sw2': "Don't care", 'sw3': 'SLOW'}],
    'layout': 'Two tables side by side: keys 1-30 on the left, keys 31-58 on the right (the right table ends with two empty rows).',
    'tableBboxes': [[240, 1697, 970, 1018], [1258, 1697, 973, 1018]],
    'rows': rows,
    'legend': [{'code': c, 'meaning': m, 'plain': X.ACTION_PLAIN[c]} for c, m in T.ACTION_LEGEND] +
              [{'code': '-', 'meaning': '(not in the printed legend)', 'plain': 'Nothing happens: these keys are under the cover and cannot be pressed while it is closed.', 'kind': 'derived', 'basis': 'only keys that sit under the cover carry a dash in the Cover CLOSE columns', 'confidence': 'high'}],
    'legendBbox': [226, 2738, 1140, 440],
    'summary': X.ACTION_SUMMARY,
    'src': src(87, [226, 1628, 2010, 1550]),
}

# =============================================================================================== lighting point
def leds(txt): return [t.strip() for t in txt.split(',')]
rows_o = []
for n in T.LIGHT_OPEN_ORDER:
    p = T.LIGHT_OPEN[n]
    rows_o.append({'key': n, 'name': T.NAME[n], 'printed': dict(zip('ABC', p)), 'leds': {k: leds(v) for k, v in zip('ABC', p)},
                   'src': src(88, T.rowbox(T.X88LO, T.Y88LO[n]))})
def parse_close(txt):
    out = []
    for part in txt.split(','):
        led, cond = [s.strip() for s in part.split(':')]
        out.append({'led': led, 'condition': cond})
    return out
rows_c = []
for n in T.LIGHT_CLOSE_ORDER:
    if n in T.LIGHT_CLOSE:
        r = {'key': n, 'name': T.NAME[n], 'printed': T.LIGHT_CLOSE[n], 'leds': parse_close(T.LIGHT_CLOSE[n]), 'src': src(88, T.rowbox(T.X88LC, T.Y88LC[n]))}
        if n == 2:
            r['uncertain'] = True
            r['note'] = 'The first LED is printed Z1 for the CD key. Every other row starts with the LED of its own key (Z3 for TUNER, Z4 for VCR 1 …) and the Cover OPEN table gives Z2 for CD, so Z1 is very probably a misprint for Z2. Transcribed as printed.'
    else:
        r = {'key': n, 'name': T.NAME[n], 'printed': T.LIGHT_CLOSE_MERGED, 'mergedCell': True,
             'plain': 'The control ring uses the same lighting as the selected source. In TAPE mode, it lights as it does when you press TAPE.', 'src': src(88, T.rowbox(T.X88LC, T.Y88LC[n]))}
    rows_c.append(r)
lighting = {
    'pdfPage': 88, 'manualPage': 102, 'title': 'Lighting point', 'titleBbox': [258, 405, 340, 55],
    'intro': X.LIGHT_INTRO,
    'columns': ['cover', 'Key No.', 'key name', 'lighting'],
    'rows': [dict(cover=cover, **row) for cover, table in (('OPEN', rows_o), ('CLOSE', rows_c)) for row in table],
    'coverOpen': {
        'columns': ['Key No.', 'COVER / SW 1 / SW 3 / SW 2 (key name)', 'A', 'B', 'C'],
        'columnHeads': {'row1': ['', 'COVER', 'OPEN'], 'row2': ['Key No.', 'SW 1', "Don't care."], 'row3': ['', 'SW 3', "Don't care."], 'row4': ['', 'SW 2', 'A', 'B', 'C']},
        'bbox': [266, 488, 568, 1055], 'rows': rows_o},
    'coverClose': {
        'columns': ['Key No.', 'COVER / SW 1 / SW 3 / SW 2 (key name)', 'lighting'],
        'columnHeads': {'row1': ['', 'COVER', 'CLOSE'], 'row2': ['Key No.', 'SW 1', "Don't care."], 'row3': ['', 'SW 3', "Don't care."], 'row4': ['', 'SW 2', "Don't care."]},
        'bbox': [882, 488, 817, 603], 'rows': rows_c,
        'mergedCellNote': 'Keys 17–20 share one cell that spans their four rows.',
        'mergedCellSrc': src(88, [1110, 967, 589, 123]),},
    'legend': [{'text': 'Detail : ○ ---------- Lighting on.', 'plain': 'A circle after an LED name means: this LED lights.'},
               {'text': 'K××-Y ------ Lighting on if the key, that is key No. ×× and SW2-Y, has been learned.',
                'plain': 'A code such as K28-B after an LED name means: this LED lights only if a code has been learned on key No. 28 with slide switch SW 2 in position B. (No learned code, no light.)'}],
    'legendBbox': [872, 1090, 830, 110],
    'summary': X.LIGHT_SUMMARY,
    'src': src(88, [258, 405, 1450, 1150]),
}

# =============================================================================================== control transmission
ct = {
    'pdfPage': 88, 'manualPage': 102, 'title': 'Control transmission', 'titleBbox': [258, 1680, 560, 55],
    'text': 'The unit transmits the code of the mode set by pushing one of 4 keys (OPERATION CONTROL keys) shown below.\nThe codes of every mode are the code setting key No. shown below.\n(The code is fixed code or learned signal in case of finishing learning. If the key has no code and no learning, the unit transmits no code.)',
    'textBbox': [258, 1735, 1200, 250],
    'plain': X.CT_PLAIN,
    'table': {'columns': ['Key No.', 'NAME'] + T.CT_COLS, 'bbox': [265, 2010, 1056, 177],
              'columnNote': 'The nine columns are the sources ("modes") listed for the closed-cover control ring. The column printed DVD/VCR3 is the DVD/VCR 3 key.',
              'rows': [{'key': n, 'name': T.NAME[n], 'cells': dict(zip(T.CT_COLS, T.CT[n])), 'src': src(88, T.rowbox(T.X88CT, T.Y88CT[n]))} for n in (17, 18, 19, 20)]},
    'legend': [{'text': 'Detail : K ××-Y  (×× = Key No., Y = The position of SW2)',
                'plain': 'K28-A means: send whatever key No. 28 would send with slide switch SW 2 in position A. The slide switch itself does not have to be in that position; the remote picks the position that belongs to the source.'}],
    'legendBbox': [258, 2195, 420, 105],
    'explain': X.CT_EXPLAIN,
    'src': src(88, [258, 1680, 1200, 620]),
}

# =============================================================================================== all key lighting
akl = {
    'pdfPage': 88, 'manualPage': 102, 'title': 'All key lighting', 'titleBbox': [255, 2382, 400, 55],
    'text': 'If the LIGHT key (Key No. 62) is pushed, the LED lights as shown below.\nIf the LIGHT key (Key No. 62) is pushed again during lighting of the LED, the LED turns off.',
    'textBbox': [255, 2440, 840, 205],
    'plain': 'Press the LIGHT key on the side of the remote (key No. 62) and the key lighting comes on. Press it again while the lights are on and they go out. With the cover open all nineteen LEDs (Z1 to Z19) light; with the cover closed only Z1 to Z16 light, because Z17, Z18 and Z19 sit under the cover.',
    'table': {'columns': ['COVER', 'OPEN', 'CLOSE'], 'bbox': [421, 2674, 413, 101],
              'rows': [{'label': 'Lighting LED', 'cells': {'OPEN': 'Z1 ~ Z19', 'CLOSE': 'Z1 ~ Z16'}, 'src': src(88, [421, 2738, 413, 37])}]},
    'explain': {'text': 'How long the lighting stays on by itself is not stated in the service manual.', 'kind': 'derived', 'basis': 'absence of any time value on pdfPages 85-88', 'confidence': 'high'},
    'src': src(88, [255, 2382, 840, 400]),
}

# =============================================================================================== macro transmission
mt = {
    'pdfPage': 88, 'manualPage': 102, 'title': 'MACRO transmission', 'titleBbox': [1250, 2382, 520, 55],
    'text': 'Transmission code of initial setting is shown below. (key No.)\nEach transmission code is the fixed or learning code.',
    'textBbox': [1250, 2440, 990, 100],
    'plain': X.MT_PLAIN,
    'table': {'columns': ['Key No.', 'COVER / SW 1 / SW 2 / SW 3 / MACRO order (key name)', '1', '2', '3', '4', '5', '6', '7'],
              'columnHeads': {'row1': ['', 'COVER', 'CLOSE'], 'row2': ['', 'SW 1', "Don't care."], 'row3': ['Key No.', 'SW 2', "Don't care."],
                              'row4': ['', 'SW 3', 'QUICK or SLOW'], 'row5': ['', 'MACRO order', '1', '2', '3', '4', '5', '6', '7']},
              'bbox': [1414, 2566, 643, 545],
              'rows': [{'key': n, 'name': T.NAME[n], 'order': T.MT[n], 'steps': [s for s in T.MT[n] if s != T.ND],
                        'plain': X.MT_ROW_PLAIN[n], 'src': src(88, T.rowbox(T.X88MT, T.Y88MT[n]))} for n in T.MT_ORDER]},
    'legend': [{'text': 'Detail : K ××-Y  (×× = Key No., Y = The position of SW2)',
                'plain': 'K13 = the code of key No. 13. K28-A = the code key No. 28 sends with SW 2 in position A.'}],
    'legendBbox': [1418, 3125, 500, 100],
    'explain': X.MT_EXPLAIN,
    'src': src(88, [1250, 2382, 990, 850]),
}

# =============================================================================================== exploded view + parts
ev = {
    'pdfPage': 89, 'manualPage': 103, 'title': '■ EXPLODED VIEW', 'titleBbox': [225, 295, 580, 60],
    'bbox': [480, 380, 1500, 1730],
    'description': X.EV_DESC,
    'balloons': [{'ref': r, 'at': at} for r, at in T.BALLOONS],
    'balloonNote': 'Ref. No. 5 (GUIDE PIN) is ballooned twice: one at each end of the hinge pin.',
    'gridRefs': {'cols': 'A-E', 'rows': '1-7'},
    'src': src(89, [480, 380, 1500, 1730]),
}
parts = []
for ref, pn, desc, d2, rem, new, y in T.PARTS:
    d = {'ref': ref, 'partNo': pn, 'desc': desc}
    if d2: d['desc2'] = d2
    d['remarks'] = rem
    d['markets'] = None
    d['new'] = new
    d['isAssembly'] = ref is None
    d['explain'] = X.PART_EXPLAIN[pn]
    d['src'] = [89, 300, y - 25, 1860, 50]
    parts.append(d)
parts_meta = {
    'columns': ['Ref. No.', 'PART NO.', 'Description', 'Remarks', 'Markets'],
    'bbox': [344, 2435, 1811, 531],
    'footnote': {'text': '* New Parts', 'plain': 'A star in front of a row marks a new part.', 'bbox': [340, 2985, 180, 40]},
    'notes': [{'text': 'The Description column has a second sub-column (model code, A/B, screw size); it is stored as desc2. The Markets column is empty on every row: the table supplies no market-specific applicability.',
               'kind': 'derived', 'basis': 'pdfPage 89 table', 'confidence': 'high'},
              {'text': 'Only the case parts are listed. For the handset electronics the diagram gives component markings, while this order table lists the complete assembly VZ338400 and seven mechanical items.',
               'kind': 'derived', 'basis': 'pdfPage 89 lists 7 mechanical parts only; pdfPages 62-78 (electrical parts list) contain no remote-control section', 'confidence': 'medium'}],
    'src': src(89, [300, 2435, 1860, 600]),
}

doc = {
    '_doc': X.DOC,
    '_task': 'T21',
    '_pages': [85, 86, 87, 88, 89],
    'model': model,
    'overview': X.OVERVIEW,
    'schematic': schematic,
    'keyArrangement': key_arr,
    'fixedCodes': fixed,
    'learningMacro': learning,
    'keyActions': actions,
    'lightingPoint': lighting,
    'controlTransmission': ct,
    'allKeyLighting': akl,
    'macroTransmission': mt,
    'explodedView': ev,
    'partsTable': parts_meta,
    'parts': parts,
    'discrepancies': X.DISCREPANCIES,
    'crossReferences': X.CROSS_REFERENCES,
    'stats': {
        'keysInTables': 58, 'keysOnKeyDrawing': len(keys), 'keyContactsOnSchematic': len(G.KEYS),
        'fixedCodeRows': 58, 'fixedCodeCells': 58 * 6, 'learningMacroRows': 58, 'keyActionRows': 58, 'keyActionCells': 58 * 6,
        'lightingOpenRows': len(rows_o), 'lightingCloseRows': len(rows_c), 'controlTransmissionRows': 4, 'macroRows': len(T.MT_ORDER),
        'partsRows': len(parts), 'balloons': len(T.BALLOONS), 'allKeyLightingRows': len(akl['table']['rows']), 'schematicComponents': len(C), 'ic1Pins': len(pins),
    },
}
for component in C:
    component['src'] = src(85)
    if 'role' in component:
        component['roleProvenance'] = D('Connections and reference designators on the schematic.')
for ic in schematic['ics']:
    ic['src'] = src(85, ic['bbox'])
    ic['functionProvenance'] = D('Connections and pin labels on the schematic.')
for region in regions:
    for component in region['keyComponents']:
        component['src'] = src(85)
for control in keys:
    control['src'] = src(86)
for balloon in ev['balloons']:
    balloon['src'] = src(89)
for record in (fixed, learning, actions, lighting, ct, mt):
    for item in record['legend']:
        item.setdefault('src', src(record['pdfPage'], record.get('legendBbox')))

out = '/Users/karan-vijayakumar/Downloads/dsp-a1/data/manual/remote.json'
with open(out, 'w', encoding='utf-8') as output:
    json.dump(doc, output, ensure_ascii=False, indent=2)
    output.write('\n')
with open(out, encoding='utf-8') as output:
    json.load(output)
print('wrote', out, os.path.getsize(out), 'bytes'); print(json.dumps(doc['stats']))

# overlay files for checking row boxes
tmp = HERE + '/'
for page, name, items in (
    (86, 'fx', [{'label': str(r['key']), 'bbox': r['src']['bbox']} for r in fixed['rows']] + [{'label': 't', 'bbox': b} for b in fixed['tableBboxes']] + [{'label': 'title', 'bbox': fixed['titleBbox']}]),
    (87, 'lm', [{'label': str(r['key']), 'bbox': r['src']['bbox']} for r in learning['rows']] + [{'label': 't', 'bbox': b} for b in learning['tableBboxes']] + [{'label': 'legend', 'bbox': learning['legendBbox']}, {'label': 'title', 'bbox': learning['titleBbox']}]),
    (87, 'act', [{'label': str(r['key']), 'bbox': r['src']['bbox']} for r in actions['rows']] + [{'label': 't', 'bbox': b} for b in actions['tableBboxes']] + [{'label': 'legend', 'bbox': actions['legendBbox']}, {'label': 'title', 'bbox': actions['titleBbox']}]),
    (88, 'lp', [{'label': str(r['key']), 'bbox': r['src']['bbox']} for r in rows_o + rows_c] + [{'label': 'tO', 'bbox': lighting['coverOpen']['bbox']}, {'label': 'tC', 'bbox': lighting['coverClose']['bbox']}, {'label': 'legend', 'bbox': lighting['legendBbox']}, {'label': 'title', 'bbox': lighting['titleBbox']}]),
    (88, 'low', [{'label': str(r['key']), 'bbox': r['src']['bbox']} for r in ct['table']['rows'] + mt['table']['rows']] +
                [{'label': 'ct', 'bbox': ct['table']['bbox']}, {'label': 'ctText', 'bbox': ct['textBbox']}, {'label': 'ctTitle', 'bbox': ct['titleBbox']}, {'label': 'ctLeg', 'bbox': ct['legendBbox']},
                 {'label': 'akl', 'bbox': akl['table']['bbox']}, {'label': 'aklText', 'bbox': akl['textBbox']}, {'label': 'aklTitle', 'bbox': akl['titleBbox']}, {'label': 'aklRow', 'bbox': akl['table']['rows'][0]['src']['bbox']},
                 {'label': 'mt', 'bbox': mt['table']['bbox']}, {'label': 'mtText', 'bbox': mt['textBbox']}, {'label': 'mtTitle', 'bbox': mt['titleBbox']}, {'label': 'mtLeg', 'bbox': mt['legendBbox']}]),
    (89, 'p89', [{'label': b['ref'], 'at': b['at']} for b in ev['balloons']] + [{'label': p['ref'] or 'assy', 'bbox': p['src'][1:]} for p in parts] +
                [{'label': 'view', 'bbox': ev['bbox']}, {'label': 'table', 'bbox': parts_meta['bbox']}, {'label': 'fn', 'bbox': parts_meta['footnote']['bbox']}, {'label': 'title', 'bbox': ev['titleBbox']}]),
):
    json.dump(items, open(tmp + 'T21-ovt-%s.json' % name, 'w'))
