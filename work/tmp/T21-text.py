"""T21 explanations and legends cross-checked against the scans."""
from importlib import import_module

T = import_module('T21-tables')
MP = {85: 99, 86: 100, 87: 101, 88: 102, 89: 103}


def source(page, bbox=None):
    result = {'pdfPage': page, 'manualPage': MP[page]}
    if bbox is not None:
        result['bbox'] = bbox
    return result


def derived(page, text, basis, confidence='high'):
    return dict(text=text, kind='derived', basis=basis, confidence=confidence, src=source(page))


DOC = (
    'Remote control transmitter RAV160, PDF pages 85–89 (printed pages 99–103). '
    'All figure locations use the unrotated 300-dpi page, with the origin at top left. '
    'The fixed-code table uses SW 1 SET MENU/PARAMETER, each with SW 2 A/B/C. '
    'The action table uses three SW 2 positions with the cover open and three SW 3 positions with it closed. '
    'Lighting has separate open and closed tables and a combined row list. The closed table repeats its merged cell in rows 17–20. '
    'Control transmission is indexed by source and macro transmission by step number. '
    'Column keys flatten the printed multi-row headings, which are retained in columnHeads. '
    'Dashes represent printed dash cells, with meanings given in each table. '
    'Parts use [pdfPage, x, y, w, h] for src. desc2 preserves the right-hand subcolumn of Description. '
    'The complete assembly has a blank reference number. Discrepancies preserve the printed readings.'
)

OVERVIEW = {
    'beginner': 'The remote sends commands as pulses of infrared light. It can also copy a command from another remote and send several commands in succession with one press.',
    'technician': 'The schematic identifies IC1 as S-1820CF-027. PDF pages 86–88 provide key numbering, command dispatch, lighting and factory macro sequences. PDF page 89 gives the assembly and mechanical parts.',
    **derived(85, 'Learning remote with separate IR transmit and receive paths.', 'PDF pages 85–89'),
}

PIN_TEXT = [
    ('VDD1', 'Filtered VDD, with C4 to ground'),
    ('VSS1', 'Ground'),
    *((f'SEN{index}', f'Key sense line {index}; also slide-switch sensing') for index in range(8)),
    ('VDD2', 'Filtered VDD, common with VDD3'),
    ('XIN', 'X1 resonator'),
    ('XOUT', 'X1 resonator and T3'),
    ('VSS2', 'Ground'),
    ('REN', 'Return for R6, R8 and C8 in the learning receiver'),
    ('RMIN', 'Receiver input via C9, with C8 to REN'),
    ('VSS3', 'Ground'),
    ('CHKOUT', 'Tied to CHKIN and T6'),
    ('CHKIN', 'Tied to CHKOUT and T6'),
    ('VADJ1', 'No external connection drawn'),
    ('VADJ2', 'No external connection drawn'),
    ('PB0', 'Ground'),
    ('PB1', 'SO, to IC3 A'),
    ('PB2', 'SCK (overbar), to IC3 and IC4 CK'),
    ('VDD3', 'Filtered VDD, common with VDD2'),
    ('NC', 'No external connection drawn'),
    ('VSS4', 'Ground'),
    ('TEST1', 'No external connection drawn'),
    ('TEST2', 'No external connection drawn'),
    ('PA4', 'IC3 and IC4 RESET'),
    ('PA5', 'IC3 and IC4 B'),
    ('PA6', 'Q2 base via R5'),
    ('PA7', 'Common cathodes of the SW1–SW4 isolating diodes'),
    ('PA0', 'Transmit indicator D3 via R3'),
    ('PA1', 'TAPE ZONE LZ17 via RZ17'),
    ('PA2', 'CD ZONE LZ18 via RZ18'),
    ('PA3', 'TUNER ZONE LZ19 via RZ19'),
    ('VSS5', 'Ground at C2 negative, tied to PB3'),
    ('PB3', 'Ground at C2 negative, tied to VSS5'),
    ('ENV', 'T5'),
    ('VDDR', 'Battery-backed rail after D6, with C2 to ground'),
    ('RESET', 'IC2 pin 1, R9, D7, C5 and T4'),
    ('CNHIGH', 'Filtered VDD'),
    ('RMOUT', 'Q1 base via R4'),
    *((f'SCN{index}', f'Key scan line {index}' if index < 8 else 'No external connection drawn') for index in range(10)),
]
IC1_PINS = [
    dict(pin=pin, label=label, net=net, src=source(85),
         **({'overbar': True} if label.startswith(('SEN', 'SCN', 'TEST')) or label in ('REN', 'RESET') else {}))
    for pin, (label, net) in enumerate(PIN_TEXT, 1)
]

