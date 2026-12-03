from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess

root = Path('work/tmp/T22b-datasheets')
index = Path('work/tmp/T22b-urls.json')
urls = json.loads(index.read_text())
more = {'rohm2396': 'https://media.digikey.com/pdf/Data%20Sheets/Rohm%20PDFs/2sd2396.pdf', 'pdtc143x': 'https://assets.nexperia.com/documents/data-sheet/PDTC143X_SER.pdf', 'pdtc114e': 'https://assets.nexperia.com/documents/data-sheet/PDTC114E_SER.pdf', 'pdtc144e': 'https://assets.nexperia.com/documents/data-sheet/PDTC144E_SER.pdf', 'pdta143e': 'https://assets.nexperia.com/documents/data-sheet/PDTA143E_SER.pdf', 'pdta144e': 'https://assets.nexperia.com/documents/data-sheet/PDTA144E_SER.pdf', 'ak04s': 'https://www.semicon.sanken-ele.co.jp/sk_content/ak%2004_ds_en.pdf', 'h8325guide': 'https://www.supplyshield.com/mm5/graphics/datasheets/4/HD6433388.pdf', '1ss355r': 'https://fscdn.rohm.com/en/products/databook/datasheet/discrete/diode/switching/1ss355-e.pdf'}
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
