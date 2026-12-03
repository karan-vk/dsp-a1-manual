import json,re
_d=json.load(open('/Users/karan-vijayakumar/Downloads/dsp-a1/work/ocr/p-56.json'))
_tr=str.maketrans({'І':'I','С':'C','О':'O','Р':'P','А':'A','В':'B','Е':'E','Т':'T','Н':'H','К':'K','М':'M','Х':'X','З':'3'})
IX={}
for l in _d['lines']:
    for w in l['words']:
        t=w['t'].translate(_tr).strip('.,:;•·*■▲▼ ')
        m=re.match(r'^[■▲▼◎◉]*((?:R|C|D|L|Q|IC|CB|XL|PJ|J)\d+)$',t)
        if m:
            IX.setdefault(m.group(1),[]).append((w['x']+w['w']//2,w['y']+w['h']//2))
def find(ref,bbox=None):
    pts=IX.get(ref,[])
    if bbox:
        x,y,w,h=bbox
        pts=[p for p in pts if x<=p[0]<=x+w and y<=p[1]<=y+h]
    # cluster
    out=[]
    for p in pts:
        for q in out:
            if abs(p[0]-q[0])<45 and abs(p[1]-q[1])<45: break
        else: out.append(p)
    return out
if __name__=='__main__':
    import sys
    want=sys.argv[1:]
    for r in want:
        print(r,find(r))
