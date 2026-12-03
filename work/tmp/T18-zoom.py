#!/usr/bin/env python3
"""Zoom montage of selected rows: args = out.png scale then items page:col:slot[:x0frac:x1frac]"""
import json, sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1'
SL=json.load(open(f'{ROOT}/work/tmp/T18-slots.json'))
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 20)
out=sys.argv[1]; sc=float(sys.argv[2]); items=sys.argv[3:]
strips=[]; cache={}
for it in items:
    f=it.split(':'); p=int(f[0]); col=f[1]; k=int(f[2])
    a=float(f[3]) if len(f)>3 else 0.0; b=float(f[4]) if len(f)>4 else 1.0
    if p not in cache: cache[p]=Image.open(f'{ROOT}/work/pages/full/p-{p}.png').convert('L')
    s=SL[str(p)][col][k]
    X0=s['x']-80; X1=s['x']+s['w']+8; W=X1-X0
    x0=int(X0+a*W); x1=int(X0+b*W)
    cr=cache[p].crop((x0,s['y']-4,x1,s['y']+54))
    cr=cr.resize((round(cr.width*sc),round(cr.height*sc)),Image.LANCZOS).convert('RGB')
    strips.append((it,cr))
W=max(c.width for _,c in strips)+170; H=sum(c.height+6 for _,c in strips)
m=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(m); y=0
for it,c in strips:
    d.text((4,y+c.height//2-10),':'.join(it.split(':')[:3]),fill=(200,0,0),font=font)
    m.paste(c,(165,y)); y+=c.height+6
m.save(out); print(out,m.size)
