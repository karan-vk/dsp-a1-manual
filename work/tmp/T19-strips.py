#!/usr/bin/env python3
# composite 2x view of carbon resistor table: value | 1/4W | 1/6W strips, for one group and y-range
import sys
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
grp, y0, h, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
strips = {'L': [(320,505),(612,860),(982,1230)], 'R': [(1335,1520),(1630,1878),(2000,2248)]}[grp]
im = Image.open('work/pages/full/p-90.png').convert('L')
parts=[im.crop((a,y0,b,y0+h)) for a,b in strips]
W=sum(p.width for p in parts)+10*(len(parts)-1)
canvas=Image.new('L',(W,h),255)
x=0
for p in parts:
    canvas.paste(p,(x,0)); x+=p.width+10
s=2.0
canvas=canvas.resize((int(W*s),int(h*s)),Image.BICUBIC)
canvas.save(out); print(out, canvas.size)
