import sys,re
from pathlib import Path
root = Path('work/tmp/T22b-datasheets')
for name in sys.argv[1:]:
 path=root/(name+'.txt')
 if not path.exists():continue
 print('\n###',name)
 s=path.read_text(errors='replace')
 for line in s.splitlines():
  if re.search(r'(?i)VCEO|collector.emitter voltage|collector current|collector power|hFE|transition frequency|VGS|IDSS|pin assignment|pin connection|pin no\.|emitter;|base;|R1 R2|resistor.*kΩ|off.control|on.control|input voltage.*VIN|Output voltage.*VOUT',line):
   print(re.sub(r'\s{2,}','  ',line.strip())[:150])