SWITCH_WIRING = {
    'SW1': dict(contacts={'SET MENU': 'SEN7 (pin 10)', 'PARAMETER': 'open'}, common='D4(1/2) anode',
                role='Selects SET MENU or PARAMETER.'),
    'SW2': dict(contacts={'A': 'SEN6 (pin 9)', 'B': 'SEN5 (pin 8)', 'C': 'SEN4 (pin 7)'}, common='D4(2/2) anode',
                role='Selects one of three command banks.'),
    'SW3': dict(contacts={'OFF': 'SEN3 (pin 6)', 'QUICK': 'SEN1 (pin 4)', 'SLOW': 'SEN2 (pin 5)'}, common='D5(1/2) anode',
                role='Turns macro playback off or selects a playback speed.'),
    'SW4': dict(contacts={'COVER OPEN': 'SEN0 (pin 3)', 'COVER CLOSE': 'open'}, common='D5(2/2) anode',
                role='Tells IC1 whether the front lid is open.'),
}
SENSE_SWITCH = ['SW4 COVER OPEN', 'SW3 QUICK', 'SW3 SLOW', 'SW3 OFF',
                'SW2 C', 'SW2 B', 'SW2 A', 'SW1 SET MENU']

SUMMARY = {
    'beginner': 'The controller looks for a pressed key by checking a grid of wires. It flashes the infrared transmitter to send a command. A separate light sensor reads commands from another remote for learning. A capacitor helps keep the memory supply alive briefly when the batteries are removed. Small visible lamps light the keys.',
    'technician': 'IC1 scans eight SCN lines against eight SEN inputs and reads SW1–SW4 through PA7. RMOUT drives Q1 and D1. D2 feeds RMIN through C9. D6/C2 supply VDDR during a battery interruption. IC2 supervises RESET. No separate memory chip is drawn. Cascaded 74HC164 registers select LZ1–LZ16, and PA1–PA3 drive LZ17–LZ19 separately.',
    **derived(85, 'Circuit overview.', 'Schematic connections on PDF page 85'),
}
RAILS = [
    dict(name='BAT', **derived(85, 'Raw two-cell supply. It feeds IR and visible LEDs, the 74HC164s and the two supply branches.', 'Battery symbol and circular supply markers.')),
    dict(name='VDD', **derived(85, 'Logic supply filtered by R1 and C3. It feeds IC1 VDD1–VDD3 and IC2.', 'R1/C3 branch and arrow markers.')),
    dict(name='VDDR', **derived(85, 'IC1 pin 41 supply after D6, held up by C2.', 'D6/C2 branch into pin 41.')),
]
REGION_TEXT = {
    'power-supply': ('Battery and supply filtering', 'power',
        'Two batteries run the remote. A filter helps keep the controller steady when the infrared lamp flashes.',
        'BAT is nominally 3 V. R1 and C3 filter VDD. C1 bypasses BAT.', [('BAT', 'battery', 'Supply'), ('R1', 'resistor', 'VDD filter'), ('C3', 'capacitor', 'VDD reservoir')]),
    'ir-transmitter': ('Infrared transmitter', 'signal',
        'This lamp sends invisible flashes toward the equipment. Too little light can shorten the working distance.',
        'IC1 RMOUT pin 44 drives Q1 through R4. BAT feeds D1 through R2.', [('D1', 'infrared LED', 'Sends the light pulses'), ('Q1', 'transistor', 'Switches LED current')]),
    'reset-backup': ('Reset and memory supply', 'power',
        'The reset circuit helps the controller start cleanly. A capacitor briefly supplies the memory circuit during battery changes.',
        'IC2 is marked 2.1V and drives pin 42 with R9, D7 and C5. D6 isolates C2 on VDDR.', [('IC2', 'voltage detector', 'Reset supervision'), ('C2', 'capacitor', 'Memory supply hold-up'), ('T4', 'test point', 'RESET')]),
    'mcu': ('Remote controller', 'logic',
        'One chip reads key presses and decides which commands and lights to turn on.',
        'IC1 handles scanning, transmit, learning and illumination. Its 54 drawn pins are indexed separately.', [('IC1', 'microcontroller', 'Key and command handling')]),
    'clock': ('Controller clock', 'logic',
        'The clock sets the chip’s pace. If it stops, the remote may appear dead.',
        'X1 is a three-terminal 4 MHz resonator between XIN and XOUT. T3 is on XOUT.', [('X1', 'resonator', 'Controller timing'), ('T3', 'test point', 'XOUT')]),
    'key-matrix': ('Key matrix', 'input',
        'The keys share wires in a grid. One bad contact can silence a single key, while a damaged shared wire can affect several keys.',
        'K1–K64 are drawn as populated positions on eight SCN and eight SEN lines. Three positions are empty.', [('T1', 'test point', 'SCN0'), ('T2', 'test point', 'SEN0')]),
    'slide-switches': ('Mode and cover switches', 'input',
        'Three sliders select how commands are sent. A fourth switch senses the lid.',
        'SW1–SW4 feed SEN0–SEN7 during the PA7 scan through dual diodes D4 and D5.', [('SW1', 'slide switch', 'SET MENU/PARAMETER'), ('SW2', 'slide switch', 'A/B/C bank'), ('SW3', 'slide switch', 'Macro speed'), ('SW4', 'cover switch', 'Lid state')]),
    'ir-receiver': ('Infrared learning receiver', 'signal',
        'A separate light sensor reads flashes from a second remote so this remote can copy a command.',
        'D2 is biased from VDD. C9 couples to RMIN. R8 and C8 return to REN. D8 and R7/R6 limit the signal-node excursion.', [('D2', 'photodiode', 'Detects incoming IR'), ('C9', 'capacitor', 'Couples pulses to RMIN')]),
    'indicator-leds': ('Transmit indicator and zone lighting', 'lighting',
        'One visible lamp shows activity. Three other lamps light the tape, disc and tuner key groups.',
        'PA0–PA3 sink current through individual series resistors from BAT to D3 and LZ17–LZ19.', [('D3', 'LED', 'TRANSMIT INDICATOR'), ('LZ17', 'LED', 'TAPE ZONE'), ('LZ18', 'LED', 'CD ZONE'), ('LZ19', 'LED', 'TUNER ZONE')]),
    'backlight': ('Key lighting drivers', 'lighting',
        'Two chips select the small lamps behind the front keys. One transistor switches their shared return.',
        'SO feeds IC3 A and IC3 QH feeds IC4 A. Both get SCK, PA5 and PA4. PA6 drives Q2 via R5.', [('IC3', 'shift register', 'Selects LZ1–LZ8'), ('IC4', 'shift register', 'Selects LZ9–LZ16'), ('Q2', 'transistor', 'Switches the shared return')]),
}
REGIONS = {
    key: dict(name=name, category=category, beginner=beginner, technician=technician, key=components)
    for key, (name, category, beginner, technician, components) in REGION_TEXT.items()
}

