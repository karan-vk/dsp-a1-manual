import numpy as np
from PIL import Image
exec(open('work/tmp/T17-nncheck.py').read().split("def cell(")[0])
def find(p,c,ref,occ=0):
    return [r for r in rowsall if r['p']==p and r['c']==c and r['ref']==ref][occ]
def prof(r,xa,xb):
    a=pages[r['p']][r['y0']-4:r['y1']+6, r['fl']+xa:r['fl']+xb]<150
    return a
tiles=[]
def add(r,xa,xb,label):
    im=pages[r['p']][r['y0']-6:r['y1']+8, r['fl']+xa:r['fl']+xb]
    tiles.append((label,Image.fromarray(im).resize(((xb-xa)*4,(r['y1']-r['y0']+14)*4),Image.LANCZOS)))
r=find(69,'R','RY301'); a=prof(r,556,930); cs=a.sum(axis=0); print('RY301 colsum 140..235:',list(cs[140:235]))
add(find(69,'R','RY301'),690,800,'RY301 OT/M')
add(find(69,'R','RY303'),690,820,'RY303 OT/M2')
add(find(67,'R','Q321'),700,790,'Q321 05 O,Y')
add(find(69,'R','CB1'),630,740,'CB1 TORX')
add(find(67,'R','G301'),690,840,'G301 TP00385')
add(find(69,'R','RY301'),130,320,'RY301 KC002020')
add(find(67,'R','Q315'),130,320,'Q315 iC1815C0')
W=max(t[1].width for t in tiles); H=sum(t[1].height+8 for t in tiles)
cv=Image.new('L',(W,H),255); y=0
for l,t in tiles:
    cv.paste(t,(0,y)); y+=t.height+8
cv.save('work/tmp/T17-glyph-tiles.png'); print(cv.size)
