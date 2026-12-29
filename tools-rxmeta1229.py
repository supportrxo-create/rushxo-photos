#!/usr/bin/env python3
"""rushxo: the 45 live pages missing a meta description, where no on-page
paragraph was usable. Built from the page's OWN title plus approved service
claims only (fixed fare agreed at booking, flight tracking, meet and greet,
cars for groups and luggage, pre-booked private hire). No prices, no invented
facts."""
import os, re, sys, json, html as H

ROOT = '/var/www/rushxo.co.uk'
LOG = '/root/px/rxmeta1229.jsonl'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv
SKIP = {'booking-logs', '_backup_promo', 'node_modules', '.git'}

if UNDO:
    n = 0
    for line in open(LOG, encoding='utf-8'):
        r = json.loads(line)
        if os.path.exists(r['p']):
            open(r['p'], 'w', encoding='utf-8').write(r['o']); n += 1
    print('reverted %d' % n); sys.exit(0)

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
fixed = 0
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        h = open(p, encoding='utf-8', errors='replace').read()
        if re.search(r'<meta[^>]+name=["\']description["\']', h, re.I):
            continue
        if re.search(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', h, re.I):
            continue
        if '</head>' not in h:
            continue
        tm = re.search(r'<title>([^<]*)</title>', h)
        if not tm:
            continue
        t = H.unescape(tm.group(1)).split('|')[0].strip().rstrip('.')
        if not t:
            continue
        d = ('%s. Pre-booked private hire with a fixed fare agreed when you book, '
             'flight tracking and meet and greet on airport runs, and cars for '
             'groups and luggage.' % t)
        if len(d) > 165:
            d = ('%s. Fixed fare agreed when you book. Pre-booked private hire, '
                 'cars for groups and luggage.' % t)
        tag = '<meta name="description" content="%s">' % H.escape(d, quote=True)
        out = h.replace('</head>', '  ' + tag + '\n</head>', 1)
        fixed += 1
        if APPLY:
            logfh.write(json.dumps({'p': p, 'o': h}) + '\n'); logfh.flush()
            open(p, 'w', encoding='utf-8').write(out)
print('%s: %d descriptions added' % ('APPLIED' if APPLY else 'DRY RUN', fixed))
if logfh:
    logfh.close()
