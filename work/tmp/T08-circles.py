import cv2,numpy as np,sys,json
from pathlib import Path
p,id=sys.argv[1:]
view=next(v for page in json.load(open('data/manual/pcb-a.json'))['pages'] for v in page['views'] if v['id']==id)
x,y,w,h=view['bbox']
full=cv2.imread(f'work/pages/full/p-{p}.png',0)
a=cv2.GaussianBlur(full[y:y+h,x:x+w],(5,5),1.1)
found=[]
for lo,hi in [(25,40),(40,60),(60,90)]:
 cs=cv2.HoughCircles(a,cv2.HOUGH_GRADIENT,1,lo*1.4,param1=105,param2=35,minRadius=lo,maxRadius=hi)
 if cs is not None:
  for cx,cy,r in cs[0]:
   if all((cx-ox)**2+(cy-oy)**2>min(r,rr)**2*.50 for ox,oy,rr in found):found.append((cx,cy,r))
found=sorted((int(cy+y)//140,int(cx+x),int(cy+y),int(r)) for cx,cy,r in found)
rows=[]
for _,cx,cy,r in found:
 rows.append([cx-r,cy-r,r*2,r*2,0])
Path(f'work/tmp/T08-circ-{id}.json').write_text(json.dumps(rows))
print(id,len(rows))
