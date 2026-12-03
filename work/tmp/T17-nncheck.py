import json,sys,collections
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
frames={67:(209,1313),68:(240,1344),69:(224,1329),70:(262,1366),71:(200,1306)}
bands=json.load(open('work/tmp/T17-rowbands.json'))
def expand(p,c):
    rows=[]
    for y0,y1 in bands[f'{p}{c}']:
        if y1-y0>45:
            n=round((y1-y0+17)/50); pitch=(y1-y0-33)/(n-1)
            for i in range(n): rows.append([round(y0+i*pitch),round(y0+i*pitch)+33])
        else: rows.append([y0,y1])
    return rows
pages={p:np.array(Image.open(f'work/pages/full/p-{p:02d}.png').convert('L')) for p in range(67,72)}
rowsall=[]
for p in range(67,72):
    tr=[l.split('|') for l in open(f'work/tmp/T17-p{p}.txt').read().strip().split('\n')]
    for ci,c in enumerate('LR'):
        fl=frames[p][ci]
        for (y0,y1),t in zip(expand(p,c),[t for t in tr if t[0]==c]):
            rowsall.append(dict(p=p,c=c,fl=fl,y0=y0,y1=y1,marks=t[1],ref=t[2],pn=t[3],typ=t[4],desc=t[5]))
def cell(r,xa,xb,W,H=46):
    a=pages[r['p']][r['y0']-3:r['y1']+5, r['fl']+xa:r['fl']+xb]<150
    cs=a.sum(axis=0); rs=a.sum(axis=1)
    xs=np.where(cs>=3)[0]; ys=np.where(rs>=3)[0]
    out=np.zeros((H,W),np.float32)
    if len(xs)==0: return out
    a=a[ys[0]:ys[-1]+1, xs[0]:xs[-1]+1]
    h=min(a.shape[0],H-8); w=min(a.shape[1],W-8)
    out[4:4+h,4:4+w]=a[:h,:w]
    return out
def run(field,xa,xb,W):
    rows=[r for r in rowsall if r['typ']!='P.C.B.']
    C=np.stack([cell(r,xa,xb,W) for r in rows])
    n=len(rows); A=C.reshape(n,-1); sa=A.sum(axis=1)
    best=np.zeros((n,n),np.float32)
    for dy in range(-3,4):
        for dx in range(-4,5):
            S=np.roll(np.roll(C,dy,axis=1),dx,axis=2).reshape(n,-1)
            inter=A@S.T
            iou=inter/(sa[:,None]+S.sum(axis=1)[None,:]-inter+1e-6)
            best=np.maximum(best,iou)
    best=np.maximum(best,best.T); np.fill_diagonal(best,0)
    lab=[r[field] for r in rows]; cnt=collections.Counter(lab)
    flags=0
    for i,r in enumerate(rows):
        j=int(np.argmax(best[i]))
        same=[best[i][k] for k in range(n) if k!=i and lab[k]==lab[i]]
        bs=max(same) if same else None
        if cnt[lab[i]]>1 and lab[j]!=lab[i]:
            flags+=1; print(f"  {field} NN-MISMATCH p{r['p']}{r['c']} {r['ref']!r} claimed {lab[i]!r} nn={lab[j]!r}({rows[j]['p']}{rows[j]['c']} {rows[j]['ref']}) iou={best[i][j]:.2f} bestSame={bs:.2f}")
        elif cnt[lab[i]]>1 and bs<0.70:
            flags+=1; print(f"  {field} WEAK-SAME   p{r['p']}{r['c']} {r['ref']!r} claimed {lab[i]!r} bestSame={bs:.2f}")
        elif cnt[lab[i]]==1 and best[i][j]>0.80:
            flags+=1; print(f"  {field} SINGLETON~  p{r['p']}{r['c']} {r['ref']!r} claimed {lab[i]!r} looks like {lab[j]!r}({rows[j]['p']}{rows[j]['c']} {rows[j]['ref']}) iou={best[i][j]:.2f}")
    print(field,'cells',n,'classes',len(cnt),'singletons',sum(1 for v in cnt.values() if v==1),'flags',flags)
run('pn',138,314,200)
run('typ',326,548,250)
run('desc',560,924,390)
