from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess

root = Path('work/tmp/T22b-datasheets')
index = Path('work/tmp/T22b-urls.json')
urls = json.loads(index.read_text())
more = {'jr': 'https://media.digikey.com/pdf/Data%20Sheets/Panasonic%20Electric%20Works%20PDFs/JR%20Relays.pdf', 'um61256f': 'https://www.igspgm.com/repairs/UM61256F.pdf', 'oki': 'https://en.wikichip.org/w/images/3/3e/OKI_Datasheet_%28July%2C_1999%29.pdf', 'c4052': 'https://toshiba.semicon-storage.com/info/TC4052BF_datasheet_en_20160115.pdf?did=18603&prodName=TC4052BF', 'c74151': 'https://toshiba.semicon-storage.com/info/TC74HC151AF_datasheet_ja_20140301.pdf?did=10129&prodName=TC74HC151AF', 'udzs68': 'https://fscdn.rohm.com/en/products/databook/datasheet-nrnd/discrete/diode/zener/udzs6.8b.pdf', 'promix': 'https://civade.com/AudioPro/Yamaha/yamaha_pro_mix_01.pdf'}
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
