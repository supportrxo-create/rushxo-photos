#!/usr/bin/env python3
"""Revert hero-v2 (full-width photo / text cap) and only hide the banner background photo."""
import glob, re

V3 = '/*rx-hero-v3*/.hero .heroimg{display:none!important}.hero{min-height:0!important}'
n = 0
for f in glob.glob('/var/www/rushxo.co.uk/*.html'):
    s = open(f, encoding='utf-8', errors='ignore').read()
    if 'rx-hero-v2' not in s:
        continue
    s = re.sub(r'/\*rx-hero-v2\*/.*?@media\(max-width:700px\)\{\.hero \.rx-photo\{height:230px!important\}\}', V3, s, count=1)
    open(f, 'w', encoding='utf-8').write(s)
    n += 1
print('reverted v2 and hid banner background on', n, 'pages')
