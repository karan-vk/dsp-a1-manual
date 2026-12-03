import json, subprocess
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1'
d=json.load(open(ROOT+'/data/manual/ics-a.json'))
T=ROOT+'/work/tmp/'
by={}
def add(src,label):
    if isinstance(src,list) and len(src)==5:
        by.setdefault(src[0],[]).append({"label":label,"bbox":src[1:]})
def walk(o,path=''):
    if isinstance(o,dict):
        for k,v in o.items():
            if k.startswith('src') or k=='headingSrc':
                add(v, (path+'.'+k)[-28:])
            elif k=='tableBboxes':
                for i,b in enumerate(v): add(b,'table%d'%i)
            elif k=='schematicRef':
                add([v['pdfPage']]+v['bbox'],'schRef')
            elif k=='pins' and isinstance(v,list) and v and isinstance(v[0],dict) and 'pin' in v[0]:
                for p in v:
                    for kk in ('protection','adCheck','diagStatus'):
                        if kk in p: walk(p[kk], 'p%d.%s'%(p['pin'],kk))
            else:
                walk(v, path+'.'+k if path else k)
    elif isinstance(o,list):
        for i,v in enumerate(o): walk(v, path+'[%d]'%i)
walk(d)
for pg in sorted(by):
    print(pg, len(by[pg]))
    for b in by[pg]: print('   ', b)
    json.dump(by[pg], open(T+'T05-chk2-p%d.json'%pg,'w'))
