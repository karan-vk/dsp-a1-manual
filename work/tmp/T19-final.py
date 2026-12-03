#!/usr/bin/env python3
"""T19: assemble data/manual/parts-d.json (rows come from T19-build.py / T19-data.py)."""
import json, importlib.util, collections
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
s = importlib.util.spec_from_file_location('b', ROOT + '/work/tmp/T19-build.py'); B = importlib.util.module_from_spec(s); s.loader.exec_module(B)
tone, chip, carbon = B.tone_rows(), B.chip_rows(), B.carbon_rows()
S = lambda p, mp, bbox=None: ({'pdfPage': p, 'manualPage': mp, 'bbox': bbox} if bbox else {'pdfPage': p, 'manualPage': mp})

# ---- per-row explanations (labelled; not transcription) --------------------------------------------------
def explain(ref_or_pn, text, kind, confidence, basis=None):
    e = {'text': text, 'kind': kind, 'confidence': confidence}
    if basis: e['basis'] = basis
    return ref_or_pn, e
EX = dict([
 explain('C817', 'The description is a maker type number, not a value. ECQ-V1H104J is a Matsushita (Panasonic) ECQ-V stacked metallised polyester film capacitor: 1H = 50 V DC, 104 = 0.1 µF, J = ±5 %.', 'general', 'medium'),
 explain('C820', 'Same part as C817: maker type number ECQ-V1H104J = 0.1 µF, 50 V DC, ±5 % film capacitor.', 'general', 'medium'),
 explain('C822', 'Same part as C817: maker type number ECQ-V1H104J = 0.1 µF, 50 V DC, ±5 % film capacitor.', 'general', 'medium'),
 explain('D302', 'MTZJ5.1B is the diode type number; 5.1V is its zener (regulating) voltage.', 'general', 'high'),
 explain('IC302', 'LB1641 is a DC-motor driver IC. The TONE CON schematic labels this area MOTOR (most likely the motor that turns the volume knob).', 'derived', 'medium', 'labels "IC302 : LB1641" and "MOTOR" read from the TONE CON schematic, pdfPage 59'),
 explain('IC801', 'Dual low-noise op-amp; the schematic legend groups IC801 and IC803 as NJM2068L in the TONE AMP section.', 'derived', 'medium', 'labels "IC801, 803 : NJM2068L" and "TONE AMP" on the TONE CON schematic, pdfPage 59'),
 explain('IC802', 'Printed "uPC4570HA": the parts-list typeface has no µ. The device is the NEC µPC4570HA dual op-amp.', 'general', 'high'),
 explain('IC803', 'Dual low-noise op-amp; the schematic legend groups IC801 and IC803 as NJM2068L in the TONE AMP section.', 'derived', 'medium', 'labels "IC801, 803 : NJM2068L" and "TONE AMP" on the TONE CON schematic, pdfPage 59'),
 explain('IC804', 'NJM4556AL is a dual op-amp with high output current; the schematic labels this stage PHONES AMP (it drives the headphone jack JK802).', 'derived', 'medium', 'labels "IC804 : NJM4556AL", "PHONES AMP" and "PHONES" on the TONE CON schematic, pdfPage 59'),
 explain('Q801', '"S,T" after the type number are the transistor\'s gain-rank letters: either rank is supplied/acceptable.', 'general', 'medium'),
 explain('Q802', '"S,T" after the type number are the transistor\'s gain-rank letters: either rank is supplied/acceptable.', 'general', 'medium'),
 explain('Q803', '"S,T" after the type number are the transistor\'s gain-rank letters: either rank is supplied/acceptable.', 'general', 'medium'),
 explain('Q804', '"S,T" after the type number are the transistor\'s gain-rank letters: either rank is supplied/acceptable.', 'general', 'medium'),
 explain('SW301', 'SW.RT.ENC = rotary encoder (EC16B is an Alps encoder family). The schematic labels the nearby circuit INPUT SEL., i.e. this is the front-panel input selector knob.', 'derived', 'medium', 'label "INPUT SEL." near SW301 on the TONE CON schematic, pdfPage 59'),
 explain('VR801', 'One of the two tone-control potentiometers (the block diagram labels "TONE CONTROL VR801,802"; the schematic labels BASS and TREBLE).', 'derived', 'medium', 'block diagram pdfPage 40 and TONE CON schematic pdfPage 59 (labels read via OCR)'),
 explain('VR802', 'One of the two tone-control potentiometers (the block diagram labels "TONE CONTROL VR801,802"; the schematic labels BASS and TREBLE).', 'derived', 'medium', 'block diagram pdfPage 40 and TONE CON schematic pdfPage 59 (labels read via OCR)'),
 explain('VR803', '"MN" is printed in front of the resistance; MN is the usual marking for a balance-control taper, and the schematic carries a "BALLANCE" [sic] label, so this is most likely the BALANCE control.', 'derived', 'medium', 'part description + "BALLANCE" label on the TONE CON schematic, pdfPage 59; VR801/VR802 are the tone controls per pdfPage 40'),
 explain('R838', 'Flame-proof carbon resistors are listed here with their own HV45 numbers (ordinary carbon resistors are not listed per board). The last four digits use the same value code as the carbon-resistor table: 3330 = 3.3 Ω.', 'derived', 'high', 'value code pattern of the carbon resistor table, pdfPage 90'),
 explain('R839', 'Flame-proof carbon resistor; value code 3330 = 3.3 Ω (same code as the carbon-resistor table, pdfPage 90).', 'derived', 'high', 'value code pattern of the carbon resistor table, pdfPage 90'),
 explain('R852', 'Flame-proof carbon resistor; value code 5220 = 220 Ω (same code as the carbon-resistor table, pdfPage 90).', 'derived', 'high', 'value code pattern of the carbon resistor table, pdfPage 90'),
 explain('R859', 'Flame-proof carbon resistor; value code 5220 = 220 Ω (same code as the carbon-resistor table, pdfPage 90).', 'derived', 'high', 'value code pattern of the carbon resistor table, pdfPage 90'),
 explain('R860', 'Flame-proof carbon resistor; value code 5100 = 100 Ω (same code as the carbon-resistor table, pdfPage 90).', 'derived', 'high', 'value code pattern of the carbon resistor table, pdfPage 90'),
 explain('R861', 'Flame-proof carbon resistor; value code 5100 = 100 Ω (same code as the carbon-resistor table, pdfPage 90).', 'derived', 'high', 'value code pattern of the carbon resistor table, pdfPage 90'),
])
for r in tone:
    if r['ref'] in EX: r['explain'] = EX[r['ref']]
    if r['isAssembly']:
        r['explain'] = {'text': 'Shaded row: the complete TONE CONTROL circuit-board assembly. The same board is labelled "TONE CON" on the PCB drawings and on the schematic.', 'kind': 'derived', 'confidence': 'high',
                        'basis': 'titles "P.C.B. TONE CON (1)…(7)" on pdfPage 47 and "SCHEMATIC DIAGRAM (TONE CON)" on pdfPage 59'}
    if r['ref'] in ('C817', 'C820', 'C822'):
        r['derived'] = {'value': '0.1µF', 'rating': '50V', 'tolerance': '±5%', 'kind': 'general', 'confidence': 'medium', 'basis': 'decoding of the maker type number ECQ-V1H104J'}
