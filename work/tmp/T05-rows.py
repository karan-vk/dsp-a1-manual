#!/usr/bin/env python3
"""Detect table rules (horizontal lines) to get exact row bboxes for the pin tables."""
import json, sys
from PIL import Image
import numpy as np
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1'
# page: (approx x0, x1, y0, y1) search window
WIN={25:(180,2300,1650,3280),26:(230,2360,540,3230),27:(420,2090,2090,3220),28:(500,2200,500,2840),
     29:(490,1950,1880,3210),30:(590,2040,500,3220),31:(500,1960,500,3200)}
out={}
for p,(x0,x1,y0,y1) in WIN.items():
    im=np.array(Image.open(f'{ROOT}/work/pages/full/p-{p:02d}.png').convert('L'))
    sub=im[y0:y1,x0:x1]<140
    # vertical lines: columns with dark fraction > 0.6
    def dil(a,axis,k=4):
        o=a.copy()
        for d in range(1,k+1):
            o|=np.roll(a,d,axis=axis)|np.roll(a,-d,axis=axis)
        return o
    colfrac=dil(sub,1).mean(axis=0)
    cols=[i for i,v in enumerate(colfrac) if v>0.6]
    # cluster
    def cluster(idx):
        g=[];
        for i in idx:
            if g and i-g[-1][-1]<=6: g[-1].append(i)
            else: g.append([i])
        return [(a[0]+a[-1])//2 for a in g]
    vx=[x0+c for c in cluster(cols)]
    left,right=vx[0],vx[-1]
    rowfrac=dil(im[y0:y1,left:right]<140,0).mean(axis=1)
    rows=[i for i,v in enumerate(rowfrac) if v>0.6]
    hy=[y0+r for r in cluster(rows)]
    out[p]={'vx':vx,'hy':hy}
    print(p,'vlines',vx,'| n hlines',len(hy),'first',hy[:3],'last',hy[-2:], 'pitches',sorted(set(b-a for a,b in zip(hy,hy[1:]))))
json.dump(out,open(f'{ROOT}/work/tmp/T05-rows.json','w'))
