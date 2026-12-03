#!/usr/bin/env python3
"""T03 helper: analyse an FL-display drawing (dot-matrix text inside a box).
usage: T03-fl.py <page> <x> <y> <w> <h> [--pitch 27.4] [--cols 16]
Region = INSIDE of the drawn box (exclude the border lines).
Finds text row bands, fits a character grid (phase) and prints which character cells contain ink per line.
Col 0 is taken as the cell whose left edge is nearest to the region's left edge + margin so that 16 cols are centred in the box.
"""
import sys, argparse
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS=None
ap=argparse.ArgumentParser(); ap.add_argument('page',type=int); ap.add_argument('rect',nargs=4,type=int)
ap.add_argument('--pitch',type=float,default=0); ap.add_argument('--cols',type=int,default=16)
ap.add_argument('--x0',type=float,default=None)
a=ap.parse_args()
im=Image.open('/Users/karan-vijayakumar/Downloads/dsp-a1/work/pages/full/p-%02d.png'%a.page).convert('L')
x,y,w,h=a.rect
arr=np.array(im.crop((x,y,x+w,y+h)))<128
rows=arr.sum(axis=1)
# bands
bands=[];inb=False
for i,v in enumerate(rows):
    if v>0 and not inb: s=i;inb=True
    if v==0 and inb:
        inb=False
        if i-s>=12: bands.append((s,i))
if inb and h-s>=12: bands.append((s,h))
# merge bands separated by <=3 px
m=[]
for b in bands:
    if m and b[0]-m[-1][1]<=3: m[-1]=(m[-1][0],b[1])
    else: m.append(b)
bands=m
print('bands (page y):',[(y+s,y+e) for s,e in bands])
prof=np.zeros(w)
for s,e in bands: prof+=arr[s:e].sum(axis=0)
best=None
pitches=[a.pitch] if a.pitch else [p/20 for p in range(520,580)]
for p in pitches:
    for ph10 in range(0,int(p*10),2):
        ph=ph10/10
        # gap column = last 1/6 of each cell
        xs=np.arange(w); frac=((xs-ph)%p)/p
        gap=prof[(frac>0.86)].sum()
        if best is None or gap<best[0]: best=(gap,p,ph)
gap,p,ph=best
print('fit: pitch %.2f phase %.1f gapink %d (page x of a cell edge: %.1f)'%(p,ph,gap,x+ph))
# choose col0: centre cols in box unless x0 given
if a.x0 is not None:
    k=round((a.x0-x-ph)/p); x0=ph+k*p
else:
    ideal=(w-a.cols*p)/2
    k=round((ideal-ph)/p); x0=ph+k*p
print('col0 left edge page x = %.1f ; margin left %.1f right %.1f'%(x+x0,x0,w-(x0+a.cols*p)))
for (s,e) in bands:
    line=''
    occ=[]
    for c in range(-2,a.cols+2):
        xa=int(round(x0+c*p)); xb=int(round(x0+(c+1)*p))
        if xb<=0 or xa>=w: continue
        ink=arr[s:e,max(0,xa):min(w,xb)].sum()
        if ink>8: occ.append(c)
    print('line y=%d..%d occupied cols:'%(y+s,y+e),occ)
    # ascii art 5x7 per cell
    hh=e-s
    for r in range(7):
        ya=s+int(round(r*hh/7)); yb=s+int(round((r+1)*hh/7))
        out=''
        for c in range(0,a.cols):
            for d in range(6):
                xa=int(round(x0+c*p+d*p/6)); xb=int(round(x0+c*p+(d+1)*p/6))
                if xa<0 or xb>w: out+=' '; continue
                cell=arr[ya:yb,xa:xb]
                out+='#' if cell.size and cell.mean()>0.25 else '.'
            out+='|'
        print('   '+out)
