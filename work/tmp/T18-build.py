#!/usr/bin/env python3
"""T18: build data/manual/parts-c.json from the hand transcription (work/tmp/T18-tx-NN.txt) + row geometry."""
import json, re, sys, collections
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS=None
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1'
SL=json.load(open(f'{ROOT}/work/tmp/T18-slots.json'))
BD=json.load(open(f'{ROOT}/work/tmp/T18-bands.json'))
MANUAL={72:84,73:85,74:86,75:87,76:88,77:89}
HEADER={72:'P.C.B. DSP',73:'P.C.B. DSP',74:'P.C.B. DSP',75:'P.C.B. DSP & VIDEO',76:'P.C.B. VIDEO',77:'P.C.B. VIDEO'}

def micro(s):
    s=re.sub(r'(?<=\d)u(?=[FH]\b)','µ',s)
    s=re.sub(r'\bu(?=P[CD]\d)','µ',s)
    return s

# ---- row-specific notes (keyed by page, col, ref, partNo) ----
NOTES={
 ('IC3','XT954A00'):  "Printed 'M5M51008BFP-55 SRA': the description field is cut off at 18 characters in the manual (compare 'UM61256FS-15Q SRAM'); the device is a static RAM.",
 ('IC4','XT954A00'):  "Printed 'M5M51008BFP-55 SRA': the description field is cut off at 18 characters in the manual; the device is a static RAM.",
 ('IC37','XT954A00'): "Printed 'M5M51008BFP-55 SRA': the description field is cut off at 18 characters in the manual; the device is a static RAM.",
 ('IC301','XT957A00'):"Printed 'DSPI56009FJ81' (the manual writes 'DSPI56009' for this DTS-decoder DSP throughout, e.g. the DIAG pages).",
 ('D12','VT707700'):  "Type column is printed 'C.TRIM' although the device KV1851-TL carries a D reference (a variable-capacitance diode used as a trimmer).",
 ('SW701','VZ075500'):"'(C)' is the market code (Canada): the schematic's 'CIRCUIT CHANGES BY MARKET' table (pdfPage 58) lists SW701 as fitted on the C model only (not used on J, U/R/T, A/B/G).",
 ('C312','VR516400'): "Value printed '15p' (no 'F').",
 ('C319','VR516400'): "Value printed '15p' (no 'F').",
 ('RY101','VK539200'):"Letter O and digit 0 are indistinguishable in the manual's typeface; 'DH12D1-O/M' is read with a letter O from context.",
 ('XL301','VZ820400'):"Printed '1MHz DOC-49S1'. On the schematic (pdfPage 55) XL301 is drawn as a three-pin part: pin 1 to VCC, pin 2 (G) to ground, pin 3 output to the DSP's SCLK line through R304 - i.e. a self-contained clock oscillator module rather than a bare two-pin resonator. No frequency is printed beside it on the schematic.",
 ('R339','VJ787600'):"Printed '0.22Ω+0.22 5W': a two-element, three-terminal resistor (0.22 Ω + 0.22 Ω in one body); the second Ω is not printed - the description field appears to be limited to 18 characters. The idling-current adjustment (pdfPage 10) measures 'between terminals of R339 / R350, at the center and one end' and adjusts VR301 / VR302 (VIDEO P.C.B.).",
 ('R350','VJ787600'):"Printed '0.22Ω+0.22 5W': a two-element, three-terminal resistor (0.22 Ω + 0.22 Ω in one body); the second Ω is not printed - the description field appears to be limited to 18 characters. The idling-current adjustment (pdfPage 10) measures 'between terminals of R339 / R350, at the center and one end' and adjusts VR301 / VR302 (VIDEO P.C.B.).",
 ('VR301','VJ692800'):"Idling-current trimmer of a power-amplifier channel on the VIDEO board: the adjustment procedure on pdfPage 10 lists 'VR301 (VIDEO P.C.B.)' with the test point across R339.",
 ('VR302','VJ692800'):"Idling-current trimmer of a power-amplifier channel on the VIDEO board: the adjustment procedure on pdfPage 10 lists 'VR302 (VIDEO P.C.B.)' with the test point across R350.",
 ('TH601','VM842400'):"'(90°C)' is the printed switching temperature of the posistor, not a market code. The schematic (pdfPage 60, block VIDEO(9)) labels TH601 'PTH9M04BE471'.",
 ('Q305','iC224000'):"Printed part number iC224000 (safety-marked) - not the iC224030 used for the other 2SC2240 GR,BL positions (Q13, Q14, Q317, Q318). Both read clearly.",
 ('Q307','iC224000'):"Printed part number iC224000 (safety-marked) - not the iC224030 used for the other 2SC2240 GR,BL positions (Q13, Q14, Q317, Q318). Both read clearly.",
 ('T101','XK354A00'):"Type column printed 'TRANS' (not 'TRANS.PWR') and no * mark, unlike the three other T101 variants. T101 is the transformer of the 'SUB POWER SUPPLY' block on the schematic (pdfPage 60), i.e. the small standby transformer, not the main power transformer.",
 ('T101','XC115B00'):"T101 is the transformer of the 'SUB POWER SUPPLY' block on the schematic (pdfPage 60): the small standby transformer on the VIDEO board, not the main power transformer.",
 ('T101','XC116B00'):"T101 is the transformer of the 'SUB POWER SUPPLY' block on the schematic (pdfPage 60): the small standby transformer on the VIDEO board, not the main power transformer.",
 ('T101','XC117B00'):"T101 is the transformer of the 'SUB POWER SUPPLY' block on the schematic (pdfPage 60): the small standby transformer on the VIDEO board, not the main power transformer.",
 ('C38','VG273600:nomarket'):"Third consecutive row printed with ref C38; this one has no market code and repeats the (UCRT) row's part number and value. The schematic's 'CIRCUIT CHANGES BY MARKET' table (pdfPage 60) knows only two C38 variants (15P for J/U/C/R/T, 3.3P for A/B/G), so this row looks like a redundant or misprinted line - kept as printed.",
 ('F101','KB000780'):"Schematic market table (pdfPage 60): F101 fitted on R,T as 'KB00078 T5AL250V' and on G as 'VT94290 T2.5AH250V'; not used on J, U, C, A, B.",
 ('F101','VT942900'):"Schematic market table (pdfPage 60): F101 fitted on R,T as 'KB00078 T5AL250V' and on G as 'VT94290 T2.5AH250V'; not used on J, U, C, A, B. The parts list prints this one 'TH2.5A', the schematic 'T2.5AH'.",
 ('F102','KB000780'):"Schematic market table (pdfPage 60): F102 is 'VU23830 12A250V' on U, C, R, T and 'KB00078 T5AL250V' on A, B, G (the Japanese model's 'VU23840 12A125V' is not in this parts list).",
 ('F102','VU238300'):"Schematic market table (pdfPage 60): F102 is 'VU23830 12A250V' on U, C, R, T and 'KB00078 T5AL250V' on A, B, G (the Japanese model's 'VU23840 12A125V' is not in this parts list).",
}