SIGNAL_PATHS = [
    dict(id=path, components=refs, **derived(85, text, 'Traced circuit connections on the schematic.'))
    for path, refs, text in [
        ('transmit', ['IC1', 'R4', 'Q1', 'R2', 'D1'], 'IC1 sends pulses from RMOUT to Q1, which switches current through the IR emitter D1.'),
        ('learn', ['D2', 'C9', 'IC1'], 'Incoming light creates pulses at D2. C9 passes them to the RMIN input of IC1.'),
        ('light', ['IC1', 'IC3', 'IC4', 'Q2'], 'IC1 clocks the selected lamp pattern into IC3/IC4 and controls the shared return through Q2.'),
    ]
]
FAILURE_MODES = [
    dict(symptom=symptom, suspects=refs, why=why, check=check,
         kind='derived', basis='Schematic on PDF page 85', confidence=confidence, src=source(85))
    for symptom, refs, why, check, confidence in [
        ('No response from any key', ['BAT', 'R1', 'C3', 'IC2', 'X1'], 'Power, reset and clock are shared by all keys.',
         'Check the battery voltage while pressing a key. Then check VDD, whether T4 releases reset and whether X1 runs with a high-impedance probe at T3.', 'high'),
        ('Visible indicator works but IR is weak or absent', ['BAT', 'C1', 'R2', 'R4', 'Q1', 'D1'], 'The visible indicator and IR emitter use separate drive paths.',
         'Check battery sag during transmit. Compare pulses at RMOUT and the drive to Q1, then check D1 and its joints.', 'high'),
        ('Fixed commands work but learning fails', ['D2', 'R8', 'C9', 'IC1'], 'Learning uses its own optical input and is allowed only on the listed keys or switch banks.',
         'Try a known working donor remote and a learnable key. If it still fails, look for the received pulses at D2 and RMIN.', 'medium'),
        ('Front key lamps all dark but commands work', ['K62', 'Q2', 'R5', 'IC3', 'IC4'], 'LZ1–LZ16 share Q2 and use two linked shift registers.',
         'Try LIGHT with the lid open and closed. Check whether PA6 enables Q2, then check the serial data, clock and reset at the drivers.', 'high'),
        ('One key or a group of keys fails', ['IC1', 'T1', 'T2'], 'A single worn key contact can fail by itself. A shared row or column can affect a group.',
         'Compare other keys in the same scan row and sense column. With the batteries removed, inspect the contact and its traces.', 'high'),
    ]
]


