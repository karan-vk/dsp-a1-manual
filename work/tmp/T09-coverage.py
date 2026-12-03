import json,re,collections,sys
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1'
rows=[]
for f in 'abc':
    d=json.load(open(f'{ROOT}/data/manual/parts-{f}.json'))
    rows+= [r for r in d['rows'] if r.get('board') in ('MAIN','VIDEO')]
def expand(ref):
    # handle ranges like "R333" only; parts rows are single refs presumably
    return [ref]
pl=collections.defaultdict(set)
for r in rows:
    if r.get('isAssembly'): continue
    ref=(r['ref'] or '').strip()
    if not re.match(r'^[A-Z]+\d',ref): continue
    pl[r['board']].add(ref)
d=json.load(open(f'{ROOT}/data/manual/pcb-b.json'))
found=collections.defaultdict(set)
for p in d['pages']:
    for v in p['views']:
        fam='MAIN' if v['board'].startswith('MAIN') else 'VIDEO'
        for l in v.get('landmarks',[]):
            for x in re.findall(r'[A-Z]+\d+[A-Z]?', l['ref']): found[fam].add(x)
        for a in v.get('adjustments',[]):
            found[fam].add(a['ref'])
            for m in a.get('measureAcross',[]): found[fam].add(m['ref'])
def pre(r): return re.match(r'[A-Z]+',r).group()
for fam in ('MAIN','VIDEO'):
    P=pl[fam]; F=found[fam]
    print(f'== {fam}: parts-list refs {len(P)}, located {len(P&F)}, extra (located, not in list) {sorted(F-P)}')
    c=collections.defaultdict(lambda:[0,0])
    for r in P:
        c[pre(r)][0]+=1
        if r in F: c[pre(r)][1]+=1
    print('  ', ' '.join(f'{k}:{v[1]}/{v[0]}' for k,v in sorted(c.items())))
    if '-v' in sys.argv:
        for k in sorted(c):
            if k in ('R','C') : continue
            miss=sorted(x for x in P-F if pre(x)==k)
            if miss: print('   missing',k,miss)
