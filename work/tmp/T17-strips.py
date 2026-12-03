import sys,json
sys.argv=[sys.argv[0]]+sys.argv[1:]
import numpy as np
from PIL import Image, ImageDraw, ImageFont
exec(open('work/tmp/T17-nncheck.py').read().split("def cell(")[0])
def strips(keys,out,scale=1.42,x0=-95,w=1040):
    ims=[]
    for (p,c,ref,occ) in keys:
        cand=[r for r in rowsall if r['p']==p and r['c']==c and r['ref']==ref]
        r=cand[occ]
        im=Image.fromarray(pages[p][r['y0']-9:r['y1']+10, r['fl']+x0:r['fl']+x0+w])
        im=im.resize((round(im.width*scale),round(im.height*scale)),Image.LANCZOS)
        ims.append(im)
    H=sum(i.height+6 for i in ims); W=max(i.width for i in ims)
    canvas=Image.new('L',(W,H),255); y=0
    for i in ims:
        canvas.paste(i,(0,y)); y+=i.height+6
    canvas.save(out); print(out,canvas.size)
if __name__=='__main__':
    spec=json.loads(sys.argv[1]); strips([tuple(k) for k in spec],sys.argv[2])
