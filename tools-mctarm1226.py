#!/usr/bin/env python3
# Remove the duplicate mcta1226 sticky bar (pages already had max-clicks-cta).
import os, re
R = '/docker/getlondontransfer/html'; n = 0
pat = re.compile(r'<style id="mcta1226">.*?</style><div class="mcta1226"[^>]*>.*?</div>', re.S)
for dp, dn, fn in os.walk(R):
    for f in fn:
        if not f.endswith('.html'): continue
        p = os.path.join(dp, f)
        h = open(p, encoding='utf-8', errors='ignore').read()
        if 'mcta1226' not in h: continue
        h2 = pat.sub('', h)
        if h2 != h and 'mcta1226' not in h2:
            open(p, 'w', encoding='utf-8').write(h2); n += 1
print('removed', n)
