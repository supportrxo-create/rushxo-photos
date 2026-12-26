#!/usr/bin/env python3
# Pages with both mob-cta and max-clicks-cta show two sticky bars on phone: hide mob-cta there.
import os, tarfile
R = '/docker/getlondontransfer/html'; ch = []
CSS = '<style id="mobdup1226">.mob-cta{display:none!important}</style>'
for dp, dn, fn in os.walk(R):
    for f in fn:
        if not f.endswith('.html') or '.bak' in f: continue
        p = os.path.join(dp, f)
        h = open(p, encoding='utf-8', errors='ignore').read()
        if 'class="mob-cta"' in h and 'max-clicks-cta' in h and 'mobdup1226' not in h:
            ch.append((p, h.replace('<div class="mob-cta"', CSS + '<div class="mob-cta"', 1)))
with tarfile.open('/root/px/mobdup1226.tgz', 'w:gz') as t:
    for p, _ in ch: t.add(p)
for p, h in ch: open(p, 'w', encoding='utf-8').write(h)
print('hidden duplicate bar on', len(ch))
