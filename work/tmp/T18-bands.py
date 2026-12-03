#!/usr/bin/env python3
"""Detect text-row bands per page column from ink projection. Writes work/tmp/T18-bands.json"""
import json, os
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS=None
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1'
out={}
def groups(xs):
    grp=[]
    for x in xs:
        if grp and x-grp[-1][-1]<=3: grp[-1].append(int(x))
        else: grp.append([int(x)])
    return [(g[0]+g[-1])//2 for g in grp]
for p in range(72,78):
    im=np.array(Image.open(f'{ROOT}/work/pages/full/p-{p}.png').convert('L'))
    H,W=im.shape
    dark=(im<140)
    mask=dark.copy()
    win=150
    for y0 in range(380,3300,win):
        seg=dark[y0:y0+win]
        cs=seg.sum(axis=0)
        for x in np.where(cs>0.8*seg.shape[0])[0]:
            mask[y0:y0+win, max(0,x-4):x+5]=False
    rx_top=groups(np.where(dark[700:900].sum(axis=0)>180)[0])
    rx_bot=groups(np.where(dark[2800:3000].sum(axis=0)>180)[0])
    rx_top=[x for x in rx_top if 150<x<2350]; rx_bot=[x for x in rx_bot if 150<x<2350]
    print(p,'rules top:',rx_top,'bot:',rx_bot)
    res={}
    for col,idx in {'L':0,'R':5}.items():
        x0=min(rx_top[idx],rx_bot[idx])+8; x1=max(rx_top[idx+2],rx_bot[idx+2])-8
        prof=mask[:, x0:x1].sum(axis=1)
        bands=[];inb=False
        for y in range(380,3300):
            on=prof[y]>=4
            if on and not inb: ys=y;inb=True
            elif not on and inb:
                inb=False
                if y-ys>=15: bands.append([ys,y-ys])
        res[col]=bands
        tall=[b for b in bands if b[1]>48]
        print(p,col,(x0,x1),len(bands),bands[:4],bands[-2:], 'TALL',tall)
    out[p]={'bands':res,'rulesTop':rx_top,'rulesBot':rx_bot}
json.dump(out,open(f'{ROOT}/work/tmp/T18-bands.json','w'))
