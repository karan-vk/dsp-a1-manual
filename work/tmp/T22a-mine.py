import json,sys,os
F=sys.argv[1]; out=sys.argv[2]
calls={}
n=0
idx=open(os.path.join(out,'index.txt'),'w')
for line in open(F):
    try: ev=json.loads(line)
    except: continue
    msg=ev.get('message') or {}
    c=msg.get('content')
    if not isinstance(c,list): continue
    for b in c:
        if b.get('type')=='tool_use':
            calls[b['id']]=(b['name'],b.get('input'))
        elif b.get('type')=='tool_result':
            n+=1
            name,inp=calls.get(b.get('tool_use_id'),('?',{}))
            cont=b.get('content')
            if isinstance(cont,list):
                cont='\n'.join(x.get('text','') for x in cont if isinstance(x,dict))
            cont=str(cont)
            fn='r%03d.txt'%n
            open(os.path.join(out,fn),'w').write(json.dumps(inp)+'\n-----\n'+cont)
            idx.write('%s %s %d %s\n'%(fn,name,len(cont),json.dumps(inp)[:220]))
