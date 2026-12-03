"""Merge the per-batch modern-parts research into data/research/modern-parts.json.

Inputs:
  work/tmp/modern-parts-specs.json         unique part specs from the parts list (specId, type, desc, partNos, refs)
  data/research/modern-parts/<batch>.json  per-batch research by the parts agents (options with verified links)

Adds to every item:
  status    verified | candidate | common | none | unresolved
  search    generated distributor and marketplace search links (DigiKey, Mouser, LCSC, AliExpress).
            These are searches, not checked listings.

Fixes known errors in the batch output (see OVERRIDES).
Run: python3 -I work/tmp/modern-parts-merge.py
"""
import glob
import json
import os
import re
from urllib.parse import quote_plus

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SPECS = os.path.join(ROOT, 'work', 'tmp', 'modern-parts-specs.json')
BATCHES = os.path.join(ROOT, 'data', 'research', 'modern-parts')
OUT = os.path.join(ROOT, 'data', 'research', 'modern-parts.json')
ACCESSED = '2026-12-03'

COMMON_EL = (
    'Common value. Any 105 °C radial aluminium electrolytic of the same capacitance, equal or higher voltage, and '
    'the same diameter and lead pitch fits (Nichicon, Panasonic, Rubycon, United Chemi-Con, Elna). Measure the '
    'old part, then use the search links.'
)

# Corrections to the batch output (kept here so re-running the merge keeps them).
OVERRIDES = {
    # b1 marked these everyday values as having no modern equivalent; they are widely stocked.
    's0170': {'noModernEquivalent': False, 'status': 'common', 'notes': COMMON_EL},
    's0191': {'noModernEquivalent': False, 'status': 'common', 'notes': COMMON_EL},
    's0195': {'noModernEquivalent': False, 'status': 'common', 'notes': COMMON_EL},
    's0192': {'noModernEquivalent': False, 'status': 'common', 'notes': COMMON_EL},
}

FAMILY = {
    'C.EL': 'electrolytic capacitor radial 105C',
    'C.CE': 'ceramic capacitor',
    'C.CE.M.CHP': 'ceramic chip capacitor MLCC',
    'C.CE.SMI': 'ceramic capacitor',
    'C.CE.TUBLR': 'ceramic capacitor',
    'C.MICA': 'C0G ceramic capacitor',
    'C.MYLAR': 'polyester film capacitor',
    'C.MYLAR.ML': 'polyester film capacitor',
    'C.POL': 'film capacitor',
    'C.POLY': 'film capacitor',
    'C.PP': 'polypropylene film capacitor',
    'R.CAR.FP': 'flame proof resistor',
    'R.FUS': 'fusible resistor',
    'R.MTL.FLM': 'metal film resistor',
    'R.MTL.OXD': 'metal oxide resistor',
    'R.MTL.PLAT': 'metal plate resistor',
    'R.WW': 'wirewound resistor',
    'COIL': 'inductor',
    'RSNR.CRYS': 'crystal HC-49',
    'RSNR.CE': 'ceramic resonator',
    'VR.TRIM': 'trimmer potentiometer',
    'FUSE': 'fuse 5x20mm',
    'VR': 'potentiometer',
}
# Types searched by their printed part code rather than by value.
CODE_TYPES = {'TR', 'TR.CHP', 'TR.DGT', 'FET', 'DIODE', 'DIODE.SHOT', 'DIODE.ZENR', 'DIODE.BRG', 'IC'}
SEMI_TYPES = CODE_TYPES | {'L.DTCT', 'L.EMIT'}
SAFETY_TYPES = {'FUSE', 'R.FUS', 'HOLDER.FUS', 'CN.OUTLET', 'TRANS.PWR', 'TRANS', 'RELAY', 'POSISTOR'}


def norm_value(desc: str) -> str:
    s = re.sub(r'\([^)]*\)', '', desc)  # market tags like (UC), (RTABG)
    s = s.replace('µ', 'u').replace('μ', 'u')
    s = re.sub(r'K\s*Ω', 'k ohm', s)
    s = re.sub(r'M\s*Ω', 'M ohm', s)
    s = s.replace('Ω', ' ohm')
    return re.sub(r'\s+', ' ', s).strip()


