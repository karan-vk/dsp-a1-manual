import sys
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS=None
p=int(sys.argv[1]); x0,y0,x1,y1=map(int,sys.argv[2:6]); thr=float(sys.argv[6]) if len(sys.argv)>6 else 0.6
im=np.array(Image.open(f'work/pages/full/p-{p:02d}.png').convert('L'))
sub=im[y0:y1,x0:x1]<128
# vertical lines in page coords (constant x)
cs=sub.mean(axis=0); rs=sub.mean(axis=1)
def runs(a,off):
    out=[];start=None
    for i,v in enumerate(a):
        if v>thr and start is None: start=i
        if v<=thr and start is not None: out.append((start+off,i-1+off)); start=None
    if start is not None: out.append((start+off,len(a)-1+off))
    return out
print('const-x lines:',runs(cs,x0))
print('const-y lines:',runs(rs,y0))
