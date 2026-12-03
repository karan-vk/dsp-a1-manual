import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
def lines(page, x0,y0,x1,y1, thr=128, frac=0.6):
    im=np.array(Image.open(f'work/pages/full/p-{page:02d}.png').convert('L'))
    reg=im[y0:y1,x0:x1]<thr
    h=reg.mean(axis=1); v=reg.mean(axis=0)
    def groups(a,off):
        idx=np.where(a>frac)[0]; out=[]
        if len(idx)==0: return out
        s=idx[0]; p=idx[0]
        for i in idx[1:]:
            if i!=p+1: out.append(((s+p)//2+off)); s=i
            p=i
        out.append((s+p)//2+off); return out
    return groups(h,y0), groups(v,x0)
if __name__=='__main__':
    page=int(sys.argv[1]); x0,y0,x1,y1=map(int,sys.argv[2:6]); frac=float(sys.argv[6]) if len(sys.argv)>6 else 0.6
    hs,vs=lines(page,x0,y0,x1,y1,frac=frac)
    print('H',hs); print('V',vs)