def SCH_NOTES(geometry):
    return [
        dict(text=text, plain=plain, src=source(85, geometry.NOTES[key]))
        for key, text, plain in [
            ('D4,D5 : 1SS184', 'D4,D5 : 1SS184', 'D4 and D5 each contain two diodes. Their type is 1SS184.'),
            ('IC3,IC4 : 74HC164', 'IC3,IC4 : 74HC164', 'IC3 and IC4 are the same type of eight-output lighting chip.'),
            ('RZXX/LZXX', 'RZXX : 1.5KΩ x19\nLZXX : CL230HR-CD-TD x19', 'There are 19 lighting resistors of 1.5 kΩ and 19 lighting LEDs of type CL230HR-CD-TD.'),
            ('zone labels', 'TRANSMIT INDICATOR\nTAPE ZONE\nCD ZONE\nTUNER ZONE', 'The visible status lamp and the three under-lid lighting groups have separate outputs.'),
        ]
    ]


def led_map(geometry):
    return [
        dict(point=f'Z{n}', ref=f'LZ{n}', resistor=f'RZ{n}', at=geometry.AT[f'LZ{n}'],
             printedLabel=label, src=source(85), kind='derived',
             basis='Schematic numbering and lighting point IDs on PDF pages 86 and 88.', confidence='high')
        for n, label in enumerate(
            [f'I-{n}' for n in range(1, 13)] +
            ['TC-17', 'TC-18', 'TC-20', 'TC-19', 'TAPE ZONE', 'CD ZONE', 'TUNER ZONE'], 1)
    ]


KEYARR_DESC = (
    'Front with the cover shut, front with it open, side view and numbered key drawing. '
    'SW 1 selects SET MENU or PARAMETER, SW 2 selects A/B/C, and SW 3 selects OFF/QUICK/SLOW. '
    'SW 4 senses the cover. “ZXX : LED point” identifies the key lamps.'
)
KEYARR_ANN = [
    derived(86, 'The case and the tables sometimes use different key names. For example, SYSTEM POWER ON is key 13 (SYSTEM POWER) and STANDBY is key 14 (POWER OFF).', 'Compare the face drawings and the fixed-code table.'),
    derived(86, 'The only label above key 11 is Z10. No Z11 label appears in the drawing, although PDF page 88 lists Z10 for key 10 and Z11 for key 11.', 'Compare PDF pages 85, 86 and 88.'),
]


def switches(geometry):
    output = []
    for name, points in geometry.SW.items():
        wiring = SWITCH_WIRING[name.replace(' ', '')]
        rendered = ['PARAMETER', 'SET MENU'] if name == 'SW 1' else list(wiring['contacts'])
        if name == 'SW 4':
            rendered = ['OPEN', 'CLOSE']
        output.append(dict(name=name, positions=rendered, plain=wiring['role'], src=source(86), **points))
    return output


def led_points(geometry):
    points = [dict(id=led, at=at, src=source(86)) for led, at in geometry.Z.items()]
    points.append(dict(id='Z11', uncertain=True, note='Listed on PDF pages 85 and 88. Its location is unlabelled in the page 86 drawing.', src=source(86)))
    return sorted(points, key=lambda point: int(point['id'][1:]))


