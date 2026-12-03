import json,re,collections
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1/'
frames={67:(209,1313),68:(240,1344),69:(224,1329),70:(262,1366),71:(200,1306)}
manual={67:79,68:80,69:81,70:82,71:83}
heading={67:'P.C.B. MAIN',68:'P.C.B. MAIN',69:'P.C.B. MAIN & DSP',70:'P.C.B. DSP',71:'P.C.B. DSP'}
bands=json.load(open(ROOT+'work/tmp/T17-rowbands.json'))
pages={p:np.array(Image.open(ROOT+f'work/pages/full/p-{p:02d}.png').convert('L')) for p in range(67,72)}
SHADE={ (69,'R'): {'band':(2612,2767),'rows':[(2612,2665),(2665,2715),(2715,2767)],'x':(1331,2257)} }
def rowbands(p,c):
    out=[]
    for y0,y1 in bands[f'{p}{c}']:
        if y1-y0>45:
            for b in SHADE[(p,c)]['rows']: out.append(('shade',b[0],b[1]))
        else: out.append(('row',y0,y1))
    return out
def inkbox(p,fl,y0,y1):
    X0=fl-118; X1=fl+945
    PAD=10
    full=(pages[p][y0-PAD:y1+PAD+1,X0:X1]<150)
    cs=full.sum(axis=0)
    full[:,cs>=full.shape[0]-2]=False          # vertical table rules
    pad=np.pad(full,1).astype(np.int16)
    nb=sum(pad[1+dy:1+dy+full.shape[0],1+dx:1+dx+full.shape[1]] for dy in (-1,0,1) for dx in (-1,0,1))-full
    b=full&(nb>=3)                              # despeckle
    core=b[PAD:PAD+(y1-y0)+1]
    xs=np.where(core.sum(axis=0)>=3)[0]
    xa,xb=int(xs[0]),int(xs[-1])
    rs=b[:,xa:xb+1].sum(axis=1)
    top=PAD
    while top>PAD-6 and rs[top-1]>0: top-=1
    bot=PAD+(y1-y0)
    while bot<PAD+(y1-y0)+7 and rs[bot+1]>0: bot+=1
    while rs[top]==0: top+=1
    while rs[bot]==0: bot-=1
    return [X0+xa,y0-PAD+top,xb-xa+1,bot-top+1]
MK={'U':'U','C':'C','R':'R','T':'T','A':'A','B':'B','G':'G','J':'J'}
def mu(s): return s.replace('uF','µF').replace('uH','µH')
def parse(typ,desc):
    o={}
    core=desc
    m=re.search(r'\(([UCRTABGJ]+)\)$',desc)
    if m:
        o['remarks']='('+m.group(1)+')'; o['markets']=list(m.group(1)); core=desc[:m.start()].strip()
    t=core.split()
    if typ=='P.C.B.': pass
    elif typ=='C.MYLAR.ML': o['model']=core
    elif typ.startswith('C.'):
        assert len(t)==2 and re.match(r'^[\d.]+[pµ]F$',t[0]) and re.match(r'^[\d.]+V$',t[1]),(typ,desc)
        o['value'],o['rating']=t
    elif typ.startswith('R.'):
        assert len(t)==2 and re.match(r'^[\d.]+K?Ω(\+0\.22)?$',t[0]) and re.match(r'^(1/4|1|5)W$',t[1]),(typ,desc)
        o['value'],o['rating']=t
    elif typ=='COIL': o['value']=core
    elif typ=='FUSE': o['value'],o['rating']=t
    elif typ=='DIODE.ZENR': o['model'],o['rating']=t
    elif typ=='DIODE.BRG':
        o['model']=t[0]
        if len(t)>1: o['rating']=' '.join(t[1:])
    elif typ in('DIODE','DIODE.SHOT','TR.DGT','RELAY','SW.SLIDE','SOCKET.IC','L.EMIT'): o['model']=core
    elif typ=='TR':
        o['model']=t[0]
        if len(t)>1: o['rank']=t[1]
        assert len(t)<=2
    elif typ in('JACK.PIN','CN.BS.PIN','TERM.SP','TERM.WRAP'):
        m2=re.match(r'^(\d+)P$',core); assert m2,(typ,desc); o['pins']=int(m2.group(1))
    elif typ=='L.DTCT':
        m2=re.match(r'^(\d+)P (\S+)$',core); o['pins']=int(m2.group(1)); o['model']=m2.group(2)
    elif typ=='VR.TRIM':
        m2=re.match(r'^([A-Z])(\d+Ω)$',core); o['taper']=m2.group(1); o['value']=m2.group(2)
    elif typ=='TERM.GND': o['size'],o['model']=t
    elif typ=='SCR.TERM': o['size']=core
    elif typ=='SCR.BND.HD': o['size']=t[0]
    elif typ=='HEAT.SINK': pass
    else: raise Exception('unhandled '+typ)
    return o