# src goes last in each row for readability
def src_last(r):
    s_ = r.pop('src'); r['src'] = s_; return r
tone = [src_last(r) for r in tone]

# ---- stats ------------------------------------------------------------------------------------------------
q_pref = collections.Counter(r['partNo_quarterW'][:4] for r in carbon)
s_pref = collections.Counter((r['partNo_sixthW'] or '※')[:4] for r in carbon)
chip_types = collections.Counter(r['type'] for r in chip)
stats = {
  'rowsPerPage': {'78': len(tone)},
  'rowsPerBoard': {'TONE CONTROL': len(tone)},
  'toneControl': {'rows': len(tone), 'assemblyRows': sum(r['isAssembly'] for r in tone), 'partRows': sum(not r['isAssembly'] for r in tone),
                  'rowsPerPrintedColumn': {'1': sum(r['col'] == 1 for r in tone), '2': sum(r['col'] == 2 for r in tone)},
                  'newPartsMarks': sum(r['new'] for r in tone), 'rowsWithoutRef': sum(r['ref'] is None for r in tone),
                  'distinctPartNos': len({r['partNo'] for r in tone})},
  'chipResistors': {'rows': len(chip), 'rowsPerType': dict(chip_types),
                    'rowsPerPrintedColumn': {'1': sum(r['col'] == 1 for r in chip), '2': sum(r['col'] == 2 for r in chip)}},
  'carbonResistors': {'rows': len(carbon), 'rowsPerColumnGroup': {'1': sum(r['group'] == 1 for r in carbon), '2': sum(r['group'] == 2 for r in carbon)},
                      'quarterW_partNos': len(carbon), 'sixthW_partNos': sum(r['partNo_sixthW'] is not None for r in carbon),
                      'sixthW_cellsPrintedAsMark': sum(r['partNo_sixthW'] is None for r in carbon),
                      'quarterW_prefixCounts': dict(q_pref), 'sixthW_prefixCounts': dict(s_pref),
                      'valuesWithSameNumberInBothColumns': sum(r['sameForBoth'] for r in carbon)},
}
marks = [r['value'] for r in carbon if r['partNo_sixthW'] is None]

