from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess

root = Path('work/tmp/T22b-datasheets')
index = Path('work/tmp/T22b-urls.json')
urls = json.loads(index.read_text())
more = {'an79m': 'https://projectpoint.in/datasheets/pdf/AN79M05.pdf', 'an78m': 'https://datasheet4u.com/pdf-down/A/N/7/AN78M20_PanasonicSemiconductor.pdf', 'tps7a47': 'https://www.ti.com/lit/ds/symlink/tps7a47-q1.pdf', 'hcu04on': 'https://www.onsemi.com/download/data-sheet/pdf/mc74hcu04a-d.pdf', 'hcu04tos': 'https://akizukidenshi.com/goodsaffix/TC74HCU04AF_datasheet_ja_20140301.pdf', 'c74153tos': 'https://toshiba.semicon-storage.com/info/TC74HC253AP_datasheet_en_20140301.pdf?did=10324&prodName=TC74HC253AP', 'upd4570ren': 'https://www.renesas.com/en/document/dst/upc4570-datasheet?r=496056', 'rohm1ss355vm': 'https://fscdn.rohm.com/en/products/databook/datasheet/discrete/diode/switching/1ss355vm-e.pdf'}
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
