import json,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
p,id,*rest=sys.argv[1:]
mode=int(rest[0]) if rest else 0
im=Image.open(f'work/pages/full/p-{p}.png').convert('L').filter(ImageFilter.GaussianBlur(.75))
boxes=json.load(open(f'work/tmp/T08-scan-{id}.json'))
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',13)
for start in range(0,len(boxes),120):
 sub=boxes[start:start+120]
 out=Image.new('RGB',(12*108,((len(sub)+11)//12)*70),'white')
 d=ImageDraw.Draw(out)
 for i,(x,y,w,h,turn) in enumerate(sub):
  px=i%12*108
  py=i//12*70
  tile=im.crop((x-2,y-2,x+w+2,y+h+2))
  if turn:tile=tile.transpose(Image.Transpose.ROTATE_90)
  if mode:tile=tile.transpose(Image.Transpose.ROTATE_180)
  tile=tile.resize((min(105,tile.width*3),min(48,tile.height*2)),Image.Resampling.BICUBIC)
  out.paste(tile,(px,py+16)); d.text((px,py),str(start+i),fill='blue',font=font)
 out.save(f'work/tmp/T08-ms{mode}-{id}-{start//120}.png')
