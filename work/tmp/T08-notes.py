import json
import runpy
from pathlib import Path

root = Path.cwd()
data = json.loads((root/'data/manual/pcb-a.json').read_text())
helpers = runpy.run_path(str(root/'work/tmp/T08-coverage.py'))
located, per_page, expected = helpers['calculate'](data, root)
sort_ref = helpers['sort_ref']

lines = [
    '# T08 · PCB layouts, PDF pages 42–47',
    '',
    'These drawings show the boards from the solder side. Where a board is drawn twice, the copper pattern '
    'stays in the same orientation. One drawing outlines the parts mounted on the other face. The other shows '
    'the parts soldered directly to the foil face. Use the board name together with the reference number. '
    'For example, DSP (1) IC1 and FUNCTION IC1 are different chips.',
    '',
    'The redrawing contains board and connector callouts, panel labels, and the numbered oscilloscope leaders. '
    'The component records added in this pass locate designator text or its corresponding footprint. '
    'Blue check boxes in the scratch overlays highlight transcribed designators and amber marks flag tentative readings.',
    '',
    '## Coverage',
    '',
    'The denominator counts distinct component refs from the electrical parts lists, across market variants. '
    'Assembly rows are excluded. Jumpers, wire labels, and generic resistor tables with no per-position designators '
    'fall outside the denominator. The DSP parts list combines several physical boards. Its 3xx, 4xx and 7xx groups '
    'map to DSP (2), DSP (5) and DSP (6), respectively. The layout and schematic distinguish DSP (3) from the '
    'SW901–SW907 key strip on DSP (4). The TONE CONTROL list also combines boards. The p47 artwork assigns '
    'its references to individual TONE CON boards. FUNCTION has one combined denominator for both drawings. '
    'A tentative reading does not count as a located ref.',
    '',
    '| PDF page | Printed footer | Views | Landmarks | Connections | Component locations | Parts-list matches | Waveforms |',
    '|---|---|---:|---:|---:|---:|---:|---:|',
]
for p in data['pages']:
    page = p['pdfPage']
    views = p['views']
    boards = {v['board'] for v in views}
    calc = lambda key: sum(len(v[key]) for v in views)
    hits = sum(len(per_page[page, board] & expected[board]) for board in boards)
    total = sum(len(expected[board]) for board in boards)
    wraps = ' (shared)' if page in (45,46) else ''
    lines.append(
        f"| {page} | {p['manualPagePrinted']} | {len(views)} | {calc('landmarks')} | "
        f"{calc('connections')} | {calc('components')} | {hits}/{total}{wraps} | {len(p['waveforms'])} |"
    )
lines += [
    '',
    '| Board | PDF page | Located refs | Parts-list matches | Other located refs |',
    '|---|---|---:|---:|---:|',
]
for board in data['boards']:
    name = board['name']
    pages = [str(p) for p, b in per_page if b == name]
    matches = len(located[name] & expected[name])
    other = len(located[name] - expected[name])
    lines.append(f"| {name} | {', '.join(pages)} | {len(located[name])} | {matches}/{len(expected[name])} | {other} |")
