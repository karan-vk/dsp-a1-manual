from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess

root = Path('work/tmp/T22b-datasheets')
index = Path('work/tmp/T22b-urls.json')
urls = json.loads(index.read_text())
more = {
'an78n': 'https://www.ame.cz/AN78N20-a18752590.pdf',
'njm79m': 'https://media.digikey.com/pdf/Data%20Sheets/NJR%20PDFs/NJM79M00%20Series.pdf',
'njm79official':'https://www.nisshinbo-microdevices.co.jp/en/pdf/datasheet/NJM79M00_E.pdf',
'st78': 'https://www.st.com/resource/en/datasheet/l78.pdf',
'st79': 'https://www.st.com/resource/en/datasheet/l79.pdf',
'lc78213': 'https://www.onsemi.com/download/data-sheet/pdf/lc78211-d.pdf',
'panasonic_f': 'https://www.part-elec.com/datasheet/panasonic/EECF5R5H474.pdf',
'kemet_fr': 'https://content.kemet.com/datasheets/KEM_S6016_FR.pdf',
'elna': 'https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6629/catalog_23-24_e.pdf',
'vs12': 'https://datasheets.ibselectronics.com/VS-12MB-NR-Fujitsu-datasheet-141892887.pdf',
'2sc2603': 'https://www.myon98.net/memo/datasheet/2sc2603.en.pdf',
'xp1504': 'https://docs.rs-online.com/52d3/0900766b80c0f4b6.pdf',
'dsps': 'https://www.nxp.com/docs/en/data-sheet/DSP56009.pdf',
'ak4324': 'https://www.alsa-project.org/files/pub/manuals/asahi_kasei/ak4324.pdf',
'2sa933s': 'https://datasheetq.com/pdf-view/2SA933S-ROHM.pdf',
'h8325': 'https://datasheetq.com/pdf-view/HD6473257-Hitachi.pdf',
'um61256': 'https://datasheetq.com/pdf-view/UM61256-UMC.pdf',
'msm27c131': 'https://datasheetq.com/pdf-view/MSM27C131-OKI.pdf',
'hc151': 'https://datasheetq.com/pdf-view/TC74HC151AF-Toshiba.pdf',
'hcu04': 'https://datasheetq.com/pdf-view/TC74HCU04AF-Toshiba.pdf',
'upd4051': 'https://datasheetq.com/pdf-view/UPD4051BC-NEC.pdf',
'upd4053': 'https://datasheetq.com/pdf-view/UPD4053BC-NEC.pdf',
'm35013': 'https://datasheetq.com/pdf-view/M35013-Mitsubishi.pdf',
'ak04': 'https://datasheetq.com/pdf-view/AK04-Sanken.pdf'
}
def run(item):
 name,url=item
 pdf=root/(name+'.pdf')
 results=subprocess.run(['curl','-fsSL','--max-time','22','--proto','=https','-o',str(pdf),url],capture_output=True)
 if results.returncode or not pdf.read_bytes().startswith(b'%PDF-'):
  if pdf.exists(): pdf.unlink()
  return name,False
 subprocess.run(['work/tmp/T22b-extract',str(pdf)],check=False, capture_output=True)
 return name,True
with ThreadPoolExecutor(max_workers=12) as pool:
 for name,ok in pool.map(run,more.items()):
  print(name,ok,flush=True)
  if ok:urls[name]=more[name]
index.write_text(json.dumps(urls,indent=2))
