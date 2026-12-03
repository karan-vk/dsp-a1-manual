#!/bin/bash
# Runs Apple Vision OCR over every page. Text pages: one pass. Diagram pages: 3 passes x 3 rotations.
cd "$(dirname "$0")/.."
jobs_file=$(mktemp)
is_diagram() { case $1 in 08|09|10|40|41|42|43|44|45|46|47|48|49|50|51|52|53|54|55|56|57|58|59|60|61|79|80|85|89) return 0;; *) return 1;; esac; }
for f in pages/full/p-*.png; do
  n=$(basename $f .png); n=${n#p-}
  if is_diagram $n; then
    echo "./tools/ocr $f ocr/raw/p-$n.A.json 1600 300 0,90,270 1.0" >> $jobs_file
    echo "./tools/ocr $f ocr/raw/p-$n.B.json 800 200 0,90,270 2.0" >> $jobs_file
    echo "./tools/ocr $f ocr/raw/p-$n.C.json 500 150 0,90,270 3.0" >> $jobs_file
  elif [ "$n" = "06" ] || [ "$n" = "78" ]; then
    echo "./tools/ocr $f ocr/raw/p-$n.A.json 1800 300 0,90,270 1.0" >> $jobs_file
    echo "./tools/ocr $f ocr/raw/p-$n.B.json 900 200 0,90,270 2.0" >> $jobs_file
  else
    echo "./tools/ocr $f ocr/raw/p-$n.A.json 1800 300 0 1.0" >> $jobs_file
    echo "./tools/ocr $f ocr/raw/p-$n.B.json 1000 200 0 2.0" >> $jobs_file
  fi
done
wc -l $jobs_file
cat $jobs_file | xargs -P 5 -I{} bash -c "{}" > ocr/raw/log.txt 2>&1
echo DONE >> ocr/raw/log.txt
