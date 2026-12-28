#!/usr/bin/env python3
# rushxo: repoint dead/stray booking links to the canonical /rushxo-booking.html
# /book.html  -> 410 Gone (122 instances, 62 pages)
# /booking-app/ -> 301 hop (83 instances)
# Canonical:  /rushxo-booking.html (33,234 instances, HTTP 200)
import os, re, sys, json

ROOT = '/var/www/rushxo.co.uk'
CANON = '/rushxo-booking.html'
LOG = '/root/px/rxbook1228.json'
UNDO = '--undo' in sys.argv
APPLY = '--apply' in sys.argv

# exact href targets to replace; deep .php endpoints deliberately untouched
BAD = ['/book.html', '/booking-app/', '/booking-app']

def pages():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in ('booking-logs', '_backup_promo', 'node_modules')]
        for f in fn:
            if f.endswith('.html'):
                yield os.path.join(dp, f)

if UNDO:
    if not os.path.exists(LOG):
        print('no log, nothing to undo'); sys.exit(1)
    rec = json.load(open(LOG))
    n = 0
    for path, subs in rec.items():
        if not os.path.exists(path): continue
        h = open(path, encoding='utf-8', errors='replace').read()
        for bad, cnt in subs.items():
            h = h.replace('href="%s"' % CANON, 'href="%s"' % bad, cnt)
        open(path, 'w', encoding='utf-8').write(h); n += 1
    print('reverted %d files' % n); sys.exit(0)

rec = {}
tot = 0
for path in pages():
    try:
        h = open(path, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    subs = {}
    out = h
    for bad in BAD:
        pat = 'href="%s"' % bad
        c = out.count(pat)
        if c:
            out = out.replace(pat, 'href="%s"' % CANON)
            subs[bad] = c
    if subs:
        rec[path] = subs
        tot += sum(subs.values())
        if APPLY:
            open(path, 'w', encoding='utf-8').write(out)

print('%s: %d pages, %d link instances' % ('APPLIED' if APPLY else 'DRY RUN', len(rec), tot))
by = {}
for s in rec.values():
    for b, c in s.items():
        by[b] = by.get(b, 0) + c
for b, c in sorted(by.items(), key=lambda x: -x[1]):
    print('   %-16s %d' % (b, c))
if APPLY:
    os.makedirs('/root/px', exist_ok=True)
    json.dump(rec, open(LOG, 'w'))
    print('undo log: %s' % LOG)