def code_query(desc: str) -> str | None:
    s = re.sub(r'\([^)]*\)', '', desc).replace('µ', 'u').replace('μ', 'u').strip()
    if not s:
        return None
    s = re.sub(r'\s+[A-Z](,[A-Z])+$', '', s)  # gain grades "Q,R,S"
    s = re.sub(r'\s+\d+(\.\d+)?V$', '', s)  # zener voltage repeated at the end
    s = re.sub(r'\s+[A-Z]$', '', s)  # single grade letter "2SK246 Y"
    return s.strip() or None


def search_links(query: str, *, safety: bool, semi: bool) -> list[dict]:
    q = quote_plus(query)
    out = [
        {'site': 'DigiKey', 'url': f'https://www.digikey.com/en/products/result?keywords={q}'},
        {'site': 'Mouser', 'url': f'https://www.mouser.com/c/?q={q}'},
        {'site': 'LCSC', 'url': f'https://www.lcsc.com/search?q={q}'},
    ]
    if not safety:
        caution = (
            'Marketplace sellers often sell fakes or relabelled parts of audio transistors and ICs. Buy from an '
            'authorised distributor where you can, and test what arrives.'
            if semi else 'Marketplace search, not a checked listing. Check the ratings in the listing before buying.'
        )
        out.append({'site': 'AliExpress', 'url': f'https://www.aliexpress.com/wholesale?SearchText={q}', 'caution': caution})
    for o in out:
        o['query'] = query
        o['kind'] = 'search'
    return out


def item_query(spec: dict) -> str | None:
    t, desc = spec['type'], spec.get('desc') or ''
    if t in CODE_TYPES or t in {'L.DTCT', 'L.EMIT', 'FL.DSPLY', 'RELAY'}:
        return code_query(desc)
    if t in FAMILY and desc:
        if re.match(r'^[A-Z]{2,}[-A-Z0-9]*\d', desc):  # printed as a maker part number (e.g. ECQ-V1H104JL3)
            return desc
        return f'{norm_value(desc)} {FAMILY[t]}'
    # Other parts: only when the desc looks like a maker part code (letters and digits, 5+ chars).
    s = code_query(desc)
    if s and re.fullmatch(r'[A-Z][A-Z0-9-]{4,}', s):
        return s
    if s and re.search(r'[A-Za-z]', s) and re.search(r'\d', s) and len(s.replace(' ', '')) >= 5 and not re.fullmatch(r'\d+P', s):
        return s
    return None


