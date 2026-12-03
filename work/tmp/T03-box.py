#!/usr/bin/env python3
"""T03 helper: find the drawn rectangle (FL display box) inside a rough region; print outer+inner bbox, then run T03-fl on the inner."""
import sys, subprocess
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS=None
page=int(sys.argv[1]); x,y,w,h=map(int,sys.argv[2:6]); extra=sys.argv[6:]
im=Image.open('/Users/karan-vijayakumar/Downloads/dsp-a1/work/pages/full/p-%02d.png'%page).convert('L')
arr=np.array(im.crop((x,y,x+w,y+h)))<128
rows=arr.sum(axis=1); cols=arr.sum(axis=0)
hr=[i for i,v in enumerate(rows) if v>0.6*w]
vc=[i for i,v in enumerate(cols) if v>0.6*h]
def groups(idx):
    g=[]
    for i in idx:
        if g and i-g[-1][1]<=2: g[-1][1]=i
        else: g.append([i,i])
    return g
hg=groups(hr); vg=groups(vc)
print('h-lines (page y):',[(y+a,y+b) for a,b in hg]); print('v-lines (page x):',[(x+a,x+b) for a,b in vg])
if len(hg)>=2 and len(vg)>=2:
    top=hg[0][1]+3; bot=hg[-1][0]-3; left=vg[0][1]+3; right=vg[-1][0]-3
    print('outer bbox [x,y,w,h]:',[x+vg[0][0],y+hg[0][0],vg[-1][1]-vg[0][0]+1,hg[-1][1]-hg[0][0]+1])
    print('inner:',x+left,y+top,right-left,bot-top)
    subprocess.run(['python3','/Users/karan-vijayakumar/Downloads/dsp-a1/work/tmp/T03-fl.py',str(page),str(x+left),str(y+top),str(right-left),str(bot-top)]+extra)
else:
    print('box not found')
