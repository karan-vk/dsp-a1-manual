import json
d=json.load(open('data/manual/display.json'))
o=json.load(open('work/ocr/p-24.json'))
words=[w for l in o['lines'] for w in l.get('words',[])] + [{'x':l['x'],'y':l['y'],'w':l['w'],'h':l['h'],'t':l['t']} for l in o['lines']]
def norm(s):
    t=s.upper()
    for a,b in (('А','A'),('В','B'),('Р','P'),('З','3'),('О','O'),('С','C'),('Е','E')): t=t.replace(a,b)
    return t.replace(' ','')
def toks(b):
    out=[]
    for w in words:
        cx,cy=w['x']+w['w']/2,w['y']+w['h']/2
        if b[0]<=cx<=b[0]+b[2] and b[1]<=cy<=b[1]+b[3]: out.append(norm(w['t']))
    return out
bad=0
for e in d['pinConnection']:
    t=toks(e['src']['bbox']); exp=[str(e['pin']), norm(e['connection'])]
    if not all(any(x in s for s in t) for x in exp): bad+=1; print('PIN',e['pin'],e['connection'],'ocr:',t)
for tb in d['anodeConnection']:
    for r in tb['rows']:
        t=toks(r['src']['bbox']); exp=[norm(r['anode'])]+[norm(v) for k,v in r['cells'].items() if k!='16GA']
        if not all(any(x in s for s in t) for x in exp): bad+=1; print('AN',r['anode'],r['cells'],'ocr:',t)
print('mismatches',bad)
