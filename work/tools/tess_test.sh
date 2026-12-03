#!/bin/bash
# tesseract recall test on crop with rotations
out=ocr/tess; mkdir -p $out
for scale in 200 300; do
for rot in 0 90 270; do
  magick ocr/crop61.png -rotate $rot -resize ${scale}% -threshold 55% $out/c-$scale-$rot.png
  for psm in 11 12; do
    tesseract $out/c-$scale-$rot.png $out/c-$scale-$rot-$psm --psm $psm -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-/ tsv >/dev/null 2>&1
  done
done
done
python3 -I - <<'PY'
import re,glob,csv
truth="R431 R432 R433 R436 R438 R439 R440 R441 R442 R443 R444 R445 R446 R447 R468 R426 R434 R435 R449 R497 R523 R471 R472 R473 R475 R507 R508 R509 R519 Q345 Q346 Q347 Q349 Q350 Q355 Q375 Q381A Q381C Q382A Q382C Q364C Q369C Q390 Q352 Q360 D308 D309 D328 D329 D330 D338 D314 D315 C378 C379 C380 C381 C382 C383 C387 C393 C399 C400 C500 VR305".split()
pat=re.compile(r'^(IC|Q|D|R|C|L|VR|CB|W|J|PJ|SW|RY|F|T|TE)\d{3}[A-Z]?$')
allf=set()
for scale in (200,300):
  for psm in (11,12):
    f=set()
    for rot in (0,90,270):
        for row in csv.reader(open(f'ocr/tess/c-{scale}-{rot}-{psm}.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE):
            t=row[-1].strip('.,;:()[]-/')
            if pat.match(t): f.add(t)
    hit=[t for t in truth if t in f]; allf|=f
    print(scale,psm,'recall %d/%d'%(len(hit),len(truth)),'extra',sorted(f-set(truth)))
print('union',len([t for t in truth if t in allf]),'missed',[t for t in truth if t not in allf])
PY