def main() -> None:
    specs = {s['specId']: s for s in json.load(open(SPECS))}
    research: dict[str, dict] = {}
    extras: list[dict] = []
    batches = []
    for f in sorted(glob.glob(os.path.join(BATCHES, '*.json'))):
        d = json.load(open(f))
        batches.append(d.get('batch') or os.path.basename(f)[:-5])
        for it in d.get('items', []):
            research[it['specId']] = it
        for it in d.get('extraItems', []) or []:
            extras.append(it)

    items = []
    for sid, spec in specs.items():
        r = dict(research.get(sid) or {})
        it = {
            'specId': sid,
            'type': spec['type'],
            'desc': spec.get('desc') or '',
            'partNos': spec.get('partNos') or [],
            'count': spec.get('count'),
            'refs': spec.get('refs') or [],
            'refsTotal': spec.get('refsTotal'),
            'plain': r.get('plain'),
            'safety': bool(spec.get('safety') or r.get('safety')),
            'safetyNote': r.get('safetyNote'),
            'options': r.get('options') or [],
            'noModernEquivalent': bool(r.get('noModernEquivalent')),
            'notes': r.get('notes'),
        }
        if r.get('guide'):
            it['guide'] = r['guide']
        if r.get('unresolved') or r.get('researchStatus'):
            it['researchStatus'] = r.get('researchStatus') or 'unresolved'
        it.update({k: v for k, v in OVERRIDES.get(sid, {}).items()})
        if not it['safety'] and spec['type'] in SAFETY_TYPES:
            it['safety'] = True
            it['safetyNote'] = it['safetyNote'] or (
                'Safety-relevant part (mains, protection or fusing). Use the exact Yamaha part or an exact-spec match '
                'checked by a qualified technician.'
            )
        verified = any(l.get('linkVerified') for o in it['options'] for l in o.get('links', []))
        if 'status' not in it:
            if it['noModernEquivalent']:
                it['status'] = 'none'
            elif verified:
                it['status'] = 'verified'
            elif it['options']:
                it['status'] = 'candidate'
            else:
                it['status'] = 'unresolved'
        semi = spec['type'] in SEMI_TYPES
        # Search links for each option's MPN, and one generic search for the item itself.
        for o in it['options']:
            if o.get('mpn'):
                o['search'] = search_links(o['mpn'], safety=it['safety'], semi=semi)
        q = item_query(spec)
        it['search'] = search_links(q, safety=it['safety'], semi=semi) if q else []
        if not research.get(sid):
            it['researchStatus'] = 'not researched'
        items.append(it)

    # Research items that are not in the spec list (e.g. the generic-resistors buying guide).
    for sid, r in research.items():
        if sid in specs:
            continue
        x = dict(r)
        x['generic'] = True
        x.setdefault('safety', False)
        for o in x.get('options') or []:
            if o.get('mpn'):
                o['search'] = search_links(o['mpn'], safety=False, semi=False)
        verified = any(l.get('linkVerified') for o in x.get('options') or [] for l in o.get('links', []))
        x.setdefault('status', 'verified' if verified else ('candidate' if x.get('options') else 'common'))
        x.setdefault('search', [])
        items.append(x)

    for i, x in enumerate(extras):
        x = dict(x)
        x.setdefault('specId', f'x{i + 1:02d}')
        x['extra'] = True
        for o in x.get('options') or []:
            if o.get('mpn'):
                o['search'] = search_links(o['mpn'], safety=bool(x.get('safety')), semi=False)
        x.setdefault('status', 'candidate' if x.get('options') else 'unresolved')
        x.setdefault('search', [])
        items.append(x)

    by_part = {}
    for it in items:
        for pn in it.get('partNos') or []:
            by_part[pn] = it['specId']
    # Ordinary carbon-film and chip resistors (parts-d tables) all point at the generic buying guide.
    if any(it['specId'] == 'generic-resistors' for it in items):
        pd = json.load(open(os.path.join(ROOT, 'data', 'manual', 'parts-d.json')))
        for row in (pd.get('carbonResistors') or {}).get('rows', []):
            for k in ('partNo_quarterW_compact', 'partNo_sixthW_compact'):
                if row.get(k):
                    by_part.setdefault(row[k], 'generic-resistors')
        for row in (pd.get('chipResistors') or {}).get('rows', []):
            if row.get('partNo'):
                by_part.setdefault(row['partNo'], 'generic-resistors')

    counts: dict[str, int] = {}
    for it in items:
        counts[it['status']] = counts.get(it['status'], 0) + 1
    links = [l for it in items for o in it.get('options', []) for l in o.get('links', [])]
    out = {
        '_doc': (
            'Modern, buyable replacement parts for every unique part spec in the DSP-A1 parts list. Options were '
            'researched by agents on ' + ACCESSED + ': each option names a current part and its distributor links; '
            '`linkVerified` true means the page was opened and named the exact MPN. Prices and stock are as seen '
            'on that date and will drift. `search` links are generated searches (DigiKey, Mouser, LCSC, '
            'AliExpress), not checked listings; AliExpress is omitted for safety-relevant parts. status: verified '
            '(at least one opened link), candidate (part named, link unverified), common (generic value, use the '
            'search), none (no sound modern equivalent: use the Yamaha part, new old stock or a technician), '
            'unresolved (not identified yet). Built by work/tmp/modern-parts-merge.py from '
            'data/research/modern-parts/*.json. Do not edit by hand.'
        ),
        '_task': 'modern-parts',
        'sourceKind': 'external',
        'accessed': ACCESSED,
        'batches': batches,
        'counts': {
            'items': len(items),
            **counts,
            'links': len(links),
            'linksVerified': sum(1 for l in links if l.get('linkVerified')),
        },
        'items': items,
        'byPartNo': by_part,
    }
    with open(OUT, 'w') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print(json.dumps(out['counts']))


if __name__ == '__main__':
    main()