doc = (
 "Task T19: electrical parts list, part D. Three things from two pages. "
 "(1) `rows`: the P.C.B. TONE CONTROL parts table (pdfPage 78 left half, manual page 90), one object per printed row in printed order, "
 "following work/tasks/PARTS_SCHEMA.md. `board` is 'TONE CONTROL' exactly as the parts list prints it; the same board is called "
 "'TONE CON' on the PCB drawings (pdfPage 47) and the schematic (pdfPage 59); see `boardInfo.aliases`. "
 "Row fields added beyond the schema: `col` (printed column of the page half, 1 = left, 2 = right), `descPrinted` (only where `desc` was "
 "normalised: the list's typeface prints µ as a plain 'u', e.g. '0.1uF', 'uPC4570HA'; `desc`/`value` store the real µ as the shared schema "
 "asks and `descPrinted` keeps the literal print), `explain` ({text, kind, confidence, basis}: a labelled note that is NOT transcription), "
 "`derived` (decoded value/rating for the three capacitors that print only a maker type number). `value`/`rating` are present only where the row "
 "prints them (capacitors, resistors, pots; the zener's 5.1V is stored as `value`). No row on this page carries a △ or # mark or a market remark, "
 "so `safety`/`notInAssy` are all false and `remarks`/`markets` are absent. Part numbers starting 'Vi' are printed with a lower-case i and are kept that way. "
 "Row `src` is the compact array [pdfPage, x, y, w, h] (page pixels of the 300-dpi PNG); other objects use {pdfPage, manualPage, bbox}. "
 "(2) `chipResistors`: the table 'CHIP RESISTOR & CHIP METAL FILM RESISTOR' (pdfPage 78 right half, manual page 91). It is a value → part-number "
 "lookup, printed in the same three-column frame as the board lists (Schm Ref. | PART NO. | Description) but with the Schm Ref. column empty on every row. "
 "Each row: `partNo`, `type` (R.CAR.CHP or R.MTL.CHP as printed), `value` and `rating` as printed, `desc` (value + rating, single-spaced), `ohms` "
 "(numeric value, parsed; a convenience, not printed), `col` (printed column), `src`. The table prints no tolerance, so there is no `tolerance` field. "
 "`groups` summarises the two resistor families; three blank lines separate them in the print. "
 "(3) `carbonResistors`: 'Parts List for Carbon Resistors' (pdfPage 90, manual page 104): Value | 1/4W Type Part No. | 1/6W Type Part No., "
 "printed as two column groups (`group` 1 = left, 2 = right). `partNo_quarterW` / `partNo_sixthW` are as printed (small 4-character prefix, space, "
 "4 large digits); `*_compact` joins them into the 8-character order number (derived). A 1/6W cell printed as the mark ※ gives `partNo_sixthW: null` "
 "plus `sixthW_printed: '※'`. `ohms` is the parsed numeric value; `sameForBoth` is true when both columns print the same number. "
 "`uncertain` + `note` + `expectedByPattern_quarterW` flag the one cell that looks like a misprint in the manual. `sizeFigure` describes the small drawing of the two body sizes. "
 "`pageNotes` holds every other piece of printed text on the two pages; `crossRefs` points at related statements on pages owned by other tasks; "
 "`stats` has the row counts."
)

