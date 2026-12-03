import json,re
from collections import defaultdict
from pathlib import Path

def sort_ref(ref):
    m = re.fullmatch(r'([A-Z]+)(\d+)(.*)', ref)
    return (m[1], int(m[2]), m[3]) if m else (ref, 0, '')

def part_group(board, ref, known_tone):
    if board == 'FUNCTION':
        return board
    _, n, _ = sort_ref(ref)
    if board == 'TONE CONTROL':
        if ref in known_tone:
            return known_tone[ref]
        if 300 <= n < 400:
            return 'TONE CON (4)'
        if 500 <= n < 600:
            return 'TONE CON (5)'
        return 'TONE CONTROL (section unresolved)'
    if n < 300:
        return 'DSP (1)'
    if n < 400:
        return 'DSP (2)'
    if n < 500:
        return 'DSP (5)'
    if 700 <= n < 800:
        return 'DSP (6)'
    if ref in {f'SW{i}' for i in range(901,908)}:
        return 'DSP (4)'
    if 900 <= n < 1000:
        return 'DSP (3)'
    return 'DSP (section unresolved)'

def calculate(data, root):
    located = defaultdict(set)
    per_page = defaultdict(set)
    known_tone = {}
    for page in data['pages']:
        for view in page['views']:
            board = view['board']
            refs = {
                part['ref'] for key in ('landmarks', 'components')
                for part in view[key] if not part.get('uncertain')
            }
            refs.update(
                ref.strip() for conn in view['connections'] if not conn.get('uncertain')
                for ref in (conn['connectorRef'] or '').split(',')
                if re.fullmatch(r'[A-Z]+\d+', ref.strip())
            )
            located[board].update(refs)
            per_page[page['pdfPage'], board].update(refs)
            if board.startswith('TONE CON '):
                for ref in refs:
                    known_tone[ref] = board
    expected = defaultdict(set)
    for path in sorted((Path(root) / 'data/manual').glob('parts-?.json')):
        for row in json.loads(path.read_text())['rows']:
            board, ref = row['board'], row['ref']
            if board not in {'DSP','TONE CONTROL','FUNCTION'} or not ref or row['isAssembly']:
                continue
            expected[part_group(board, ref, known_tone)].add(ref)
    return located, per_page, expected

if __name__ == '__main__':
    data = json.loads(Path('data/manual/pcb-a.json').read_text())
    located, per_page, expected = calculate(data, Path.cwd())
    for board in sorted(located.keys() | expected.keys()):
        print(board, len(located[board]), len(located[board] & expected[board]), len(expected[board]))
        print('Missing:', ' '.join(sorted(expected[board] - located[board], key=sort_ref)))
