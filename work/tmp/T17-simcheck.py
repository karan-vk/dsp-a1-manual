import json,sys,collections
import numpy as np
from PIL import Image
sys.path.insert(0,'work/tmp')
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
def cell(p,x0,x1,y0,y1):
    a=pages[p][y0-6:y1+7,x0:x1]<150
    # drop full-height vertical line remnants
    colsum=a.sum(axis=0)
    a[:,colsum>=a.shape[0]-2]=False
    ys=np.where(a.any(axis=1))[0]; xs=np.where(a.any(axis=0))[0]
    if len(ys)==0: return np.zeros((1,1),bool)
    return a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
def sim(a,b):
    best=0
    H=max(a.shape[0],b.shape[0])+4; W=max(a.shape[1],b.shape[1])+4
    A=np.zeros((H,W),bool); A[2:2+a.shape[0],2:2+a.shape[1]]=a
    for dy in range(0,5):
        for dx in range(0,5):
            B=np.zeros((H,W),bool); B[dy:dy+b.shape[0],dx:dx+b.shape[1]]=b
            inter=(A&B).sum(); uni=(A|B).sum()
            if uni and inter/uni>best: best=inter/uni
    return best
rowsall=[]
for p in range(67,72):
    tr=[l.split('|') for l in open(f'work/tmp/T17-p{p}.txt').read().strip().split('\n')]
    for ci,c in enumerate('LR'):
        fl=frames[p][ci]
        for (y0,y1),t in zip(expand(p,c),[t for t in tr if t[0]==c]):
            rowsall.append(dict(p=p,c=c,fl=fl,y0=y0,y1=y1,marks=t[1],ref=t[2],pn=t[3],typ=t[4],desc=t[5]))
if __name__=='__main__':
    # shaded rows are excluded from template matching
    for field,(xa,xb) in {'pn':(133,316),'typ':(325,549),'desc':(558,925)}.items():
        groups=collections.defaultdict(list)
        for r in rowsall:
            if r['typ']=='P.C.B.': continue
            groups[r[field]].append(r)
        low=[];single=0
        for k,g in groups.items():
            if len(g)==1: single+=1; continue
            cells=[cell(r['p'],r['fl']+xa,r['fl']+xb,r['y0'],r['y1']) for r in g]
            # medoid as reference
            n=len(cells)
            idx=list(range(min(n,5)))
            sc=[np.mean([sim(cells[i],cells[j]) for j in idx if j!=i]) for i in idx]
            ref=cells[idx[int(np.argmax(sc))]]
            for r,cimg in zip(g,cells):
                s=sim(ref,cimg)
                if s<0.62: low.append((round(s,2),r['p'],r['c'],r['ref'],k,cimg.shape,ref.shape))
        print(field,'groups',len(groups),'singletons',single,'low-sim',len(low))
        for l in sorted(low): print('   ',l)