out = {
 '_doc': doc, '_task': 'T19', '_pages': [78, 90],
 'pages': {
   '78': {'manualPage': '90-91', 'width': 4963, 'height': 3509, 'layout': 'A3 spread. Left half (manual page 90): P.C.B. TONE CONTROL parts table in two printed columns. Right half (manual page 91): CHIP RESISTOR & CHIP METAL FILM RESISTOR table in two printed columns.',
          'tables': [{'id': 'toneControl-col1', 'bbox': [443, 424, 928, 2775]}, {'id': 'toneControl-col2', 'bbox': [1546, 422, 926, 2775]},
                     {'id': 'chipResistors-col1', 'bbox': [2733, 420, 929, 2775]}, {'id': 'chipResistors-col2', 'bbox': [3835, 419, 931, 2774]}]},
   '90': {'manualPage': 104, 'width': 2480, 'height': 3509, 'layout': 'A4 page: one ruled table, two column groups of Value | 1/4W Type Part No. | 1/6W Type Part No.; the size drawing sits in the lower right of the second group.',
          'tables': [{'id': 'carbonResistors', 'bbox': [270, 446, 2043, 2763]}]},
 },
 'rows': tone,
 'boardInfo': {
   'board': 'TONE CONTROL', 'titlePrinted': 'P.C.B. TONE CONTROL', 'aliases': ['TONE CON'],
   'assemblyPartNo': 'VZ802500', 'assemblyIsNewPart': True,
   'columns': ['Schm Ref.', 'PART NO.', 'Description'],
   'src': S(78, 90, [1164, 330, 603, 57]),
   'seeAlso': [
     {'what': 'PCB drawings titled "P.C.B. TONE CON (1)" … "(7)": the assembly is drawn as seven small boards', 'pdfPage': 47, 'kind': 'derived', 'confidence': 'medium', 'basis': 'board titles read from the OCR of pdfPage 47 (page owned by the PCB task)'},
     {'what': 'schematic titled "SCHEMATIC DIAGRAM (TONE CON)"', 'pdfPage': 59, 'kind': 'derived', 'confidence': 'high', 'basis': 'sheet title read from pdfPage 59 (page owned by the schematic task)'},
     {'what': 'block diagram label "TONE CONTROL VR801,802"', 'pdfPage': 40, 'kind': 'derived', 'confidence': 'medium', 'basis': 'OCR of pdfPage 40'}],
   'beginner': ('This is the shopping list for the circuit board(s) behind the front-panel tone and listening controls. It carries the BASS and TREBLE knobs and (most likely) the BALANCE knob, '
                'the small amplifier chips that do the tone shaping, the headphone amplifier and headphone socket, the input-selector knob, front-panel input sockets (the diagram labels them VIDEO AUX), and the chip that drives a '
                'small motor (most likely the one that turns the volume knob). The first, shaded line is the whole board as one spare part; every line under it is one component on that board. '
                'The left code (for example C803) is the label printed next to the part on the board and on the circuit diagram; the 8-character PART NO. is what you would order. '
                'An asterisk in front of a line means "New Parts"; a part that was new for this model. Ordinary small resistors are deliberately missing from this list: their order numbers are in the two resistor tables '
                '(chip resistors beside this list, wire-leaded carbon resistors on the last page).'),
   'technician': ('P.C.B. TONE CONTROL ass\'y VZ802500 (new part), 99 component rows: CB301/302, CB501/502/504/505, CB801–803/805 board connectors; C302–C305 and C801–C858 (no C304, C828 in the list); D302 (MTZJ5.1B), D801/802 (1SR139-400); '
                  'IC302 LB1641 (motor driver), IC801/803 NJM2068LD and IC802 µPC4570HA (tone amp), IC804 NJM4556AL (phones amp); JK801 CN.DIN 1P, JK802 phone jack HLJ5307, PJ801 3P pin jack; Q801–804 2SD1915F (S,T); '
                  'R838/839 3.3 Ω, R852/859 220 Ω, R860/861 100 Ω flame-proof carbon 1/4 W; SW301 rotary encoder EC16B12202 (new part), SW801 push SPUN12, SW803 rotary SRRM17; VR801 16 kΩ, VR802 20 kΩ, VR803 MN 30 kΩ; '
                  'plus PIN IMSA-6024-03E (VJ828000) and SCR.TERM 8.3x13 (BB071360) without references. All other resistors on the board are chip or ordinary carbon types and must be looked up by value in `chipResistors` / `carbonResistors`.'),
   'kind': 'derived', 'confidence': 'medium',
   'basis': 'part descriptions on this page plus section labels (TONE AMP, PHONES AMP, PHONES, MOTOR, INPUT SEL., BASS, TREBLE, BALLANCE, EXTENSION, VIDEO AUX, RECOUT, MUTE) read via OCR from the TONE CON schematic, pdfPage 59; function-to-reference assignments other than those quoted in row `explain` notes were not traced on the schematic',
 },
 'chipResistors': {
   'title': 'CHIP RESISTOR & CHIP METAL FILM RESISTOR', 'titlePrinted': '■ CHIP RESISTOR & CHIP METAL FILM RESISTOR',
   'manualPage': 91, 'src': S(78, 91, [2749, 306, 1455, 62]),
   'columns': ['Schm Ref.', 'PART NO.', 'Description'],
   'columnsNote': 'Same frame as the board parts lists. "Schm Ref." is empty on every row (the table is not tied to particular references). "Description" holds three things side by side: type abbreviation, resistance, power rating.',
   'groups': [
     {'type': 'R.CAR.CHP', 'meaning': 'CHIP RESISTOR', 'meaningSrc': S(62, 74, [1324, 1182, 564, 40]), 'rows': chip_types['R.CAR.CHP'], 'rating': '1/10W', 'first': '0Ω', 'last': '1MΩ',
      'partNoPattern': {'text': 'RD25 + decade digit + two significant figures + 0 (decade digit 3 = ×0.1 Ω, 4 = ×1 Ω, 5 = ×10 Ω, 6 = ×100 Ω, 7 = ×1 kΩ, 8 = ×10 kΩ, 9 = ×100 kΩ); RD250000 is the 0 Ω jumper. Every printed row fits.', 'kind': 'derived', 'confidence': 'high', 'basis': 'all 36 printed rows checked against the rule'}},
     {'type': 'R.MTL.CHP', 'meaning': 'CHIP METAL FILM RESISTOR', 'meaningSrc': S(62, 74, [1324, 1311, 780, 40]), 'rows': chip_types['R.MTL.CHP'], 'rating': '1/10W', 'first': '47Ω', 'last': '1MΩ',
      'partNoPattern': {'text': 'Not value-coded: Vi19xxxx numbers rise by 100 per standard (E24) value step, with two irregular steps as printed (3.3KΩ Vi196100 → 4.7KΩ Vi196600, and 82KΩ Vi199600 → 91KΩ Vi199900); values above 100KΩ use VK58xxxx numbers. Do not compute a number for an unlisted value.', 'kind': 'derived', 'confidence': 'medium', 'basis': 'differences between consecutive printed part numbers'}}],
   'rows': chip,
   'notes': ['*New Parts'],
   'notesDetail': [
     {'text': '*New Parts', 'plain': 'Footer printed under both columns of the table. It explains the * mark used in the parts lists; no row of this table carries the mark.', 'src': S(78, 91, [2737, 3210, 165, 31])},
     {'text': '*New Parts', 'plain': 'Same footer under the second column.', 'src': S(78, 91, [3840, 3211, 162, 29])},
     {'text': 'Three blank lines separate the R.CAR.CHP block (36 rows) from the R.MTL.CHP block (47 rows, continuing into the second column).', 'kind': 'derived', 'confidence': 'high', 'basis': 'layout of the printed table', 'src': S(78, 91, [2733, 2330, 929, 150])}],
   'explain': {
     'beginner': ('Chip resistors are the tiny black rectangles soldered flat onto the boards. The board-by-board parts lists leave them out, so this table is where you find their order numbers. '
                  'Read the resistance you need from the circuit diagram, find the same value here, and take the PART NO. on that line. There are two families: ordinary chip resistors (R.CAR.CHP) and more precise metal-film chip resistors (R.MTL.CHP); '
                  'replace like with like (the circuit diagram, not this table, tells you which kind sits where). All of them are rated 1/10 watt. "K" means thousands of ohms and "M" millions (4.7KΩ = 4,700 Ω). 0 Ω is a link, a chip used as a wire bridge.'),
     'technician': ('83 rows, all 1/10 W: 36 × R.CAR.CHP (RD25xxxx, 0 Ω and 2.2 Ω–1 MΩ, selected values only) and 47 × R.MTL.CHP (Vi19xxxx / Vi200000 / VK58xxxx, 47 Ω–1 MΩ, selected values only). '
                    'No tolerance, size code or reference designators are printed; the board lists (pdfPages 63–77) contain no chip-resistor rows, so the schematic value is the only key. '
                    'Only the printed values are listed: a value missing from the table has no part number here, and the table does not say which circuit positions use which family; take that from the schematic.'),
     'kind': 'derived', 'confidence': 'medium',
     'basis': 'this table; note on pdfPage 62 "Chip resistors and chip metal film resistors are listed on page 91."; absence of R.CAR.CHP / R.MTL.CHP rows in the OCR of pdfPages 63–77'},
 },
 'carbonResistors': {
   'title': 'Parts List for Carbon Resistors', 'manualPage': 104, 'src': S(90, 104, [641, 308, 1300, 82]),
   'columns': ['Value', '1/4W Type Part No.', '1/6W Type Part No.'],
   'columnsNote': 'The three headings are printed twice (two column groups side by side). "1/4W" and "1/6W" are in bold. Each part number is printed as a small 4-character prefix followed by four large digits.',
   'rows': carbon,
   'notes': [
     '※, printed alone in the 1/6W Type Part No. cell for ' + ', '.join(marks) + '. The page prints no legend for this mark.',
     '1992, printed small under the lower right corner of the table.'],
   'notesDetail': [
     {'text': '※', 'cells': marks, 'plain': 'For these four values the 1/6W column shows only the mark ※ instead of a number: the table offers no 1/6W-type part number for them. The page does not explain the mark; "no part number assigned / not available in this type" is the conventional meaning.',
      'kind': 'derived', 'confidence': 'medium', 'basis': 'the mark replaces the part number in exactly four cells and no legend is printed on pdfPage 90', 'src': S(90, 104)},
     {'text': '1992', 'plain': 'A bare number under the table, probably the form/issue code of this standard Yamaha page (the same carbon-resistor page is reused across service manuals). Not a part number.',
      'kind': 'derived', 'confidence': 'low', 'basis': 'position and typography only', 'src': S(90, 104, [2245, 3229, 68, 26])},
     {'text': 'HJ35 4470 (1/4W cell of the 39 Ω row)', 'plain': 'Printed as 4470, which is the code for 47 Ω. By the table\'s own numbering 39 Ω should be HJ35 4390 (the 1/6W cell of the same row reads HF85 4390). Treat as a probable misprint and verify before ordering.',
      'kind': 'derived', 'confidence': 'medium', 'basis': 'value code = two significant figures between a decade digit and a trailing 0, obeyed by the other 187 printed part numbers on the page', 'src': S(90, 104, [545, 1059, 373, 49])},
     {'text': 'Bottom of the second column group: after 4.7 MΩ the remaining lines are blank; the size drawing occupies a merged cell in the two part-number columns.', 'kind': 'derived', 'confidence': 'high', 'basis': 'layout', 'src': S(90, 104, [1290, 2605, 1021, 602])}],
   'partNoPattern': {
     'text': ('Order number = prefix + 4-digit value code. Value code: first digit = decade (3 → ×0.1 Ω, 4 → ×1 Ω, 5 → ×10 Ω, 6 → ×100 Ω, 7 → ×1 kΩ, 8 → ×10 kΩ, 9 → ×100 kΩ), next two digits = significant figures, last digit 0, '
              'e.g. 6470 = 47 × 100 Ω = 4.7 kΩ. Prefix: HJ35 = "1/4W Type" with 10 mm lead span; HF45 = "1/4W Type" in the small body with 5 mm lead span; HF85 = "1/6W Type", 5 mm. '
              'In the table a value either shows HF45 in both columns (one part serves both sizes) or HJ35 in the 1/4W column with HF85 (or ※) in the 1/6W column.'),
     'prefixes': [{'prefix': 'HJ35', 'label': '1/4W Type', 'dimension': '10mm', 'usedIn': '1/4W column', 'count': q_pref['HJ35']},
                  {'prefix': 'HF45', 'label': '1/4W Type', 'dimension': '5mm', 'usedIn': 'both columns (same number in both)', 'count': q_pref['HF45']},
                  {'prefix': 'HF85', 'label': '1/6W Type', 'dimension': '5mm', 'usedIn': '1/6W column', 'count': s_pref['HF85']}],
     'kind': 'derived', 'confidence': 'high',
     'basis': 'all 96 rows read at 2× and compared with the labels in the size drawing; the only printed number that breaks the value code is the 1/4W cell of 39 Ω'},
   'sizeFigure': {
     'bbox': [1562, 2705, 748, 398], 'src': S(90, 104, [1562, 2705, 748, 398]),
     'description': ('Line drawing in the lower right corner of the table showing the two body sizes of carbon resistor, each drawn as a small banded resistor with its two leads bent down. '
                     'Left: heading "1/4W Type", part-number pattern "HJ35 ○○○○", dimension arrow "10mm" spanning the two legs. '
                     'Right: headings "1/4W Type" with "HF45 ○○○○" and "1/6W Type" with "HF85 ○○○○" above one smaller drawing, dimension arrow "5mm" spanning its legs. ○○○○ stands for the four value digits.'),
     'labels': ['1/4W Type', 'HJ35 ○○○○', '10mm', '1/4W Type', 'HF45 ○○○○', '1/6W Type', 'HF85 ○○○○', '5mm'],
     'items': [{'label': '1/4W Type', 'partNoPattern': 'HJ35 ○○○○', 'dimension': '10mm', 'bbox': [1640, 2815, 240, 280]},
               {'label': '1/4W Type', 'partNoPattern': 'HF45 ○○○○', 'dimension': '5mm', 'bbox': [2005, 2735, 240, 85]},
               {'label': '1/6W Type', 'partNoPattern': 'HF85 ○○○○', 'dimension': '5mm', 'bbox': [2005, 2830, 240, 255]}],
     'plain': ('What the little drawing shows: the part-number families and the distance between the bent legs (the formed lead pitch). HJ35 parts are 1/4-watt resistors formed to a 10 mm pitch. '
               'HF45 (1/4-watt) and HF85 (1/6-watt) parts are both formed to a 5 mm pitch, so a 5 mm pitch alone does not tell you the wattage. '
               'To choose the column you need the original power rating, from the part number of the old resistor, an identifiable part family, or the circuit documentation. If a 5 mm resistor\'s rating cannot be established, treat it as unresolved rather than guessing.'),
     'interpretation': {'text': 'The dimension arrows are drawn between the two bent legs, so 10 mm / 5 mm is the lead span (hole pitch) of the formed resistor rather than the bare body length.', 'kind': 'derived', 'confidence': 'medium', 'basis': 'the extension lines of both dimensions line up with the outer edges of the bent leads in the drawing'}},
   'explain': {
     'beginner': ('Carbon resistors are the small bead-shaped parts with coloured stripes and a wire at each end. There are hundreds of them in the amplifier, so the manual does not list them board by board. '
                  'Instead this single table gives the order number for each resistance value. Read the value from the circuit diagram (or the colour stripes). Then find the original power rating, 1/4 W or 1/6 W, from the old part\'s number, its part family or the circuit documentation, and read across in that column. Do not go by size or lead spacing alone: the 1/4-watt HF45 and the 1/6-watt HF85 parts use the same 5 mm lead pitch. '
                  'Ω = ohms, kΩ = thousands of ohms, MΩ = millions of ohms. If both columns show the same number, that one part is used for both sizes. A ※ means no number is given for that size. '
                  'Never fit a resistor with a lower watt rating than the original, and where the board list calls for a flame-proof or fusible resistor use exactly that type; those are safety parts and are listed separately.'),
     'technician': ('96 values from 1.0 Ω to 4.7 MΩ (54 in the left group to 9.1 kΩ, 42 in the right group from 10 kΩ; not a complete E24 series). 1/4W column: HF45 (5 mm) for %d values, HJ35 (10 mm) for %d. '
                    '1/6W column: HF45 for %d, HF85 for %d, ※ (no number) for %d (%s). Flame-proof (R.CAR.FP, HV45xxxx), fusible, metal-film and metal-oxide resistors are not covered here: they appear in the board lists with their own numbers.'
                    % (q_pref['HF45'], q_pref['HJ35'], s_pref['HF45'], s_pref['HF85'], s_pref['※'], ', '.join(marks))),
     'kind': 'derived', 'confidence': 'high',
     'basis': 'this page; note on pdfPage 62 "Carbon resistors (1/6W or 1/4W) are not included in the ELECTRICAL PARTS List. For the part Nos. of the carbon resistors refer to the last page."; safety sentence is general practice'},
 },
 'pageNotes': [
   {'pdfPage': 78, 'text': 'DSP-A1', 'what': 'running header, top right', 'src': S(78, '90-91', [4614, 122, 155, 36])},
   {'pdfPage': 78, 'text': 'P.C.B. TONE CONTROL', 'what': 'boxed title above the left-half table', 'src': S(78, 90, [1164, 330, 603, 57])},
   {'pdfPage': 78, 'text': '■ CHIP RESISTOR & CHIP METAL FILM RESISTOR', 'what': 'heading above the right-half table', 'src': S(78, 91, [2749, 306, 1455, 62])},
   {'pdfPage': 78, 'text': 'Schm Ref.  PART NO.  Description', 'what': 'column heading, printed at the top of each of the four table columns', 'src': S(78, '90-91', [443, 424, 928, 100])},
   {'pdfPage': 78, 'text': '*New Parts', 'what': 'footer under each of the four table columns (legend for the * mark)', 'plain': 'A line marked * is a part that is new with this model.',
    'src': S(78, '90-91', [447, 3210, 3555, 36]), 'bboxes': [[447, 3216, 162, 29], [1546, 3213, 168, 30], [2737, 3210, 165, 31], [3840, 3211, 162, 29]]},
   {'pdfPage': 78, 'text': '90', 'what': 'printed page number, left half', 'src': S(78, 90, [2502, 3281, 55, 31])},
   {'pdfPage': 78, 'text': '91', 'what': 'printed page number, right half', 'src': S(78, 91, [4798, 3279, 47, 34])},
   {'pdfPage': 90, 'text': 'DSP-A1', 'what': 'running header, top right; repeated sideways in the black thumb tab on the right edge', 'src': S(90, 104, [2140, 130, 152, 35]), 'bboxes': [[2140, 130, 152, 35], [2400, 150, 75, 225]]},
   {'pdfPage': 90, 'text': 'Parts List for Carbon Resistors', 'what': 'page title', 'src': S(90, 104, [641, 308, 1300, 82])},
   {'pdfPage': 90, 'text': 'Value  1/4W Type Part No.  1/6W Type Part No.', 'what': 'column heading, printed above each of the two column groups', 'src': S(90, 104, [270, 446, 2043, 62])},
   {'pdfPage': 90, 'text': '1992', 'what': 'small number under the lower right corner of the table', 'src': S(90, 104, [2245, 3229, 68, 26])},
   {'pdfPage': 90, 'text': '104', 'what': 'printed page number', 'src': S(90, 104, [2318, 3289, 73, 31])},
 ],
 'crossRefs': [
   {'text': 'Carbon resistors (1/6W or 1/4W) are not included in the ELECTRICAL PARTS List. For the part Nos. of the carbon resistors refer to the last page.',
    'plain': 'Ordinary carbon resistors are not in the board-by-board lists; their order numbers are in the table on the last page (manual page 104 = `carbonResistors` here).',
    'pointsTo': 'carbonResistors', 'src': S(62, 74, [1055, 440, 1215, 85])},
   {'text': 'Chip resistors and chip metal film resistors are listed on page 91.',
    'plain': 'Chip resistors are not in the board-by-board lists either; look them up by value in the table on manual page 91 (= `chipResistors` here).',
    'pointsTo': 'chipResistors', 'src': S(62, 74, [1055, 540, 1010, 45])},
   {'text': 'R.CAR : CARBON RESISTOR / R.CAR.CHP : CHIP RESISTOR / R.CAR.FP : FLAME PROOF CARBON RESISTOR / R.MTL.CHP : CHIP METAL FILM RESISTOR',
    'plain': 'Abbreviation key for the resistor types that appear on these pages (full key belongs to the task that owns pdfPage 62).', 'src': S(62, 74, [1324, 1141, 900, 210])},
   {'text': '390 [HF45539] / 330 [HF45533]', 'plain': 'A model-variant table on the schematic sheet quotes carbon-resistor numbers in brackets with the final 0 dropped; they correspond to HF45 5390 (390 Ω) and HF45 5330 (330 Ω) in this table.',
    'kind': 'derived', 'confidence': 'medium', 'basis': 'crop of pdfPage 61 around x 7450–8350, y 1100–1520 (page owned by the schematic task)', 'src': S(61, None, [7450, 1330, 900, 60])},
 ],
 'stats': stats,
}
# tidy: drop None manualPage
for c in out['crossRefs']:
    if c['src'].get('manualPage') is None: c['src'].pop('manualPage')
json.dump(out, open(ROOT + '/data/manual/parts-d.json', 'w'), ensure_ascii=False, indent=2)
print(json.dumps(stats, ensure_ascii=False, indent=1))
