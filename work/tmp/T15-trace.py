#!/usr/bin/env python3
"""T15 wire follower. usage: T15-trace.py x y dir [maxlen]   dir in R L U D
Follows a schematic wire from (x,y) on page 61, turning corners automatically, and reports
corners, junction dots (with branch directions), plain crossings are skipped."""
import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
P='/Users/karan-vijayakumar/Downloads/dsp-a1/work/pages/full/p-61.png'
import os
NPY='/Users/karan-vijayakumar/Downloads/dsp-a1/work/tmp/T15-p61.npy'
if os.path.exists(NPY):
    A=np.load(NPY)
else:
    A=(np.array(Image.open(P).convert('L'))<110)
    np.save(NPY,A)
H,W=A.shape
DIRS={'R':(1,0),'L':(-1,0),'U':(0,-1),'D':(0,1)}
def dark(x,y):
    return 0<=x<W and 0<=y<H and A[y,x]
def perp_run(x,y,d):
    """dark run through (x,y) perpendicular to d; returns (lo,hi) offsets or None"""
    dx,dy=DIRS[d]; px,py=dy,dx  # perpendicular unit (abs)
    px,py=abs(px),abs(py)
    if not dark(x,y): return None
    lo=0
    while dark(x-(lo+1)*px,y-(lo+1)*py) and lo<400: lo+=1
    hi=0
    while dark(x+(hi+1)*px,y+(hi+1)*py) and hi<400: hi+=1
    return (-lo,hi)
def snap(x,y,d):
    dx,dy=DIRS[d]; px,py=abs(dy),abs(dx)
    for off in [0,1,-1,2,-2,3,-3,4,-4,5,-5,6,-6]:
        xx,yy=x+off*px,y+off*py
        r=perp_run(xx,yy,d)
        if r and (r[1]-r[0]+1)<=40:
            c=(r[0]+r[1])//2
            return xx+c*px,yy+c*py
    return None
def run_len(x,y,d,maxn=60):
    """length of dark run from (x,y) in direction d allowing small centre wobble"""
    dx,dy=DIRS[d]; n=0; gap=0
    px,py=abs(dy),abs(dx)
    cx,cy=x,y
    while n<maxn:
        nx,ny=cx+dx,cy+dy
        ok=False
        for off in (0,1,-1,2,-2):
            if dark(nx+off*px,ny+off*py):
                ok=True; break
        if not ok:
            gap+=1
            if gap>2: break
        else: gap=0
        cx,cy=nx,ny; n+=1
    return n
def follow(x,y,d,maxlen=20000,depth=0):
    out=[]
    s=snap(x,y,d)
    if not s:
        print('  no line at',x,y); return
    x,y=s
    total=0
    print(f'start ({x},{y}) dir {d}')
    while total<maxlen:
        dx,dy=DIRS[d]; px,py=abs(dy),abs(dx)
        wide=0; widestart=None; steps=0
        while True:
            nx,ny=x+dx,y+dy
            # recentre
            best=None
            for off in (0,1,-1,2,-2):
                r=perp_run(nx+off*px,ny+off*py,d)
                if r:
                    best=(off,r); break
            if best is None:
                # gap tolerance
                g=0; found=False
                for k in range(2,6):
                    for off in (0,1,-1,2,-2):
                        if dark(x+k*dx+off*px,y+k*dy+off*py):
                            found=True; nx,ny=x+k*dx+off*px,y+k*dy+off*py; break
                    if found: break
                if not found: break
                x,y=nx,ny; steps+=1; continue
            off,r=best
            w=r[1]-r[0]+1
            if w<=6:
                c=(r[0]+r[1])//2
                nx,ny=nx+(off+c)*px,ny+(off+c)*py
                if wide>=6:
                    # passed a wide blob: classify
                    cxm=(widestart[0]+x)//2; cym=(widestart[1]+y)//2
                    br=[]
                    for bd in ('U','D') if d in 'RL' else ('L','R'):
                        bx,by=DIRS[bd]
                        if run_len(cxm+bx*14,cym+by*14,bd,50)>=40: br.append(bd)
                    kind='DOT' if wide<=22 else f'BLOB{wide}'
                    print(f'  {kind} at ({cxm},{cym}) branches {br}')
                wide=0; widestart=None
            else:
                nx,ny=nx+off*px,ny+off*py
                if wide==0: widestart=(nx,ny)
                wide+=1
                if wide>70:
                    print(f'  entered large object near ({nx},{ny}); stop'); return
            x,y=nx,ny; steps+=1; total+=1
            if total>=maxlen: break
        # line ended at (x,y)
        cands=[]
        for nd in ('U','D') if d in 'RL' else ('L','R'):
            bx,by=DIRS[nd]
            # search a little around the end for a perpendicular line
            for back in range(0,7):
                sx,sy=x-back*dx,y-back*dy
                if run_len(sx+bx*5,sy+by*5,nd,60)>=45:
                    cands.append((nd,sx,sy)); break
        print(f'  end of {d} run at ({x},{y}) after {steps}px; turns: {[c[0] for c in cands]}')
        if len(cands)==1:
            d,x,y=cands[0]
            s=snap(x+DIRS[d][0]*8,y+DIRS[d][1]*8,d)
            if not s: print('  snap failed'); return
            x,y=s
        else:
            return
if __name__=='__main__':
    # each argument: "x y dir [maxlen] [label]"
    for a in sys.argv[1:]:
        t=a.split()
        x,y,d=int(t[0]),int(t[1]),t[2]
        ml=20000; lab=''
        if len(t)>3:
            if t[3].isdigit(): ml=int(t[3]); lab=' '.join(t[4:])
            else: lab=' '.join(t[3:])
        print('==',lab,a)
        follow(x,y,d,ml)
