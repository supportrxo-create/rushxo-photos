#!/usr/bin/env python3
"""GLT: remove junk links to /404.html emitted by a page generator.

The anchor text is literally "404" and it sits in a routes/guides list -- the
generator treated the 404 file as if it were a route. 2,402 pages carry it.
Removes the whole <li> (or the bare <a> if it isn't in a list item), never the
surrounding block.
"""
import os, re, sys, json

ROOT = '/docker/getlondontransfer/html'
LOG = '/root/px/glt404-1229.json'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv
SKIP = {'booking-logs', '_backup_promo', 'node_modules', '.git'}

# <li ...><a href="/404.html">anything</a></li>  -> gone
LI = re.compile(r'<li\b[^>]*>\s*<a\s+href="/404\.html"[^>]*>.*?</a>\s*</li>', re.I | re.S)
# any leftover bare anchor -> gone
A = re.compile(r'<a\s+href="/404\.html"[^>]*>.*?</a>', re.I | re.S)

if UNDO:
    if not os.path.exists(LOG):
        print('no log'); sys.exit(1)
    for p, o in json.load(open(LOG)).items():
        if os.path.exists(p):
            open(p, 'w', encoding='utf-8').write(o)
    print('reverted'); sys.exit(0)

orig = {}
pages = li_n = a_n = 0
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if not f.endswith('.html'):
            continue
        path = os.path.join(dp, f)
        # never touch the 404 page itself
        if os.path.basename(path) == '404.html':
            continue
        try:
            h = open(path, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        if 'href="/404.html"' not in h:
            continue
        pages += 1
        out, n1 = LI.subn('', h)
        out, n2 = A.subn('', out)
        li_n += n1; a_n += n2
        if out != h:
            orig[path] = h
            if APPLY:
                open(path, 'w', encoding='utf-8').write(out)

print('%s' % ('APPLIED' if APPLY else 'DRY RUN'))
print('  pages with the junk link : %d' % pages)
print('  <li> wrappers removed    : %d' % li_n)
print('  bare anchors removed     : %d' % a_n)
print('  files changed            : %d' % len(orig))
if APPLY:
    json.dump(orig, open(LOG, 'w'))
    print('  undo log: %s' % LOG)
