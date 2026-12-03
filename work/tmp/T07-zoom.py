#!/usr/bin/env python3
"""T07 helper: crop a region and scale by an arbitrary factor, with a labelled grid."""
import sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
page,x,y,w,h,s,grid,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),float(sys.argv[6]),int(sys.argv[7]),sys.argv[8]
im=Image.open('/Users/karan-vijayakumar/Downloads/dsp-a1/work/pages/full/p-%02d.png'%page).convert('L')
c=im.crop((x,y,x+w,y+h)).resize((round(w*s),round(h*s)),Image.LANCZOS).convert('RGB')
d=ImageDraw.Draw(c,'RGBA')
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',14)
if grid:
    gx=(x//grid+1)*grid
    while gx<x+w:
        px=(gx-x)*s; d.line([(px,0),(px,c.size[1])],fill=(230,30,30,110)); d.text((px+3,2),str(gx),fill=(200,0,0,255),font=font); gx+=grid
    gy=(y//grid+1)*grid
    while gy<y+h:
        py=(gy-y)*s; d.line([(0,py),(c.size[0],py)],fill=(30,30,230,110)); d.text((3,py+2),str(gy),fill=(0,0,200,255),font=font); gy+=grid
c.save(out); print(out,c.size)
