#!/usr/bin/env python3
"""Proof sheets: each row's image crop next to the JSON text for that row (from data/manual/parts-c.json)."""
import json, sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1'
D=json.load(open(f'{ROOT}/data/manual/parts-c.json'))
SL=json.load(open(f'{ROOT}/work/tmp/T18-slots.json'))
f1=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 17)
f3=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 12)
fl=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 14)
byslot={}
for r in D['rows']: byslot[(r['src'][0],r['col'],r['row'])]=r
RH=52
for p in range(72,78):
    img=Image.open(f'{ROOT}/work/pages/full/p-{p}.png').convert('L')
    for col in 'LR':
        slots=SL[str(p)][col][:53]
        while len(slots)<53:
            last=slots[-1]; slots.append({'k':last['k']+1,'y':last['y']+50,'x':last['x'],'w':last['w']})
        for half,(a,b) in enumerate([(0,27),(27,53)]):
            W=1500; H=(b-a)*RH+4
            m=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(m)
            for i,s in enumerate(slots[a:b]):
                y=i*RH+2
                X0=s['x']-82; X1=s['x']+s['w']+8
                cr=img.crop((X0,s['y']-1,X1,s['y']+51))
                m.paste(cr.convert('RGB'),(28,y))
                d.text((2,y+16),str(s['k']),fill=(200,0,0),font=fl)
                tx=28+cr.width+10
                r=byslot.get((p,col,s['k']))
                d.line([(0,y+RH-1),(W,y+RH-1)],fill=(200,200,255))
                if r is None:
                    d.text((tx,y+14),'-- no row (blank) --',fill=(150,150,150),font=f1); continue
                mk=('△' if r['safety'] else '')+('*' if r['new'] else '')+('#' if r['notInAssy'] else '')
                l1=f"{mk:2s} {r['ref'] or '∅':6s} {r['partNo']} {r['type']}"
                l2=f"{r['desc']} {r.get('remarks','')}"
                ex=[]
                for kx,lab in (('value','v'),('rating','r'),('model','m'),('rank','rk'),('pins','pins')):
                    if kx in r: ex.append(f"{lab}={r[kx]}")
                if 'markets' in r: ex.append('mk='+''.join(r['markets']))
                ex.append(r['board']+('/ASM' if r['isAssembly'] else ''))
                d.text((tx,y+0),l1,fill=(0,0,0),font=f1)
                d.text((tx,y+18),l2,fill=(0,0,160),font=f1)
                d.text((tx,y+37),' '.join(ex),fill=(110,110,110),font=f3)
            fn=f'{ROOT}/work/tmp/T18-proof-{p}{col}{half}.png'; m.save(fn)
print('done')
