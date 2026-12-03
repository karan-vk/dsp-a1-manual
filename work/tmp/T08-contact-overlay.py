import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',13)
for page in range(42,48):
    full=Image.open(f'work/pages/full/p-{page}.png').convert('RGB').filter(ImageFilter.GaussianBlur(.55))
    all_boxes=json.loads(Path(f'work/tmp/T08-ov-{page}.json').read_text())
    box_colors = {'#163cee', '#a66000'}
    centers = {
        (x + w // 2, y + h // 2)
        for item in all_boxes if item.get('color') in box_colors
        for x, y, w, h in [item['bbox']]
    }
    boxes = [
        item for item in all_boxes
        if item.get('color') in box_colors
        or (item.get('color') == '#646524' and 'at' in item and tuple(item['at']) not in centers)
    ]
    for start in range(0,len(boxes),112):
        chosen=boxes[start:start+112]
        sheet=Image.new('RGB',(14*103,((len(chosen)+13)//14)*65),'white')
        painter=ImageDraw.Draw(sheet)
        for i,box in enumerate(chosen):
            label=box['label']
            if 'bbox' in box:
                x,y,w,h=box['bbox']
            else:
                cx,cy=box['at']
                x,y,w,h=cx-4,cy-4,8,8
            px,py=i%14*103,i//14*65
            margin=4
            crop=full.crop((x-margin,y-margin,x+w+margin,y+h+margin))
            d=ImageDraw.Draw(crop)
            d.rectangle((margin,margin,margin+w-1,margin+h-1),outline=box['color'],width=1)
            if h>w+3:
                crop=crop.transpose(Image.Transpose.ROTATE_90)
            crop=crop.resize((min(101,crop.width*3),min(47,crop.height*2)),Image.Resampling.BICUBIC)
            sheet.paste(crop,(px,py+17))
            painter.text((px,py),f'{start+i} {label}'[:16],font=font,fill=box['color'])
        sheet.save(f'work/tmp/T08-proof-{page}-{start//112}.png')
