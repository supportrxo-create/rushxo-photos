#!/usr/bin/env python3
"""GLT scope separation (Option A): homepage becomes the brand root, the hub
/london-airport-transfers.html owns the broad 'London airport transfers' term.
1. index.html: brand-led title + H1 (content untouched).
2. Sitewide: svc-hub's first link '/' 'Airport Transfers' -> hub page with the
   broad anchor 'London Airport Transfers'.
Undo: /root/px/gltscope1229.jsonl"""
import os, json, sys

APPLY = '--apply' in sys.argv
ROOT = '/docker/getlondontransfer/html'

OLD_UL = ('<ul style="columns:2 220px;column-gap:24px;line-height:1.9">'
          '<li><a href="/">Airport Transfers</a></li>')
NEW_UL = ('<ul style="columns:2 220px;column-gap:24px;line-height:1.9">'
          '<li><a href="/london-airport-transfers.html">London Airport Transfers</a></li>')

OLD_TITLE = '<title>London Airport Transfers &amp; Private Taxi Service | Get London Transfer</title>'
NEW_TITLE = '<title>Get London Transfer | Fixed-Fare Airport Taxis, Licensed Drivers</title>'
OLD_H1 = 'London airport transfers with licensed drivers, fixed fares'
NEW_H1 = 'Get London Transfer &#8212; fixed-fare airport taxis with licensed drivers'

undo = open('/root/px/gltscope1229.jsonl', 'w') if APPLY else None
hub_links = home = 0
for dirpath, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d != 'booking-logs']
    for f in files:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dirpath, f)
        try:
            s = open(p, encoding='utf-8').read()
        except Exception:
            continue
        orig = s
        if OLD_UL in s:
            s = s.replace(OLD_UL, NEW_UL)
        if p == os.path.join(ROOT, 'index.html'):
            if OLD_TITLE in s:
                s = s.replace(OLD_TITLE, NEW_TITLE, 1)
            if OLD_H1 in s:
                s = s.replace(OLD_H1, NEW_H1, 1)
            home = 1
        if s != orig:
            hub_links += 1
            if APPLY:
                undo.write(json.dumps({'path': p}) + '\n')
                open(p, 'w', encoding='utf-8').write(s)
if undo:
    undo.close()
print(('APPLIED' if APPLY else 'DRY RUN') +
      f' | pages changed: {hub_links} | homepage seen: {home}')
