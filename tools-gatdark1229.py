#!/usr/bin/env python3
"""GAT: body text inside dark cards (background:#18202b) is invisible because the
.88rem spans inherit the page's dark text colour. Add color:#dbe4ef to those
spans, and to bare text after <br> in the same cards. Undo: /root/px/gatdark1229.jsonl"""
import re, os, sys, json

import sys as _s
ROOT = next((a for a in _s.argv[1:] if not a.startswith('--')), '/docker/gatwick-airporttaxis/site')
UNDO = '/root/px/gatdark1229-' + ROOT.strip('/').replace('/', '_') + '.jsonl'
APPLY = '--apply' in sys.argv

card_re = re.compile(r'<div style="background:#18202b[^"]*">.*?</div>', re.S)
span_re = re.compile(r'<span style="font-size:\.88rem">')

pages = cards = spans = 0
undo = open(UNDO, 'w') if APPLY else None
for dirpath, dirs, files in os.walk(ROOT):
  for fn in files:
    if not fn.endswith('.html'):
        continue
    fp = os.path.join(dirpath, fn)
    s = open(fp, encoding='utf-8').read()
    orig = s
    n_sp = 0

    def fix_card(m):
        global cards
        seg = m.group(0)
        new, k = span_re.subn('<span style="font-size:.88rem;color:#dbe4ef">', seg)
        if k:
            cards += 1
        return new

    before = s
    s = card_re.sub(fix_card, s)
    n_sp = len(span_re.findall(before)) - len(span_re.findall(s))
    if s != orig:
        pages += 1
        spans += n_sp
        if APPLY:
            undo.write(json.dumps({'f': fp, 'orig': orig}) + '\n')
            open(fp, 'w', encoding='utf-8').write(s)
print(('APPLIED' if APPLY else 'DRY') + ': %d pages, %d cards, %d spans recoloured' % (pages, cards, spans))
