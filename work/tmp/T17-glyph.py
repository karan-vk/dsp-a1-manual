import numpy as np
exec(open('work/tmp/T17-nncheck.py').read().split("def cell(")[0])
def find(p,c,ref,occ=0):
    return [r for r in rowsall if r['p']==p and r['c']==c and r['ref']==ref][occ]
def glyphs(r,xa=556,xb=930):
    a=pages[r['p']][r['y0']-4:r['y1']+6, r['fl']+xa:r['fl']+xb]<150
    cs=a.sum(axis=0)
    cs[cs>=a.shape[0]-3]=0
    segs=[];cur=None
    for i,v in enumerate(cs):
        if v>0:
            if cur is None: cur=[i,i]
            else: cur[1]=i
        elif cur is not None:
            segs.append(tuple(cur)); cur=None
    if cur: segs.append(tuple(cur))
    return a,[(s[0],s[1]-s[0]+1) for s in segs]
def gimg(a,seg):
    g=a[:,seg[0]:seg[0]+seg[1]]
    ys=np.where(g.any(axis=1))[0]
    return g[ys[0]:ys[-1]+1]
def iou(g1,g2):
    H=max(g1.shape[0],g2.shape[0])+2; W=max(g1.shape[1],g2.shape[1])+2
    best=0
    for dy in range(3):
        for dx in range(3):
            A=np.zeros((H,W),bool);B=np.zeros((H,W),bool)
            A[1:1+g1.shape[0],1:1+g1.shape[1]]=g1
            B[dy:dy+g2.shape[0],dx:dx+g2.shape[1]]=g2
            best=max(best,(A&B).sum()/max(1,(A|B).sum()))
    return best
# reference glyphs: letter O from 'COIL' type cell (L301), digit 0 from pn 'VC664100' last char
r=find(67,'R','L301')
a,s=glyphs(r,326,548); print('COIL segs',s)
a2,s2=glyphs(r,138,318); print('VC664100 segs',s2)
r2=find(67,'R','Q321'); a3,s3=glyphs(r2); print('Q321 desc segs',s3)
r3=find(67,'L','D301'); a4,s4=glyphs(r3,326,548); print('DIODE segs',s4)
print('=====')
refO=gimg(a3,s3[7]); ref0=gimg(a3,s3[5])
# more refs for robustness
def classify(g):
    return iou(g,refO), iou(g,ref0)
import collections
# 1. rank letters: last 3 segments of desc are X , Y  -> take the one before the comma
res=collections.defaultdict(list)
for r in rowsall:
    d=r['desc']
    if r['typ']=='TR' and (d.endswith('O,Y') or d.endswith('O,R')):
        a,s=glyphs(r)
        # find comma: narrow seg (<=8) ; glyph before it
        ci=[i for i,x in enumerate(s) if x[1]<=8]
        if not ci: print('no comma',r['p'],r['c'],r['ref'],s); continue
        g=gimg(a,s[ci[-1]-1]); o,z=classify(g)
        res[d].append((s[ci[-1]-1][1],round(o,2),round(z,2)))
        if o<=z: print('  RANK looks like digit!',r['p'],r['c'],r['ref'],d,s[ci[-1]-1],o,z)
for d,v in res.items():
    print(d,len(v),'width',collections.Counter(x[0] for x in v),'minO',min(x[1] for x in v),'max0',max(x[2] for x in v))
# 2. digits in the type numbers of those same rows e.g. 2SC2705: the '0' glyph, sanity check classify works for digits
r=find(67,'R','Q321'); a,s=glyphs(r); print('digit0 self-test',classify(gimg(a,s[5])))
r=find(68,'L','Q329'); a,s=glyphs(r); print('2705 zero in Q329',s[5],classify(gimg(a,s[5])))
# 3. relay and TORX rows: print segs
for key in [(69,'R','RY301'),(69,'R','RY303'),(69,'R','CB1'),(69,'R','CB3'),(67,'R','G301'),(70,'L','CB11')]:
    r=find(*key); a,s=glyphs(r); print(key,r['desc'],s)
