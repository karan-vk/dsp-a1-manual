from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess

root = Path('work/tmp/T22b-datasheets')
index = Path('work/tmp/T22b-urls.json')
urls = json.loads(index.read_text())
more = {'dtc143xa': 'https://fscdn.rohm.com/en/products/databook/datasheet/discrete/transistor/digital/dtc143x.pdf', 'dtc114e': 'https://fscdn.rohm.com/en/products/databook/datasheet/discrete/transistor/digital/dtc114e.pdf', 'dtc144e': 'https://fscdn.rohm.com/en/products/databook/datasheet/discrete/transistor/digital/dtc144e.pdf', 'dta143e': 'https://fscdn.rohm.com/en/products/databook/datasheet/discrete/transistor/digital/dta143e.pdf', 'dta144e': 'https://fscdn.rohm.com/en/products/databook/datasheet/discrete/transistor/digital/dta144e.pdf', 'kemet': 'https://assets.rs-online.com/v1699374520/Datasheets/0db6e60df418a8b808e4e95ade10df43.pdf', '3311': 'https://media.digikey.com/pdf/Data%20Sheets/Panasonic%20Semiconductors%20ICs%20PDFs/2SC3311A.pdf', '1ss355': 'https://fscdn.rohm.com/en/products/databook/datasheet/discrete/diode/switching/1ss355te-17-e.pdf', 'cd4051': 'https://www.ti.com/lit/ds/symlink/cd4051b.pdf', 'hcu04ti': 'https://www.ti.com/lit/ds/symlink/sn74hcu04.pdf', 'hc151ti': 'https://www.ti.com/lit/ds/symlink/sn74hc151.pdf', 'hc153ti': 'https://www.ti.com/lit/ds/symlink/sn74hc153.pdf', '1n4148': 'https://www.vishay.com/docs/81857/1n4148.pdf', 'mje': 'https://www.onsemi.com/pdf/datasheet/mje15032-d.pdf', 'ksc2383': 'https://www.onsemi.com/pdf/datasheet/ksc2383-d.pdf', 'bc337': 'https://www.onsemi.com/pdf/datasheet/bc337-d.pdf', 'dtc143xkafra': 'https://fscdn.rohm.com/en/products/databook/datasheet-nrnd/discrete/transistor/digital/dtc143xkafra-e.pdf', 'rohm1994': 'https://bitsavers.trailing-edge.com/components/rohm/1994_Rohm_Short_Form_Catalog.pdf', 'panasonicJr': 'https://industry.panasonic.com/global/en/downloads/?file_cd=300044'}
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
