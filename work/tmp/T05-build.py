#!/usr/bin/env python3
"""T05: build data/manual/ics-a.json (IC data part A: main CPU, sub CPU, CDSP).

Every table row below was typed from the 300-dpi page images (pdfPage 25-31) and proofread against
them; row boxes come from the detected table rules (work/tmp/T05-rows.json).
"""
import json, os, sys
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
sys.path.insert(0, os.path.join(ROOT, 'work', 'tmp'))
ROWS = json.load(open(os.path.join(ROOT, 'work/tmp/T05-rows.json')))


def lin(a, b, n):
    return [round(a + (b - a) * i / (n - 1)) for i in range(n)]


def row_box(page, idx):
    """bbox of table row idx (1 = first data row) on a page, from the detected rules."""
    r = ROWS[str(page)]
    x0, x1 = r['vx'][0], r['vx'][-1]
    y0, y1 = r['hy'][idx], r['hy'][idx + 1]
    return [page, x0, y0, x1 - x0, y1 - y0]


def split_box(page, i0, n, k):
    """k-th (0-based) of n equal sub-rows inside rule interval i0 (rows whose rules do not span the table)."""
    r = ROWS[str(page)]
    x0, x1 = r['vx'][0], r['vx'][-1]
    y0, y1 = r['hy'][i0], r['hy'][i0 + 1]
    h = (y1 - y0) / n
    return [page, x0, round(y0 + k * h), x1 - x0, round(h)]


D = '---'      # printed as three short dashes in the Power On / Power Off / Backup columns
NU = 'Not used; tied to ground (0 V).'

