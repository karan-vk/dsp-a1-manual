#!/usr/bin/env python3 -I
"""Apply emdash-rules.fix to data/**/*.json, data/notes/*.md and design/DESIGN.md, in place.

JSON files are patched token by token in the raw text, so formatting stays byte-identical outside the changed strings.
Also writes a per-dash replacement table (JSON) that emdash-builders.py uses to patch the Python builders the same way.

Usage: python3 -I work/tmp/emdash-apply.py [--dry] [--out DIR] [--table FILE] [--file JSON ...]
  --dry   : report only, write nothing
  --out D : write patched copies under D (mirrors repo paths) instead of in place
"""
import json, os, re, sys, glob, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
spec = importlib.util.spec_from_file_location('emdash_rules', os.path.join(ROOT, 'work', 'tmp', 'emdash-rules.py'))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
ED = R.ED
args = sys.argv[1:]
DRY = '--dry' in args
OUT = args[args.index('--out') + 1] if '--out' in args else None
TABLE = args[args.index('--table') + 1] if '--table' in args else None

TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"')


def walk(o, key=''):
    if isinstance(o, dict):
        for k, v in o.items():
            if ED in k:
                raise SystemExit('em dash in a JSON key: %r' % k)
            yield from walk(v, k)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v, key)
    elif isinstance(o, str) and ED in o:
        yield key, o


def alnum(t):
    return re.sub(r'[^A-Za-z0-9]', '', t)


def segments_table(old, new):
    """Return list of (leftkey, rightkey, replacement) for every dash in old, aligned in new."""
    segs = old.split(ED)
    res = []
    pos = 0                      # position in new after the previous core
    lo = new.lower()
    for i in range(len(segs) - 1):
        a = segs[i]
        b = segs[i + 1]
        core_a = a.strip()
        core_b = b.strip()
        # locate core_a end in new
        if i == 0:
            ia = lo.find(core_a.lower()[:max(1, len(core_a))], pos) if core_a else pos
            end_a = ia + len(core_a) if core_a else pos
        else:
            end_a = pos
        # for the right side, find core_b head
        hb = core_b[:40].lower()
        ib = lo.find(hb, end_a) if hb else len(new)
        if ib < 0:
            res.append((alnum(a)[-20:], alnum(b)[:20], None))
            pos = end_a
            continue
        rep = new[end_a:ib]
        res.append((alnum(a)[-20:], alnum(b)[:20], rep))
        pos = ib + len(core_b) if core_b else ib
        if i + 1 < len(segs) - 1:
            pos = ib + len(core_b) if core_b else ib
    return res


def process_json(path, table, report):
    raw = open(path, encoding='utf-8').read()
    data = json.loads(raw)
    olds = list(walk(data))
    news = [(k, R.fix(s, k)) for k, s in olds]
    for (k, s), (_, n) in zip(olds, news):
        assert ED not in n, (path, k, s, n)
        for lk, rk, rep in segments_table(s, n):
            table.setdefault((lk, rk), set()).add(rep)
    # patch raw
    out = []
    last = 0
    idx = 0
    for m in TOKEN.finditer(raw):
        tok = m.group(0)
        if ED not in tok and '\\u2014' not in tok:
            continue
        val = json.loads(tok)
        if ED not in val:
            continue
        if raw[m.end():m.end() + 1] == ':' or raw[m.end():].lstrip()[:1] == ':':
            raise SystemExit('dash in key %s' % tok)
        k, old = olds[idx]
        assert old == val, (path, idx, old[:60], val[:60])
        new = news[idx][1]
        out.append(raw[last:m.start()])
        out.append(json.dumps(new, ensure_ascii=False))
        last = m.end()
        idx += 1
    assert idx == len(olds), (path, idx, len(olds))
    out.append(raw[last:])
    patched = ''.join(out)
    assert ED not in patched
    json.loads(patched)
    report.append((os.path.relpath(path, ROOT), len(olds), sum(s.count(ED) for _, s in olds)))
    return patched


def md_fix(text):
    text = text.replace(' ' + ED + '\n', ';\n')
    text = text.replace('\n   ' + ED + ' not a footer.', ',\n   not a footer.')
    text = re.sub(r'(?<=\| )' + ED + r'(?= \|)', 'n/a', text)
    lines = text.split('\n')
    return '\n'.join(R.fix(l, '') if ED in l else l for l in lines)


def main():
    table = {}
    report = []
    targets = []
    if '--file' in args:
        # extra intermediate JSON files (e.g. work/tmp/T22b-original.json), patched in place
        for f in args[args.index('--file') + 1:]:
            if f.startswith('--'):
                break
            targets.append(('json', os.path.abspath(f)))
    else:
        for f in sorted(glob.glob(os.path.join(ROOT, 'data', '**', '*.json'), recursive=True)):
            targets.append(('json', f))
        for f in sorted(glob.glob(os.path.join(ROOT, 'data', 'notes', '*.md'))) + [os.path.join(ROOT, 'design', 'DESIGN.md')]:
            targets.append(('md', f))
    for kind, f in targets:
        raw = open(f, encoding='utf-8').read()
        if ED not in raw:
            continue
        if kind == 'json':
            patched = process_json(f, table, report)
        else:
            patched = md_fix(raw)
            assert ED not in patched, f
            report.append((os.path.relpath(f, ROOT), 0, raw.count(ED)))
        if DRY:
            continue
        dest = f
        if OUT:
            dest = os.path.join(OUT, os.path.relpath(f, ROOT))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, 'w', encoding='utf-8').write(patched)
    for r in report:
        print('%-55s strings=%-5d dashes=%d' % r)
    if TABLE:
        ser = {'%s|%s' % k: sorted(x for x in v if x is not None) for k, v in table.items()}
        json.dump(ser, open(TABLE, 'w'), ensure_ascii=False, indent=0)
        conflicts = {k: v for k, v in ser.items() if len(v) > 1}
        print('table entries', len(ser), 'conflicting', len(conflicts))


main()
