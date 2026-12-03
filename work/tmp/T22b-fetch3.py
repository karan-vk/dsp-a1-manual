from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess

root = Path('work/tmp/T22b-datasheets')
index = Path('work/tmp/T22b-urls.json')
urls = json.loads(index.read_text())
more = {'rohm_dtc_old': 'https://datasheet.datasheetarchive.com/originals/library/Datasheet-040/DSA00103639.pdf', 'eaton_kw': 'https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-kw-supercapacitors-coin-cells-data-sheet.pdf', 'lc_eol': 'https://www.mouser.com/PCN/ON_Semiconductor_20301.pdf', '2sa1695': 'https://www.semicon.sanken-ele.co.jp/sk_content/2sa1695_ds_en.pdf', '2sc4468': 'https://www.semicon.sanken-ele.co.jp/sk_content/2sc4468_ds_en.pdf', '2sd2396rohm': 'https://fscdn.rohm.com/en/products/databook/datasheet/discrete/transistor/bipolar/2sd2396.pdf', 'lc7535p': 'https://datasheetq.com/pdf-view/LC7535P-SANYO.pdf'}
def run(item):
 name,url=item
 pdf=root/(name+'.pdf')
 results=subprocess.run(['curl','-fsSL','--max-time','22','--proto','=https','-o',str(pdf),url],capture_output=True)
 if results.returncode or not pdf.read_bytes().startswith(b'%PDF-'):
  if pdf.exists(): pdf.unlink()
  return name,False
 subprocess.run(['/opt/homebrew/Cellar/poppler/26.09.0/bin/pdftotext','-layout',str(pdf),str(root/(name+'.txt'))],check=False, capture_output=True)
 return name,True
with ThreadPoolExecutor(max_workers=12) as pool:
 for name,ok in pool.map(run,more.items()):
  print(name,ok,flush=True)
  if ok:urls[name]=more[name]
index.write_text(json.dumps(urls,indent=2))
