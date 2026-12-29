#!/usr/bin/env python3
"""TOTG: enrich the skeleton hub pages (cruise-ports 37 words, guides 41,
cities 45, london-airports 57). Everything added is real: an intro built from
approved service claims, then each child page the hub already links to, shown
with that child's own title and meta description."""
import os, re, sys, json, html as H

ROOT = '/var/www/taxionthego.co.uk'
LOG = '/root/px/totghubs1229.jsonl'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv

HUBS = {
    '/hubs/cruise-ports/': ('Cruise port transfers',
        'Pre-booked cars from South East London and Kent to the UK cruise terminals: '
        'Southampton, Dover, Portsmouth and Tilbury. The fare is fixed when you book, '
        'the driver tracks your ship on the return leg, and the car is sized for '
        'cruise luggage. These are the port runs we drive most:'),
    '/guides/': ('Guides',
        'Plain-answer guides to the journeys we drive: what the run is like, where '
        'the pick-up points are, and what to allow for at busy times. Every guide '
        'below is about a journey you can book with us at a fixed fare:'),
    '/hubs/cities/': ('City transfers',
        'Long-distance pre-booked cars from South East London and Kent to cities '
        'across the UK. One fixed fare agreed when you book, door to door, with '
        'cars for groups and luggage. The city runs we cover:'),
    '/hubs/london-airports/': ('London airport transfers',
        'Pre-booked airport cars across Heathrow, Gatwick, Stansted, Luton, London '
        'City and Southend. Fixed fare agreed when you book, flight tracking, and '
        'meet and greet on request. Pick your airport:'),
}

if UNDO:
    n = 0
    for line in open(LOG, encoding='utf-8'):
        r = json.loads(line)
        if os.path.exists(r['p']):
            open(r['p'], 'w', encoding='utf-8').write(r['o']); n += 1
    print('reverted %d' % n); sys.exit(0)

def path_of(u):
    p = os.path.join(ROOT, u.strip('/'), 'index.html')
    return p if os.path.exists(p) else None

def meta_of(href):
    rel = href.strip('/')
    for cand in (os.path.join(ROOT, rel, 'index.html'), os.path.join(ROOT, rel + '.html'), os.path.join(ROOT, rel)):
        if os.path.exists(cand) and cand.endswith('.html'):
            hh = open(cand, encoding='utf-8', errors='replace').read()
            tm = re.search(r'<title>([^<|]*)', hh)
            dm = re.search(r'<meta[^>]+name=["\']description["\'][^>]*content=["\']([^"\']*)', hh, re.I)
            return (H.unescape(tm.group(1)).strip() if tm else '',
                    H.unescape(dm.group(1)).strip() if dm else '')
    return ('', '')

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
for hub, (name, intro) in HUBS.items():
    p = path_of(hub)
    if not p:
        print('%-28s MISSING' % hub); continue
    h = open(p, encoding='utf-8', errors='replace').read()
    if 'totg-hub-rich' in h:
        print('%-28s already enriched' % hub); continue
    # the children the hub already links to
    kids = []
    for m in re.finditer(r'<a\s+href="(/[^"#?]+)"', h):
        u = m.group(1)
        if u in ('/', hub) or u.startswith(('/hubs/', '/taxionthego-booking')) and u != hub:
            if not u.startswith('/hubs/'):
                continue
        t, d = meta_of(u)
        if t and u != hub and (u, t, d) not in kids:
            kids.append((u, t, d))
    kids = [k for k in kids if k[1]][:30]
    if not kids:
        print('%-28s no resolvable children, skipped' % hub); continue
    lis = ''.join('<li><a href="%s">%s</a>%s</li>'
                  % (u, H.escape(t), (' — ' + H.escape(d[:140])) if d else '')
                  for u, t, d in kids)
    block = ('<section class="wrap totg-hub-rich"><p>%s</p>'
             '<ul class="hublist">%s</ul></section>\n' % (H.escape(intro), lis))
    i = h.find('<footer')
    if i < 0:
        i = h.find('</body>')
    if i < 0:
        print('%-28s no anchor, skipped' % hub); continue
    out = h[:i] + block + h[i:]
    print('%-28s +intro +%d described child links' % (hub, len(kids)))
    if APPLY:
        logfh.write(json.dumps({'p': p, 'o': h}) + '\n'); logfh.flush()
        open(p, 'w', encoding='utf-8').write(out)
print('%s' % ('APPLIED' if APPLY else 'DRY RUN'))
if logfh:
    logfh.close()
