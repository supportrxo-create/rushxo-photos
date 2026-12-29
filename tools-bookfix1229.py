#!/usr/bin/env python3
"""Repoint dead and hop booking links across GAT, WFC and TOTG.

Found by the HTTP-aware auditor (tools-httpaudit1229.py), confirmed by live status:
  GAT   /book/      -> 404, 149 link instances   => /booking/   (200)
  WFC   /book.html  -> 404,  18 link instances   => /booking/   (200, 8759 existing uses)
  TOTG  /book/      -> 301, 1351 link instances  => /taxionthego-booking/  (final target)

The GAT and WFC ones are dead booking CTAs: a visitor clicking Book got a 404.
"""
import os, re, sys, json

JOBS = {
    'gat':  ('/docker/gatwick-airporttaxis/site',       {'/book/': '/booking/', '/book': '/booking/'}),
    'wfc':  ('/var/www/woodfordchauffeurcars.co.uk',    {'/book.html': '/booking/'}),
    'totg': ('/var/www/taxionthego.co.uk',              {'/book/': '/taxionthego-booking/',
                                                         '/book': '/taxionthego-booking/'}),
}
LOG = '/root/px/bookfix1229.json'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv
SKIP = {'booking-logs', '_backup_promo', 'node_modules', '.git'}

if UNDO:
    if not os.path.exists(LOG):
        print('no log'); sys.exit(1)
    for p, o in json.load(open(LOG)).items():
        if os.path.exists(p):
            open(p, 'w', encoding='utf-8', newline='').write(o)
    print('reverted'); sys.exit(0)

orig = {}
for key, (root, mapping) in JOBS.items():
    if not os.path.isdir(root):
        print('%-6s skip (missing %s)' % (key, root)); continue
    pages = changed = inst = 0
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP]
        for f in fn:
            if not f.endswith('.html'):
                continue
            path = os.path.join(dp, f)
            try:
                h = open(path, encoding='utf-8', errors='replace').read()
            except Exception:
                continue
            pages += 1
            out, n = h, 0
            for bad, good in mapping.items():
                pat = 'href="%s"' % bad
                c = out.count(pat)
                if c:
                    out = out.replace(pat, 'href="%s"' % good)
                    n += c
            if n:
                changed += 1; inst += n
                orig[path] = h
                if APPLY:
                    open(path, 'w', encoding='utf-8').write(out)
    print('%-6s %4d pages changed, %5d link instances  (of %d scanned)' % (key, changed, inst, pages))

print('%s - %d files' % ('APPLIED' if APPLY else 'DRY RUN', len(orig)))
if APPLY:
    json.dump(orig, open(LOG, 'w'))
    print('undo log: %s' % LOG)
