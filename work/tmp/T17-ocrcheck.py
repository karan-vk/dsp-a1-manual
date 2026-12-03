import json,re,sys
frames={67:(209,1313),68:(240,1344),69:(224,1329),70:(262,1366),71:(200,1306)}
bands=json.load(open('work/tmp/T17-rowbands.json'))
def expand(p,c):
    rows=[]
    for y0,y1 in bands[f'{p}{c}']:
        if y1-y0>45:
            n=round((y1-y0+17)/50)
            pitch=(y1-y0-33)/(n-1) if n>1 else 0
            for i in range(n):
                rows.append([round(y0+i*pitch),round(y0+i*pitch)+33])
        else: rows.append([y0,y1])
    return rows
def norm(s):
    return re.sub(r'[\s\.,]','',s).upper().replace('O','0').replace('Ω','').replace('Q','0')
if __name__=='__main__':
    tot=0;bad=0
    for p in range(67,72):
        d=json.load(open(f'work/ocr/p-{p}.json'))
        words=[]
        for l in d['lines']:
            if l.get('rot',0)!=0: continue
            words.append((l['x'],l['y'],l['w'],l['h'],l['t'],l.get('cfg')))
        tr=[l.split('|') for l in open(f'work/tmp/T17-p{p}.txt').read().strip().split('\n')]
        for ci,c in enumerate('LR'):
            rows=expand(p,c)
            mine=[t for t in tr if t[0]==c]
            assert len(rows)==len(mine),(p,c,len(rows),len(mine))
            fl=frames[p][ci]
            for (y0,y1),t in zip(rows,mine):
                cy=(y0+y1)/2
                toks=[w for w in words if abs((w[1]+w[3]/2)-cy)<14 and fl-100<=w[0]<fl+940]
                txt=' '.join(w[4] for w in sorted(toks))
                n=norm(txt)
                _,marks,ref,pn,typ,desc=t
                miss=[]
                if norm(pn) not in n: miss.append('PN')
                if ref and norm(ref) not in n: miss.append('REF')
                for part in desc.replace('(',' (').split():
                    if norm(part) and norm(part) not in n: miss.append('D:'+part)
                if norm(typ) not in n: miss.append('TYPE')
                tot+=1
                if miss:
                    bad+=1
                    print(p,c,ref,pn,typ,desc,'| MISS',miss,'| OCR:',txt[:150])
    print('rows',tot,'flagged',bad)