CODE_FORMAT = derived(86, 'The table prints three hexadecimal pairs per command, separated by hyphens. The pairs are kept together in the order shown.', 'Fixed-code table.')
CODE_FAMILIES = [
    dict(prefix=prefix, **derived(86, description, 'Grouping by printed prefix in the fixed-code table.'))
    for prefix, description in [('7D-82', 'Most amplifier and DSP keys.'), ('7A-85', 'The usual prefix for bank A transport and tuner keys.'), ('7C-83', 'Bank B fixed codes for supported disc keys.')]
]
FIXED_NOTES = [
    derived(86, 'Read across first for SW 1, then pick the column for SW 2. Compare the action table to see whether a press uses the printed code.', 'PDF pages 86–87.'),
]

LEARN_LEGEND = [
    dict(group='LEARN', code='○', text="○ : Learning key A (The key of learning 1 position (Don't care every SW).)",
         plain='This key can store one learned command, shared across the switch positions.'),
    dict(group='LEARN', code='●', text='● : Learning key B (The key of learning 2 position of SW3-B and SW3-C. in case of SW3-A, non-learning key, without regard to the positions of other SW.)',
         plain='This key can store one command in bank B and another in bank C. Bank A uses its factory behavior.',
         note='The legend prints SW3 for A/B/C. The switch drawings and the action table identify the A/B/C switch as SW 2.'),
    dict(group='LEARN', code='×', text='X : Non-learning key (The key of non-learning without regard to positions of every SW.)',
         plain='This key never accepts a copied command.'),
    dict(group='MACRO', code='○', text='○ : The key of macro setting',
         plain='This key can trigger a programmed sequence.'),
    dict(group='MACRO', code='×', text='X : The key of macro non-setting',
         plain='This key does not have its own programmable sequence.'),
]
LEARN_SUMMARY = derived(87, 'TV POWER and VCR POWER each hold one learned command. Keys 28–58 have two learnable banks, B and C. Macro-capable keys are 1–11, 13 and 14.', 'Learning and macro legend, switch drawings and key-action table.')
ACTION_PLAIN = {
    'A': 'Send the built-in command.',
    'B': 'Send the learned command if one is stored. Otherwise send the built-in command.',
    'AS': 'Send the built-in command and light the relevant keys.',
    'BS': 'Send the learned command if stored, otherwise the built-in command, and light the relevant keys.',
    'CS': 'Send the command associated with the active source and light the relevant keys.',
    'G': 'Send the learned command if stored. With an empty slot, the remote sends nothing.',
    'GS': 'Light the relevant keys and send the learned command if stored.',
    'M': 'Send the macro sequence.',
    'MS': 'Send the macro sequence and light the relevant keys.',
    'NS': 'Light the relevant keys only.',
}
ACTION_SUMMARY = derived(87, 'With the cover open, use the column for SW 2. With it closed, use the column for SW 3. The action labels tell you whether the remote sends a command, lights the keys, or runs a macro.', 'Printed headings and action legend.')
LIGHT_INTRO = derived(88, 'Use the key number to look up which lamps can come on for a particular press.', 'Lighting point table.')
LIGHT_SUMMARY = derived(88, 'With the lid open the switch bank determines which under-lid group lights. With it closed the control ring follows the current source. Some of the ring lamps light only after the corresponding key has learned a command.', 'OPEN, CLOSE and Detail entries on PDF page 88.')

CT_PLAIN = ('With the lid shut, choose a source and press one of the four OPERATION CONTROL keys. '
            'Follow the column for that source to find the key and bank whose command the remote sends. '
            'It uses a learned command when stored, otherwise the built-in command if available. An empty slot sends nothing.')
CT_EXPLAIN = derived(88, 'For example, selecting CD makes the ring PLAY key send K36-A. The same ring key sends K28-B after selecting VCR 1. A dash means this ring position has no command mapping for that source.', 'Control transmission rows 17–20 and closed-cover action CS on PDF page 87.')
MT_PLAIN = ('These are the factory macro sequences. Shut the cover and set SW 3 to QUICK or SLOW to use them. '
            'The remote sends the listed commands from left to right. A step can use a built-in or a learned command.')
