#!/usr/bin/env python3
"""T08 zoom helper with blur: python3 T08-z.py <page> <name> x y w h [scale=3] [blur=1.0] [grid=50] [rot=0]"""
import sys
from PIL import Image, ImageFilter, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
root='/Users/karan-vijayakumar/Downloads/dsp-a1'
page=int(sys.argv[1]); name=sys.argv[2]; x,y,w,h=map(int,sys.argv[3:7])
scale=float(sys.argv[7]) if len(sys.argv)>7 else 3
blur=float(sys.argv[8]) if len(sys.argv)>8 else 1.0
grid=int(sys.argv[9]) if len(sys.argv)>9 else 50
rot=int(sys.argv[10]) if len(sys.argv)>10 else 0
im=Image.open(f'{root}/work/pages/full/p-{page:02d}.png').convert('L').crop((x,y,x+w,y+h))
if blur>0: im=im.filter(ImageFilter.GaussianBlur(blur))
im=im.resize((round(w*scale),round(h*scale)),Image.BICUBIC).convert('RGB')
if grid:
    d=ImageDraw.Draw(im,'RGBA')
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',14)
    gx=(x//grid+1)*grid
    while gx<x+w:
        px=(gx-x)*scale; d.line([(px,0),(px,im.size[1])],fill=(230,30,30,90),width=1); d.text((px+2,2),str(gx),fill=(200,0,0,255),font=font); gx+=grid
    gy=(y//grid+1)*grid
    while gy<y+h:
        py=(gy-y)*scale; d.line([(0,py),(im.size[0],py)],fill=(30,30,230,90),width=1); d.text((2,py+2),str(gy),fill=(0,0,200,255),font=font); gy+=grid
if rot: im=im.rotate(-rot,expand=True)
out=f'{root}/work/tmp/T08-p{page}-{name}.png'; im.save(out); print(out,im.size)
