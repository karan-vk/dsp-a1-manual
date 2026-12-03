#!/usr/bin/env python3
"""T08 batch blur-zoom: python3 T08-zb.py <page> <scale> <blur> <grid> name:x,y,w,h[:rot] ..."""
import sys
from PIL import Image, ImageFilter, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
root='/Users/karan-vijayakumar/Downloads/dsp-a1'
page=int(sys.argv[1]); scale=float(sys.argv[2]); blur=float(sys.argv[3]); grid=int(sys.argv[4])
full=Image.open(f'{root}/work/pages/full/p-{page:02d}.png').convert('L')
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',14)
for spec in sys.argv[5:]:
    parts=spec.split(':'); name=parts[0]; x,y,w,h=map(int,parts[1].split(',')); rot=int(parts[2]) if len(parts)>2 else 0
    im=full.crop((x,y,x+w,y+h))
    if blur>0: im=im.filter(ImageFilter.GaussianBlur(blur))
    im=im.resize((round(w*scale),round(h*scale)),Image.BICUBIC).convert('RGB')
    if grid:
        d=ImageDraw.Draw(im,'RGBA')
        gx=(x//grid+1)*grid
        while gx<x+w:
            px=(gx-x)*scale; d.line([(px,0),(px,im.size[1])],fill=(230,30,30,90),width=1)
            d.rectangle([px+1,1,px+38,16],fill=(255,255,255,200)); d.text((px+2,2),str(gx),fill=(200,0,0,255),font=font); gx+=grid
        gy=(y//grid+1)*grid
        while gy<y+h:
            py=(gy-y)*scale; d.line([(0,py),(im.size[0],py)],fill=(30,30,230,90),width=1)
            d.rectangle([1,py+1,38,py+16],fill=(255,255,255,200)); d.text((2,py+2),str(gy),fill=(0,0,200,255),font=font); gy+=grid
    if rot: im=im.rotate(-rot,expand=True)
    out=f'{root}/work/tmp/T08-p{page}-{name}.png'; im.save(out); print(out,im.size)
