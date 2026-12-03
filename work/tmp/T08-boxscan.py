import cv2, numpy as np, json, sys
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
page = int(sys.argv[1])
page_data = next(p for p in json.loads(Path('data/manual/pcb-a.json').read_text())['pages'] if p['pdfPage']==page)
full = cv2.imread(f'work/pages/full/p-{page}.png',0)
image = Image.fromarray(full)
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',13)

for v in page_data['views']:
 id=v['id']
 if len(sys.argv)>2 and id not in sys.argv[2:]: continue
 x,y,w,h=v['bbox']
 arr=full[y:y+h,x:x+w]
 candidates=[]
 # Find small framed labels by intersecting uninterrupted horizontal and vertical rules.
 for turn in (0,1):
  a = np.rot90(arr) if turn else arr
  boxes=[]
  for threshold in (100,150,195):
   black = (a<threshold).astype('uint8')
   hr=cv2.morphologyEx(black,cv2.MORPH_OPEN,np.ones((1,16),np.uint8))
   vr=cv2.morphologyEx(black,cv2.MORPH_OPEN,np.ones((13,1),np.uint8))
   features=cv2.morphologyEx(hr|vr,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
   cnt, hierarchy=cv2.findContours(features,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
   for c in cnt:
    bx,by,bw,bh=cv2.boundingRect(c)
    if not (16<=bw<=80 and 10<=bh<=31 and 1.03<=bw/bh<=4.9):continue
    if cv2.contourArea(c) < .6*bw*bh:continue
    top=hr[max(0,by-3):by+4,bx:bx+bw].max(axis=0).mean()
    bot=hr[by+bh-4:by+bh+3,bx:bx+bw].max(axis=0).mean()
    lft=vr[by:by+bh,max(0,bx-3):bx+4].max(axis=1).mean()
    rgt=vr[by:by+bh,bx+bw-4:bx+bw+3].max(axis=1).mean()
    if min(top,bot,lft,rgt)<.47:continue
    score=top+bot+lft+rgt
    boxes.append((score,bx,by,bw,bh))
  kept=[]
  for score,bx,by,bw,bh in sorted(boxes,reverse=True):
   if any(abs(bx+bw/2-ox-ow/2)<9 and abs(by+bh/2-oy-oh/2)<7 for ox,oy,ow,oh in kept):continue
   kept.append((bx,by,bw,bh))
   if turn:
    candidates.append((x+w-by-bh,y+bx,bh,bw,turn))
   else:
    candidates.append((x+bx,y+by,bw,bh,turn))
 candidates.sort(key=lambda b:(b[1]//140,b[0],b[1]))
 print(page,id,len(candidates))
 Path(f'work/tmp/T08-scan-{id}.json').write_text(json.dumps(candidates))
 for start in range(0,len(candidates),120):
  subset=candidates[start:start+120]
  out=Image.new('RGB',(12*106,((len(subset)+11)//12)*76),'white')
  d=ImageDraw.Draw(out)
  for idx,(bx,by,bw,bh,turn) in enumerate(subset):
   xp=(idx%12)*106
   yp=(idx//12)*76
   margin=3
   crop=image.crop((bx-margin,by-margin,bx+bw+margin,by+bh+margin))
   if turn:crop=crop.transpose(Image.Transpose.ROTATE_90)
   crop.thumbnail((95,55))
   crop=crop.resize((min(103,crop.width*3),min(52,crop.height*2)),Image.Resampling.BICUBIC)
   out.paste(crop,(xp,yp+18))
   d.text((xp,yp),str(idx+start),fill='blue',font=font)
  out.save(f'work/tmp/T08-scan-{id}-{start//120}.png')
