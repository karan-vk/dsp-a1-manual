#!/usr/bin/env python3
"""Independent third read: tesseract on each row's ref and part-number cells; report disagreements with the JSON."""
import json, subprocess, os, re, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1'
OUT=sys.argv[1]
D=json.load(open(f'{ROOT}/data/manual/parts-c.json'))
SL=json.load(open(f'{ROOT}/work/tmp/T18-slots.json'))
BD=json.load(open(f'{ROOT}/work/tmp/T18-bands.json'))
def norm(s):
    s=s.strip().replace(' ','').replace('|','')
    return s
def canon(s):  # confusable-insensitive
    return s.upper().replace('O','0').replace('I','1').replace('L','1').replace('!','1')
imgs={}
jobs=[]
for n,r in enumerate(D['rows']):
    p=r['src'][0]
    if p not in imgs: imgs[p]=Image.open(f'{ROOT}/work/pages/full/p-{p}.png').convert('L')
    col=r['col']; k=r['row']; s=SL[str(p)][col][k]; idx=0 if col=='L' else 5
    rt=BD[str(p)]['rulesTop'][idx:idx+5]; rb=BD[str(p)]['rulesBot'][idx:idx+5]
    f=(s['y']+25-800)/2100.0
    R=[rt[i]+(rb[i]-rt[i])*f for i in range(5)]
    y0=s['y']+3; y1=s['y']+47
    for name,(a,b) in (('pn',(R[1]+7,R[2]-5)),('ref',(R[0]+7,R[1]-5))):
        if name=='ref' and not r['ref']: continue
        cr=imgs[p].crop((int(a),y0,int(b),y1))
        cr=cr.resize((cr.width*3,cr.height*3),Image.LANCZOS)
        big=Image.new('L',(cr.width+60,cr.height+60),255); big.paste(cr,(30,30))
        fn=f'{OUT}/{n:03d}-{name}.png'; big.save(fn); jobs.append((n,name,fn))
open(f'{OUT}/list.txt','w').write('\n'.join(j[2] for j in jobs)+'\n')
subprocess.run(['tesseract',f'{OUT}/list.txt',f'{OUT}/out','--psm','7','-c','tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZi0123456789','-c','page_separator=@@PAGE@@\n'],check=True,capture_output=True)
txt=open(f'{OUT}/out.txt').read().split('@@PAGE@@\n')
print('jobs',len(jobs),'outputs',len(txt))
exact=0;conf=0;bad=[]
for (n,name,fn),t in zip(jobs,txt):
    r=D['rows'][n]; want=r['partNo'] if name=='pn' else r['ref']; got=norm(t)
    if got==want: exact+=1
    elif canon(got)==canon(want): conf+=1
    else: bad.append((r['src'][0],r['col'],r['row'],name,want,got))
print('exact',exact,'confusable-only',conf,'different',len(bad))
for b in bad: print('  ',b)
