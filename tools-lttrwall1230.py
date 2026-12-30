#!/usr/bin/env python3
# lttrwall1230: full-tree pack applier + [citation:N] artifact stripper for LTT.
#  - lttrw.py only handles 4 heading types on route dirs; this walks EVERY html
#    file and applies any remaining exact old->new pair from all batches.
#  - also strips literal [citation:12]-style artifacts left in page copy.
import os, re, glob, json, sys

APPLY = '--apply' in sys.argv
ROOT = '/docker/lutontaxitransfers/html'
CIT = re.compile(r'\[citation:\d+\]')

g = json.load(open('/root/px/lttguides.json'))
pack = {}
for bf in sorted(glob.glob('/root/px/lttrw/batch*.json'), key=lambda p: int(''.join(ch for ch in os.path.basename(p) if ch.isdigit()))):
    try:
        pack.update(json.load(open(bf)))
    except Exception as e:
        print('BAD', bf, e)

pairs = []
for k, new in pack.items():
    old = g.get(k) or g.get(k + ' ') or g.get(k.rstrip())
    if old and new and old != new:
        pairs.append((old, new))
        # list sections: pages may wrap, shuffle or sample the bullets, so also
        # replace item by item
        if '<li>' in old and '<li>' in new:
            io_ = re.findall(r'<li>.*?</li>', old, re.S)
            in_ = re.findall(r'<li>.*?</li>', new, re.S)
            if len(io_) == len(in_):
                for a, b in zip(io_, in_):
                    if a != b:
                        pairs.append((a, b))
print('pairs:', len(pairs), flush=True)

files_changed = reps = cites = 0
n_seen = 0
for dp, dn, fn in os.walk(ROOT):
    if 'booking-logs' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        try:
            s = open(p, encoding='utf-8', errors='surrogateescape').read()
        except Exception:
            continue
        n_seen += 1
        orig = s
        for old, new in pairs:
            if old in s:
                s = s.replace(old, new)
                reps += 1
        if '[citation:' in s:
            s, c = CIT.subn('', s)
            cites += c
        if s != orig:
            files_changed += 1
            if APPLY:
                open(p, 'w', encoding='utf-8', errors='surrogateescape').write(s)
        if n_seen % 4000 == 0:
            print('scanned', n_seen, flush=True)
print('files seen:', n_seen, 'changed:', files_changed, 'section-reps:', reps, 'citation-artifacts-removed:', cites, 'MODE:', 'APPLIED' if APPLY else 'DRY-RUN', flush=True)