MT_EXPLAIN = derived(88, 'A dash means that step is empty. QUICK and SLOW share the printed sequences. The table gives no step intervals. TV POWER and VCR POWER need learned commands before those two steps can send anything.', 'Macro transmission and fixed-code rows 15–16 on PDF page 86.')
MT_ROW_PLAIN = {
    1: 'Turn on the amplifier, select TAPE and send tape PLAY from bank A.',
    2: 'Turn on the amplifier, select CD and send disc PLAY from bank A.',
    3: 'Turn on the amplifier and select TUNER.',
    4: 'Turn on the amplifier, select VCR 1 and use the bank B command for key 28.',
    5: 'Turn on the amplifier, select LD and send disc PLAY from bank B.',
    6: 'Turn on the amplifier and select TV/DBS.',
    7: 'Turn on the amplifier, select VCR 2 and use the bank C command for key 28.',
    8: 'Turn on the amplifier, select DVD/VCR 3 and use the bank C command for key 36.',
    9: 'Turn on the amplifier and select V-AUX.',
    10: 'Turn on the amplifier and send the TAPE 2 MON/EXTDEC command.',
    11: 'Turn on the amplifier and select PHONO.',
    13: 'Send SYSTEM POWER, followed by TV POWER and VCR POWER if their commands have been learned.',
    14: 'Send POWER OFF.',
}

EV_DESC = 'The drawing separates the front lid, its hinge parts, the main body and the battery cover. Match the numbered circles to the parts table.'
PART_EXPLAIN = {
    'VZ338400': 'Complete remote assembly.',
    'CX680040': 'Removable cover over the batteries.',
    'CX680610': 'Front lid that covers the extra keys.',
    'CX680060': 'Bracket A, one of the two hinge brackets.',
    'CX680070': 'Bracket B, the other hinge bracket.',
    'CX680080': 'Guide piece at each end of the hinge pin.',
    'CX680090': 'Long hinge pivot pin.',
    'EX603910': 'Fastener shown next to bracket B.',
}

DISCREPANCIES = [
    dict(id='undrawn-k27', **derived(85, 'Key 27 ON SCREEN is shown and coded on PDF page 86, but K27 is absent from the schematic. Its expected grid position is SCN3/SEN2.', 'Compare the empty key-matrix position to key arrangement and fixed codes.', 'medium')),
    dict(id='z10-z11-drawing', **derived(86, 'The drawing puts Z10 above key 11 and omits Z11. The lighting tables assign Z10 to key 10 and Z11 to key 11.', 'Compare pages 86 and 88.')),
    dict(id='fixed-key-28', **derived(86, 'Key 28 PARAMETER/A is printed 7D-82-00, while SET MENU/A is 7A-85-00. Verify the actual transmitter before treating the latter as the code in both settings.', 'Compare the paired fixed-code cells in rows 28–46.', 'medium')),
    dict(id='learn-switch', **derived(87, 'The learning legend prints SW3 for A/B/C. SW 2 is the A/B/C slider in the drawings and tables. SW 3 is the OFF/QUICK/SLOW macro slider.', 'Compare drawings and tables on PDF pages 85–88.')),
    dict(id='action-41-42', **derived(87, 'The OPEN/A action shows AS for key 41 and NS for key 42. The fixed-code table gives no code for 41 and gives 7A-85-0C for 42. The manual may have exchanged the action cells.', 'Compare code and action rows 41–42.', 'medium')),
    dict(id='lighting-cd', **derived(88, 'The closed-cover CD row prints Z1. The open-cover table and numbered drawing associate CD with Z2, so Z1 may be a misprint.', 'Compare the key drawing and the two lighting tables.', 'medium')),
]

CROSS_REFERENCES = [
    {'text': 'The accessories list identifies the handset as the RAV160 and lists the LR6/AA batteries and remote label.', 'src': {'pdfPage': 84, 'manualPage': 98}},
    {'text': 'The receiver inside the amplifier is U901 on DSP (3). Follow the REM signal from U901 to the main CPU on the FUNCTION schematic.', 'kind': 'derived', 'confidence': 'high', 'basis': 'The REM net and receiver labels on the amplifier schematics.', 'src': {'pdfPage': 58}, 'alsoSee': [57]},
    {'text': 'The DIAG instructions use the remote cursor and program keys for menu selection.', 'src': {'pdfPage': 12, 'manualPage': 10}},
]
