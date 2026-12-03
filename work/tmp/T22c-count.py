import json,collections,re,sys
rows=[]
for f in 'abcd':
    d=json.load(open(f'data/manual/parts-{f}.json'))
    for r in d['rows']: r['_f']=f; rows.append(r)
def uf(v):
    m=re.match(r'([\d.]+)\s*(µF|pF|nF|F)',v or '')
    x=float(m.group(1)); u=m.group(2)
    return x*{'µF':1,'nF':1e-3,'pF':1e-6,'F':1e6}[u]
el=[r for r in rows if r.get('type')=='C.EL']
print('C.EL total rows',len(el))
mk=[r for r in el if r.get('markets') or r.get('marketVariantOf')]
print('C.EL with market restriction:',[(r['board'],r['ref'],r['desc'],r.get('markets')) for r in mk])
byb=collections.defaultdict(collections.Counter)
for r in el: byb[r['board']][(r['value'],r['rating'])]+=1
out={}
for b,c in byb.items():
    print('\n==',b,sum(c.values()))
    items=sorted(c.items(), key=lambda kv:(uf(kv[0][0]),kv[0][1]))
    out[b]=[{'value':k[0],'rating':k[1],'count':v,'refs':sorted([r['ref'] for r in el if r['board']==b and (r['value'],r['rating'])==k],key=lambda s:int(re.sub(r'\D','',s)))} for k,v in items]
    for k,v in items: print(f'  {k[0]:>10} {k[1]:>6} x{v}')
# overall
tot=collections.Counter((r['value'],r['rating']) for r in el)
print('\nDistinct value/rating',len(tot))
big=[r for r in el if uf(r['value'])>=1000]
print('>=1000uF:',[(r['board'],r['ref'],r['desc']) for r in big])
json.dump(out,open('work/tmp/T22c-el-by-board.json','w'),ensure_ascii=False,indent=1)
