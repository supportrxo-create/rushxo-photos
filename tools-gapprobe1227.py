#!/usr/bin/env python3
"""gapprobe1227 (read-only): fare engines, booking links, route URL patterns for the gap-page build."""
import os, re, json, glob, subprocess, collections, hashlib
from urllib.parse import urlparse
print('node on host:', subprocess.run('which node nodejs', shell=True, capture_output=True, text=True).stdout.strip() or 'none')
fes = subprocess.run("find /docker /var/www -name 'fare-engine*.js' -size +5k 2>/dev/null | grep -v node_modules | grep -v '\\.bak'", shell=True, capture_output=True, text=True).stdout.split()
for f in fes: print('FE', hashlib.md5(open(f, 'rb').read()).hexdigest()[:8], os.path.getsize(f), f)
src = open('/docker/hlt-booking/fare-engine.js', encoding='utf-8').read().split('\n')
for i, l in enumerate(src):
    if 150 <= i <= 236 or re.search(r'function (zoneOf|airportOf|price)\b', l): print('%3d %s' % (i + 1, l[:170]))