# ---------------------------------------------------------------------------------------------
# IC1 (P.C.B. FUNCTION) HD64F3337YF16, main CPU
# (pin, terminal, [overbarred parts], port, portOverbar, portName, portNameOverbar, function, on, off, backup)
# ---------------------------------------------------------------------------------------------
MAIN = [
    (1, 'RES', ['RES'], 'RES', True, 'Reset', False, 'Reset', D, D, D),
    (2, 'XTAL', [], 'XTAL', False, 'Oscillator', False, 'Oscillator : 8MHz', D, D, D),
    (3, 'EXTAL', [], 'EXTAL', False, 'Oscillator', False, 'Oscillator : 8MHz', D, D, D),
    (4, 'MD1', [], 'MD1', False, 'CPU mode', False, 'Normal : 5V', D, D, D),
    (5, 'MD0', [], 'MD0', False, 'CPU mode', False, 'Normal : 5V', D, D, D),
    (6, 'NMI', ['NMI'], 'NMI', True, 'NMI Interrupt', False, 'Not used (5V)', D, D, D),
    (7, 'STBY/FVpp', ['STBY'], 'STBY', True, 'Standby', False, 'Not used (5V)', D, D, D),
    (8, 'Vcc', [], 'Vcc', False, '+5BU', False, 'Power supply', D, D, D),
    (9, 'P52/SCK0', [], 'SCK0', False, 'CLK', False, 'COM: CLOCK', 'O', 'OL', 'OL'),
    (10, 'P51/RxD0', [], 'RxD0', False, 'STM', False, 'COM: RXD', 'I', 'I', 'OL'),
    (11, 'P50/TxD0', [], 'TxD0', False, 'MTS', False, 'COM: TXD', 'O', 'OL', 'OL'),
    (12, 'Vss', [], 'Vss', False, 'Ground', False, '0V', D, D, D),
    (13, 'P97/SDA', [], 'P97', False, 'MRQ', True, 'COM: O-STROBE', 'O', 'OL', 'OL'),
    (14, 'P96/Ø', [], 'P96', False, '', False, 'Not used (0V)', 'I', 'I', 'HiZ'),
    (15, 'P95', [], 'P95', False, 'SBR', True, 'Sub CPU reset', 'O', 'OL', 'OL'),
    (16, 'P94', [], 'P94', False, 'FLR', True, 'FL driver reset', 'O', 'OL', 'OL'),
    (17, 'P93', [], 'P93', False, 'PSW', False, 'Power SW detect', 'I', 'I', 'OL'),
    (18, 'P92/IRQ0', ['IRQ0'], 'IRQ0', False, 'PDT', False, 'Power detect', 'I', 'I', 'OL'),
    (19, 'P91/IRQ1', ['IRQ1'], 'IRQ1', False, 'REM', False, 'Remocon in', 'I', 'I', 'OL'),
    (20, 'P90/IRQ2/ADTRG', ['IRQ2', 'ADTRG'], 'IRQ2', False, 'SRQ', True, 'Strobe from Sub CPU', 'I', 'I', 'OL'),
    (21, 'P60/FTCI/KEYIN0', ['KEYIN0'], 'P60', False, 'IPA', False, 'I-SEL. encoder in A', 'I', 'I', 'OL'),
    (22, 'P61/FTOA/KEYIN1', ['KEYIN1'], 'P61', False, 'IPB', False, 'I-SEL. encoder in B', 'I', 'I', 'OL'),
    (23, 'P62/FTIA/KEYIN2', ['KEYIN2'], 'P62', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (24, 'P63/FTIB/KEYIN3', ['KEYIN3'], 'P63', False, 'VUP(volume)', False, 'Stop : HI, Up : LO, Down : HI', 'O', 'OL', 'OL'),
    (25, 'P64/FTIC/KEYIN4', ['KEYIN4'], 'P64', False, 'VDN(volume)', False, 'Stop : HI, Up : HI, Down : LO', 'O', 'OL', 'OL'),
    (26, 'P65/FTID/KEYIN5', ['KEYIN5'], 'P65', False, 'VIND', False, 'Volume LED', 'O', 'OL', 'OL'),
    (27, 'P66/FTOB/KEYIN6/IRQ6', ['KEYIN6', 'IRQ6'], 'IRQ6', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (28, 'P67/IRQ7/KEYIN7', ['IRQ7', 'KEYIN7'], 'IRQ7', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (29, 'Avcc', [], 'Avcc', False, '+5M', False, 'Power supply for AD', D, D, D),
    (30, 'P70/AN0', [], 'AN0', False, 'PRV', False, 'Power supply error detect', 'I', 'I', 'HiZ'),
    (31, 'P71/AN1', [], 'AN1', False, 'PRD', False, 'Power amplifier output DC detect', 'I', 'I', 'HiZ'),
    (32, 'P72/AN2', [], 'AN2', False, 'KEY', False, 'Key scan', 'I', 'I', 'HiZ'),
    (33, 'P73/AN3', [], 'AN3', False, 'REC', False, 'Rec out selector posision detect', 'I', 'I', 'HiZ'),
    (34, 'P74/AN4', [], 'AN4', False, 'THM', False, 'Radiator temperature detect', 'I', 'I', 'HiZ'),
    (35, 'P75/AN5', [], 'AN5', False, '', False, 'Not used (0V)', '', '', 'HiZ'),
    (36, 'P76/AN6/DA0', [], 'AN6', False, '', False, 'Not used (0V)', '', '', 'HiZ'),
    (37, 'P77/AN7/DA1', [], 'DA1', False, 'FAN', False, 'DAC output for Fan drive', 'O', 'OL', 'HiZ'),
    (38, 'Avss', [], 'Avss', False, 'Ground', False, 'Ground for AD', D, D, D),
    (39, 'P40/TMCI0', [], 'P40', False, 'HMT', True, 'Head phones mute', 'O', 'OL', 'OL'),
    (40, 'P41/TMO0', [], 'P41', False, 'HPI', True, 'Head phones detect', 'I', 'I', 'OL'),
    (41, 'P42/TMRI0', [], 'P42', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (42, 'P43/TMCI1', [], 'P43', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (43, 'P44/TMO1', [], 'P44', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (44, 'P45/TMRI1', [], 'P45', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (45, 'P46/PW0', [], 'P46', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (46, 'P47/PW1', [], 'P47', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (47, 'Vcc', [], 'Vcc', False, '+5BU', False, 'Power supply', D, D, D),
    (48, 'P27', [], 'P27', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (49, 'P26', [], 'P26', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (50, 'P25', [], 'P25', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (51, 'P24', [], 'P24', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (52, 'P23', [], 'P23', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (53, 'P22', [], 'P22', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (54, 'P21', [], 'P21', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (55, 'P20', [], 'P20', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (56, 'Vss', [], 'Vss', False, 'Ground', False, '0V', D, D, D),
    (57, 'P17', [], 'P17', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (58, 'P16', [], 'P16', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (59, 'P15', [], 'P15', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (60, 'P14', [], 'P14', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (61, 'P13', [], 'P13', False, '', False, 'Not used (0V)', '', '', 'OL'),
    (62, 'P12', [], 'P12', False, 'EX/AT', False, 'SPI : FIXED/AUTO (H/L)', 'I', 'I', 'OL'),
    (63, 'P11', [], 'P11', False, 'INP/N', False, 'SPI : PAL/NTSC (H/L)', 'I', 'I', 'OL'),
    (64, 'P10', [], 'P10', False, 'RP/N', False, 'R model  PAL/NTSC SW detect', 'I', 'I', 'OL'),
    (65, 'P30', [], 'P30', False, 'PRI', False, 'Power amplifier excess current detect', 'I', 'I', 'OL'),
    (66, 'P31', [], 'P31', False, 'FMT', True, 'Full mute', 'O', 'OL', 'OL'),
    (67, 'P32', [], 'P32', False, 'MLV', True, 'Main level : 0dB/-10dB(H/L)', 'O', 'OL', 'OL'),
    (68, 'P33', [], 'P33', False, 'SRY', False, 'Speaker relay', 'O', 'OL', 'OL'),
    (69, 'P34', [], 'P34', False, 'PRY', False, 'Power relay', 'O', 'OL', 'OL'),
    (70, 'P35', [], 'P35', False, 'CET', False, 'CE: TC9273N/TC9162AN', 'O', 'OL', 'OL'),
    (71, 'P36', [], 'P36', False, 'CEL1', False, 'CE: LC7824/LC75710NE/LC7535', 'O', 'OL', 'OL'),
    (72, 'P37', [], 'P37', False, 'CEL2', False, 'CE: LC75710NE/LC78213....', 'O', 'OL', 'OL'),
    (73, 'Vss', [], 'Vss', False, 'Ground', False, '0V', D, D, D),
    (74, 'P80', [], 'P80', False, 'SCK', False, 'External clock', 'O', 'OL', 'OL'),
    (75, 'P81', [], 'P81', False, 'SDT', False, 'External data', 'O', 'OL', 'OL'),
    (76, 'P82', [], 'P82', False, 'CES', False, 'CE: M35013', 'O', 'OL', 'OL'),
    (77, 'P83', [], 'P83', False, 'E/I', False, 'Video Sync : External/Internal(H/L)', 'O', 'OL', 'OL'),
    (78, 'P84/IRQ3/TxD1', ['IRQ3'], 'TxD1', False, 'Programboot', False, 'Data transfer', 'O', 'OL', 'OL'),
    (79, 'P85/IRQ4/RxD1', ['IRQ4'], 'RxD1', False, 'Programboot', False, 'Data receive', 'I', 'I', 'OL'),
    (80, 'P86/SCK1/IRQ5/SCL', ['IRQ5'], 'IRQ5', False, 'VSY', False, 'V-sync detect', 'I', 'I', 'OL'),
]

# Package-drawing labels on pdfPage 25 (subscripts written inline): pin -> (label, [overbarred parts])
MAIN_DRAW = {
    1: ('RES', ['RES']), 2: ('XTAL', []), 3: ('EXTAL', []), 4: ('MD1', []), 5: ('MD0', []), 6: ('NMI', ['NMI']),
    7: ('STBY/FVPP', ['STBY']), 8: ('Vcc', []), 9: ('SCK0/P52', []), 10: ('RxD0/P51', []), 11: ('TxD0/P50', []),
    12: ('Vss', []), 13: ('WAIT/SDA/P97', ['WAIT']), 14: ('Ø/P96', []), 15: ('AS/P95', ['AS']), 16: ('WR/P94', ['WR']),
    17: ('RD/P93', ['RD']), 18: ('IRQ0/P92', ['IRQ0']), 19: ('IRQ1/EIOW/P91', ['IRQ1', 'EIOW']),
    20: ('ADTRG/IRQ2/ECS2/P90', ['ADTRG', 'IRQ2', 'ECS2']),
    21: ('KEYIN0/FTCI/P60', ['KEYIN0']), 22: ('KEYIN1/FTOA/P61', ['KEYIN1']), 23: ('KEYIN2/FTIA/P62', ['KEYIN2']),
    24: ('KEYIN3/FTIB/P63', ['KEYIN3']), 25: ('KEYIN4/FTIC/P64', ['KEYIN4']), 26: ('KEYIN5/FTID/P65', ['KEYIN5']),
    27: ('FTOB/KEYIN6/IRQ6/P66', ['KEYIN6', 'IRQ6']), 28: ('KEYIN7/IRQ7/P67', ['KEYIN7', 'IRQ7']), 29: ('AVcc', []),
    30: ('AN0/P70', []), 31: ('AN1/P71', []), 32: ('AN2/P72', []), 33: ('AN3/P73', []), 34: ('AN4/P74', []),
    35: ('AN5/P75', []), 36: ('AN6/DA0/P76', []), 37: ('AN7/DA1/P77', []), 38: ('AVss', []), 39: ('TMCI0/P40', []),
    40: ('TMO0/P41', []),
    41: ('P42/TMRI0', []), 42: ('P43/TMCI1/HIRQ11', []), 43: ('P44/TMO1/HIRQ1', []), 44: ('P45/TMRI1/HIRQ12', []),
    45: ('P46/PW0', []), 46: ('P47/PW1', []), 47: ('Vcc', []), 48: ('P27/A15', []), 49: ('P26/A14', []),
    50: ('P25/A13', []), 51: ('P24/A12', []), 52: ('P23/A11', []), 53: ('P22/A10', []), 54: ('P21/A9', []),
    55: ('P20/A8', []), 56: ('Vss', []), 57: ('P17/A7', []), 58: ('P16/A6', []), 59: ('P15/A5', []), 60: ('P14/A4', []),
    61: ('P13/A3', []), 62: ('P12/A2', []), 63: ('P11/A1', []), 64: ('P10/A0', []),
    65: ('P30/HDB0/D0', []), 66: ('P31/HDB1/D1', []), 67: ('P32/HDB2/D2', []), 68: ('P33/HDB3/D3', []),
    69: ('P34/HDB4/D4', []), 70: ('P35/HDB5/D5', []), 71: ('P36/HDB6/D6', []), 72: ('P37/HDB7/D7', []),
    73: ('Vss', []), 74: ('P80/HA0', []), 75: ('P81/GA20', []), 76: ('P82/CS1', ['CS1']), 77: ('P83/IOR', ['IOR']),
    78: ('P84/IOW/IRQ3/TxD1', ['IOW', 'IRQ3']), 79: ('P85/CS2/IRQ4/RxD1', ['CS2', 'IRQ4']),
    80: ('P86/IRQ5/SCK1/SCL', ['IRQ5']),
}

# Net label and DC voltage printed beside each pin of the IC1 symbol on the FUNCTION schematic (pdfPage 57).
MAIN_SCH = {
    1: ('/RES', '0'), 2: ('XTAL', '2.0'), 3: ('EXTAL', '2.2'), 4: ('MD1', '4.6'), 5: ('MD0', '4.8'), 6: ('/NMI', '4.8'),
    7: ('FVPP', '4.6'), 8: ('VCC', '4.8'), 9: ('CLK', '5.1'), 10: ('STM', '0'), 11: ('MTS', '0'), 12: ('VSS', '0'),
    13: ('/MRQ', '4.8'), 14: ('', '0'), 15: ('/SBR', '4.8'), 16: ('/FLR', '4.8'), 17: ('PSW', '0'), 18: ('PDT', '4.7'),
    19: ('REM', '4.9'), 20: ('/SRQ', '5.1'),
    21: ('IPA', '4.9'), 22: ('IPB', '4.9'), 23: ('', '0'), 24: ('VUP', '4.4'), 25: ('VDN', '4.4'), 26: ('VIND', '4.8'),
    27: ('', '0'), 28: ('', '0'), 29: ('AVCC', '4.9'), 30: ('PRV', '0.5'), 31: ('PRD', '0.4'), 32: ('KEY', '4.9'),
    33: ('REC', '2.5'), 34: ('THM', '1.3'), 35: ('', '0'), 36: ('', '0'), 37: ('FAN', '0'), 38: ('AVSS', '0'),
    39: ('/HMT', '0'), 40: ('/HPI', '4.9'),
    41: ('', '0'), 42: ('', '0'), 43: ('', '0'), 44: ('', '0'), 45: ('', '0'), 46: ('', '0'), 47: ('VCC', '4.8'),
    48: ('', '0'), 49: ('', '0'), 50: ('', '0'), 51: ('', '0'), 52: ('', '0'), 53: ('', '0'), 54: ('', '0'),
    55: ('', '0'), 56: ('VSS', '0'), 57: ('', '0'), 58: ('', '0'), 59: ('', '0'), 60: ('', '0'),
    61: ('', '0'), 62: ('EX/AT', '0'), 63: ('INP/N', '0'), 64: ('RP/N', '0'), 65: ('PRI', '0'), 66: ('/FMT', '4.8'),
    67: ('/MLV', '4.8'), 68: ('SRY', '4.8'), 69: ('PRY', '0'), 70: ('CET', '0'), 71: ('CEL1', '0'), 72: ('CEL2', '0'),
    73: ('VSS', '0'), 74: ('SCK', '0'), 75: ('SDT', '0'), 76: ('CES', '4.8'), 77: ('E/I', '0'), 78: ('TXD', '4.9'),
    79: ('RXD', '4.8'), 80: ('VSY', '0'),
}
MAIN_SCH_NOTE = {
    1: "'0' is printed beside /RES at the IC1 symbol, but the same net at the collector of reset transistor Q3 is annotated 4.8 V on the same sheet. A running CPU needs /RES high (about 5 V); treat the '0' as doubtful.",
    34: "Small print; read as 1.3 (could be 1.5). Either is inside the normal THM range of 6-40 % of 5 V.",
    69: "'0' is printed beside PRY although SRY (speaker relay) on the next pin is 4.8 V. The block diagram shows PRY driving the power relay RY101 through Q101/Q102 (NPN symbol), which implies PRY is high while the amplifier is on. Check the relay-drive polarity on the MAIN schematic before relying on this value.",
}

MAIN_EXPLAIN = {
    1: "Reset input. The reset circuit (transistor Q3 on the FUNCTION board) holds this pin low for a moment when power arrives so the CPU starts from a known state; after that it must sit high (about 5 V). If it stays low the CPU never starts and the whole amplifier is dead.",
    2: "One of the two pins of the CPU's 8 MHz clock oscillator (resonator XL1). Without this clock the CPU cannot run at all.",
    3: "The other pin of the 8 MHz clock oscillator (resonator XL1).",
    4: "Mode-select pin, tied to 5 V so the CPU runs its normal program.",
    5: "Mode-select pin, tied to 5 V so the CPU runs its normal program.",
    6: "Non-maskable interrupt input. Not used in this amplifier and tied to 5 V.",
    7: "Hardware-standby input, shared with the flash-memory programming-voltage pin (FVpp). Not used in normal operation and held at 5 V.",
    8: "Main 5 V supply of the CPU, taken from the backed-up rail +5BU. It is present whenever the amplifier is plugged in, including standby.",
    9: "Clock line of the serial link ('COM') between the main CPU and the sub CPU on the DSP board. The main CPU generates it.",
    10: "Serial data coming in from the sub CPU (STM = sub to main).",
    11: "Serial data going out to the sub CPU (MTS = main to sub).",
    12: "Ground (0 V) for the CPU.",
    13: "Request strobe to the sub CPU (active low): the main CPU pulses it when it wants to send a message over the serial link.",
    14: NU,
    15: "Reset output for the sub CPU on the DSP board (active low). The table shows it held low in standby ('Power Off: OL'), so the sub CPU and the digital audio section it controls only run while the amplifier is on.",
    16: "Reset output for the fluorescent-display driver ICs (FL DRIVER IC901, IC902), active low.",
    17: "Input that tells the CPU the front-panel power switch has been operated.",
    18: "Power-detect input (interrupt IRQ0) from the POWER DOWN DETECT circuit on the FUNCTION board. It tells the CPU whether the supply is present or collapsing, so it can shut down in an orderly way before its own 5 V disappears.",
    19: "Input from the remote-control receiver (REMOCON U901). Each button press on the remote arrives here as a burst of pulses (interrupt IRQ1).",
    20: "Request strobe from the sub CPU (active low, interrupt IRQ2): the sub CPU pulses it when it has something to send.",
    21: "Phase A signal from the INPUT SELECTOR rotary encoder. The CPU compares phases A and B to tell which way the knob was turned.",
    22: "Phase B signal from the INPUT SELECTOR rotary encoder.",
    23: NU,
    24: "'Volume up' drive for the motor that turns the volume knob. VUP and VDN both high = motor stopped; VUP low with VDN high = volume going up.",
    25: "'Volume down' drive for the volume-knob motor. Both high = stopped; VDN low with VUP high = volume going down.",
    26: "Drives the indicator LED on the volume control.",
    27: NU,
    28: NU,
    29: "5 V supply (+5M) for the CPU's analog-to-digital converter. It is also the reference for the analog readings on pins 30-34, so a wrong voltage here makes every protection reading wrong.",
    30: "Protection input, read as an analog voltage: it watches the power-supply voltages. DIAG menu 9 (AD DATA CHK) shows it as PRV in % of 5 V, normal 3 to 20. If it goes out of range the amplifier stores 'PS PRT' in its protection history and switches itself off after 2 seconds.",
    31: "Protection input, read as an analog voltage: it watches for DC (a steady voltage that would damage loudspeakers) at the power-amplifier outputs. DIAG menu 9 shows it as PRD in % of 5 V, normal 1 to 13. If it goes out of range the amplifier stores 'DC PRT' and switches itself off after about 3 seconds.",
    32: "Front-panel key input. The keys sit on a chain of resistors, so each key produces its own voltage and the CPU can tell which key is pressed from this one analog pin (DIAG menu 9 shows it as KEY in 10 % steps; 100 % = no key pressed).",
    33: "Position of the REC OUT selector, read the same way as the keys: each switch position gives a different voltage step (DIAG menu 9 shows it as REC in 10 % steps).",
    34: "Protection input, read as an analog voltage from the heat-sink temperature sensor. DIAG menu 9 shows it as THM in % of 5 V, normal 6 to 40. The reading falls as the heat sink gets hotter: below 5 % the amplifier stores 'TMP PRT' and switches itself off. Above 40 % the manual says the temperature detection system may be abnormal, so check that circuit.",
    35: NU,
    36: NU,
    37: "Analog output from the CPU's built-in D/A converter that sets how hard the cooling fan is driven.",
    38: "Ground for the analog-to-digital converter.",
    39: "Headphone mute output (active low). It silences the headphone output through the H.P. MUTE CONTROL circuit on the FUNCTION board.",
    40: "Input that tells the CPU whether headphones are plugged in.",
    47: "Second 5 V supply pin of the CPU (+5BU), same rail as pin 8.",
    56: "Ground (0 V) for the CPU.",
    62: "Setting input for the on-screen display (the table calls it SPI, the 'Super Impose' circuit that writes text over the video picture): the CPU reads high as FIXED and low as AUTO.",
    63: "Setting input for the on-screen display (SPI): the CPU reads high as PAL and low as NTSC, the two television standards.",
    64: "General (R) model only: reads the position of that model's PAL/NTSC switch.",
    65: "Protection input (a plain high/low signal, not an analog reading): excess current in the power amplifier. When it trips, the amplifier switches off instantly and stores 'I PROTECTION' in its protection history.",
    66: "Full-mute output (active low): silences all the audio outputs, for example while switching or powering up and down.",
    67: "Sets the level of the main channels: high = 0 dB (normal), low = -10 dB.",
    68: "Drives the speaker relays that connect the power amplifiers to the speaker terminals.",
    69: "Drives the power relay (RY101, through transistors Q101/Q102) that connects the main power transformer. This is the signal that actually turns the amplifier on.",
    70: "Chip-enable line for the Toshiba TC9273N / TC9162AN switching ICs: it tells those chips that the data now arriving on the SCK/SDT serial bus is meant for them.",
    71: "Chip-enable line for one group of Sanyo serially controlled chips: LC7824, an LC75710NE display driver and the LC7535 electronic volume ICs.",
    72: "Chip-enable line for a second group of Sanyo serially controlled chips: an LC75710NE display driver, the LC78213 switching ICs and others (the manual's list trails off with '....').",
    73: "Ground (0 V) for the CPU.",
    74: "Clock of the serial control bus that the CPU shares between its peripheral chips (electronic volume, input switching, display drivers, on-screen display).",
    75: "Data line of that shared serial control bus.",
    76: "Chip-enable line for the M35013 on-screen-display IC on the VIDEO board.",
    77: "Tells the on-screen-display circuit which video sync to use: high = external (taken from the incoming video), low = internal (generated inside the amplifier).",
    78: "Serial transmit line used for 'program boot', that is, loading the CPU's own flash program memory.",
    79: "Serial receive line used for 'program boot' (loading the CPU's flash program memory).",
    80: "Input for the vertical-sync pulse of the video signal (interrupt IRQ5), used to detect a video signal and time the on-screen display.",
}
for p in list(range(41, 47)) + list(range(48, 56)) + list(range(57, 62)):
    MAIN_EXPLAIN[p] = NU

MAIN_CONNECTS = {
    1: ("Reset circuit Q3 on the FUNCTION board (block diagram, pdfPage 40; FUNCTION schematic, pdfPage 57).", None, 'high'),
    2: ("Resonator XL1 (8 MHz; schematic part EFO-FC8004A4).", None, 'high'),
    3: ("Resonator XL1 (8 MHz; schematic part EFO-FC8004A4).", None, 'high'),
    9: ("Sub CPU IC1 (P.C.B. DSP) pin 30, SCK1 'CPU I/F (CLK)'.", [('dsp-ic1', 30)], 'high'),
    10: ("Sub CPU IC1 (P.C.B. DSP) pin 28, TXD1 'CPU I/F (STM)'.", [('dsp-ic1', 28)], 'high'),
    11: ("Sub CPU IC1 (P.C.B. DSP) pin 29, RXD1 'CPU I/F (MTS)'.", [('dsp-ic1', 29)], 'high'),
    13: ("Sub CPU IC1 (P.C.B. DSP) pin 31, /IS 'CPU I/F (MRQ)'.", [('dsp-ic1', 31)], 'high'),
    15: ("Sub CPU IC1 (P.C.B. DSP) pin 8, /RES (inferred: the function is 'Sub CPU reset', /SBR arrives on the DSP board on the same connector as CLK, STM, MTS, /MRQ and /SRQ, and both ends are marked 4.8 V; the trace from the connector to pin 8 was not followed).", [('dsp-ic1', 8)], 'medium'),
    16: ("FL driver ICs IC901, IC902 (LC75710NE).", None, 'medium'),
    18: ("POWER DOWN DETECT circuit (Q1, D1, D2) on the FUNCTION schematic, pdfPage 57.", None, 'medium'),
    19: ("Remote-control receiver U901 (block diagram, pdfPage 40).", None, 'high'),
    20: ("Sub CPU IC1 (P.C.B. DSP) pin 32, /OS 'CPU I/F (SRQ)'.", [('dsp-ic1', 32)], 'high'),
    32: ("Front-panel key switches SW901~907 (block diagram, pdfPage 40).", None, 'medium'),
    39: ("H.P. MUTE CONTROL transistors Q4/Q5 on the FUNCTION schematic, pdfPage 57.", None, 'medium'),
    65: ("PROTECTION block Q317, 318, 339, 340, 355, 356, 375, 376 (block diagram, pdfPage 40).", None, 'low'),
    69: ("Relay driver Q101/Q102 and power relay RY101 (block diagram, pdfPage 41).", None, 'high'),
    70: ("TC9273N-004 (IC403, IC405) and TC9162AN (IC404), schematic pdfPage 54.", None, 'medium'),
    71: ("LC7824 (IC8, schematic pdfPage 60), LC75710NE (one of IC901/IC902, pdfPage 58), LC7535 (IC6~9, pdfPage 57).", None, 'medium'),
    72: ("LC75710NE (one of IC901/IC902, pdfPage 58), LC78213 (IC4, IC5, pdfPage 57) and others.", None, 'medium'),
    76: ("M35013-076SP (IC12, P.C.B. VIDEO; IC data on pdfPage 39).", None, 'high'),
}

# Protection / A-D cross references (manual statements on pdfPages 11 and 21)
MAIN_PROT = {
    30: {"adItem": "PRV", "adItemText": "PRV: Power supply voltage protection value (Normal value 3 ~ 20)",
         "normalPercent": [3, 20], "normalVolts": "0.15-1.0 V",
         "display": "PS PRT", "action": "The power turns OFF after 2 seconds.",
         "cause": "There is an abnormality in the power supply section (voltage).",
         "plain": "One of the internal supply voltages is wrong. The amplifier switches itself off 2 seconds later and records PS PRT; the display may stay blank if the supply that failed is the one feeding the display.",
         "srcAd": [21, 225, 2384, 1099, 42], "srcDisplay": [11, 1150, 2160, 1100, 450]},
    31: {"adItem": "PRD", "adItemText": "PRD: DC detect protection value (Normal value 1 ~ 13)",
         "normalPercent": [1, 13], "normalVolts": "0.05-0.65 V",
         "display": "DC PRT", "action": "The power turns OFF after about 3 seconds",
         "cause": "The DC output of the power amplifier is detected in each channel.",
         "plain": "A steady (DC) voltage has appeared at a speaker output, which usually means a failed power-amplifier channel. The amplifier switches itself off about 3 seconds later and records DC PRT.",
         "srcAd": [21, 225, 2337, 916, 45], "srcDisplay": [11, 1150, 2636, 1100, 100]},
    34: {"adItem": "THM", "adItemText": "THM: Detection of heat sink temperature (Normal value 6 ~ 40)",
         "normalPercent": [6, 40], "normalVolts": "0.3-2.0 V",
         "display": "TMP PRT",
         "action": "When THM becomes less than 5%, the protection function works to turn off the power. When it exceeds 40%, it is possible that there is an abnormality in the temperature detection system.",
         "cause": "The temperature of the heat sink (J, U, C: D101 of the main P.C.B. (3)) in the diode bridge or of the heat sink (R, T, A, B, G) in the power amplifier is detected. When the temperature rises and an abnormality is detected, the power supply will turn OFF.",
         "plain": "The heat sink has become too hot (the THM reading falls as the temperature rises; below 5 % the amplifier switches itself off and records TMP PRT). Above 40 % the manual says only that the temperature detection system may be abnormal: check the sensor circuit, its wiring and connector, and how the reading was taken, before replacing anything. A single high reading is not a verdict on the sensor.",
         "srcAd": [21, 222, 2201, 1049, 39], "srcDisplay": [11, 1150, 2762, 1100, 230], "srcAction": [21, 215, 2940, 1900, 92]},
    65: {"display": "I PROTECTION",
         "action": "The power turns OFF instantly, display is provided only to show the history.",
         "cause": "There is an abnormal current flow to the power amplifier.",
         "supplementary": "As the current of the power transistor is checked in each channel, it is possible to determine the abnormal channel by checking the transistor where a current is detected.",
         "plain": "Too much current is flowing in a power-amplifier channel (for example a shorted speaker cable or a failed output transistor). The amplifier switches off at once; 'I PROTECTION' only appears afterwards in the protection history. Each channel has its own current-sensing transistor, so finding the one that is conducting shows which channel is at fault.",
         "srcDisplay": [11, 1150, 1862, 1100, 250]},
}
def _std(rows):
    out = []
    for label, pct in rows:
        o = {"label": label, "percent": pct}
        if isinstance(pct, int):
            o["volts"] = round(pct * 0.05, 2)        # derived: the manual says '5V as 100%'
        out.append(o)
    return out


_TOL = {"tolerance": "REC and KEY A/Ds fail to operate properly if they are ±4% off from the standard value. In this case, check the constant of the partial pressure resistor, poor soldering, etc.",
        "tolerancePlain": "If the displayed REC or KEY value is more than 4 % away from the standard value, the CPU can no longer tell the positions or keys apart. Check the values of the voltage-divider resistors and look for bad solder joints.",
        "srcTolerance": [21, 215, 2850, 1900, 92]}
MAIN_AD = {
    32: dict({"adItem": "KEY", "adItemText": "KEY: Detection of main unit panel key operation (10% step)", "srcAd": [21, 225, 2154, 994, 42],
              "standardValuesTitle": "Standard value of KEY (main unit panel key)",
              "standardValues": _std([("TAPE2 MONITOR", 0), ("INPUT MODE", 60), ("EFFECT", 70), ("PROGRAM +", 80), ("PROGRAM –", 90),
                                      ("NEXT", 30), ("SET MENU +", "---"), ("SET MENU –", 50), ("KEY OFF state", 100)]),
              "standardValuesNote": "Note: The SET MENU + key is normal if the DIAG menu switches from No.9 to No.10.",
              "standardValuesNotePlain": "No value is given for SET MENU + because in this menu that key moves on to the next DIAG menu; if pressing it changes the display from No.9 to No.10, the key works.",
              "srcStandardValues": [21, 1790, 2012, 455, 562], "srcStandardValuesNote": [21, 1775, 2585, 480, 105]}, **_TOL),
    33: dict({"adItem": "REC", "adItemText": "REC: Value at REC OUT position (10% step)", "srcAd": [21, 225, 2103, 752, 50],
              "standardValuesTitle": "Standard value of REC OUT position",
              "standardValues": _std([("TAPE1-CD", 60), ("SOURCE", 50), ("LD", 40), ("TV/DBS", 30), ("VCR2", 20), ("VCR3/DVD", 10), ("VIDE AUX", 0)]),
              "standardValuesNote": "'VIDE AUX' is printed as such in the table (sic, for VIDEO AUX).",
              "srcStandardValues": [21, 1368, 2012, 380, 480]}, **_TOL),
}
_PRDPRV = {"adNote": "When the PRD/PRV value becomes abnormal, the protection function works to turn off the power.",
           "adNotePlain": "If the PRD or PRV reading goes outside its normal range, the amplifier switches itself off to protect itself.",
           "srcAdNote": [21, 215, 3033, 1700, 50]}
MAIN_PROT[30].update(_PRDPRV)
MAIN_PROT[31].update(_PRDPRV)

# ---------------------------------------------------------------------------------------------
# IC1 (P.C.B. DSP) HD6473257P10, sub CPU   (pin, Port column, Name column, I/O, Function, group)
# ---------------------------------------------------------------------------------------------
SUB = [
    (1, 'P60', 'KM1', 'O', 'DIR forcible mode (L : ANALOG)', None),
    (2, 'P61', 'CLD', 'O', 'DIR CE', None),
    (3, 'P62', 'CCK', 'O', 'DIR CLK', None),
    (4, 'P63', 'CD0', 'I', 'DIR data', None),
    (5, 'P64//IRQ0', '/DIRER', 'IRQ', 'DIR ERR detect interrupt', None),
    (6, 'P65//IRQ1', 'DTS', 'IRQ', 'DTS decoder', None),
    (7, 'P66//IRQ2', '/IRQ', 'IRQ', 'CDSP interrrupt request', None),
    (8, '/RES', '/RES', '', 'RESET', None),
    (9, 'XTAL', 'XTAL', '', '20MHz', None),
    (10, 'EXTAL', 'EXTAL', '', '20MHz', None),
    (11, 'MD1', 'MD1', '', '+ 5V', None),
    (12, 'MD0', 'MD0', '', '+ 5V', None),
    (13, '/NMI', '/NMI', '', '+ 5V', None),
    (14, 'VCC', 'VCC', '', '+ 5V', None),
    (15, '/SYBY', '/STBY', '', '+ 5V', None),
    (16, 'VSS', 'VSS', '', 'GND', None),
    (17, 'P40', '/ICA', 'O', 'DIR/AC3PLav IC', None),
    (18, 'P41', '/AD', 'O', 'A/D', None),
    (19, 'P42', 'ADSEL', 'O', 'SOURCE/MIC    Normal : "H" (SOURCE)', None),
    (20, 'P43', 'NC', '', 'Not used', None),
    (21, 'P44', 'AC3MT', 'I', 'AC3PL MUTE', None),
    (22, 'P45', '/RSEL', 'O', 'RECIEVE SEL  (L : DTS)', None),
    (23, 'P46', '/HREQ', 'I', 'DTS HOST REQUEST', None),
    (24, 'P47/E', '/CE', 'O', 'AC3PLav/DTS I/F', None),
    (25, 'P50/TXD0', 'TXDO', 'O', 'AC3PLav/DTS I/F', None),
    (26, 'P51/RXD0', 'RXDO', 'I', 'AC3PLav/DTS I/F', None),
    (27, 'P52/SCK0', 'SCKO', 'O', 'AC3PLav/DTS I/F', None),
    (28, 'P53/TXD1', 'TXD1', 'O', 'CPU I/F (STM)', None),
    (29, 'P54/RXD1', 'RXD1', 'I', 'CPU I/F (MTS)', None),
    (30, 'P55/SCK1', 'SCK1', 'I', 'CPU I/F (CLK)', None),
    (31, 'P70', '/IS', 'I', 'CPU I/F (MRQ)', None),
    (32, 'P71', '/OS', 'O', 'CPU I/F (SRQ)', None),
    (33, 'P72', 'DMT', 'O', 'DAC MUTE (H : MUTE)', None),
    (34, 'P73/IOS', 'NC', '', 'Not used', None),
    (35, 'P74/AS', 'MUTO', 'I', 'DEM MUTO', None),
    (36, 'P75/WR', 'DVOPT', 'I', 'DVD/VCR3 OPTICAL', None),
    (37, 'P76/RD', 'TVOPT', 'I', 'TV/DBS OPTICAL', None),
    (38, 'P77/WAIT', 'CDOPT', 'I', 'CD OPTICAL', None),
    (39, 'VCC', 'VCC', '', '+ 5V', None),
    (40, 'P27/A15', '/DTSB', 'I', 'DTS BOARD (Low active)', None),
    (41, 'P26/A14', 'MODC', 'O', 'DTS MODE', None),
    (42, 'P25/A13', 'MODB', 'O', 'DTS MODE', None),
    (43, 'P24/A12', 'MODA', 'O', 'DTS MODE', None),
    (44, 'P23/A11', 'PINIT', 'O', 'DTS PLL INITIALIZE', None),
    (45, 'P22/A10', '/DTSRST', 'O', 'DTS RESET', None),
    (46, 'P21/A9', '/ICB', 'I', 'CDSP IC', None),
    (47, 'P20/A8', '/MUI', 'O', 'CDSP INPUT MUTE', None),
    (48, 'VSS', 'VSS', '', 'GND', None),
    (49, 'P17/A7', '/WAIT', 'I', 'CDSP Wait', None),
    (50, 'P16/A6', '/MOE', 'O', 'CDSP OE (Output enable)', None),
    (51, 'P15/A5', '/MWE', 'O', 'CDSP WE (Write enable)', None),
    (52, 'P14/A4', '/MCE', 'O', 'CDSP CE (Chip enable)', None),
    (53, 'P13/A3', 'MA3', 'O', 'CDSP address', 'CDSP address'),
    (54, 'P12/A2', 'MA2', 'O', 'CDSP address', 'CDSP address'),
    (55, 'P11/A1', 'MA1', 'O', 'CDSP address', 'CDSP address'),
    (56, 'P10/A0', 'MA0', 'O', 'CDSP address', 'CDSP address'),
    (57, 'P30/D0', 'MD0', 'I/O', 'CDSP data bus', 'CDSP data bus'),
    (58, 'P31/D1', 'MD1', 'I/O', 'CDSP data bus', 'CDSP data bus'),
    (59, 'P32/D2', 'MD2', 'I/O', 'CDSP data bus', 'CDSP data bus'),
    (60, 'P33/D3', 'MD3', 'I/O', 'CDSP data bus', 'CDSP data bus'),
    (61, 'P34/D4', 'MD4', 'I/O', 'CDSP data bus', 'CDSP data bus'),
    (62, 'P35/D5', 'MD5', 'I/O', 'CDSP data bus', 'CDSP data bus'),
    (63, 'P36/D6', 'MD6', 'I/O', 'CDSP data bus', 'CDSP data bus'),
    (64, 'P37/D7', 'MD7', 'I/O', 'CDSP data bus', 'CDSP data bus'),
]

SUB_DRAW = {
    1: ('P60/FTCI', []), 2: ('P61/FTOA', []), 3: ('P62/FTOB', []), 4: ('P63/FTI', []), 5: ('P64/IRQ0', ['IRQ0']),
    6: ('P65/IRQ1', ['IRQ1']), 7: ('P66/IRQ2', ['IRQ2']), 8: ('RES', ['RES']), 9: ('XTAL', []), 10: ('EXTAL', []),
    11: ('MD1', []), 12: ('MD0', []), 13: ('NMI', ['NMI']), 14: ('VCC', []), 15: ('STBY', ['STBY']), 16: ('VSS', []),
    17: ('P40/TMCI0', []), 18: ('P41/TMO0', []), 19: ('P42/TMRI0', []), 20: ('P43/TMCI1', []), 21: ('P44/TMO1', []),
    22: ('P45/TMRI1', []), 23: ('P46/Ø', []), 24: ('P47/E', []), 25: ('P50/TXD0', []), 26: ('P51/RXD0', []),
    27: ('P52/SCK0', []), 28: ('P53/TXD1', []), 29: ('P54/RXD1', []), 30: ('P55/TXD1', []), 31: ('P70/IS', ['IS']),
    32: ('P71/OS', ['OS']),
    33: ('P72/BUSY', ['BUSY']), 34: ('P73/IOS', ['IOS']), 35: ('P74/AS', ['AS']), 36: ('P75/WR', ['WR']),
    37: ('P76/RD', []), 38: ('P77/WAIT', ['WAIT']), 39: ('VCC', []), 40: ('P27/A15', []), 41: ('P26/A14', []),
    42: ('P25/A13', []), 43: ('P24/A12', []), 44: ('P23/A11', []), 45: ('P22/A10', []), 46: ('P21/A9', []),
    47: ('P20/A8', []), 48: ('VSS', []), 49: ('P17/A7', []), 50: ('P16/A6', []), 51: ('P15/A5', []),
    52: ('P14/A4', []), 53: ('P13/A3', []), 54: ('P12/A2', []), 55: ('P11/A1', []), 56: ('P10/A0', []),
    57: ('P30/D0', []), 58: ('P31/D1', []), 59: ('P32/D2', []), 60: ('P33/D3', []), 61: ('P34/D4', []),
    62: ('P35/D5', []), 63: ('P36/D6', []), 64: ('P37/D7', []),
}
SUB_DRAW_NOTE = {
    30: "The package drawing prints 'P55/TXD1' for pin 30; the pin table prints 'P55/SCK1' (function CPU I/F (CLK)). The table is the consistent reading; the drawing label looks like a slip (TXD1 is already pin 28).",
    15: "The table's Port column prints '/SYBY' (a typing slip for /STBY); the Name column and the drawing print STBY.",
    37: "The drawing prints 'P76/RD' with no overbar on RD, unlike its neighbours WAIT, WR, AS, IOS and BUSY, which are overlined.",
    23: "The drawing gives the alternate function 'P46/Ø'; the table prints only 'P46'.",
    33: "The drawing gives the alternate function 'P72/BUSY' (overlined); the table prints only 'P72'.",
}

# Net label and DC voltage printed beside each pin of the IC1 symbol on the DSP schematic (pdfPage 56). '~' = pulsing line.
SUB_SCH = {
    1: ('/KM1', '5.1'), 2: ('CLD', '5.1'), 3: ('CCK', '0'), 4: ('CDO', '0'), 5: ('/DIRER', '5.1'), 6: ('DTS', '5.1'),
    7: ('/IRQ', '5.1'), 8: ('/RES', '4.8'), 9: ('XTAL', '2.0'), 10: ('EXTAL', '2.3'), 11: ('MD1', '5.1'),
    12: ('MD0', '5.1'), 13: ('/NMI', '5.1'), 14: ('VCC', '5.1'), 15: ('/STBY', '5.1'), 16: ('VSS', '0'),
    17: ('/ICA', '5.1'), 18: ('/AD', '5.1'), 19: ('ADSEL', '5.1'), 20: ('NC', ''), 21: ('AC3MT', '0'),
    22: ('/RSEL', '0.8'), 23: ('/HREQ', '5.1'), 24: ('/CE', '5.1'), 25: ('TXD0', '3.5'), 26: ('RXD0', '2.5'),
    27: ('SCK0', '3.2'), 28: ('TXD1', '~'), 29: ('RXD1', '~'), 30: ('SCK1', '4.8'), 31: ('/IS', '4.8'),
    32: ('/OS', '~'),
    33: ('DMT', '0'), 34: ('NC', ''), 35: ('MUTO', '4.5'), 36: ('DVOPT', '0'), 37: ('TVOPT', '0'), 38: ('CDOPT', '5.0'),
    39: ('VCC', '5.1'), 40: ('/DTSB', '0.7'), 41: ('MODC', '0'), 42: ('MODB', '0'), 43: ('MODA', '5.1'),
    44: ('PINIT', '0'), 45: ('/DRST', '5.1'), 46: ('/ICB', '5.1'), 47: ('/MUI', '5.1'), 48: ('VSS', '0'),
    49: ('/WAIT', '5.1'), 50: ('/MOE', '5.1'), 51: ('/MWE', '5.1'), 52: ('/MCE', '5.1'), 53: ('MA3', '5.1'),
    54: ('MA2', '5.1'), 55: ('MA1', '5.1'), 56: ('MA0', '0'), 57: ('MD0', '0'), 58: ('MD1', '0'), 59: ('MD2', '0'),
    60: ('MD3', '0'), 61: ('MD4', '0'), 62: ('MD5', '5.1'), 63: ('MD6', '5.1'), 64: ('MD7', '0'),
}

SUB_EXPLAIN = {
    1: "Forces the mode of the digital audio receiver (DIR); pulling it low forces the analog input path.",
    2: "Chip-enable (latch) line of the small serial port the sub CPU uses to control the digital audio receiver (DIR).",
    3: "Clock line of that DIR control port.",
    4: "Data read back from the DIR over that port (the status of the incoming digital signal).",
    5: "Interrupt from the DIR when it reports an error, such as losing lock on the incoming digital signal (active low). DIAG menu 10 STATUS (1) shows the matching flag 'DIR2 UNLOCK & ERR'.",
    6: "Interrupt input from the DTS decoder.",
    7: "Interrupt request from the CDSP (YSS214), active low. DIAG menu 10 STATUS (1) shows it as 'CDSP/IRQ', which reads 0 when a YSS214 error has occurred.",
    8: "Reset input (active low). It must be high for the sub CPU to run; the main CPU's 'Sub CPU reset' output controls it.",
    9: "One of the two pins of the sub CPU's 20 MHz clock oscillator (resonator XL5).",
    10: "The other pin of the 20 MHz clock oscillator (resonator XL5).",
    11: "Mode-select pin, tied to +5 V.",
    12: "Mode-select pin, tied to +5 V.",
    13: "Non-maskable interrupt input; not used, tied to +5 V.",
    14: "+5 V supply for the sub CPU.",
    15: "Hardware-standby input; not used, tied to +5 V.",
    16: "Ground.",
    17: "Initial-clear (reset) output for the DIR and the AC-3/Pro Logic decoder ('AC3PLav', YSS249), active low.",
    18: "Control output to the A/D converter (the table says only 'A/D'). The leading slash marks it active low, so it most likely resets or disables the converter.",
    19: "Selects what feeds the A/D converter: high = SOURCE (the normal state), low = MIC.",
    20: "Not used.",
    21: "Mute flag coming from the AC-3/Pro Logic decoder. DIAG menu 10 STATUS (1) shows it as 'AC3PLav MUTE', which reads 1 when a YSS249 error has occurred.",
    22: "Receive select (active low): low makes the sub CPU's serial receive line listen to the DTS decoder instead of the AC-3/Pro Logic decoder.",
    23: "'Host request' from the DTS decoder: the decoder asks the sub CPU to service it (active low).",
    24: "Chip-enable line of the serial interface between the sub CPU and the AC-3/Pro Logic and DTS decoders (active low).",
    25: "Serial data from the sub CPU to the AC-3/Pro Logic and DTS decoders.",
    26: "Serial data from the decoders back to the sub CPU.",
    27: "Clock of the serial interface to the AC-3/Pro Logic and DTS decoders.",
    28: "Serial data from the sub CPU to the main CPU (STM = sub to main).",
    29: "Serial data from the main CPU to the sub CPU (MTS = main to sub).",
    30: "Clock of the serial link to the main CPU; the main CPU supplies it.",
    31: "Request strobe from the main CPU (MRQ = transmission request from main CPU to sub CPU), active low.",
    32: "Request strobe to the main CPU (SRQ = transmission request from sub CPU to main CPU), active low.",
    33: "Mutes the D/A converters: high = muted. Used to hide clicks while the digital section changes mode or loses its signal.",
    34: "Not used.",
    35: "Mute flag from the AC-3 RF demodulator (DEM). DIAG menu 10 STATUS (1) shows it as 'DEM MUTO', which reads 0 when an AC-3 RF signal is being received.",
    36: "Input belonging to the DVD/VCR3 optical digital jack (the table gives only the jack's name). It most likely tells the sub CPU that a signal is arriving on that optical input.",
    37: "Input belonging to the TV/DBS optical digital jack; most likely 'signal present' on that optical input.",
    38: "Input belonging to the CD optical digital jack; most likely 'signal present' on that optical input.",
    39: "+5 V supply for the sub CPU.",
    40: "Tells the sub CPU whether the DTS decoder circuit board is fitted: low = fitted. DIAG menu 10 STATUS (8) shows it as 'DTS BOARD'.",
    41: "One of three mode-select lines (MODA/MODB/MODC) to the DTS decoder.",
    42: "One of three mode-select lines (MODA/MODB/MODC) to the DTS decoder.",
    43: "One of three mode-select lines (MODA/MODB/MODC) to the DTS decoder.",
    44: "Initialises the clock PLL of the DTS decoder.",
    45: "Reset output for the DTS decoder (active low).",
    46: "'Initial clear' (reset) line of the CDSP (YSS214). The table prints it as an input, although the schematic runs this net (/ICB) to the CDSP's /IC reset pin 126.",
    47: "Mutes the audio going into the CDSP (active low); it drives the CDSP's 'serial data input gate' pin.",
    48: "Ground.",
    49: "'Wait' signal from the CDSP: the CDSP pulls it low to make the sub CPU hold a bus access until it is ready.",
    50: "Output-enable (read) strobe of the bus to the CDSP (active low).",
    51: "Write-enable strobe of the bus to the CDSP (active low).",
    52: "Chip-enable of the bus to the CDSP (active low).",
}
for p, n in zip(range(53, 57), (3, 2, 1, 0)):
    SUB_EXPLAIN[p] = "Address line MA%d of the bus to the CDSP: together MA3-MA0 choose which CDSP register is read or written." % n
for p in range(57, 65):
    SUB_EXPLAIN[p] = "Data line MD%d of the 8-bit bus over which the sub CPU reads and writes the CDSP's registers." % (p - 57)

SUB_CONNECTS = {
    1: ("DIR, YM3436DK (IC8, P.C.B. DSP).", None, 'medium'),
    2: ("DIR, YM3436DK (IC8, P.C.B. DSP).", None, 'medium'),
    3: ("DIR, YM3436DK (IC8, P.C.B. DSP).", None, 'medium'),
    4: ("DIR, YM3436DK (IC8, P.C.B. DSP).", None, 'medium'),
    5: ("DIR, YM3436DK (IC8, P.C.B. DSP).", None, 'medium'),
    6: ("DTS decoder DSPI56009 (IC301).", None, 'medium'),
    7: ("CDSP IC2 (YSS214) pin 29, /IRQ.", [('dsp-ic2', 29)], 'high'),
    8: ("Main CPU IC1 (P.C.B. FUNCTION) pin 15, /SBR 'Sub CPU reset' (inferred: /SBR arrives on the DSP board on the connector that carries the CPU link, and both ends are marked 4.8 V on the schematics; the trace to this pin was not followed).", [('function-ic1', 15)], 'medium'),
    9: ("Resonator XL5 (20 MHz; schematic part CSA20.00MXZ040).", None, 'high'),
    10: ("Resonator XL5 (20 MHz; schematic part CSA20.00MXZ040).", None, 'high'),
    17: ("DIR YM3436DK (IC8) and AC3PLav YSS249 (IC5).", None, 'medium'),
    18: ("A/D converter AK5391 (IC9).", None, 'low'),
    21: ("AC3PLav YSS249 (IC5).", None, 'medium'),
    23: ("DTS decoder DSPI56009 (IC301).", None, 'medium'),
    24: ("AC3PLav YSS249 (IC5) and DTS decoder DSPI56009 (IC301).", None, 'medium'),
    25: ("AC3PLav YSS249 (IC5) and DTS decoder DSPI56009 (IC301).", None, 'medium'),
    26: ("AC3PLav YSS249 (IC5) and DTS decoder DSPI56009 (IC301).", None, 'medium'),
    27: ("AC3PLav YSS249 (IC5) and DTS decoder DSPI56009 (IC301).", None, 'medium'),
    28: ("Main CPU IC1 (P.C.B. FUNCTION) pin 10, RxD0 'STM'.", [('function-ic1', 10)], 'high'),
    29: ("Main CPU IC1 (P.C.B. FUNCTION) pin 11, TxD0 'MTS'.", [('function-ic1', 11)], 'high'),
    30: ("Main CPU IC1 (P.C.B. FUNCTION) pin 9, SCK0 'CLK'.", [('function-ic1', 9)], 'high'),
    31: ("Main CPU IC1 (P.C.B. FUNCTION) pin 13, /MRQ.", [('function-ic1', 13)], 'high'),
    32: ("Main CPU IC1 (P.C.B. FUNCTION) pin 20, /SRQ.", [('function-ic1', 20)], 'high'),
    33: ("D/A converters AK4324 (IC10~13).", None, 'medium'),
    35: ("AC-3 RF demodulator PM4007A (IC6).", None, 'medium'),
    40: ("DTS decoder circuit board.", None, 'medium'),
    41: ("DTS decoder DSPI56009 (IC301).", None, 'medium'),
    42: ("DTS decoder DSPI56009 (IC301).", None, 'medium'),
    43: ("DTS decoder DSPI56009 (IC301).", None, 'medium'),
    44: ("DTS decoder DSPI56009 (IC301).", None, 'medium'),
    45: ("DTS decoder DSPI56009 (IC301).", None, 'medium'),
    46: ("CDSP IC2 (YSS214) pin 126, /IC (schematic net /ICB).", [('dsp-ic2', 126)], 'high'),
    47: ("CDSP IC2 (YSS214) pin 26, /MUI.", [('dsp-ic2', 26)], 'high'),
    49: ("CDSP IC2 (YSS214) pin 2, /WAIT.", [('dsp-ic2', 2)], 'high'),
    50: ("CDSP IC2 (YSS214) pin 128, /MOE.", [('dsp-ic2', 128)], 'high'),
    51: ("CDSP IC2 (YSS214) pin 127, /MWE.", [('dsp-ic2', 127)], 'high'),
    52: ("CDSP IC2 (YSS214) pin 1, /MCE.", [('dsp-ic2', 1)], 'high'),
    53: ("CDSP IC2 (YSS214) pin 14, MA3.", [('dsp-ic2', 14)], 'high'),
    54: ("CDSP IC2 (YSS214) pin 13, MA2.", [('dsp-ic2', 13)], 'high'),
    55: ("CDSP IC2 (YSS214) pin 12, MA1.", [('dsp-ic2', 12)], 'high'),
    56: ("CDSP IC2 (YSS214) pin 11, MA0.", [('dsp-ic2', 11)], 'high'),
}
for p in range(57, 65):
    SUB_CONNECTS[p] = ("CDSP IC2 (YSS214) pin %d, MD%d." % (p - 54, p - 57), [('dsp-ic2', p - 54)], 'high')

# DIAG menu 10 STATUS cross references (pdfPage 22): pin -> (status item as printed, bbox)
SUB_DIAG = {
    28: ('STATUS (1) 1st byte bit3: STM (Data transmitted from sub CPU to main CPU)', [22, 272, 1228, 840, 40]),
    29: ('STATUS (1) 1st byte bit2: MTS (Data transmitted from main CPU to sub CPU)', [22, 272, 1270, 840, 40]),
    32: ('STATUS (1) 1st byte bit1: SRQ (Transmission request from sub CPU to main CPU)', [22, 272, 1313, 920, 40]),
    31: ('STATUS (1) 1st byte bit0: MRQ (Transmission request from main CPU to sub CPU)', [22, 272, 1356, 920, 40]),
    35: ('STATUS (1) 2nd byte bit7: DEM MUTO ("0" when AC-3 RF signal is input)', [22, 272, 1481, 772, 39]),
    36: ('STATUS (1) 2nd byte bit 6: OPTICAL ("1" when selected signal is input to the optical terminal)', [22, 272, 1523, 1060, 40]),
    37: ('STATUS (1) 2nd byte bit 6: OPTICAL ("1" when selected signal is input to the optical terminal)', [22, 272, 1523, 1060, 40]),
    38: ('STATUS (1) 2nd byte bit 6: OPTICAL ("1" when selected signal is input to the optical terminal)', [22, 272, 1523, 1060, 40]),
    21: ('STATUS (1) 2nd byte bit3: AC3PLav MUTE ("1" when a YSS249 error has occurred)', [22, 272, 1649, 930, 40]),
    7: ('STATUS (1) 2nd byte bit2: CDSP/IRQ ("0" when a YSS214 error has occurred)', [22, 272, 1691, 840, 40]),
    5: ('STATUS (1) 2nd byte bit0: DIR2 UNLOCK & ERR ("1" when the lock has come off or an error has occurred)', [22, 270, 1769, 1260, 45]),
    40: ('STATUS (8) 3rd byte bit0: DTS BOARD ("1" when DTS circuit board exists)', [22, 1347, 3093, 793, 34]),
}

# ---------------------------------------------------------------------------------------------
# IC2 (P.C.B. DSP) YSS214: CDSP   (pin, name, io, function)
# ---------------------------------------------------------------------------------------------
NC = ('N.C.', '–', 'Unconnected')
VDD = ('VDD', '–', '+5V power supply')
VSS = ('VSS', '–', 'Ground')
CDSP = {}
CDSP[1] = ('/MCE', 'Is+', 'Chip enable input from CPU')
CDSP[2] = ('/WAIT', 'OD', 'Wait signal output to CPU')
for i in range(8):
    CDSP[3 + i] = ('MD%d' % i, 'Is/O', 'CPU I/F parallel data')
for i in range(4):
    CDSP[11 + i] = ('MA%d' % i, 'Is', 'CPU I/F address input')
CDSP[15] = NC; CDSP[16] = VDD; CDSP[17] = VDD; CDSP[18] = NC; CDSP[19] = VSS; CDSP[20] = VSS
for p in (21, 22, 23, 24, 25):
    CDSP[p] = NC
CDSP[26] = ('/MUI', 'Is+', 'Serial data input gate')
CDSP[27] = ('/MUO', 'O', 'Serial data output mute')
CDSP[28] = ('MDS', 'Is+', 'Micro-processor communication mode select')
CDSP[29] = ('/IRQ', 'OD', 'Interrupt request')
CDSP[30] = ('/TEST', 'Is+', 'LSI test (normally unconnected)')
CDSP[31] = ('XCLK', 'Is/O', 'Serial control data shift clock')
CDSP[32] = ('/CRS', 'Is+/O', 'Reset signal for serial control data synchronization')
CDSP[33] = ('CDI', 'Is+', 'Serial control data input')
CDSP[34] = ('CDO', 'O', 'Serial control data output')
for i in range(4):
    CDSP[35 + i] = ('SI%d' % i, 'Is+', 'Serial data input')
    CDSP[39 + i] = ('SO%d' % i, 'O', 'Serial data output')
CDSP[43] = ('/SYW', 'Is', 'Signal input for system synchronization')
CDSP[44] = ('MCLK', 'Is', 'Master clock input (256fs)')
CDSP[45] = NC; CDSP[46] = NC; CDSP[47] = NC; CDSP[48] = VSS; CDSP[49] = VSS; CDSP[50] = NC
CDSP[51] = VDD; CDSP[52] = VDD; CDSP[53] = NC
CDSP[54] = ('SCLK', 'O', 'Clock output (64fs)')
for i in range(3):
    CDSP[55 + i] = ('DIT%d' % i, 'O', 'Digital audio interface data output')
CDSP[58] = ('DBOE', 'Is+', 'memory data bus output enable')
CDSP[59] = NC
CDSP[60] = ('/WE', 'O', 'External RAM write enable')
CDSP[61] = ('/OE', 'O', 'External RAM output enable')
CDSP[62] = ('/CE', 'O', 'External RAM chip enable')
CDSP[63] = ('D23', 'Is+/O', 'External RAM data')
CDSP[64] = ('D22', 'Is+/O', 'External RAM data')
for i, p in enumerate(range(65, 74)):          # 65 = D21 ... 73 = D13
    CDSP[p] = ('D%d' % (21 - i), 'Is+/O', 'External RAM data')
CDSP[74] = NC; CDSP[75] = VSS; CDSP[76] = VSS; CDSP[77] = NC; CDSP[78] = VDD; CDSP[79] = VDD
for p in (80, 81, 82, 83):
    CDSP[p] = NC
for i, p in enumerate(range(84, 97)):          # 84 = D12 ... 96 = D0
    CDSP[p] = ('D%d' % (12 - i), 'Is+/O', 'External RAM data')
for i, p in enumerate(range(97, 108)):         # 97 = A0 ... 107 = A10
    CDSP[p] = ('A%d' % i, 'O', 'External RAM address')
CDSP[108] = NC; CDSP[109] = VDD; CDSP[110] = VDD; CDSP[111] = NC; CDSP[112] = VSS; CDSP[113] = VSS
for p in (114, 115, 116, 117):
    CDSP[p] = NC
for i, p in enumerate(range(118, 125)):        # 118 = A11 ... 124 = A17
    CDSP[p] = ('A%d' % (11 + i), 'O', 'External RAM address')
CDSP[125] = ('A18/LHS', 'O', 'External RAM address/L/H word clock')
CDSP[126] = ('/IC', 'Is', 'Initial clear')
CDSP[127] = ('/MWE', 'Is+', 'Write enable input from CPU')
CDSP[128] = ('/MOE', 'Is+', 'Output enable input from CPU')
assert sorted(CDSP) == list(range(1, 129))

# Package-drawing labels on pdfPage 29; read independently of the table (the drawing prints 'N. C.' with a space).
CDSP_DRAW_SEQ = (
    ['/MCE', '/WAIT'] + ['MD%d' % i for i in range(8)] + ['MA%d' % i for i in range(4)] +
    ['N. C.', 'VDD', 'VDD', 'N. C.', 'VSS', 'VSS'] + ['N. C.'] * 5 + ['/MUI', '/MUO', 'MDS', '/IRQ', '/TEST', 'XCLK', '/CRS'] +      # 1-32 bottom
    ['CDI', 'CDO', 'SI0', 'SI1', 'SI2', 'SI3', 'SO0', 'SO1', 'SO2', 'SO3', '/SYW', 'MCLK', 'N. C.', 'N. C.', 'N. C.',
     'VSS', 'VSS', 'N. C.', 'VDD', 'VDD', 'N. C.', 'SCLK', 'DIT0', 'DIT1', 'DIT2', 'DBOE', 'N. C.', '/WE', '/OE', '/CE',
     'D23', 'D22'] +                                                                                                               # 33-64 right
    ['D21', 'D20', 'D19', 'D18', 'D17', 'D16', 'D15', 'D14', 'D13', 'N. C.', 'VSS', 'VSS', 'N. C.', 'VDD', 'VDD',
     'N. C.', 'N. C.', 'N. C.', 'N. C.', 'D12', 'D11', 'D10', 'D9', 'D8', 'D7', 'D6', 'D5', 'D4', 'D3', 'D2', 'D1', 'D0'] +      # 65-96 top
    ['A%d' % i for i in range(11)] + ['N. C.', 'VDD', 'VDD', 'N. C.', 'VSS', 'VSS', 'N. C.', 'N. C.', 'N. C.', 'N. C.'] +
    ['A11', 'A12', 'A13', 'A14', 'A15', 'A16', 'A17', 'A18/LHS', '/IC', '/MWE', '/MOE']                                           # 97-128 left
)
assert len(CDSP_DRAW_SEQ) == 128
for i, lab in enumerate(CDSP_DRAW_SEQ):       # drawing and table must agree on every pin name
    assert lab.replace('N. C.', 'N.C.') == CDSP[i + 1][0], (i + 1, lab, CDSP[i + 1][0])

# Net label and DC voltage printed beside the IC2 symbol on the DSP schematic (pdfPage 56). '~' = pulsing line, '' = none printed.
CDSP_SCH = {1: ('/MCE', '5.1'), 2: ('/WAIT', '5.1'), 3: ('MD0', '0'), 4: ('MD1', '0'), 5: ('MD2', '0'), 6: ('MD3', '0'),
            7: ('MD4', '0'), 8: ('MD5', '5.1'), 9: ('MD6', '5.1'), 10: ('MD7', '0'), 11: ('MA0', '0'), 12: ('MA1', '5.1'),
            13: ('MA2', '5.1'), 14: ('MA3', '5.1'), 16: ('VDD', '5.0'), 17: ('VDD', '5.0'), 19: ('GND', '0'), 20: ('GND', '0'),
            26: ('/MUI', '5.1'), 27: ('/MUO', ''), 28: ('MDS', '5.0'), 29: ('/IRQ', '5.1'), 30: ('TEST', '5.0'),
            31: ('XCLK', '5.0'), 32: ('/CRS', '5.0'), 33: ('CDI', '5.0'), 34: ('CDO', ''), 35: ('SI0', '2.5'),
            36: ('SI1', '~'), 37: ('SI2', '2.5'), 38: ('SI3', '1.2'), 39: ('SO0', '1.9'), 40: ('SO1', '1.9'), 41: ('SO2', '1.9'),
            42: ('SO3', '1.9'), 43: ('/SYW', ''), 44: ('MCLK', ''), 48: ('GND', '0'), 49: ('GND', '0'), 51: ('VDD', '5.0'),
            52: ('VDD', '5.0'), 54: ('SCLK', ''), 55: ('DIT0', ''), 56: ('DIT1', ''), 57: ('DIT2', ''), 58: ('DBOE', ''),
            60: ('/WE', '4.7'), 61: ('/OE', '2.5'), 62: ('/CE', '2.2'), 63: ('CD23', '2.1'), 64: ('CD22', '2.1'),
            75: ('GND', '0'), 76: ('GND', '0'), 78: ('VDD', '5.0'), 79: ('VDD', '5.0'),
            109: ('VDD', '5.0'), 110: ('VDD', '5.0'), 112: ('GND', '0'), 113: ('GND', '0'),
            118: ('CA11', '2.5'), 119: ('CA12', '~'), 120: ('CA13', '~'), 121: ('CA14', '~'), 122: ('CA15', '~'),
            123: ('CA16', '~'), 124: ('CA17', ''), 125: ('CA18', ''), 126: ('/ICB', '5.1'), 127: ('/MWE', '5.1'),
            128: ('/MOE', '5.1')}
for i, p in enumerate(range(65, 74)):
    CDSP_SCH[p] = ('CD%d' % (21 - i), '2.1')
for i, p in enumerate(range(84, 97)):
    CDSP_SCH[p] = ('CD%d' % (12 - i), '2.1')
for i, p in enumerate(range(97, 108)):
    CDSP_SCH[p] = ('CA%d' % i, '2.5')
for p in range(1, 129):
    if CDSP[p][0] == 'N.C.':
        CDSP_SCH[p] = ('NC', '')
CDSP_SCH_NOTE = {}
CDSP_SCH_PLAIN_NOTE = {
    37: "The '2.5' is printed inside the symbol beside pin number 36, with a curved leader line running to the SI2 (pin 37) line.",
    40: "The '1.9' is printed inside the symbol beside pin number 39, with a curved leader line running to the SO1 (pin 40) line.",
}

CDSP_EXPLAIN = {
    1: "Chip-enable from the sub CPU (active low): the CDSP only responds to the data/address bus while this is low.",
    2: "Open-drain 'wait' output to the sub CPU: the CDSP pulls it low to ask the sub CPU to hold a bus access until the CDSP is ready.",
    26: "Gate for the incoming audio: the sub CPU pulls it low ('CDSP INPUT MUTE') to shut off the serial audio inputs.",
    27: "Output that signals the CDSP's serial audio outputs are muted.",
    28: "Selects how the controlling microprocessor talks to the chip (this amplifier uses the 8-bit parallel bus MD/MA).",
    29: "Open-drain interrupt request to the sub CPU (active low). DIAG menu 10 STATUS (1) shows it as 'CDSP/IRQ', which reads 0 when a YSS214 error has occurred.",
    30: "Factory test pin of the chip; not used in operation.",
    31: "Shift clock of the chip's alternative serial control port (the sub CPU controls the chip over the parallel bus instead).",
    32: "Synchronising reset of that serial control port.",
    33: "Data input of that serial control port.",
    34: "Data output of that serial control port.",
    43: "Synchronising (word-timing) input that keeps the CDSP in step with the rest of the digital audio chain.",
    44: "Master clock input, 256 times the sampling frequency (256fs). With no clock here the chip does nothing and there is no digital-path sound.",
    54: "Bit clock output for the serial audio data, 64 times the sampling frequency (64fs).",
    58: "Enables the chip's data-bus drivers toward the external delay memory.",
    60: "Write-enable strobe to the external delay memory (RAM IC3, IC4, IC37), active low.",
    61: "Output-enable (read) strobe to the external delay memory, active low.",
    62: "Chip-enable to the external delay memory, active low.",
    125: "Highest address line (A18) of the external delay memory, shared with the L/H word-clock function.",
    126: "'Initial clear': the chip's reset input (active low). It must be high for the CDSP to run.",
    127: "Write strobe from the sub CPU (active low): data on MD0-MD7 is written into the register selected by MA0-MA3.",
    128: "Read strobe from the sub CPU (active low): the CDSP puts the selected register onto MD0-MD7.",
}
for i in range(8):
    CDSP_EXPLAIN[3 + i] = "Data line MD%d of the 8-bit bus over which the sub CPU reads and writes the CDSP's registers." % i
for i in range(4):
    CDSP_EXPLAIN[11 + i] = "Address line MA%d from the sub CPU: MA3-MA0 choose which CDSP register is read or written." % i
    CDSP_EXPLAIN[35 + i] = "Serial digital audio input %d: one of four stereo data streams coming into the sound-field processor from the digital input / decoder side." % i
    CDSP_EXPLAIN[39 + i] = "Serial digital audio output %d: one of four stereo data streams leaving the sound-field processor on their way to the D/A converters." % i
for i in range(3):
    CDSP_EXPLAIN[55 + i] = "Digital audio interface output %d: a ready-formatted digital audio (IEC958-type) data stream from the chip." % i
for p in range(1, 129):
    n = CDSP[p][0]
    if n == 'N.C.':
        CDSP_EXPLAIN[p] = "No connection."
    elif n == 'VDD':
        CDSP_EXPLAIN[p] = "+5 V supply pin. The chip has eight of these (16, 17, 51, 52, 78, 79, 109, 110); all must be at 5 V."
    elif n == 'VSS':
        CDSP_EXPLAIN[p] = "Ground pin."
    elif n[0] == 'D' and n[1:].isdigit():
        CDSP_EXPLAIN[p] = "Data line %s of the 24-bit bus to the external delay memory (RAM IC3, IC4, IC37) that the chip uses to create echoes and reverberation." % n
    elif n[0] == 'A' and n[1:].isdigit():
        CDSP_EXPLAIN[p] = "Address line %s to the external delay memory (RAM IC3, IC4, IC37)." % n
assert sorted(CDSP_EXPLAIN) == list(range(1, 129))

CDSP_CONNECTS = {
    1: ("Sub CPU IC1 (P.C.B. DSP) pin 52, /MCE.", [('dsp-ic1', 52)], 'high'),
    2: ("Sub CPU IC1 (P.C.B. DSP) pin 49, /WAIT.", [('dsp-ic1', 49)], 'high'),
    11: ("Sub CPU IC1 (P.C.B. DSP) pin 56, MA0.", [('dsp-ic1', 56)], 'high'),
    12: ("Sub CPU IC1 (P.C.B. DSP) pin 55, MA1.", [('dsp-ic1', 55)], 'high'),
    13: ("Sub CPU IC1 (P.C.B. DSP) pin 54, MA2.", [('dsp-ic1', 54)], 'high'),
    14: ("Sub CPU IC1 (P.C.B. DSP) pin 53, MA3.", [('dsp-ic1', 53)], 'high'),
    26: ("Sub CPU IC1 (P.C.B. DSP) pin 47, /MUI 'CDSP INPUT MUTE'.", [('dsp-ic1', 47)], 'high'),
    29: ("Sub CPU IC1 (P.C.B. DSP) pin 7, /IRQ 'CDSP interrrupt request'.", [('dsp-ic1', 7)], 'high'),
    126: ("Sub CPU IC1 (P.C.B. DSP) pin 46, /ICB 'CDSP IC' (schematic net /ICB).", [('dsp-ic1', 46)], 'high'),
    127: ("Sub CPU IC1 (P.C.B. DSP) pin 51, /MWE.", [('dsp-ic1', 51)], 'high'),
    128: ("Sub CPU IC1 (P.C.B. DSP) pin 50, /MOE.", [('dsp-ic1', 50)], 'high'),
}
for i in range(8):
    CDSP_CONNECTS[3 + i] = ("Sub CPU IC1 (P.C.B. DSP) pin %d, MD%d." % (57 + i, i), [('dsp-ic1', 57 + i)], 'high')
for p in range(1, 129):
    n = CDSP[p][0]
    if (n[0] in 'DA' and n[1:].isdigit()) or p in (60, 61, 62, 125):
        CDSP_CONNECTS[p] = ("External delay RAM IC3, IC4, IC37 (block diagram, pdfPage 40; schematic lists M5M51008BFP-55).", None, 'medium')
for p in (39, 40, 41, 42):
    CDSP_CONNECTS[p] = ("Toward the D/A converters AK4324 (IC10~13).", None, 'low')


# ---------------------------------------------------------------------------------------------
# assemble
# ---------------------------------------------------------------------------------------------
def links(lst):
    return [{"ic": a, "pin": b} for a, b in lst] if lst else None


def add_connects(o, table, p):
    if p in table:
        text, lk, conf = table[p]
        o["connectsTo"] = text
        o["connectsConfidence"] = conf
        if lk:
            o["links"] = links(lk)


def pads_main():
    P = {}
    for i, x in enumerate(lin(924, 1508, 20)): P[1 + i] = [x, 1331]
    for i, y in enumerate(lin(1271, 684, 20)): P[21 + i] = [1576, y]
    for i, x in enumerate(lin(1508, 925, 20)): P[41 + i] = [x, 614]
    for i, y in enumerate(lin(684, 1271, 20)): P[61 + i] = [866, y]
    return P


def pads_sub():
    P = {}
    for i, y in enumerate(lin(589, 1904, 32)): P[1 + i] = [1040, y]
    for i, y in enumerate(lin(1904, 589, 32)): P[33 + i] = [1460, y]
    return P


def pads_cdsp():
    P = {}
    for i, x in enumerate(lin(784, 1677, 32)): P[1 + i] = [x, 1665]
    for i, y in enumerate(lin(1573, 680, 32)): P[33 + i] = [1765, y]
    for i, x in enumerate(lin(1674, 792, 32)): P[65 + i] = [x, 580]
    for i, y in enumerate(lin(682, 1572, 32)): P[97 + i] = [700, y]
    return P


def build_main():
    pads = pads_main()
    pins = []
    for (p, term, tob, port, pob, pname, pnob, func, on, off, bk) in MAIN:
        page, idx = (25, p) if p <= 29 else (26, p - 29)
        supply = on == D
        unused = func.startswith('Not used')
        if supply:
            sig = ('/' if pob else '') + (port if port in ('RES', 'NMI', 'STBY', 'XTAL', 'EXTAL', 'MD1', 'MD0') else term)
        else:
            sig = ('/' if pnob else '') + pname if pname else ''
        o = {"pin": p, "name": term}
        if tob: o["nameOverbar"] = tob
        o["port"] = port
        if pob: o["portOverbar"] = True
        o["portName"] = pname
        if pnob: o["portNameOverbar"] = True
        if sig: o["signal"] = sig
        o["activeLow"] = bool(pnob or pob)
        o["io"] = on if on in ('I', 'O') else None
        o["function"] = func
        o["powerOn"], o["powerOff"], o["backup"] = on, off, bk
        o["used"] = not unused
        dl, dob = MAIN_DRAW[p]
        o["drawingLabel"] = dl
        if dob: o["drawingOverbar"] = dob
        o["drawingAt"] = pads[p]
        sl, sv = MAIN_SCH[p]
        sch = {"label": sl, "dcV": sv}
        if p in MAIN_SCH_NOTE:
            sch["uncertain"] = True
            sch["note"] = MAIN_SCH_NOTE[p]
        o["schematic"] = sch
        o["explain"] = MAIN_EXPLAIN[p]
        add_connects(o, MAIN_CONNECTS, p)
        if p in MAIN_PROT:
            o["protection"] = MAIN_PROT[p]
        if p in MAIN_AD:
            o["adCheck"] = MAIN_AD[p]
        o["src"] = row_box(page, idx)
        pins.append(o)
    assert [x["pin"] for x in pins] == list(range(1, 81))
    # notes on individual cells
    by = {x["pin"]: x for x in pins}
    by[33]["note"] = "Function text printed as 'posision' (sic, for 'position')."
    by[40]["note"] = "The overbar on HPI suggests the input is low when headphones are plugged in; the schematic prints 4.9 V beside it. Polarity not stated in the manual."
    by[62]["note"] = "'SPI' is not spelled out in this table. The IC DATA page of the on-screen-display chip IC12 M35013-076SP (pdfPage 39) is titled 'Super Impose' and the VIDEO schematic labels the block SUPERIMPOSE, so SPI most likely stands for Super Impose (text laid over the video picture). What exactly is FIXED or AUTO is not stated."
    by[63]["note"] = "See pin 62 for the meaning of 'SPI'."
    by[72]["note"] = "The function text ends in four dots ('LC78213....') as printed: the list of chips on this enable line is not complete in the manual."
    by[14]["note"] = "Unlike the other unused pins this one is listed as an input (I / I / HiZ); it is the CPU's clock-output pin (Ø) left unused."
    return {
        "id": "function-ic1", "ref": "IC1", "board": "FUNCTION",
        "heading": "IC1 : HD64F3337YF16 (P.C.B. FUNCTION)",
        "partNumber": "HD64F3337YF16", "title": "8 bit µ-COM (Main CPU)",
        "headingSrc": [25, 222, 400, 860, 110],
        "pages": [25, 26],
        "role": {
            "beginner": "This is the amplifier's main 'brain': a small computer on a single chip (a microcomputer) on the FUNCTION circuit board. It stays awake whenever the amplifier is plugged in, even in standby, so that it can notice the power switch and the remote control. It reads the front-panel keys, the input-selector knob and the remote control; turns the motor of the volume knob; switches the power relay and the speaker relays; tells the display, the electronic volume chips, the input-switching chips and the on-screen-display chip what to do; exchanges messages with a second microcomputer (the 'sub CPU') that runs the digital sound section; and continuously watches four safety signals: power-supply voltage, DC at the speaker outputs, heat-sink temperature and excess output current. If one of those goes out of range it switches the amplifier off to protect it. When this chip is not running, nothing on the amplifier responds.",
            "technician": "Hitachi H8/3337YF single-chip flash microcomputer, 80-pin QFP, 8 MHz (XL1). Vcc = +5BU (pins 8, 47), AVcc = +5M (pin 29). A/D inputs AN0-AN4 = PRV, PRD, KEY (key ladder), REC (REC OUT selector ladder), THM; DA1 = FAN drive; P30 = PRI over-current input. P31-P34 = /FMT, /MLV, SRY, PRY. P80/P81 = SCK/SDT serial control bus with chip enables CET (P35), CEL1 (P36), CEL2 (P37), CES (P82). SCI0 (CLK, STM, MTS) plus strobes /MRQ (P97) and /SRQ (IRQ2) = link to the sub CPU; /SBR (P95) resets the sub CPU, /FLR (P94) resets the FL drivers. IRQ0 = PDT power detect, IRQ1 = REM, IRQ5 = VSY. P63/P64 = volume motor up/down, P60/P61 = input-selector encoder. SCI1 (TxD1/RxD1) is reserved for flash 'Programboot'. Ports P13-P17, P20-P27, P42-P47 and several others are unused and tied to 0 V.",
            "kind": "derived", "confidence": "high",
            "basis": "Pin table on pdfPages 25-26, block diagram pdfPage 40, DIAG text pdfPages 11 and 21."
        },
        "package": {
            "type": "QFP", "pinCount": 80, "pinsPerSide": [20, 20, 20, 20],
            "pin1": "Bottom side, left end (next to the chamfered bottom-left corner of the outline).",
            "numbering": "counter-clockwise",
            "sides": {"bottom": [1, 20], "right": [21, 40], "top": [41, 60], "left": [61, 80]},
            "sideDirection": {"bottom": "left to right", "right": "bottom to top", "top": "right to left", "left": "top to bottom"},
            "drawingBbox": [625, 395, 1290, 1255], "pdfPage": 25,
            "note": "The drawing lists every alternate function of each pin (address/data bus, host interface, timers); the pin table lists only the function chosen in this amplifier. No pin name in the drawing contradicts the table."
        },
        "pinColumns": ["No.", "Terminal", "Port", "Port Name", "Function", "Power On", "Power Off", "Backup"],
        "columnMap": {"No.": "pin", "Terminal": "name", "Port": "port", "Port Name": "portName", "Function": "function",
                      "Power On": "powerOn", "Power Off": "powerOff", "Backup": "backup"},
        "tableBboxes": [[25, 220, 1688, 2021, 1511], [26, 273, 574, 2022, 2605]],
        "schematicRef": {"pdfPage": 57, "bbox": [1060, 3380, 780, 690],
                         "note": "IC1 'MAIN CPU' symbol on the FUNCTION schematic. The per-pin `schematic` label/dcV values were read from the numbers printed beside this symbol.",
                         "kind": "derived", "confidence": "medium"},
        "pins": pins,
        "stateColumns": {
            "kind": "derived", "confidence": "medium",
            "basis": "The manual prints no legend for these three columns; meanings inferred from the entries and from how the amplifier is powered (+5BU backup supply, power relay).",
            "Power On": "What the pin is while the amplifier is switched on: I = input, O = output.",
            "Power Off": "What the pin is in standby (plugged in, switched off). The CPU is still running: inputs stay inputs (I) so it can see the power switch, remote control and power-detect signal, and every output is parked low (OL).",
            "Backup": "What the pin is while the CPU is only being kept alive by its backed-up 5 V supply (mains removed). Almost every pin is driven low (OL) so nothing floats and wastes current; the analog pins are left high-impedance (HiZ).",
            "plain": "Read the three columns as three situations: amplifier on, amplifier in standby, and amplifier unplugged but still remembering its settings."
        },
        "ioLegend": [
            {"code": "I", "meaning": "Input", "kind": "derived", "confidence": "high"},
            {"code": "O", "meaning": "Output", "kind": "derived", "confidence": "high"},
            {"code": "OL", "meaning": "Output, held at low level (0 V)", "kind": "derived", "confidence": "medium"},
            {"code": "HiZ", "meaning": "High impedance: the pin is neither driven high nor low", "kind": "derived", "confidence": "high"},
            {"code": "---", "meaning": "Not applicable: supply, ground, clock, reset or mode pin, not a port", "kind": "derived", "confidence": "high"},
            {"code": "", "meaning": "Blank cell as printed (unused pins; they are wired to 0 V)", "kind": "derived", "confidence": "medium"},
        ],
        "signalGroups": [
            {"name": "Supply, clock, reset, mode", "pins": [1, 2, 3, 4, 5, 6, 7, 8, 12, 29, 38, 47, 56, 73],
             "plain": "What the chip needs before it can do anything: 5 V, ground, an 8 MHz clock and a released reset."},
            {"name": "Link to the sub CPU (COM)", "pins": [9, 10, 11, 13, 15, 20],
             "plain": "Serial clock and two data lines, a request strobe in each direction, and the sub CPU's reset."},
            {"name": "Power control", "pins": [17, 18, 69],
             "plain": "Power switch in, power-detect in, power relay out."},
            {"name": "Protection inputs", "pins": [30, 31, 34, 65],
             "plain": "Supply voltage (PRV), DC at the outputs (PRD), heat-sink temperature (THM) and over-current (PRI)."},
            {"name": "Front panel and remote", "pins": [19, 21, 22, 32, 33, 16, 26],
             "plain": "Remote receiver, input-selector encoder, key ladder, REC OUT selector, display-driver reset, volume LED."},
            {"name": "Volume motor", "pins": [24, 25], "plain": "Up and down drive for the motorised volume control."},
            {"name": "Audio switching and muting", "pins": [39, 40, 66, 67, 68],
             "plain": "Headphone mute and detect, full mute, main level, speaker relays."},
            {"name": "Serial control bus to peripheral chips", "pins": [70, 71, 72, 74, 75, 76],
             "plain": "One shared clock and data pair plus four chip-enable lines that pick which group of chips listens."},
            {"name": "Video / on-screen display", "pins": [62, 63, 64, 77, 80],
             "plain": "PAL/NTSC and sync selection and the vertical-sync input."},
            {"name": "Fan", "pins": [37], "plain": "Analog fan-speed control voltage."},
            {"name": "Flash programming", "pins": [78, 79], "plain": "Serial lines used only to load the CPU's program."},
        ],
        "diagnostics": [
            {"what": "Supply first: about 5 V on Vcc (pins 8 and 47, rail +5BU) and on AVcc (pin 29, rail +5M), 0 V on Vss (12, 56, 73) and AVss (38). The schematic prints 4.8 V on Vcc and 4.9 V on AVcc. +5BU must be there even in standby.",
             "pins": [8, 47, 29, 12, 56, 73, 38], "kind": "derived", "confidence": "high"},
            {"what": "Reset: /RES (pin 1) must be high (about 5 V) once power is stable. The reset transistor Q3's collector, which is this net, is marked 4.8 V on the schematic. Stuck low = CPU held in reset = dead set.",
             "pins": [1], "kind": "derived", "confidence": "medium"},
            {"what": "Clock: an 8 MHz oscillation on XTAL/EXTAL (pins 2, 3). A DC meter reads roughly half supply (the schematic prints 2.0 V and 2.2 V); an oscilloscope should show the 8 MHz waveform. Use a x10 probe so the probe does not stop the oscillator.",
             "pins": [2, 3], "kind": "derived", "confidence": "high"},
            {"what": "Mode pins: MD1, MD0, /NMI and STBY/FVpp (pins 4-7) all sit near 5 V in normal use.",
             "pins": [4, 5, 6, 7], "kind": "derived", "confidence": "high"},
            {"what": "Will not leave standby: check PSW (pin 17) changes when the power switch is operated, REM (pin 19) idles high and pulses with the remote, PDT (pin 18) is at its normal level (4.7 V printed), then watch PRY (pin 69) and the power relay.",
             "pins": [17, 19, 18, 69], "kind": "derived", "confidence": "medium"},
            {"what": "Turns on, then off again (protection): read the protection history in DIAG, then measure the matching pin. PS PRT = PRV pin 30 (normal 3-20 % of 5 V, about 0.15-1.0 V). DC PRT = PRD pin 31 (normal 1-13 %, about 0.05-0.65 V). TMP PRT = THM pin 34 (normal 6-40 %, about 0.3-2.0 V; trips below 5 %, 0.25 V). I PROTECTION = PRI pin 65 (logic input, 0 V printed on the schematic).",
             "pins": [30, 31, 34, 65], "kind": "derived", "confidence": "high"},
            {"what": "Powered but silent: /FMT (pin 66) high means not muted, SRY (pin 68) high means the speaker relays are driven (the schematic prints 4.8 V on both), and check /HMT (39) and /HPI (40) for the headphone path.",
             "pins": [66, 68, 39, 40], "kind": "derived", "confidence": "medium"},
            {"what": "Digital section dead: /SBR (pin 15) must be high so the sub CPU is out of reset, and CLK, STM, MTS, /MRQ and /SRQ (pins 9, 10, 11, 13, 20) should show bursts of activity. DIAG menu 10 STATUS (1) displays these as bits.",
             "pins": [15, 9, 10, 11, 13, 20], "kind": "derived", "confidence": "medium"},
            {"what": "Blank display: /FLR (pin 16) must be high (4.8 V printed), and SCK, SDT, CEL1 and CEL2 (pins 74, 75, 71, 72) should pulse when the display changes.",
             "pins": [16, 74, 75, 71, 72], "kind": "derived", "confidence": "medium"},
        ],
        "notes": [
            {"text": "No legend is printed for the Power On / Power Off / Backup columns; see `stateColumns` for the derived meaning.", "kind": "derived", "src": [25, 1740, 1690, 500, 60]},
            {"text": "The package drawing shows the full Hitachi pin names; the table's Terminal column shortens them.", "kind": "derived", "src": [25, 625, 395, 1290, 1255]},
            {"text": "DIAG menu 9 (AD DATA CHK): 'The A/D conversion value (5ch) of the main CPU (IC1 of the function circuit board) detecting the REC OUT selector, the main unit key, protection, etc. is divided into 2 pages and displayed in % by using the sub-menu. (5V as 100%).' The five channels are pins 30-34 (PRV, PRD, KEY, REC, THM), so a displayed percentage times 0.05 is the voltage to expect on the pin.",
             "kind": "derived", "confidence": "high", "src": [21, 222, 1455, 1880, 190]},
        ],
    }


def build_sub():
    pads = pads_sub()
    pins = []
    for (p, port, name, io, func, group) in SUB:
        if p <= 20:
            src = row_box(27, p)
        elif p <= 52:
            src = row_box(28, p - 20)
        elif p <= 56:
            src = split_box(28, 33, 4, p - 53)
        else:
            src = split_box(28, 34, 8, p - 57)
        o = {"pin": p, "name": port, "portName": name}
        sig = name
        if name == 'NC': sig = ''
        if sig: o["signal"] = sig
        o["activeLow"] = name.startswith('/')
        o["io"] = io
        o["function"] = func
        if group: o["group"] = group
        o["used"] = name != 'NC'
        dl, dob = SUB_DRAW[p]
        o["drawingLabel"] = dl
        if dob: o["drawingOverbar"] = dob
        o["drawingAt"] = pads[p]
        if p in SUB_DRAW_NOTE:
            o["drawingNote"] = SUB_DRAW_NOTE[p]
        sl, sv = SUB_SCH[p]
        o["schematic"] = {"label": sl, "dcV": sv}
        if p == 15:
            o["schematic"]["note"] = "No separate value is printed at /STBY; the pin is tied to the same node as VCC, /NMI, MD0 and MD1, which are each marked 5.1."
        if p == 8:
            o["schematic"]["note"] = "The 4.8 is printed above the /RES label, next to the part number of resonator XL5."
        o["explain"] = SUB_EXPLAIN[p]
        add_connects(o, SUB_CONNECTS, p)
        if p in SUB_DIAG:
            o["diagStatus"] = {"text": SUB_DIAG[p][0], "src": SUB_DIAG[p][1]}
        o["src"] = src
        pins.append(o)
    assert [x["pin"] for x in pins] == list(range(1, 65))
    by = {x["pin"]: x for x in pins}
    by[7]["note"] = "Function printed 'interrrupt' with three r's (sic)."
    by[15]["note"] = "Port column printed '/SYBY' (sic); Name column '/STBY'."
    by[17]["note"] = "'AC3PLav' is the manual's name for the AC-3 / Pro Logic decoder, YSS249 (IC5)."
    by[22]["note"] = "Function printed 'RECIEVE' (sic)."
    for p in (25, 26, 27):
        by[p]["note"] = "The Name column prints the last character as a capital letter O (%s); the Port column and the schematic print the digit 0 (%s)." % (by[p]["portName"], by[p]["portName"][:-1] + '0')
    by[4]["note"] = "Name printed 'CD0' with a digit zero; the schematic prints the net as 'CDO'."
    by[1]["note"] = "The table prints the name as 'KM1'; the schematic prints the net as '/KM1'."
    by[45]["note"] = "The table prints the name as '/DTSRST'; the schematic prints the net as '/DRST'."
    by[46]["uncertain"] = True
    by[46]["note"] = "I/O is printed 'I' (input). The neighbouring reset output /ICA (pin 17) is 'O', and /ICB reaches the CDSP's /IC pin, so either the table's direction is a slip or /ICB is generated elsewhere and only monitored here. Not resolved from the IC data pages."
    by[18]["uncertain"] = True
    by[18]["note"] = "Function is given only as 'A/D'; what the line does to the A/D converter is not stated."
    by[30]["note"] = SUB_DRAW_NOTE[30]
    return {
        "id": "dsp-ic1", "ref": "IC1", "board": "DSP",
        "heading": "IC1 : HD6473257P10 (P.C.B. DSP)",
        "partNumber": "HD6473257P10", "title": "8 bit µ-COM (Sub CPU)",
        "headingSrc": [27, 225, 400, 720, 110],
        "pages": [27, 28],
        "role": {
            "beginner": "A second, smaller microcomputer that lives on the DSP circuit board and looks after the digital sound chips. The main CPU tells it what the user wants (which input, which sound program). The sub CPU then sets up the digital-input receiver (called DIR), the Dolby Digital (AC-3) / Pro Logic decoder, the DTS decoder and Yamaha's sound-field processor (the CDSP), keeps an eye on their error signals, and mutes the sound for a moment while things change so that you do not hear clicks. It only runs while the amplifier is switched on: in standby the main CPU holds it in reset. If it fails, analog sources may still play but digital inputs and sound-field effects will not work properly.",
            "technician": "Hitachi H8/325 single-chip microcomputer (HD6473257 = PROM version), 64-pin shrink DIP, 20 MHz (XL5, CSA20.00MXZ040), supply +5D. Port 1 = MA0-MA3 plus /MCE, /MWE, /MOE, /WAIT and port 3 = MD0-MD7: 8-bit parallel host bus to the CDSP YSS214. SCI0 (TXD0, RXD0, SCK0 with /CE and /RSEL) = serial interface to AC3PLav (YSS249) and the DTS decoder. SCI1 (TXD1 = STM, RXD1 = MTS, SCK1 = CLK) plus /IS (MRQ) and /OS (SRQ) = link to the main CPU. P60-P63 = DIR control port (KM1, CLD, CCK, CD0). IRQ0-IRQ2 = /DIRER, DTS, CDSP /IRQ. Port 2 = DTS decoder control (/DTSB, MODA-C, PINIT, /DTSRST), /ICB, /MUI. P72 = DMT (DAC mute), P74-P77 = MUTO and the three optical-input sense lines, P40-P42 = /ICA, /AD, ADSEL.",
            "kind": "derived", "confidence": "high",
            "basis": "Pin table on pdfPages 27-28, DSP schematic symbol on pdfPage 56, DIAG menu 10 STATUS text on pdfPage 22."
        },
        "package": {
            "type": "DIP", "pinCount": 64, "pinsPerSide": [32, 32],
            "pin1": "Top of the left-hand row; a circular index mark is drawn inside the outline at the top left, beside pin 2.",
            "numbering": "counter-clockwise",
            "sides": {"left": [1, 32], "right": [33, 64]},
            "sideDirection": {"left": "top to bottom", "right": "bottom to top"},
            "drawingBbox": [860, 555, 800, 1395], "pdfPage": 27,
            "note": "Drawn as a 64-pin dual-in-line package (the 'P' in the part number). Drawing and table disagree on pin 30 (drawing P55/TXD1, table P55/SCK1): see that pin."
        },
        "pinColumns": ["No.", "Port", "Name", "I/O", "Function"],
        "columnMap": {"No.": "pin", "Port": "name", "Name": "portName", "I/O": "io", "Function": "function"},
        "tableBboxes": [[27, 457, 2120, 1574, 1054], [28, 551, 533, 1579, 2259]],
        "schematicRef": {"pdfPage": 56, "bbox": [3105, 2190, 1030, 340],
                         "note": "IC1 (HD6473257P) symbol on the DSP schematic; the per-pin `schematic` label/dcV values were read from it. '~' is how the schematic marks a line that carries pulses rather than a steady level.",
                         "kind": "derived", "confidence": "medium"},
        "pins": pins,
        "ioLegend": [
            {"code": "I", "meaning": "Input", "kind": "derived", "confidence": "high"},
            {"code": "O", "meaning": "Output", "kind": "derived", "confidence": "high"},
            {"code": "I/O", "meaning": "Input and output (bidirectional bus line)", "kind": "derived", "confidence": "high"},
            {"code": "IRQ", "meaning": "Interrupt request input", "kind": "derived", "confidence": "high"},
            {"code": "", "meaning": "Blank as printed: supply, ground, clock, reset, mode or unused pin", "kind": "derived", "confidence": "high"},
            {"code": "/", "meaning": "A leading slash in a name marks an active-low signal (this table uses a slash where the drawing uses an overbar)", "kind": "derived", "confidence": "high"},
        ],
        "signalGroups": [
            {"name": "Supply, clock, reset, mode", "pins": [8, 9, 10, 11, 12, 13, 14, 15, 16, 39, 48],
             "plain": "5 V, ground, the 20 MHz clock, reset and the pins strapped to +5 V."},
            {"name": "Link to the main CPU", "pins": [28, 29, 30, 31, 32],
             "plain": "Serial data each way, the clock from the main CPU and a request strobe each way."},
            {"name": "DIR (digital input receiver) control", "pins": [1, 2, 3, 4, 5, 17],
             "plain": "Mode force, a three-wire control port, the error interrupt and the reset shared with the AC-3 decoder."},
            {"name": "AC-3 / Pro Logic and DTS decoder serial interface", "pins": [21, 22, 23, 24, 25, 26, 27],
             "plain": "Serial data, clock and enables shared by the two decoders, plus their mute and request flags."},
            {"name": "DTS decoder control", "pins": [6, 40, 41, 42, 43, 44, 45],
             "plain": "Board-fitted detect, mode lines, PLL initialise, reset and the decoder's interrupt."},
            {"name": "CDSP (YSS214) host bus", "pins": [7, 46, 47, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64],
             "plain": "8 data lines, 4 address lines, chip-enable, write and read strobes, wait, interrupt, reset and input mute."},
            {"name": "Converters and input sensing", "pins": [18, 19, 33, 35, 36, 37, 38],
             "plain": "A/D control and source select, DAC mute, RF-demodulator mute flag and the three optical-input sense lines."},
        ],
        "diagnostics": [
            {"what": "Supply: +5 V on VCC (pins 14 and 39; 5.1 V printed on the schematic, rail +5D) and 0 V on VSS (16, 48).",
             "pins": [14, 39, 16, 48], "kind": "derived", "confidence": "high"},
            {"what": "Reset: /RES (pin 8) must be high (4.8 V printed). It follows the main CPU's /SBR output, which is low in standby, so a low here with the amplifier on points back to the main CPU or the wiring between the boards.",
             "pins": [8], "kind": "derived", "confidence": "medium"},
            {"what": "Clock: 20 MHz on XTAL/EXTAL (pins 9, 10); a DC meter reads about half supply (2.0 V and 2.3 V printed).",
             "pins": [9, 10], "kind": "derived", "confidence": "high"},
            {"what": "Strap pins MD1, MD0, /NMI, /STBY (pins 11, 12, 13, 15) at +5 V.",
             "pins": [11, 12, 13, 15], "kind": "derived", "confidence": "high"},
            {"what": "Talking to the main CPU: activity on TXD1, RXD1, SCK1, /IS, /OS (pins 28-32). The manual's own check is 'Malfunction of sub-CPU: Check the version of CPU by using Menu No.11 and communication operation by using Menu No.10.'",
             "pins": [28, 29, 30, 31, 32], "kind": "derived", "confidence": "high",
             "manualText": "Malfunction of sub-CPU: Check the version of CPU by using Menu No.11 and communication operation by using Menu No.10.",
             "src": [13, 594, 775, 1595, 55]},
            {"what": "Talking to the CDSP: /MCE, /MWE, /MOE (pins 52, 51, 50) pulse low and MD0-MD7 change whenever a sound program or parameter is changed; /WAIT (49) and /IRQ (7) idle high (5.1 V printed).",
             "pins": [52, 51, 50, 49, 7], "kind": "derived", "confidence": "medium"},
            {"what": "No sound from digital sources: check DMT (pin 33, high = DACs muted) and the error inputs /DIRER (5), AC3MT (21) and MUTO (35); DIAG menu 10 STATUS (1) shows the same flags as bits.",
             "pins": [33, 5, 21, 35], "kind": "derived", "confidence": "medium"},
        ],
        "notes": [
            {"text": "This table writes active-low names with a leading slash (/RES, /IRQ ...) and has no overbars; the package drawing above it uses overbars.", "kind": "derived", "src": [27, 457, 2120, 1574, 1054]},
            {"text": "Rows 53-56 share one Function cell, 'CDSP address', and rows 57-64 share 'CDSP data bus' (each printed once with a brace). The text is repeated on every pin here with `group` set.", "kind": "derived", "src": [28, 1190, 2181, 940, 611]},
            {"text": "No I/O legend is printed for this IC.", "kind": "derived", "src": [28, 551, 533, 1579, 2259]},
        ],
    }


def build_cdsp():
    pads = pads_cdsp()
    pins = []
    for p in range(1, 129):
        name, io, func = CDSP[p]
        if p <= 24:
            src = row_box(29, p)
        elif p <= 76:
            src = row_box(30, p - 24)
        else:
            src = row_box(31, p - 76)
        o = {"pin": p, "name": name}
        if name not in ('N.C.',):
            o["signal"] = name
        o["activeLow"] = name.startswith('/')
        o["io"] = io
        o["function"] = func
        o["used"] = name != 'N.C.'
        o["drawingLabel"] = CDSP_DRAW_SEQ[p - 1]
        o["drawingAt"] = pads[p]
        if p in CDSP_SCH:
            sl, sv = CDSP_SCH[p]
            sch = {"label": sl, "dcV": sv}
            if p in CDSP_SCH_NOTE:
                sch["uncertain"] = True
                sch["note"] = CDSP_SCH_NOTE[p]
            if p in CDSP_SCH_PLAIN_NOTE:
                sch["note"] = CDSP_SCH_PLAIN_NOTE[p]
            o["schematic"] = sch
        o["explain"] = CDSP_EXPLAIN[p]
        add_connects(o, CDSP_CONNECTS, p)
        o["src"] = src
        pins.append(o)
    by = {x["pin"]: x for x in pins}
    by[30]["note"] = "The table says 'normally unconnected'; the schematic labels the pin TEST and prints 5.0 V beside it."
    by[29]["diagStatus"] = {"text": SUB_DIAG[7][0], "src": SUB_DIAG[7][1]}
    by[28]["note"] = "Which level selects which mode is not stated; the schematic prints 5.0 V beside MDS."
    for p in (55, 56, 57):
        by[p]["note"] = "Where these outputs go in this amplifier is not stated on the IC data pages."
    return {
        "id": "dsp-ic2", "ref": "IC2", "board": "DSP",
        "heading": "IC2 : YSS214 (P.C.B. DSP)",
        "partNumber": "YSS214", "title": "CDSP",
        "headingSrc": [29, 218, 400, 620, 110],
        "pages": [29, 30, 31],
        "role": {
            "beginner": "Yamaha's own sound-field processor chip, called the CDSP in this manual. It is the part that creates the 'concert hall', 'movie theater' and other surround effects. Digital audio goes in; the chip calculates echoes and reverberation, using three memory chips as its delay line (a store that holds sound for a fraction of a second); and digital audio for the speaker channels comes out toward the digital-to-analog converters. It also contains the noise generator that makes the speaker test tone. It has no program of its own that a repairer can see: the sub CPU loads its settings over an 8-bit data bus. The manual warns that the self-diagnosis cannot detect a failure of this chip, so it has to be judged by checking the signals going in and coming out.",
            "technician": "YSS214 (the schematic prints YSS214-F), 128-pin QFP, +5 V on eight VDD pins (16, 17, 51, 52, 78, 79, 109, 110), eight VSS pins (19, 20, 48, 49, 75, 76, 112, 113). Clocks: MCLK 256fs in (44), SCLK 64fs out (54), /SYW sync in (43). Audio: SI0-SI3 serial in (35-38), SO0-SO3 serial out (39-42), DIT0-DIT2 digital audio interface out (55-57), /MUI input gate (26), /MUO output mute (27). External delay RAM: A0-A18 (97-107, 118-125), D0-D23 (96-84, 73-63), /CE, /OE, /WE (62, 61, 60), DBOE (58). Host: 8-bit parallel MD0-MD7 (3-10), MA0-MA3 (11-14), /MCE (1), /MWE (127), /MOE (128), /WAIT (2, open drain), /IRQ (29, open drain), all to the sub CPU; alternative serial control port XCLK, /CRS, CDI, CDO (31-34); MDS (28) selects the host mode; /IC (126) = initial clear. 25 pins are N.C.",
            "kind": "derived", "confidence": "high",
            "basis": "Pin table on pdfPages 29-31, block diagram pdfPage 40, troubleshooting text on pdfPage 13."
        },
        "package": {
            "type": "QFP", "pinCount": 128, "pinsPerSide": [32, 32, 32, 32],
            "pin1": "Bottom side, left end; a circular index mark is drawn inside the outline at the bottom-left corner, beside pins 127/128 and 1.",
            "numbering": "counter-clockwise",
            "sides": {"bottom": [1, 32], "right": [33, 64], "top": [65, 96], "left": [97, 128]},
            "sideDirection": {"bottom": "left to right", "right": "bottom to top", "top": "right to left", "left": "top to bottom"},
            "drawingBbox": [505, 470, 1440, 1360], "pdfPage": 29,
            "note": "All 128 labels on the drawing agree with the Name column of the table (the drawing prints 'N. C.' with a space)."
        },
        "pinColumns": ["No.", "Name", "I/O", "Function"],
        "pinColumnsNote": "pdfPages 29 and 30 print the headings as 'No. / Name / I/O / Function'; pdfPage 31 prints 'No. / NAME / I/O / FUNCTION'.",
        "columnMap": {"No.": "pin", "Name": "name", "I/O": "io", "Function": "function"},
        "tableBboxes": [[29, 536, 1918, 1349, 1248], [30, 626, 527, 1349, 2649], [31, 544, 527, 1349, 2647]],
        "schematicRef": {"pdfPage": 56, "bbox": [3080, 2890, 1180, 1260],
                         "note": "IC2 'CDSP' symbol (YSS214-F) on the DSP schematic. The symbol is drawn with pins 1-32 along the top, 33-64 down the left, 65-96 along the bottom and 97-128 up the right, which is not how the package drawing on pdfPage 29 is oriented. On the schematic the RAM buses are labelled CA0-CA18 and CD0-CD23.",
                         "kind": "derived", "confidence": "medium"},
        "pins": pins,
        "ioLegend": [
            {"code": "I", "meaning": "Input", "src": [31, 538, 3195, 130, 45]},
            {"code": "O", "meaning": "Output", "src": [31, 714, 3195, 190, 45]},
            {"code": "+", "meaning": "Built-in pull-up resistor", "src": [31, 949, 3195, 440, 45]},
            {"code": "s", "meaning": "Schmidt input", "src": [31, 1473, 3195, 290, 45]},
            {"code": "OD", "meaning": "Open drain", "src": [31, 538, 3245, 270, 45]},
            {"code": "N.C.", "meaning": "Non-connect (unconnected)", "src": [31, 949, 3245, 580, 45]},
            {"code": "Is", "meaning": "Schmitt-trigger input (I + s)", "kind": "derived", "confidence": "high"},
            {"code": "Is+", "meaning": "Schmitt-trigger input with built-in pull-up resistor", "kind": "derived", "confidence": "high"},
            {"code": "Is/O", "meaning": "Bidirectional: Schmitt-trigger input / output", "kind": "derived", "confidence": "high"},
            {"code": "Is+/O", "meaning": "Bidirectional: Schmitt-trigger input with pull-up / output", "kind": "derived", "confidence": "high"},
            {"code": "–", "meaning": "No signal direction (supply, ground or unconnected pin)", "kind": "derived", "confidence": "high"},
        ],
        "ioLegendText": {"text": "I: Input   O: Output   +: Built-in pull-up resistor   s: Schmidt input   OD: Open drain   N.C.: Non-connect (unconnected)",
                         "plain": "Key to the I/O column. I = input, O = output. A small s means a Schmitt-trigger input (one that ignores small amounts of noise; the manual spells it 'Schmidt'). A + means the chip has its own pull-up resistor on that pin, so it reads high if nothing drives it. OD = open drain: the pin can only pull low and needs a resistor to pull it high. N.C. = not connected.",
                         "src": [31, 530, 3190, 1250, 105]},
        "signalGroups": [
            {"name": "Supply", "pins": [16, 17, 51, 52, 78, 79, 109, 110, 19, 20, 48, 49, 75, 76, 112, 113],
             "plain": "Eight +5 V pins and eight ground pins spread around the package."},
            {"name": "Clocks, sync and reset", "pins": [43, 44, 54, 126],
             "plain": "Master clock in, bit clock out, sync in and the reset ('initial clear')."},
            {"name": "Host bus (sub CPU)", "pins": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 28, 29, 127, 128],
             "plain": "8 data lines, 4 address lines and the strobes the sub CPU uses to program the chip."},
            {"name": "Serial control port", "pins": [31, 32, 33, 34], "plain": "An alternative way to control the chip; the sub CPU uses the parallel bus."},
            {"name": "Audio data", "pins": [26, 27, 35, 36, 37, 38, 39, 40, 41, 42, 55, 56, 57],
             "plain": "Four serial audio inputs, four serial audio outputs, three digital-interface outputs and the mute/gate lines."},
            {"name": "External delay memory", "pins": [58, 60, 61, 62] + list(range(63, 74)) + list(range(84, 108)) + list(range(118, 126)),
             "plain": "19 address lines, 24 data lines and three control strobes to the RAM chips that hold the delayed sound."},
            {"name": "Test", "pins": [30], "plain": "Factory test pin."},
        ],
        "diagnostics": [
            {"what": "The manual's own guidance: 'Malfunction of CDSP (YSS214): As it is undetectable by using DIAG, check the signals before and after CDSP.'",
             "pins": [35, 36, 37, 38, 39, 40, 41, 42], "kind": "manual", "src": [13, 592, 905, 1570, 55],
             "plain": "The self-test cannot tell you this chip has failed. Compare the digital audio going in (SI pins) with what comes out (SO pins)."},
            {"what": "Test tone: 'The test tone of this product is output from the noise generator which is built in the CDSP (YSS214) through DAC (AK4324). If the test tone is not output through the connector #7 of the DSP circuit board, an abnormality exists in either CDSP or DAC.'",
             "pins": [39, 40, 41, 42], "kind": "manual", "src": [13, 592, 975, 1640, 185],
             "plain": "The speaker test tone is made inside this chip. If no test tone reaches connector #7 of the DSP board, either this chip or the D/A converter after it is faulty."},
            {"what": "Supply: 5 V on all eight VDD pins (16, 17, 51, 52, 78, 79, 109, 110; 5.0 V printed on the schematic) and 0 V on the eight VSS pins.",
             "pins": [16, 17, 51, 52, 78, 79, 109, 110, 19, 20, 48, 49, 75, 76, 112, 113], "kind": "derived", "confidence": "high"},
            {"what": "Reset: /IC (pin 126) must be high (5.1 V printed; schematic net /ICB).",
             "pins": [126], "kind": "derived", "confidence": "high"},
            {"what": "Clocks: MCLK (pin 44, 256fs: about 11.3 MHz at 44.1 kHz, 12.3 MHz at 48 kHz) and /SYW (pin 43) must be present; SCLK (pin 54, 64fs) appears only if the chip is running.",
             "pins": [44, 43, 54], "kind": "derived", "confidence": "medium"},
            {"what": "Alive check on the delay-memory buses: the schematic prints about 2.1 V on the data lines (CD0-CD23) and 2.5 V on the address lines (CA0-CA11). Those are the averages of rapidly toggling lines, so a line stuck at 0 V or 5 V is suspect.",
             "pins": list(range(63, 74)) + list(range(84, 108)) + [118], "kind": "derived", "confidence": "medium"},
            {"what": "Host bus idle levels: /MCE, /MWE, /MOE, /WAIT and /IRQ (pins 1, 127, 128, 2, 29) all rest high (5.1 V printed) and pulse low only while the sub CPU is loading a program or parameter.",
             "pins": [1, 127, 128, 2, 29], "kind": "derived", "confidence": "medium"},
        ],
        "notes": [
            {"text": "No internal block diagram is printed for this IC on pdfPages 29-31.", "kind": "derived", "src": [29, 505, 470, 1440, 1360]},
            {"text": "The I/O legend is printed once, under the last part of the table on pdfPage 31.", "kind": "derived", "src": [31, 530, 3190, 1250, 105]},
            {"text": "'fs' in the clock descriptions means the audio sampling frequency (for example 44.1 kHz for CD), so 256fs and 64fs are 256 and 64 times that.", "kind": "general", "confidence": "high", "src": [30, 626, 1493, 1349, 50]},
        ],
    }


def main():
    ics = [build_main(), build_sub(), build_cdsp()]
    doc = {
        "_doc": ("IC data, part A (manual pages 23-29): the pin tables and package drawings of the main CPU (IC1, P.C.B. FUNCTION, HD64F3337YF16), "
                 "the sub CPU (IC1, P.C.B. DSP, HD6473257P10) and the CDSP sound-field processor (IC2, P.C.B. DSP, YSS214). Shape follows work/tasks/IC_SCHEMA.md: "
                 "`ics[]`, each with `package`, `pinColumns`, `pins[]`, `ioLegend`, `diagnostics`, `notes`. No block diagram is printed for these three ICs, so there is no `blockDiagram`. "
                 "TRANSCRIBED (kind manual) pin fields: `pin`, `name`, `port`, `portName`, `io` (sub CPU and CDSP), `function`, `powerOn`, `powerOff`, `backup`, `group`, `drawingLabel`. "
                 "`columnMap` on each IC says which printed column each field holds, because the three tables use different headings: for the main CPU `name` = Terminal, `port` = Port, `portName` = Port Name; "
                 "for the sub CPU `name` = Port column (the chip's own pin name) and `portName` = Name column (the signal name in this amplifier); for the CDSP `name` = Name. "
                 "Overbars: the main CPU table and both microcomputer drawings mark active-low names with an overbar; `nameOverbar` / `drawingOverbar` list the overlined parts and `portOverbar` / `portNameOverbar` are true when that cell is overlined. "
                 "The sub CPU and CDSP tables print a leading slash instead and that slash is kept in the text. `activeLow` is true when the signal used in this amplifier is printed active-low either way. "
                 "The main CPU table has no I/O column: its `io` is copied from the Power On column (I or O) and is null for supply/clock pins. Cells printed as three dashes are stored as '---', blank cells as '', the CDSP's single dash as '–'. "
                 "ADDED fields beyond the schema (all kind derived unless they carry their own `kind`): `signal` (uniform net name with '/' for active low), `used` (false for N.C./Not used pins), "
                 "`explain` (plain-language sentence on what the pin does in this amplifier), `connectsTo` + `connectsConfidence` + `links` (machine-readable {ic, pin} cross references between these three ICs), "
                 "`drawingAt` ([x, y] centre of the pin's pad/lead on the package drawing, page pixels on `package.pdfPage`), `drawingNote` (drawing/table disagreement), "
                 "`schematic` {label, dcV} = the net label and the DC voltage printed beside that pin on the schematic symbol located by the IC's `schematicRef` (dcV is a string as printed, '~' = marked as a pulsing line, '' = nothing printed; "
                 "these are cross-references read from the schematic sheets, confidence medium, and the schematic task's data wins if it differs), "
                 "`protection` / `adCheck` (main CPU: the DIAG protection display and AD DATA CHK item that belong to the pin, quoted verbatim from pdfPages 11 and 21 with a `plain` rewrite; `normalVolts` and `standardValues[].volts` are derived as percent x 5 V because the manual says '5V as 100%'; "
                 "`adCheck.standardValues` copies the manual's standard-value tables for the KEY and REC readings so the expected voltage for each key / selector position can be shown beside the pin), "
                 "`diagStatus` (sub CPU / CDSP: the DIAG menu 10 STATUS bit that shows the signal, quoted from pdfPage 22; the pin-to-bit match is derived from the names), `note` and `uncertain`. "
                 "Per IC: `heading`, `headingSrc`, `pages`, `columnMap`, `tableBboxes`, `schematicRef`, `signalGroups`, `stateColumns` (main CPU: derived meaning of the Power On / Power Off / Backup columns), `ioLegendText` (CDSP: the printed legend verbatim plus a plain rewrite). "
                 "Top level: `crossLinks` (the main-CPU/sub-CPU serial link, the sub-CPU/CDSP bus and the four protection inputs as machine-readable pin pairs) and `relatedIcData` (where the chips these CPUs control have their own IC DATA pages). "
                 "`src` everywhere is the compact form [pdfPage, x, y, w, h] in 300-dpi page pixels; manualPage = pdfPage - 2 on these pages (see `pageMap`). Pin `src` is the table row."),
        "_task": "T05",
        "_pages": [25, 26, 27, 28, 29, 30, 31],
        "pageMap": [{"pdfPage": p, "manualPage": p - 2} for p in range(25, 32)],
        "sectionHeading": {"text": "IC DATA", "src": [25, 222, 300, 330, 60]},
        "crossLinks": {
            "kind": "derived",
            "basis": "Signal names shared between the pin tables (e.g. STM/MTS/CLK/MRQ/SRQ on both CPUs; MA/MD//MCE//MWE//MOE//WAIT//IRQ on sub CPU and CDSP) and the net labels on the schematic symbols.",
            "linkConnector": {"signals": ["CLK", "STM", "MTS", "/MRQ", "/SBR", "/SRQ"],
                              "where": "Connector marked #6 on the DSP schematic, going to the FUNCTION board: these six lines are the whole main-CPU/sub-CPU link and are the easiest place to probe it.",
                              "src": [56, 7040, 850, 110, 200], "kind": "derived", "confidence": "medium"},
            "mainToSub": [
                {"signal": "CLK", "from": {"ic": "function-ic1", "pin": 9}, "to": {"ic": "dsp-ic1", "pin": 30}, "direction": "main to sub", "plain": "Serial clock."},
                {"signal": "MTS", "from": {"ic": "function-ic1", "pin": 11}, "to": {"ic": "dsp-ic1", "pin": 29}, "direction": "main to sub", "plain": "Serial data, main to sub."},
                {"signal": "STM", "from": {"ic": "dsp-ic1", "pin": 28}, "to": {"ic": "function-ic1", "pin": 10}, "direction": "sub to main", "plain": "Serial data, sub to main."},
                {"signal": "/MRQ", "from": {"ic": "function-ic1", "pin": 13}, "to": {"ic": "dsp-ic1", "pin": 31}, "direction": "main to sub", "plain": "Main CPU asks to transmit."},
                {"signal": "/SRQ", "from": {"ic": "dsp-ic1", "pin": 32}, "to": {"ic": "function-ic1", "pin": 20}, "direction": "sub to main", "plain": "Sub CPU asks to transmit."},
                {"signal": "/SBR", "from": {"ic": "function-ic1", "pin": 15}, "to": {"ic": "dsp-ic1", "pin": 8}, "direction": "main to sub", "plain": "Main CPU resets the sub CPU.", "confidence": "medium"},
            ],
            "subToCdsp": [
                {"signal": "MD0-MD7", "from": {"ic": "dsp-ic1", "pins": [57, 58, 59, 60, 61, 62, 63, 64]}, "to": {"ic": "dsp-ic2", "pins": [3, 4, 5, 6, 7, 8, 9, 10]}, "direction": "both ways", "plain": "8-bit data bus."},
                {"signal": "MA0-MA3", "from": {"ic": "dsp-ic1", "pins": [56, 55, 54, 53]}, "to": {"ic": "dsp-ic2", "pins": [11, 12, 13, 14]}, "direction": "sub CPU to CDSP", "plain": "Register address."},
                {"signal": "/MCE", "from": {"ic": "dsp-ic1", "pin": 52}, "to": {"ic": "dsp-ic2", "pin": 1}, "direction": "sub CPU to CDSP", "plain": "Chip enable."},
                {"signal": "/MWE", "from": {"ic": "dsp-ic1", "pin": 51}, "to": {"ic": "dsp-ic2", "pin": 127}, "direction": "sub CPU to CDSP", "plain": "Write strobe."},
                {"signal": "/MOE", "from": {"ic": "dsp-ic1", "pin": 50}, "to": {"ic": "dsp-ic2", "pin": 128}, "direction": "sub CPU to CDSP", "plain": "Read strobe."},
                {"signal": "/WAIT", "from": {"ic": "dsp-ic2", "pin": 2}, "to": {"ic": "dsp-ic1", "pin": 49}, "direction": "CDSP to sub CPU", "plain": "CDSP asks the sub CPU to wait."},
                {"signal": "/IRQ", "from": {"ic": "dsp-ic2", "pin": 29}, "to": {"ic": "dsp-ic1", "pin": 7}, "direction": "CDSP to sub CPU", "plain": "Interrupt request."},
                {"signal": "/MUI", "from": {"ic": "dsp-ic1", "pin": 47}, "to": {"ic": "dsp-ic2", "pin": 26}, "direction": "sub CPU to CDSP", "plain": "Input mute / serial data input gate."},
                {"signal": "/ICB", "from": {"ic": "dsp-ic1", "pin": 46}, "to": {"ic": "dsp-ic2", "pin": 126}, "direction": "uncertain", "plain": "CDSP reset (initial clear). The sub CPU table prints its pin as an input.", "uncertain": True},
            ],
            "protection": [
                {"display": "I PROTECTION", "ic": "function-ic1", "pin": 65, "signal": "PRI"},
                {"display": "PS PRT", "ic": "function-ic1", "pin": 30, "signal": "PRV"},
                {"display": "DC PRT", "ic": "function-ic1", "pin": 31, "signal": "PRD"},
                {"display": "TMP PRT", "ic": "function-ic1", "pin": 34, "signal": "THM"},
            ],
        },
        "relatedIcData": {
            "kind": "derived",
            "basis": "Headings of the following IC DATA pages (another task's pages) matched to the chip names in these pin tables. `expectedId` follows the IC_SCHEMA id rule (board + ref) and has not been checked against the part-B file.",
            "items": [
                {"heading": "IC5 : YSS249 (P.C.B. DSP)", "partNumber": "YSS249", "title": "AC3PLav", "calledHere": "AC3PLav", "pdfPages": [32, 33, 34], "expectedId": "dsp-ic5",
                 "src": [32, 272, 408, 515, 39], "controlledBy": [{"ic": "dsp-ic1", "pins": [17, 21, 24, 25, 26, 27]}]},
                {"heading": "IC6 : PM4007A", "partNumber": "PM4007A", "title": "AC-3 RF Demodulator", "calledHere": "DEM", "pdfPages": [35, 36, 37], "expectedId": "dsp-ic6",
                 "src": [35, 217, 413, 288, 37], "controlledBy": [{"ic": "dsp-ic1", "pins": [35]}]},
                {"heading": "IC8 : YM3436DK (P.C.B. DSP)", "partNumber": "YM3436DK", "title": "DIR ( Digital Format Interface Receiver )", "calledHere": "DIR", "pdfPages": [38], "expectedId": "dsp-ic8",
                 "src": [38, 277, 404, 573, 45], "controlledBy": [{"ic": "dsp-ic1", "pins": [1, 2, 3, 4, 5, 17]}]},
                {"heading": "IC12 : M35013-076SP (P.C.B. VIDEO)", "partNumber": "M35013-076SP", "title": "Super Impose", "calledHere": "M35013 (SPI)", "pdfPages": [39], "expectedId": "video-ic12",
                 "src": [39, 225, 406, 709, 39], "controlledBy": [{"ic": "function-ic1", "pins": [62, 63, 74, 75, 76, 77, 80]}]},
            ],
        },
        "ics": ics,
    }
    out = os.path.join(ROOT, 'data', 'manual', 'ics-a.json')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
        f.write('\n')
    for ic in ics:
        print(ic['id'], ic['partNumber'], 'pins', len(ic['pins']), 'package', ic['package']['pinCount'],
              'explained', sum(1 for p in ic['pins'] if p.get('explain')))


if __name__ == '__main__':
    main()
