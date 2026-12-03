import numpy as np, collections
exec(open('work/tmp/T17-nncheck.py').read().split("def cell(")[0])
out=collections.defaultdict(list)
for r in rowsall:
    if not r['marks'] or r['marks']=='A': continue
    a=pages[r['p']][r['y0']-6:r['y1']+8, r['fl']-118:r['fl']-7]<150
    cs=a.sum(axis=0); xs=np.where(cs>=3)[0]
    # segments
    segs=[];cur=None
    for x in xs:
        if cur and x-cur[1]<=2: cur[1]=x
        else:
            cur=[x,x]; segs.append(cur)
    segs=[(int(s[0]),int(s[1]-s[0]+1)) for s in segs if s[1]-s[0]>=5]
    out[r['marks'].replace('A','')].append((tuple(w for _,w in segs),r['p'],r['c'],r['ref']))
for m,v in out.items():
    c=collections.Counter(x[0] for x in v)
    print(repr(m),len(v),dict(c))