count = sum(len(located[b] & refs) for b,refs in expected.items())
total = sum(map(len,expected.values()))
uncertain = sum(x.get('uncertain',False) for p in data['pages'] for v in p['views'] for x in v['components'])
lines += [
    '',
    f'Combined coverage is **{count}/{total} ({count/total:.1%})**. This includes all matched refs across both '
    f'FUNCTION views once. The component layer includes {uncertain} tentative readings with coordinates.',
    '',
    '## How to use the pages',
    '',
    '- **42.** DSP (3) is the display and remote receiver board. Start at CB901 for its control and supply cable to '
    'FUNCTION. DSP (4) is the button strip and its foil drawing shows the resistor chain that makes the buttons '
    'distinguishable on a shared line. DSP (6) is the C-model impedance selector. See the DSP (3/4/6) schematic '
    'on PDF page 58, the display data on pages 23–24, and the MAIN (3) power circuit on page 61.',
    '- **43.** DSP (5) carries the rear analog audio jacks and routes the signal from the chosen input. '
    'DSP (2) is the small DTS decoder connected to DSP (1). The plots compare several clock signals against the '
    'manual’s printed scope settings. Point ① is marked on DSP (2) here. Points ②–⑤ are on the next spread. '
    'See schematic PDF pages 54–55.',
    '- **44.** DSP (1) carries the rear digital inputs and converts audio between digital and analog. The left '
    'drawing shows the major chips and sockets. The right drawing shows the small foil-mounted parts. See '
    'the DSP (1) schematic and its market-change table on PDF page 56.',
    '- **45.** The component-outline view of FUNCTION locates the front-panel volume motor and the connectors '
    'that carry audio, control signals and power between boards. See the internal view on PDF page 8 and '
    'the FUNCTION schematic on page 57.',
    '- **46.** The foil-mounted view of FUNCTION shows small parts on the same copper pattern. Point ⑥ is the '
    'processor clock. Point ⑦ has two leaders and shows the incoming supply and reset signal around startup. '
    'The captions print a 1:1 probe. Apparent trace amplitudes and schematic levels disagree, with no confirmed '
    'correction factor.',
    '- **47.** TONE CON (1) amplifies the tone-control and headphone signals. (2) carries the tone knobs and '
    'bass extension switch. (3) carries REC OUT. (4) reads INPUT SELECTOR and drives the volume motor. (5) '
    'carries audio lines for video sources. (6) contains the VIDEO AUX jacks and (7) the PHONES jack. See '
    'the TONE CON schematic on PDF page 59 and its parts list on page 78.',
    '',
    '## Open readings and discrepancies',
    '',
    '- **42 / DSP (3).** C901 may be the oval near the remote receiver, but the print looks like D953 or C953 '
    'in the scan. The neighbouring round outline near W901 lacks a readable designator.',
    '- **43 / DSP (5).** The A/B/G and J/U/C/R/T callouts overlap fine artwork. Two J/U/C/R/T resistor targets '
    'are inferred as R455/R456 from the market table. The remaining missing caps are listed below.',
    '- **44 / DSP (1).** The IC30 location is clear. The layout numbers it as a 14-pin package, while the '
    'schematic and parts list specify the TC74HC157AF. One FUNCTION cable has two printed /SRO names and '
    'one unnamed line. A market-option jumper read as J12 is also supported by the schematic. '
    'The drawing gives no legend for the circled-X marks.',
    '- **45 / FUNCTION.** CB3 is the connection toward TONE CON (4). Its callout prints VIND alongside the ten '
    'signals named by the schematic and parts list. CB11 is inferred from its link to CB12; its label is coarse. '
    'Both references are excluded from confirmed coverage. The layout uses the same unexplained circled-X symbol as page 44.',
    '- **47 / TONE CON.** The heavy outline by the headphone amplifier is interpreted as a bracket. '
    'The black arrows on TONE CON (2) and (4) point to ringed pads whose purpose is unclear. '
    'On TONE CON (4), the scan does not reliably distinguish VUD/VDD from VUO/VDO at the FUNCTION cable.',
    '',
    '### Parts-list refs without a confirmed layout position',
    '',
]
for board in data['boards']:
    name = board['name']
    missing = sorted(expected[name] - located[name],key=sort_ref)
    if missing:
        lines.append(f'- **{name} ({len(missing)})**: ' + ', '.join(missing) + '.')
lines += ['', '### Tentative readings retained in the JSON', '',
          'Numbers in parentheses are the label centers in PDF-page pixels.', '']
for p in data['pages']:
    for v in p['views']:
        labels = [f"{m['ref']} ({m['at'][0]}, {m['at'][1]})" for m in v['components'] if m.get('uncertain')]
        if labels:
            lines.append(f"- **{p['pdfPage']} / {v['id']}**: " + ', '.join(labels) + '.')
lines += ['', '## Verification', '',
          'The six structural overlays were compared with the full scans. The component boxes were reviewed in '
          'enlarged contact sheets against the grayscale artwork. Check the remaining parts-list refs against the '
          'source drawing or an alternate scan before treating these positions as confirmed.', '']
(root/'data/notes/T08.md').write_text('\n'.join(lines))
