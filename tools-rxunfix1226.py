#!/usr/bin/env python3
"""Remove the rxfix1226 contrast override from LTT and GAT: their rx1226
content sits inside a dark container, so the original light text was right.
LT247 keeps it (white container). Dry run by default; --apply writes."""
import os, re, sys
APPLY = '--apply' in sys.argv
ROOTS = {'ltt': '/docker/lutontaxitransfers/html', 'gat': '/docker/gatwick-airporttaxis/site'}
RX = re.compile(r'<style id="rxfix1226">.*?</style>', re.S)
for k, root in ROOTS.items():
    n = 0
    for dp, ds, fs in os.walk(root):
        for fn in fs:
            if not fn.endswith('.html'): continue
            p = os.path.join(dp, fn)
            try: h = open(p, encoding='utf-8', errors='ignore').read()
            except Exception: continue
            if 'rxfix1226' not in h: continue
            h2 = RX.sub('', h)
            if APPLY: open(p, 'w', encoding='utf-8').write(h2)
            n += 1
    print(k, 'removed=%d' % n)
print('RXUNFIX', 'APPLIED' if APPLY else 'DRY')
