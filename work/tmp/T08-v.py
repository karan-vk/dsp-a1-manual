#!/usr/bin/env python3
"""T08 helper: python3 T08-v.py <page> <name>:x,y,w,h[:grid[:max]] ...  -> work/tmp/T08-p<page>-<name>.png"""
import sys, subprocess, os
page = sys.argv[1]
root = '/Users/karan-vijayakumar/Downloads/dsp-a1'
for spec in sys.argv[2:]:
    parts = spec.split(':')
    name = parts[0]; x, y, w, h = parts[1].split(',')
    grid = parts[2] if len(parts) > 2 else '100'
    mx = parts[3] if len(parts) > 3 else '1500'
    out = f'{root}/work/tmp/T08-p{page}-{name}.png'
    r = subprocess.run(['python3', f'{root}/work/tools/view.py', page, x, y, w, h, '--grid', grid, '--max', mx, '--out', out], capture_output=True, text=True)
    print(r.stdout.strip().replace('\n', ' | '), r.stderr.strip())
