import json,sys
def rows(p, ymin=0, ymax=99999, xmin=0, xmax=99999):
    d=json.load(open('/Users/karan-vijayakumar/Downloads/dsp-a1/work/ocr/p-%02d.json'%p))
    L=[l for l in d['lines'] if l['rot']==0 and ymin<=l['y']<=ymax and xmin<=l['x']<=xmax]
    L.sort(key=lambda l:(l['y'],l['x']))
    rows=[]
    for l in L:
        cy=l['y']+l['h']/2
        if rows and abs(rows[-1][0]-cy)<14: rows[-1][1].append(l)
        else: rows.append([cy,[l]])
    for cy,ls in rows:
        ls.sort(key=lambda l:l['x'])
        out=[]
        for l in ls:
            if out and l['x']<out[-1][0]+out[-1][2]-5:
                if len(l['t'])>len(out[-1][1]): out[-1]=(l['x'],l['t'],l['w'])
                continue
            out.append((l['x'],l['t'],l['w']))
        print(int(cy),' | '.join('%d:%s'%(x,t) for x,t,w in out))
if __name__=='__main__':
    a=[int(x) for x in sys.argv[1:]]
    print('=== page',a[0]); rows(*a)
