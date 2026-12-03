import json, os, subprocess, sys
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1'
d=json.load(open(ROOT+'/data/manual/ics-a.json'))
T=ROOT+'/work/tmp/'
def run(page, boxes, name, region=None, mx=1500):
    f=T+'T05-chk-%s.json'%name
    json.dump(boxes, open(f,'w'))
    cmd=['python3', ROOT+'/work/tools/overlay.py', str(page), f]
    if region: cmd+=[str(v) for v in region]
    cmd+=['--max', str(mx), '--out', T+'T05-chk-%s.png'%name]
    r=subprocess.run(cmd, capture_output=True, text=True)
    print(name, r.stdout.strip(), r.stderr.strip()[:300])
for ic in d['ics']:
    pk=ic['package']
    b=[{"label":str(p['pin']),"at":p['drawingAt']} for p in ic['pins']]
    b.append({"label":"drawing","bbox":pk['drawingBbox']})
    b.append({"label":"heading","bbox":ic['headingSrc'][1:]})
    x,y,w,h=pk['drawingBbox']
    run(pk['pdfPage'], b, ic['id']+'-pads', [max(0,x-120), max(0,ic['headingSrc'][2]-40), w+240, (y+h+60)-max(0,ic['headingSrc'][2]-40)])
    # rows per page
    pages={}
    for p in ic['pins']:
        pages.setdefault(p['src'][0], []).append({"label":str(p['pin']),"bbox":p['src'][1:]})
    for pg, bx in pages.items():
        ys=[b['bbox'][1] for b in bx]; ye=[b['bbox'][1]+b['bbox'][3] for b in bx]
        x0=bx[0]['bbox'][0]; w=bx[0]['bbox'][2]
        y0=min(ys); y1=max(ye)
        # split in chunks of ~1300px height
        n=0
        yy=y0-80
        while yy<y1:
            run(pg, bx, '%s-rows-p%d-%d'%(ic['id'],pg,n), [x0-60, yy, w+120, 1350], 1500)
            yy+=1250; n+=1
