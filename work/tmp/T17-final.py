import json,collections,re
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1/'
d=json.load(open(ROOT+'work/tmp/T17-rows.json')); rows=d['rows']
manual={67:79,68:80,69:81,70:82,71:83}
heading={67:'P.C.B. MAIN',68:'P.C.B. MAIN',69:'P.C.B. MAIN & DSP',70:'P.C.B. DSP',71:'P.C.B. DSP'}
frames={67:(209,1313),68:(240,1344),69:(224,1329),70:(262,1366),71:(200,1306)}
pages={p:np.array(Image.open(ROOT+f'work/pages/full/p-{p:02d}.png').convert('L')) for p in range(67,72)}
ocr={p:json.load(open(ROOT+f'work/ocr/p-{p}.json'))['lines'] for p in range(67,72)}
def ink(p,x,y,w,h,thr=150,minc=2):
    a=pages[p][y:y+h,x:x+w]<thr
    xs=np.where(a.sum(axis=0)>=minc)[0]; ys=np.where(a.sum(axis=1)>=minc)[0]
    return [int(x+xs[0]),int(y+ys[0]),int(xs[-1]-xs[0]+1),int(ys[-1]-ys[0]+1)]
def find(p,pat,cond=lambda l:True):
    return [l for l in ocr[p] if re.fullmatch(pat,l['t']) and l.get('cfg')=='A' and cond(l)]
NEWPLAIN='A "*" in the margin left of a row marks a "New Part": a part number newly registered for this model when the manual was issued, so older Yamaha parts catalogues will not list it.'
notes=[]
for p in range(67,72):
    mp=manual[p]
    h=find(p,r'DSP-A1',lambda l:l['h']<60)[0]
    notes.append({"pdfPage":p,"manualPage":mp,"kind":"runningHeader","text":"DSP-A1","bbox":ink(p,h['x']-10,h['y']-10,h['w']+20,h['h']+20)})
    tabx = 30 if p in(67,69,71) else 2380
    tb=ink(p,(0 if p in(67,69,71) else 2350),40,130,460,thr=100,minc=25)
    notes.append({"pdfPage":p,"manualPage":mp,"kind":"edgeTab","text":"DSP-A1","note":"Model name printed sideways, white on a black tab at the outer page edge.","bbox":tb})
    hh=find(p,re.escape(heading[p]))[0]
    htop={67:410,68:402,69:407,70:410,71:404}[p]
    hb=ink(p,hh['x']-260,hh['y']-45,hh['w']+520,(htop-12)-(hh['y']-45),minc=3)
    notes.append({"pdfPage":p,"manualPage":mp,"kind":"heading","text":heading[p],"bbox":hb})
    for ci,c in enumerate('LR'):
        fl=frames[p][ci]
        top=[r for r in rows if r['src'][0]==p and r['pageCol']==c][0]['src'][2]
        hb2=ink(p,fl+8,top-118,915,95,minc=2)
        notes.append({"pdfPage":p,"manualPage":mp,"kind":"columnHeader","pageCol":c,"text":"Schm Ref. | PART NO. | Description","columns":["Schm Ref.","PART NO.","Description"],
                      "plain":"Column titles: the schematic reference of the part (its label on the circuit diagram and board), Yamaha's part number to order, and a description (a type abbreviation, then value / rating / market remarks).","plainKind":"derived","confidence":"high","bbox":hb2})
    for c in 'LR':
        fs=find(p,r'\* ?New Parts',lambda l:(l['x']<1200)==(c=='L'))[0]
        notes.append({"pdfPage":p,"manualPage":mp,"kind":"footnote","pageCol":c,"text":"* New Parts","plain":NEWPLAIN,"plainKind":"derived",
                      "basis":"the footnote says only \"New Parts\"; the explanation is the usual meaning of this mark in Yamaha service manuals","confidence":"medium",
                      "bbox":ink(p,fs['x']-25,fs['y']-8,fs['w']+40,fs['h']+16)})
    pn=find(p,str(mp))[0]
    notes.append({"pdfPage":p,"manualPage":mp,"kind":"pageNumber","text":str(mp),"bbox":ink(p,pn['x']-10,pn['y']-10,pn['w']+20,pn['h']+20)})
json.dump(notes,open(ROOT+'work/tmp/T17-notes.json','w'),ensure_ascii=False,indent=1)
for n in notes:
    if n['pdfPage'] in (67,70): print(n['kind'],n.get('pageCol',''),n['text'][:30],n['bbox'])
