import json,re,sys
d=json.load(open(sys.argv[1]))
pat=re.compile(r'^(IC|Q|D|R|C|L|VR|CB|CN|W|J|JK|PJ|SW|RY|F|T|X|XL|TP|ZD|TH|TE)\d{3}[A-Z]?$')
f=set()
for l in d['lines']:
    for w in l['words']:
        t=w['t'].strip('.,;:()[]')
        if pat.match(t): f.add(t)
truth="R431 R432 R433 R436 R438 R439 R440 R441 R442 R443 R444 R445 R446 R447 R468 R426 R434 R435 R449 R497 R523 R471 R472 R473 R475 R507 R508 R509 R519 Q345 Q346 Q347 Q349 Q350 Q355 Q375 Q381A Q381C Q382A Q382C Q364C Q369C Q390 Q352 Q360 D308 D309 D328 D329 D330 D338 D314 D315 C378 C379 C380 C381 C382 C383 C387 C393 C399 C400 C500 VR305".split()
hit=[t for t in truth if t in f]
print(sys.argv[2],'| lines',len(d['lines']),'| recall %d/%d'%(len(hit),len(truth)),'| extra',sorted(f-set(truth)), '| missed', [t for t in truth if t not in f])