def parse_desc(typ, rest):
    out={}
    remarks=None; markets=None
    m=re.search(r'\s*\(([UCRTABGJ]+)\)$', rest)
    core=rest
    if m:
        remarks='('+m.group(1)+')'; markets=list(m.group(1)); core=rest[:m.start()].strip()
    core=micro(core)
    toks=core.split()
    def isval(t): return re.fullmatch(r'[\d.]+(pF|µF|p)',t)
    if typ=='P.C.B.':
        pass
    elif typ.startswith('C.') and typ!='C.TRIM':
        if toks and isval(toks[0]):
            out['value']=toks[0]
            if len(toks)>1 and re.fullmatch(r'[\d.]+V',toks[1]): out['rating']=toks[1]
            assert len(toks)<=2,(typ,rest)
        else:
            assert len(toks)==1,(typ,rest); out['model']=toks[0]
    elif typ.startswith('R.'):
        assert len(toks)==2 and 'Ω' in toks[0] and toks[1].endswith('W'),(typ,rest)
        out['value']=toks[0]; out['rating']=toks[1]
    elif typ=='COIL':
        assert len(toks)==1 and toks[0].endswith('µH'),(typ,rest); out['value']=toks[0]
    elif typ=='FUSE':
        assert len(toks)==2 and toks[0].endswith('A') and toks[1].endswith('V'),(typ,rest)
        out['value']=toks[0]; out['rating']=toks[1]
    elif typ in ('RSNR.CRYS','RSNR.CE','RESONATOR'):
        assert toks[0].endswith('MHz'),(typ,rest); out['value']=toks[0]
        if len(toks)>1: out['model']=' '.join(toks[1:])
    elif typ=='VR.TRIM':
        assert len(toks)==1 and 'Ω' in toks[0]; out['value']=toks[0]
    elif typ=='DIODE.ZENR':
        assert len(toks)==2 and toks[1].endswith('V'),(typ,rest); out['model']=toks[0]; out['rating']=toks[1]
    elif typ=='DIODE.BRG':
        assert len(toks)==3,(typ,rest); out['model']=toks[0]; out['rating']=' '.join(toks[1:])
    elif typ in ('DIODE','DIODE.SHOT','C.TRIM'):
        out['model']=toks[0]
    elif typ=='IC':
        if re.search(r'\d',toks[0]):
            out['model']=toks[0]; rest_t=toks[1:]
        else:
            rest_t=toks
        if rest_t:
            rem=' '.join(rest_t)
            if re.fullmatch(r'\d+V\d+A',rem): out['rating']=rem
            else: out['function']=rem
    elif typ=='RELAY':
        out['model']=toks[-1]
        if len(toks)>1: out['function']=' '.join(toks[:-1])
    elif typ=='POSISTOR':
        assert toks[-1]=='(90°C)',toks
        out['model']=' '.join(toks[:-1]); out['rating']='90°C'
    elif typ in ('TR','TR.CHP','TR.DGT','FET'):
        out['model']=toks[0]
        if len(toks)>1: out['rank']=' '.join(toks[1:])
    else:
        if len(toks)>=1 and re.fullmatch(r'(\d+)P',toks[0]):
            out['pins']=int(toks[0][:-1])
            if len(toks)>1: out['model']=' '.join(toks[1:])
        elif len(toks)==1 and re.fullmatch(r'[\d.]+x[\d.]+',toks[0]):
            out['size']=toks[0]
        elif len(toks)==1:
            out['model']=toks[0]
    return core, remarks, markets, out

