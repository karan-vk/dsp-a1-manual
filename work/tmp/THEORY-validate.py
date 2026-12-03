import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

def read(path):
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            assert key not in result, (path, 'duplicate key', key)
            result[key] = value
        return result
    return json.loads(Path(path).read_text(), object_pairs_hook=unique_keys)

def slug(label):
    s = unicodedata.normalize('NFKD', label.lower())
    return re.sub(r'-+', '-', re.sub(r'[\s_]+','-',re.sub(r'[^\w\s-]','',s,flags=re.ASCII).strip()))

def walk(item):
    if isinstance(item, dict):
        yield item
        for v in item.values():
            yield from walk(v)
    if isinstance(item, list):
        for v in item:
            yield from walk(v)

theory = read('data/synth/how-it-works.json')
glossary = read('data/synth/glossary.json')
chapters = theory['chapters']
terms = glossary['terms']
ids = {t['id'] for t in terms}
assert len(ids) == len(terms) >= 150
alias_owners = {}
for t in terms:
    assert t['short'] and t['related'] and t['id'] == slug(t['term'])
    assert set(t['related']) <= ids
    for alias in (t['term'], *t.get('aka', [])):
        key = slug(alias)
        assert alias_owners.setdefault(key, t['id']) == t['id'], (key, alias_owners[key], t['id'])
    assert t['kind'] == 'general' or 'src' in t
expected = {x['abbr']:x for x in read('data/manual/parts-a.json')['abbreviations']}
entries = {t['term']:t for t in terms if t['category']=='parts abbreviation'}
assert len(expected) == 110 and set(entries) == set(expected)
for k, a in expected.items():
    assert [entries[k]['src']['pdfPage'],*entries[k]['src']['bbox']] == a['src']
    assert entries[k]['text'] == a['meaning']

symptoms = set(re.findall(r"\bid: '([^']+)'",Path('site/src/lib/symptoms.ts').read_text()))
parts=set()
for p in Path('data/manual').glob('parts-?.json'):
    parts.update((row.get('board'),row.get('ref')) for row in read(p)['rows'])
missing_parts = []
assert len({c['id'] for c in chapters}) == len(chapters) == 16
for c in chapters:
    for group in ('claims','figures','keyParts','whatGoesWrong'):
        assert c[group] and all(x.get('src') and x.get('kind') for x in c[group]), (c['id'],group)
    for level in ('beginner','technician'):
        assert c[level] == '\n\n'.join(x[level] for x in c['claims'])
    for item in c['keyParts']:
        if (item['board'],item['ref']) not in parts:
            missing_parts.append((c['id'],item['board'],item['ref']))
    for x in c['whatGoesWrong']:
        assert x['symptomId'] in symptoms and x['href']==f"/troubleshoot?symptom={x['symptomId']}"
assert not missing_parts, missing_parts

dimensions = {}
for doc in (theory,glossary):
    for s in walk(doc):
        if 'pdfPage' not in s:
            continue
        page=s['pdfPage']
        assert isinstance(page,int) and page in doc['_pages']
        if page not in dimensions:
            scan = json.loads(Path(f'work/ocr/p-{page:02d}.json').read_text()) # OCR may have duplicate raw labels
            dimensions[page]=(scan['width'],scan['height'])
        if 'bbox' in s:
            x,y,w,h=s['bbox']
            assert all(isinstance(i,int) for i in (x,y,w,h))
            assert min(x,y)>=0 and min(w,h)>0 and x+w<=dimensions[page][0] and y+h<=dimensions[page][1], s

print('Chapters:',len(chapters))
for group in ('claims','figures','keyParts','whatGoesWrong','messages','boards'):
    print(f'{group}:',sum(len(c.get(group,[])) for c in chapters))
print('Terms:',len(terms),dict(Counter(t['category'] for t in terms)))
print('Validated JSON, source box bounds, glossary links and aliases, exact parts-table expansions, board-scoped parts and symptom URLs.')