NOTE_2SBM={"note":"Printed exactly \"2SBM\" (a truncated description). The MAIN schematic labels this transistor \"B1375\", i.e. 2SB1375, and the semiconductor pin chart on pdf page 53 lists 2SB1375; order by the Yamaha part number.",
 "xref":{"deviceType":"2SB1375","kind":"derived","basis":"schematic pdf page 61: Q101 in FAN CONTROL and Q103 in -VP REGULATOR are both labelled B1375; pin-connection chart pdf page 53 lists 2SB1375","confidence":"high",
         "src":[{"pdfPage":61,"bbox":[1050,4050,220,130],"what":"Q101 B1375 (FAN CONTROL)"},{"pdfPage":61,"bbox":[980,4810,180,110],"what":"Q103 B1375 (-VP REGULATOR)"},{"pdfPage":53,"bbox":[3225,2500,180,60],"what":"2SB1375 in pin chart"}]}}
NOTE_FUSE={"note":"The rating is printed \"125A\" on this (UC) row; the other market's row prints \"250V\" in the same position, so \"125A\" is almost certainly a misprint for 125V. Kept as printed.",
 "manualErratum":{"printed":"125A","probable":"125V","kind":"derived","basis":"same column position holds the voltage rating (250V) on the RTABG fuse row; a 4 A fuse cannot have a 125 A rating","confidence":"high"}}
NOTE_PLAT={"note":"Printed \"0.22Ω+0.22\": one metal-plate resistor body containing two 0.22 Ω elements.","noteKind":"derived","noteConfidence":"medium"}
NOTE_V2={"note":"Part number begins \"V2\" (digit 2), not \"VZ\", checked at 2x zoom against the VZ numbers printed on the neighbouring rows."}
rows=[]; stats_col={}
for p in range(67,72):
    tr=[l.split('|') for l in open(ROOT+f'work/tmp/T17-p{p}.txt').read().strip().split('\n')]
    for ci,c in enumerate('LR'):
        fl=frames[p][ci]; rb=rowbands(p,c); mine=[t for t in tr if t[0]==c]
        assert len(rb)==len(mine),(p,c,len(rb),len(mine))
        stats_col[f'{p}{c}']=len(mine)
        for i,((kind,y0,y1),t) in enumerate(zip(rb,mine),1):
            _,marks,ref,pn,typ,desc=t
            desc=mu(desc)
            isA='A' in marks
            assert isA==(kind=='shade')==(typ=='P.C.B.')
            if p<69 or (p==69 and c=='L'): board='MAIN'
            elif p==69: board='DSP' if (isA or len([r for r in rows if r['board']=='DSP'])>0) else 'MAIN'
            else: board='DSP'
            r={'board':board,'ref':ref or None,'partNo':pn,'type':typ,'desc':desc}
            r.update(parse(typ,desc))
            mref=re.match(r'^(Q\d+)([AC])$',ref)
            if mref: r['refBase']=mref.group(1); r['refSuffix']=mref.group(2)
            r.update({'new':'N' in marks,'safety':'S' in marks,'notInAssy':'H' in marks,'isAssembly':isA,
                      'manualPage':manual[p],'pageCol':c,'rowInCol':i})
            if kind=='shade':
                sx0,sx1=SHADE[(p,c)]['x']
                x0=sx0
                if 'N' in marks:
                    bx=inkbox(p,fl,y0+10,y1-12); 
                    a=(pages[p][y0+8:y1-8,fl-40:fl-4]<150); xs=np.where(a.sum(axis=0)>=3)[0]
                    x0=int(fl-40+xs[0]) if len(xs) else sx0
                r['src']=[p,x0,y0,sx1-x0+1,y1-y0]
            else:
                r['src']=[p]+inkbox(p,fl,y0,y1)
            if desc=='2SBM': r.update(json.loads(json.dumps(NOTE_2SBM)))
            if typ=='FUSE' and '125A' in desc: r.update(json.loads(json.dumps(NOTE_FUSE)))
            if typ=='R.MTL.PLAT': r.update(NOTE_PLAT)
            if pn in('V2261600','V2067500'): r.update(NOTE_V2)
            rows.append(r)
json.dump({'rows':rows,'stats_col':stats_col},open(ROOT+'work/tmp/T17-rows.json','w'),ensure_ascii=False,indent=1)
print(len(rows),stats_col)
print(collections.Counter(r['board'] for r in rows))
for r in rows:
    if r['isAssembly'] or r['ref'] is None or r['rowInCol'] in (1,53) and r['manualPage'] in (79,81): print(json.dumps(r,ensure_ascii=False))
ws=[r['src'][3] for r in rows]; hs=[r['src'][4] for r in rows]
print('w',min(ws),max(ws),'h',min(hs),max(hs))
for r in rows:
    if r['src'][4]>48 and not r['isAssembly'] or r['src'][4]<30: print('odd h',r['ref'],r['src'])
