"""Build the mechanical table and exploded-view links from the reviewed T20 data."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
TMP = ROOT / 'work/tmp'
MANUAL_PAGES = {79: '92-93', 80: '94', 81: '95', 82: '96', 83: '97', 84: '98'}
FINISHES = {'BL': 'Black', 'TI': 'Titanium', 'GD': 'Gold'}
FIGURE_SPECS = [
    ('exploded-main', 79, 'EXPLODED VIEW', [405, 306, 4040, 2984],
     'The two-page drawing lays out the front panel and hinged control lid at lower left, the transformer and fan at upper left, the two finned heat sinks across the middle, the cover and side trim at upper centre, the rear panel at upper right, and the base and feet below right.', [], []),
    ('exploded-black', 80, 'Black model', [427, 405, 1595, 904],
     'Vented top and side cover with its screws and the small cushion beneath the front lip.', [], ['BL']),
    ('exploded-rear-A', 80, 'A model', [427, 1378, 905, 574],
     'Australian rear-panel detail, showing the AC outlet and slide switch.', ['A'], []),
    ('exploded-rear-G', 80, 'G model', [1390, 1378, 920, 584],
     'European rear-panel detail, showing the AC outlet and slide switch.', ['G'], []),
    ('exploded-rear-B', 80, 'B model', [427, 1950, 905, 617],
     'British rear-panel detail, showing the AC outlet and slide switch.', ['B'], []),
    ('exploded-rear-RT', 80, 'R, T models', [1390, 1950, 920, 635],
     'General and China rear-panel detail, showing the voltage selector and slide switch.', ['R', 'T'], []),
    ('exploded-rear-C', 80, 'C model', [427, 2590, 905, 635],
     'Canadian rear-panel detail, showing DSP board (6) on the inside of the panel.', ['C'], []),
    ('exploded-rear-U', 80, 'U model', [1390, 2590, 920, 635],
     'U.S.A. rear-panel detail, showing the slide switch and panel screws.', ['U'], []),
]
BOARD_NAMES = {'7': 'FUNCTION', '8': 'MAIN', '9': 'DSP', '10': 'VIDEO', '11': 'TONE CONTROL'}


def source(page, box):
    return {'pdfPage': page, 'manualPage': MANUAL_PAGES[page], 'bbox': box}


def for_page(page, role, value, box, plain=None):
    note = {'pdfPage': page, 'role': role, 'text': value, 'src': source(page, box)}
    if plain:
        note['plain'] = plain
    return note


def inside(at, bbox):
    x, y = at
    left, top, width, height = bbox
    return left <= x < left + width and top <= y < top + height


def ref_order(ref):
    return tuple(map(int, ref.split('-')))


def get_rows():
    rows, headings = [], []
    row_numbers = Counter()
    for g in json.loads((TMP / 'T20-geom.json').read_text()):
        page = g['page']
        if 'heading' in g:
            headings.append(for_page(page, 'section', g['heading'], g['bbox'],
                                     'Items supplied with the amplifier.'))
            continue
        row_numbers[page] += 1
        row = {
            'id': f'mech-{page}-{row_numbers[page]:02}',
            'ref': g['ref'].replace(' ', ''),
            'partNo': g['partNo'],
            'desc': ' '.join(filter(None, (g['name'], g['spec']))),
            'remarks': g['remarks'],
            'markets': g['markets'],
            'new': '*' in g['marks'],
            'safety': 'T' in g['marks'],
            'notInAssy': '#' in g['marks'],
            'src': [page, *g['bbox']],
        }
        if g['spec']:
            row['spec'] = g['spec']
        if row['ref'] != g['ref']:
            row['refPrinted'] = g['ref']
        if g['markets']:
            assert re.fullmatch(r'\([UCABGRT]+\)', g['markets'])
            row['marketsParsed'] = list(g['markets'][1:-1])
        finish_codes = re.split(r',\s*', g['remarks'])
        if all(code in FINISHES for code in finish_codes):
            row['finishCodes'] = finish_codes
        if g['section']:
            row['section'] = g['section']
        rows.append(row)
    return rows, headings


def get_figures():
    figures = []
    for ident, page, title, bbox, description, markets, finishes in FIGURE_SPECS:
        figure = {
            'id': ident, 'pdfPage': page, 'manualPage': MANUAL_PAGES[page],
            'title': title, 'bbox': bbox, 'description': description,
            'src': source(page, bbox),
            'descriptionProvenance': {'kind': 'derived', 'basis': 'Printed illustration and its parts callouts.', 'confidence': 'high'},
        }
        if markets:
            figure['marketsParsed'] = markets
        if finishes:
            figure['finishCodes'] = finishes
        figures.append(figure)
    return figures


MARKET_CALLOUTS = {
    28: ['U', 'C'],  # Fan cover plate.
    36: ['R', 'T'],  # VIDEO (8).
    37: ['R', 'T'],  # Screw drawn with VIDEO (8).
    87: ['A', 'B', 'G', 'T', 'R'],  # Screw drawn with the first VIDEO (9) variant.
    88: ['A', 'B', 'G', 'T', 'R'],  # First VIDEO (9) variant.
    93: ['U', 'C'],  # Second VIDEO (9) variant.
    103: ['U', 'C'],  # Screw drawn with the second VIDEO (9) variant.
}

LEADER_TARGETS = {
    '1-11': 'Front faceplate with the display and knob openings.',
    '2-11': 'Hinged lid in front of the lower controls.',
    '2-23': 'Gear damper next to the lid hinge shaft.',
    '3-1': 'Large finned amplifier heat sink assembly.',
    '3-5': 'Sheet that fits between a transistor and its heat sink.',
    '3-13': 'Long damper strip that lies along the heat sink fins.',
    '13': 'AC outlet that fits through the rear panel.',
    '14': 'Large power transformer bolted to the left frame.',
    '14-1': 'Round voltage selector on the General and China rear panels.',
    '15': 'Slide switch behind the rear panel.',
    '17': 'Strain relief where the power cord passes through the rear panel.',
    '18': 'Square cooling fan in front of the fan support.',
    '51': 'Vented cover that wraps over the top and down the sides.',
    '61': 'Vented bottom plate above the feet.',
    '64': 'Rear panel with cutouts for connectors.',
    '65': 'Support bracket with an opening for the fan.',
    '69': 'Metal shield around the DSP board assembly.',
    '94': 'Cushion strip on the fan support.',
    '95': 'Small fan cover plate fitted in front of the cooling fan.',
    '98': 'Small cushion underneath the front lip of the top cover.',
    '106': 'Trim ring behind the volume knob.',
    '108': 'Trim ring behind the selector knob.',
    '121': 'Outer side trim panel.',
    '160': 'Heat sink beside the DTS decoder board.',
    '161': 'Square sheet between the DTS decoder board and its heat sink.',
    '162': 'Spacer between the main DSP board and the DTS decoder board.',
}


def get_balloons(rows, figures):
    rows_by_ref = defaultdict(list)
    for row in rows:
        if row['ref']:
            rows_by_ref[row['ref']].append(row)

    balloons = []
    for page_string, group in json.loads((TMP / 'T20-balloons.json').read_text()).items():
        page = int(page_string)
        for b in group:
            ref, at = b['ref'], b['at']
            matches = [f for f in figures if f['pdfPage'] == page and inside(at, f['bbox'])]
            assert len(matches) == 1, (page, b, matches)
            figure = matches[0]
            balloon = {
                'id': f'exp-{page}-{b["n"]:03}', 'figure': figure['id'], 'ref': ref, 'at': at,
                'src': source(page, b['bbox']),
            }
            markets = figure.get('marketsParsed', [])
            if page == 79 and b['n'] in MARKET_CALLOUTS:
                markets = MARKET_CALLOUTS[b['n']]
                balloon['marketsParsed'] = markets
            finishes = figure.get('finishCodes', [])
            if page == 79 and ref in ('51', '149'):
                finishes = ['GD', 'TI']
                balloon['finishCodes'] = finishes

            candidates = rows_by_ref[ref]
            linked = [
                r for r in candidates
                if (not markets or not r.get('marketsParsed') or set(markets).intersection(r['marketsParsed']))
                and (not finishes or not r.get('finishCodes') or set(finishes).intersection(r['finishCodes']))
            ]
            assert linked or not candidates, (b, figure)
            balloon['rowIds'] = [r['id'] for r in linked]
            if 'sub' in b:
                balloon['sub'] = b['sub']
                balloon['subSide'] = b['subSide']
                balloon['pointsTo'] = f'P.C.B. {BOARD_NAMES[ref]} {b["sub"]}'
            elif ref in LEADER_TARGETS:
                balloon['pointsTo'] = LEADER_TARGETS[ref]
            balloons.append(balloon)
    return balloons


def get_page_notes(headings):
    notes = [
        for_page(79, 'title', 'EXPLODED VIEW', [413, 312, 575, 54]),
        for_page(80, 'title', 'EXPLODED VIEW', [431, 290, 583, 58]),
        for_page(81, 'title', 'MECHANICAL PARTS', [213, 287, 708, 65]),
        for_page(79, 'marketCallout', 'R,T only', [2050, 840, 125, 33], 'General and China models only.'),
        for_page(79, 'marketCallout', 'U, C only', [1155, 863, 111, 32], 'U.S.A. and Canada models only.'),
        for_page(79, 'marketCallout', 'A, B, G, T, R only', [2747, 1289, 201, 35],
                 'Australia, Britain, Europe, China and General models only.'),
        for_page(79, 'marketCallout', 'U, C only', [1512, 1486, 117, 34], 'U.S.A. and Canada models only.'),
    ]
    headers = {
        79: [412, 198, 156, 40], 80: [2140, 183, 159, 40],
        81: [224, 108, 158, 42], 82: [2137, 110, 160, 40],
        83: [214, 106, 158, 43], 84: [2121, 113, 161, 42],
    }
    tabs = {
        81: [60, 151, 50, 184], 82: [2414, 151, 45, 181],
        83: [49, 154, 50, 181], 84: [2399, 154, 45, 181],
    }
    for p, box in headers.items():
        notes.append(for_page(p, 'header', 'DSP-A1', box))
    for p, box in tabs.items():
        notes.append(for_page(p, 'edgeTab', 'DSP-A1', box))
    numbers = {
        79: [('92', [331, 3288, 60, 43]), ('93', [2616, 3284, 61, 42])],
        80: [('94', [2318, 3270, 59, 39])],
        81: [('95', [135, 3266, 60, 35])],
        82: [('96', [2324, 3268, 60, 40])],
        83: [('97', [124, 3266, 60, 35])],
        84: [('98', [2303, 3271, 60, 37])],
    }
    for p, values in numbers.items():
        for value, box in values:
            notes.append(for_page(p, 'pageNumber', value, box))

    table_headers = {
        81: [340, 404, 1813, 108], 82: [388, 408, 1813, 108],
        83: [330, 402, 1813, 108], 84: [366, 410, 1816, 108],
    }
    footers = {
        81: [345, 3198, 174, 36], 82: [392, 3202, 174, 39],
        83: [334, 3193, 174, 37], 84: [368, 3200, 174, 34],
    }
    for p, box in table_headers.items():
        notes.append(for_page(p, 'tableHeader', 'Ref. No. | PART NO. | Description | Remarks | Markets', box))
        notes.append(for_page(p, 'footer', '* New Parts', footers[p], 'An asterisk marks a part Yamaha lists as new.'))
    return sorted(notes + headings, key=lambda n: (n['pdfPage'], n['src']['bbox'][1], n['src']['bbox'][0]))


def main():
    rows, headings = get_rows()
    figures = get_figures()
    balloons = get_balloons(rows, figures)
    linked_rows = {row_id for b in balloons for row_id in b['rowIds']}
    drawn_refs = {b['ref'] for b in balloons}
    row_refs = {r['ref'] for r in rows if r['ref']}
    data = {
        '_doc': (
            'Yamaha DSP-A1 exploded views (manual pp. 92–94) and mechanical parts list (pp. 95–98). '
            'All coordinates are absolute 300-dpi page pixels. Each balloon is a separate occurrence, '
            'with at at its centre and src.bbox around the oval. The derived rowIds point to rows[].id '
            'by reference number, narrowed by an applicable market or finish where the figure identifies it. '
            'Where a balloon does not distinguish two printed rows (including transistor remark continuations), '
            'it retains both links. sub and subSide give the separate printed P.C.B. sub-board tag and its position '
            'relative to the balloon. pointsTo is a derived reading of the leader and its target. '
            'Rows preserve printed order and separate Remarks from Markets. desc joins the two Description '
            'subcolumns; spec repeats the right-hand subcolumn when populated. refPrinted retains the '
            'typesetting space in single-digit subreferences where applicable. A blank ref or partNo is printed '
            'as a blank cell. marketsParsed splits the parenthesized codes using manual p. 3: U = U.S.A., '
            'C = Canada, R = General, T = China, A = Australia, B = British, G = European. '
            'finishCodes are derived from Remarks: BL = Black (the Black model cover inset), TI = Titanium '
            'and GD = Gold (the paired side-panel finish codes and the manual pp. 3 and 5 finish descriptions). '
            'The triangle indicates a part with special characteristics, and # indicates a part not included '
            "in the P.C.B. assembly (manual p. 74)."
        ),
        '_task': 'T20',
        '_pages': list(MANUAL_PAGES),
        'figures': figures,
        'balloons': balloons,
        'rows': rows,
        'pageNotes': get_page_notes(headings),
        'stats': {
            'rowsPerPage': dict(Counter(r['src'][0] for r in rows)),
            'balloonsFound': len(balloons),
            'balloonsPerPage': dict(Counter(b['src']['pdfPage'] for b in balloons)),
            'balloonsPerFigure': dict(Counter(b['figure'] for b in balloons)),
            'refsWithoutBalloon': sorted(row_refs - drawn_refs, key=ref_order),
            'balloonsWithoutRow': sorted(drawn_refs - row_refs, key=ref_order),
            'rowsWithoutRef': sum(not r['ref'] for r in rows),
            'rowsWithoutBalloonLink': [r['id'] for r in rows if r['id'] not in linked_rows],
        },
    }
    output = ROOT / 'data/manual/mechanical.json'
    output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    print(data['stats'])


if __name__ == '__main__':
    main()
