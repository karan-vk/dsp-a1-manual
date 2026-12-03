#!/usr/bin/env python3
"""Define 50-px row slots per page column, flag ink per slot, render reading crops with slot labels.
Writes work/tmp/T18-slots.json and crops work/tmp/T18-c-<page><col><seg>.png"""
import json, sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
Image.MAX_IMAGE_PIXELS=None
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1'
B=json.load(open(f'{ROOT}/work/tmp/T18-bands.json'))
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 22)
SC=float(sys.argv[1]) if len(sys.argv)>1 else 1.4
out={}
for p in range(72,78):
    img=Image.open(f'{ROOT}/work/pages/full/p-{p}.png').convert('L')
    im=np.array(img); dark=im<140
    info=B[str(p)]
    out[p]={}
    for col,idx in {'L':0,'R':5}.items():
        rt=info['rulesTop'][idx:idx+5]; rb=info['rulesBot'][idx:idx+5]
        bands=info['bands'][col]
        # first data band: first band with y>500
        data=[b for b in bands if 500<b[0]<3180]
        import statistics
        norm=[b for b in data if 28<=b[1]<=42]
        P=49.98
        ref=norm[len(norm)//2]; refc=ref[0]+ref[1]/2
        offs=[((b[0]+b[1]/2-refc+P/2)%P)-P/2 for b in norm]
        refc+=statistics.median(offs)
        lastbot=data[-1][0]+data[-1][1]; firsttop=data[0][0]
        kmin=round((firsttop+17-refc)/P); kmax=round((lastbot-17-refc)/P)
        # first data band may be merged with header rule: clamp first centre >= 535
        c0=refc+P*kmin
        while c0<535: c0+=P
        n=round((refc+P*kmax-c0)/P)
        slots=[]
        for k in range(n+1):
            cy=c0+49.98*k
            # skew-adjusted x
            f=(cy-800)/(2900-800)
            x1=rt[0]+(rb[0]-rt[0])*f; x5=rt[4]+(rb[4]-rt[4])*f
            y0=int(round(cy-25)); 
            xa=int(x1)+8; xb=int(x5)-8
            seg=dark[y0+6:y0+44, xa:xb]
            # remove vertical rules
            cs=seg.sum(axis=0); seg=seg[:, cs<30]
            ink=int(seg.sum())
            slots.append({'k':k,'y':y0,'h':50,'x':int(round(x1)),'w':int(round(x5-x1)),'ink':ink})
        out[p][col]=slots
        print(p,col,'n slots',len(slots),'c0 %.1f'%c0,'blank:',[s['k'] for s in slots if s['ink']<40], 'ink min', min(s['ink'] for s in slots))
        # crops
        segs=[(0,18),(18,36),(36,len(slots))]
        for si,(a,b) in enumerate(segs):
            X0=min(rt[0],rb[0])-130; X1=max(rt[4],rb[4])+20
            Y0=slots[a]['y']-12; Y1=slots[b-1]['y']+50+12
            if si==0: Y0=slots[0]['y']-110
            if si==2: Y1=slots[-1]['y']+50+70
            cr=img.crop((X0,Y0,X1,Y1))
            cr=cr.resize((round(cr.width*SC),round(cr.height*SC)),Image.BICUBIC).convert('RGB')
            d=ImageDraw.Draw(cr)
            for s in slots[a:b]:
                d.text((4,(s['y']+12-Y0)*SC),str(s['k']),fill=(200,0,0),font=font)
            cr.save(f'{ROOT}/work/tmp/T18-c-{p}{col}{si}.png')
json.dump(out,open(f'{ROOT}/work/tmp/T18-slots.json','w'))