def read_tx():
    secs=collections.OrderedDict(); cur=None
    for p in range(72,78):
        for ln in open(f'{ROOT}/work/tmp/T18-tx-{p}.txt',encoding='utf-8'):
            ln=ln.rstrip('\n')
            if not ln or ln.startswith('#'): continue
            if ln.startswith('@'): cur=(int(ln[1:3]),ln[3]); secs[cur]=[]; continue
            if ln=='-': secs[cur].append(None); continue
            f=ln.split('|'); assert len(f)==5,ln
            secs[cur].append(f)
    return secs

def main():
    secs=read_tx()
    rows=[]; board='DSP'; stats_pc=collections.OrderedDict(); problems=[]
    pages={}
    for (p,col),items in secs.items():
        if p not in pages:
            im=np.array(Image.open(f'{ROOT}/work/pages/full/p-{p}.png').convert('L')); pages[p]=im<140
        dark=pages[p]
        slots=SL[str(p)][col]
        if len(items)>len(slots): problems.append(f'{p}{col}: {len(items)} tx rows > {len(slots)} slots')
        # extra slots beyond transcription must be blank/border
        idx=0 if col=='L' else 5
        rt=BD[str(p)]['rulesTop'][idx:idx+5]; rb=BD[str(p)]['rulesBot'][idx:idx+5]
        n=0
        for k,slot in enumerate(slots):
            it=items[k] if k<len(items) else None
            y0=slot['y']; f=(y0+25-800)/2100.0
            r1=rt[0]+(rb[0]-rt[0])*f; r5=rt[4]+(rb[4]-rt[4])*f
            xa=int(r1)-75; xb=int(r5)-6
            seg=dark[y0:y0+50, xa:xb].copy()
            # drop vertical rules (cols dark for most of an extended band) and horizontal rules
            exa=dark[max(0,y0-70):y0+45, xa:xb]; exb=dark[y0+5:y0+120, xa:xb]
            vr=(exa.sum(axis=0)>0.85*exa.shape[0])|(exb.sum(axis=0)>0.85*exb.shape[0])
            for x in np.where(vr)[0]: seg[:,max(0,x-3):x+4]=False
            hr=seg.sum(axis=1)>0.5*seg.shape[1]
            for y in np.where(hr)[0]: seg[max(0,y-6):y+7,:]=False
            # also drop the frame's left rule region for ink-in-margin test
            core=seg.copy(); core[:6,:]=False; core[45:,:]=False
            cp=core.sum(axis=0); on=np.where(cp>0)[0]
            runs=[]
            for x in on:
                if runs and x-runs[-1][1]<=12: runs[-1][1]=int(x)
                else: runs.append([int(x),int(x)])
            keep=[r_ for r_ in runs if int(cp[r_[0]:r_[1]+1].sum())>=45]
            if not keep: keep=runs or [[0,core.shape[1]-1]]
            xs=np.array([keep[0][0],keep[-1][1]])
            sub=core[:, keep[0][0]:keep[-1][1]+1]
            ys=np.where(sub.sum(axis=1)>=3)[0]
            ink=int(seg.sum())
            if it is None:
                if ink>150: problems.append(f'{p}{col} slot {k}: transcription blank but ink={ink}')
                continue
            if ink<150: problems.append(f'{p}{col} slot {k}: transcription has row but ink={ink}')
            bx=xa+int(xs.min()); bw=int(xs.max()-xs.min())+1; by=y0+int(ys.min()); bh=int(ys.max()-ys.min())+1
            mark,ref,pn,typ,rest=it
            new='*' in mark; safety='△' in mark; nia='#' in mark
            assert set(mark)<=set('*△#'),mark
            # mark presence check from ink left of rule1
            mseg=dark[y0+5:y0+45, int(r1)-75:int(r1)-6]
            mink=int(mseg.sum())
            if (mink>60)!=(mark!=''): problems.append(f'{p}{col} slot {k} {ref}: mark "{mark}" vs margin ink {mink}')
            tri=int(dark[y0+5:y0+45, int(r1)-75:int(r1)-34].sum()); ast=int(dark[y0+5:y0+45, int(r1)-30:int(r1)-7].sum())
            if (tri>80)!=safety or (ast>40)!=new: problems.append(f'{p}{col} slot {k} {ref}: mark "{mark}" vs zone ink tri={tri} ast={ast}')
            isasm=(typ=='P.C.B.')
            if isasm: board=rest.split('(')[0].strip()
            core,remarks,markets,extra=parse_desc(typ,rest)
            row=collections.OrderedDict()
            row['board']=board; row['ref']=ref or None; row['partNo']=pn; row['type']=typ; row['desc']=core
            for kx in ('value','rating'):
                if kx in extra: row[kx]=extra[kx]
            if remarks: row['remarks']=remarks; row['markets']=markets
            row['new']=new; row['safety']=safety; row['notInAssy']=nia; row['isAssembly']=isasm
            for kx in ('model','rank','function','pins','size'):
                if kx in extra: row[kx]=extra[kx]
            if extra.get('model')=='ECQ-V1H104JL3':
                row['decoded']={'value':'0.1µF','rating':'50V','tolerance':'±5%','kind':'general','confidence':'high',
                                'basis':'Panasonic ECQ-V film-capacitor type code: 1H = 50 V DC, 104 = 0.1 µF, J = ±5 %'}
            nt=NOTES.get((ref,pn))
            if ref=='C38' and pn=='VG273600' and not remarks: nt=NOTES[('C38','VG273600:nomarket')]
            if nt and not (ref in('IC3','IC4') and board!='DSP'): row['note']=nt
            row['col']=col; row['row']=k
            row['src']=[p,bx,by,bw,bh]
            rows.append(row); n+=1
        stats_pc[f'{p}{col}']=n
    return rows,stats_pc,problems

if __name__=='__main__':
    rows,stats_pc,problems=main()
    print('rows',len(rows)); print(stats_pc)
    for pr in problems: print('PROBLEM',pr)
    json.dump({'rows':rows,'stats_pc':stats_pc},open(f'{ROOT}/work/tmp/T18-rows.json','w'),ensure_ascii=False,indent=1)
