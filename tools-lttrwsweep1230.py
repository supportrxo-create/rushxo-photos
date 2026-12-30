#!/usr/bin/env python3
# lttrwsweep1230: apply the accumulated lttrw rewrite pack to LTT's special/hub
# directories (airports/, london-venues/, counties/, etc.) that lttrw.py's
# route-dir walk never visits. Replaces exact original section text only.
import os, glob, json, sys

APPLY = '--apply' in sys.argv
ROOT = '/docker/lutontaxitransfers/html'
g = json.load(open('/root/px/lttguides.json'))

pack = {}
for bf in sorted(glob.glob('/root/px/lttrw/batch*.json'), key=lambda p: int(''.join(ch for ch in os.path.basename(p) if ch.isdigit()))):
    try:
        pack.update(json.load(open(bf)))
    except Exception as e:
        print('BAD BATCH', bf, e)

pairs = []
for k, new in pack.items():
    old = g.get(k)
    if old and new and old != new:
        pairs.append((old, new))
print('replacement pairs:', len(pairs))

files = []
for d in sorted(os.listdir(ROOT)):
    full = os.path.join(ROOT, d)
    if not os.path.isdir(full) or '-to-' in d or d == 'booking-logs':
        continue
    for dp, dn, fn in os.walk(full):
        if 'booking-logs' in dp:
            continue
        for f in fn:
            if f.endswith('.html'):
                files.append(os.path.join(dp, f))
print('special-dir files:', len(files))

changed = reps = 0
for p in files:
    try:
        s = open(p, encoding='utf-8', errors='surrogateescape').read()
    except Exception:
        continue
    orig = s
    n = 0
    for old, new in pairs:
        if old in s:
            s = s.replace(old, new)
            n += 1
    if n and s != orig:
        changed += 1
        reps += n
        if APPLY:
            open(p, 'w', encoding='utf-8', errors='surrogateescape').write(s)
        print(os.path.relpath(p, ROOT), '->', n, 'sections')
print('TOTAL files:', changed, 'sections:', reps, 'MODE:', 'APPLIED' if APPLY else 'DRY-RUN')
