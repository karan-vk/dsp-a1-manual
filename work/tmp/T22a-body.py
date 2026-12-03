import sys,re
# print lines between first marker match and boilerplate end; drop short nav lines
t=open(sys.argv[1],encoding='utf-8',errors='replace').read().split('\n')
start=int(sys.argv[2]) if len(sys.argv)>2 else 0
end=int(sys.argv[3]) if len(sys.argv)>3 else len(t)
for i,l in enumerate(t[start:end],start):
    s=l.strip()
    if len(s)<3: continue
    print(i,s[:700])
