#!/usr/bin/env python3 -I
"""Patch the Python builders in work/tmp so they no longer contain U+2014, using the same punctuation choices that
emdash-apply.py made in the data (per-dash table by alphanumeric left/right context), with the rule engine as fallback.

Usage: python3 -I work/tmp/emdash-builders.py TABLE.json [--out DIR]
"""
import json, os, re, sys, glob, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
spec = importlib.util.spec_from_file_location('emdash_rules', os.path.join(ROOT, 'work', 'tmp', 'emdash-rules.py'))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
ED = R.ED

table_path = sys.argv[1]
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
raw_table = json.load(open(table_path, encoding='utf-8'))
ENTRIES = []   # (lk, rk, rep)
for k, v in raw_table.items():
    lk, rk = k.split('|', 1)
    if len(v) == 1 and len(lk) + len(rk) >= 10 and len(v[0]) <= 6:
        ENTRIES.append((lk, rk, v[0]))
ENTRIES.sort(key=lambda e: -(len(e[0]) + len(e[1])))


def alnum(t):
    return re.sub(r'[^A-Za-z0-9]', '', t)


def lookup(text, j):
    left = alnum(text[max(0, j - 160):j])
    right = alnum(text[j + 1:j + 161])
    for lk, rk, rep in ENTRIES:
        if left.endswith(lk) and right.startswith(rk):
            return rep
    return None


def field_for(prefix):
    m = re.search(r'["\']?(\w+)["\']?\s*[:=]\s*[rfbu]*$', prefix)
    return m.group(1) if m else ''


def patch(text, stats):
    out = text
    # pass 1: table lookup, from the end
    positions = [m.start() for m in re.finditer(ED, text)]
    fallback = []
    for j in reversed(positions):
        rep = lookup(out, j)
        if rep is None:
            fallback.append(j)
            continue
        a = j
        while a > 0 and out[a - 1] == ' ':
            a -= 1
        b = j + 1
        while b < len(out) and out[b] == ' ':
            b += 1
        nxt = out[b:b + 1]
        if (rep.endswith('. ') or rep == '.') and nxt.isalpha() and nxt.islower():
            out = out[:b] + nxt.upper() + out[b + 1:]
        out = out[:a] + rep + out[b:]
        stats['table'] += 1
    # pass 2: fallback by region (between the nearest quotes on the line, else the whole line)
    while ED in out:
        j = out.find(ED)
        ls = out.rfind('\n', 0, j) + 1
        le = out.find('\n', j)
        le = len(out) if le < 0 else le
        line = out[ls:le]
        k = j - ls
        lo, hi = 0, len(line)
        for q in ('"', "'"):
            a = line.rfind(q, 0, k)
            b = line.find(q, k)
            if a >= 0 and b >= 0 and (a > lo or lo == 0):
                # choose the quote pair that actually encloses the dash with the closest left quote
                if a + 1 > lo:
                    lo, hi = a + 1, b
        region = line[lo:hi] if lo > 0 or hi < len(line) else line
        if ED not in region:
            region = line
            lo, hi = 0, len(line)
        fld = field_for(line[:max(0, lo - 1)])
        new = R.fix(region, fld)
        out = out[:ls + lo] + new + out[ls + hi:]
        stats['fallback'] += 1
        stats['fallback_examples'].append((region[:90], new[:90]))
    return out


def main():
    files = sorted(set(glob.glob(os.path.join(ROOT, 'work', 'tmp', '*.py')) + glob.glob(os.path.join(ROOT, 'work', 'tmp', '*', '*.py'))))
    total = {'table': 0, 'fallback': 0, 'fallback_examples': []}
    for f in files:
        if os.path.basename(f).startswith('emdash-'):
            continue
        text = open(f, encoding='utf-8').read()
        if ED not in text:
            continue
        st = {'table': 0, 'fallback': 0, 'fallback_examples': []}
        new = patch(text, st)
        compile(new, f, 'exec')
        dest = f
        if OUT:
            dest = os.path.join(OUT, os.path.relpath(f, ROOT))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, 'w', encoding='utf-8').write(new)
        print('%-40s table=%-4d fallback=%d' % (os.path.relpath(f, ROOT), st['table'], st['fallback']))
        for k in ('table', 'fallback'):
            total[k] += st[k]
        for a, b in st['fallback_examples']:
            print('     FB: %s  =>  %s' % (a.replace('\n', ' '), b.replace('\n', ' ')))
    print('TOTAL table=%d fallback=%d' % (total['table'], total['fallback']))


main()
