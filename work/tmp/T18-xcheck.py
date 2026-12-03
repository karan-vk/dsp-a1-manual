#!/usr/bin/env python3
"""Cross-check transcription (T18-rows.json) against the OCR words; print rows where neither OCR variant agrees."""
import json, re, sys
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1'
R=json.load(open(f'{ROOT}/work/tmp/T18-rows.json'))['rows']
SL=json.load(open(f'{ROOT}/work/tmp/T18-slots.json'))
BD=json.load(open(f'{ROOT}/work/tmp/T18-bands.json'))
def norm(s):
    s=s.replace('µ','U').replace('и','U').replace('ш','U').upper()
    for a,b in zip('АВСЕНКМОРТХЗІ','ABCEHKMOPTX31'): s=s.replace(a,b)
    s=re.sub(r'[\s.,\'"`:;|_]','',s)
    s=s.replace('O','0').replace('I','1').replace('L','1').replace('Q','0').replace('Ω','0').replace('S','5').replace('B','8').replace('Z','2').replace('G','6')
    return s
ocr={}
bad={'pn':[], 'ref':[], 'desc':[]}
for r in R:
    p=r['src'][0]
    if p not in ocr: ocr[p]=json.load(open(f'{ROOT}/work/ocr/p-{p}.json'))['lines']
    col=r['col']; k=r['row']; slot=SL[str(p)][col][k]
    idx=0 if col=='L' else 5
    rt=BD[str(p)]['rulesTop'][idx:idx+5]
    y0=slot['y']; 
    words=[]
    for l in ocr[p]:
        for w in l['words']:
            cy=w['y']+w['h']/2
            if y0+5<=cy<=y0+45 and rt[0]-90<=w['x']<=rt[4]+10: words.append(w)
    def zone(a,b): return [w['t'] for w in words if a-25<=w['x']+w['w']/2<=b+10]
    refz=''.join(zone(rt[0],rt[1])); pnz=zone(rt[1],rt[2]); 
    allt=norm(''.join(w['t'] for w in sorted(words,key=lambda w:w['x'])))
    pn=norm(r['partNo'])
    cands=[norm(t) for t in pnz]
    if not any(pn==c or pn in c for c in cands) and pn not in allt:
        bad['pn'].append((p,col,k,r['ref'],r['partNo'],pnz))
    if r['ref']:
        rf=norm(r['ref'])
        if rf not in allt: bad['ref'].append((p,col,k,r['ref'],[w['t'] for w in words if w['x']<rt[1]]))
    # description tokens
    dz=[w['t'] for w in words if w['x']+w['w']/2>rt[3]-10]
    dn=norm(''.join(dz)); 
    miss=[]
    for key in ('value','rating','model','rank','remarks'):
        if key in r:
            v=norm(str(r[key]))
            if v and v not in dn and v not in allt: miss.append((key,r[key]))
    if miss: bad['desc'].append((p,col,k,r['ref'],r['partNo'],miss,dz))
for kx,v in bad.items():
    print('==',kx,len(v))
    for b in v: print('  ',b)
