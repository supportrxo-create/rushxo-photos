#!/usr/bin/env python3
"""GAT: repair garbled bottom-CTA button rows. Some pages have a <div class="cb">
with stray 'rarr;' text and duplicated 'Check My Fare' anchors (a bad earlier
entity edit). Rebuild those blocks as: Book Now (if the block had it) + one
'Check My Fare' anchor. Only blocks containing a stray rarr; (not part of
&rarr;) are touched. Undo: /root/px/gatcta1229.jsonl"""
import os, re, json, sys

APPLY = '--apply' in sys.argv
ROOT = '/docker/gatwick-airporttaxis/site'

CB_RE = re.compile(r'<div class="cb">.*?</div>', re.S)
STRAY = re.compile(r'(?<!&)\brarr;')

undo = open('/root/px/gatcta1229.jsonl', 'w') if APPLY else None
pages = blocks = 0
for dirpath, dirs, files in os.walk(ROOT):
    for f in files:
        if f != 'index.html':
            continue
        p = os.path.join(dirpath, f)
        try:
            s = open(p, encoding='utf-8').read()
        except Exception:
            continue
        n_here = 0

        def fix(m):
            global blocks
            block = m.group(0)
            if not STRAY.search(block):
                return block
            blocks += 1
            nonlocal_n[0] += 1
            new = '<div class="cb">'
            if 'href="/booking/"' in block:
                new += '<a class="btn btn-a" href="/booking/">Book Now </a>'
            new += '<a class="btn btn-a" href="#quote">Check My Fare \u2192</a></div>'
            return new

        nonlocal_n = [0]
        s2 = CB_RE.sub(fix, s)
        if s2 != s:
            pages += 1
            if APPLY:
                undo.write(json.dumps({'path': p, 'fixed_blocks': nonlocal_n[0]}) + '\n')
                open(p, 'w', encoding='utf-8').write(s2)
if undo:
    undo.close()
print(('APPLIED' if APPLY else 'DRY RUN') + f' | pages: {pages} | blocks fixed: {blocks}')
