import json,re,sys,os,unicodedata
root=sys.argv[1]
d=json.load(open(os.path.join(root,'data/research/unit.json')))
def norm(s):
    s=unicodedata.normalize('NFKC',s)
    s=s.replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"').replace('&#039;',"'").replace('&quot;','"').replace('&amp;','&')
    s=re.sub(r'-\s+','-',s)
    return re.sub(r'\s+',' ',s).strip().lower()
cache={}
bad=0
items=[('fact',x) for x in d['facts']]+[('fault',x) for x in d['faultReports']]
for kind,it in items:
    for s in it['sources']:
        q=s['quote']; wc=len(q.split())
        if wc>25: print('LONG',it['id'],wc,q[:60])
        lc=s.get('_localCopy')
        if not lc: print('NOLOCAL',it['id'],s['site']); continue
        p=os.path.join(root,lc)
        if p not in cache:
            t=open(p,encoding='utf-8',errors='replace').read()
            if p.endswith('om.txt') or 'sr/' in p:
                # multi-column OCR: join and also test word-sequence
                pass
            cache[p]=norm(t)
        T=cache[p]
        if norm(q) in T: continue
        # fallback: all words present in order within window
        words=norm(q).split()
        idx=T.find(words[0]); ok=False
        while idx!=-1 and not ok:
            pos=idx; good=True
            for w in words[1:]:
                n=T.find(w,pos)
                if n==-1 or n-pos>400: good=False;break
                pos=n
            ok=good
            idx=T.find(words[0],idx+1)
        print(('ORDERED ' if ok else 'MISSING ')+it['id'],'|',q[:90],'|',lc)
        bad+= (not ok)
print('bad',bad)
