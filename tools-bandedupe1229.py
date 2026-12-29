#!/usr/bin/env python3
"""Banbury: remove the 3 duplicate reverse pages I generated, and give the
pre-existing reverse pages a 'from' price that matches their forward twin.

My generator derived the reverse slug from the forward slug, so
banbury-to-heathrow-airport-taxi produced heathrow-airport-to-banbury-taxi while
the site already had the established heathrow-to-banbury-taxi. Same for Gatwick
and Stansted. The established page wins every time: it has history, mine is
hours old. The new page is deleted and every link I added to it is repointed at
the established one, so the interlinking survives the cleanup.

The pre-existing reverses carry no price. Prices are dynamic and shown as
"from", so each one takes its forward twin's published figure -- not the raw
engine number, which is lower and would advertise two different prices for the
same journey in opposite directions.
"""
import os, re, sys, json, shutil, html as H

ROOT = '/docker/banburytaxis/site'
LOG = '/root/px/bandedupe1229.jsonl'
APPLY = '--apply' in sys.argv

# mine -> the established page that keeps the query
DUPES = {
    'heathrow-airport-to-banbury-taxi': 'heathrow-to-banbury-taxi',
    'gatwick-airport-to-banbury-taxi':  'gatwick-to-banbury-taxi',
    'stansted-airport-to-banbury-taxi': 'stansted-to-banbury-taxi',
}
# pre-existing reverse page -> forward twin whose published fare it should mirror
PRICE_FROM = {
    'heathrow-to-banbury-taxi':           'banbury-to-heathrow-airport-taxi',
    'gatwick-to-banbury-taxi':            'banbury-to-gatwick-airport-taxi',
    'luton-airport-to-banbury-taxi':      'banbury-to-luton-airport-taxi',
    'birmingham-airport-to-banbury-taxi': 'banbury-to-birmingham-airport-taxi',
    'stansted-to-banbury-taxi':           'banbury-to-stansted-airport-taxi',
}
SKIPD = {'booking-logs', 'node_modules', '.git', 'backups-seo-20261202', 'old-root-files'}

def read(p):
    return open(p, encoding='utf-8', errors='replace').read()

def published_fare(slug):
    f = os.path.join(ROOT, slug, 'index.html')
    if not os.path.exists(f):
        return None
    t = re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', read(f)))
    t = H.unescape(re.sub(r'\s+', ' ', t))
    for m in re.finditer(r'£\s?([0-9]{2,4})', t):
        c = t[max(0, m.start() - 90):m.end() + 40].lower()
        if any(k in c for k in ('congestion', 'ulez', 'parking')):
            continue
        return m.group(1)
    return None

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
def save(p, orig):
    if APPLY:
        logfh.write(json.dumps({'p': p, 'o': orig}) + '\n'); logfh.flush()

# 1. repoint every link that points at a duplicate
repointed = 0
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIPD]
    for f in fn:
        if not f.endswith(('.html', '.xml')):
            continue
        p = os.path.join(dp, f)
        h = read(p)
        out = h
        for bad, good in DUPES.items():
            out = out.replace('/%s/' % bad, '/%s/' % good)
        if out != h:
            repointed += 1
            save(p, h)
            if APPLY:
                open(p, 'w', encoding='utf-8').write(out)
print('files repointed away from duplicates: %d' % repointed)

# 2. delete the duplicate pages I made
removed = []
for bad in DUPES:
    d = os.path.join(ROOT, bad)
    if os.path.isdir(d):
        removed.append(bad)
        if APPLY:
            shutil.rmtree(d)
print('duplicate pages removed: %d  %s' % (len(removed), ', '.join(removed)))

# 3. give the established reverse pages a matching "from" price
priced = []
for rev, fwd in PRICE_FROM.items():
    f = os.path.join(ROOT, rev, 'index.html')
    if not os.path.exists(f):
        continue
    h = read(f)
    if re.search(r'[Ff]rom £[0-9]', h):
        continue
    fare = published_fare(fwd)
    if not fare:
        continue
    # put it in the title and after the h1, matching how the forward pages read
    out = h
    m = re.search(r'<title>([^<]*)</title>', out)
    if m and '£' not in m.group(1):
        out = out.replace(m.group(0), '<title>%s | Fixed Fare from £%s</title>'
                          % (m.group(1).strip().rstrip('|').strip(), fare), 1)
    m1 = re.search(r'</h1>', out)
    if m1:
        line = ('<p class="lede">From £%s one way, a fixed fare agreed when you book. '
                'Flight tracking and meet and greet included.</p>' % fare)
        out = out[:m1.end()] + line + out[m1.end():]
    if out != h:
        priced.append((rev, fare))
        save(f, h)
        if APPLY:
            open(f, 'w', encoding='utf-8').write(out)
print('established reverses given a from-price: %d' % len(priced))
for r, v in priced:
    print('      %-40s from £%s' % (r, v))

if logfh:
    logfh.close()
print('%s' % ('APPLIED' if APPLY else 'DRY RUN'))
