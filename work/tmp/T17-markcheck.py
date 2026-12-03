import numpy as np, collections
exec(open('work/tmp/T17-nncheck.py').read().split("def cell(")[0])
def mcell(r):
    a=pages[r['p']][r['y0']-6:r['y1']+8, r['fl']-118:r['fl']-7]<150
    return a
res=collections.Counter(); bad=0
feat=[]
for r in rowsall:
    a=mcell(r); ink=int(a.sum())
    cs=a.sum(axis=0); xs=np.where(cs>=2)[0]
    span=(int(xs[0]),int(xs[-1])) if len(xs) else None
    has=ink>40
    claimed=r['marks']!=''
    if has!=claimed:
        bad+=1; print('MISMATCH',r['p'],r['c'],r['ref'],r['pn'],'claimed',repr(r['marks']),'ink',ink,span)
    feat.append((r['marks'],ink,span,r['p'],r['c'],r['ref']))
print('presence mismatches',bad)
# summarise ink by claimed mark class
by=collections.defaultdict(list)
for m,ink,span,p,c,ref in feat: by[m].append((ink,span,p,c,ref))
for m,v in by.items():
    inks=[x[0] for x in v]
    print(repr(m),len(v),'ink min/median/max',min(inks),int(np.median(inks)),max(inks))
    if m:
        # show outliers
        med=np.median(inks)
        for x in v:
            if abs(x[0]-med)>0.3*med: print('    outlier',x)
    else:
        for x in v:
            if x[0]>0: print('    blank-with-ink',x)
print('--- span summary (x offsets within mark cell, cell starts at fl-118)')
for m,v in by.items():
    if not m or m=='A': continue
    s0=[x[1][0] for x in v]; s1=[x[1][1] for x in v]
    print(repr(m),len(v),'left',min(s0),max(s0),'right',min(s1),max(s1),'width',min(b-a for a,b in zip(s0,s1)),max(b-a for a,b in zip(s0,s1)))
