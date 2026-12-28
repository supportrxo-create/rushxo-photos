#!/usr/bin/env python3
"""rushxo: link Category-A orphans from topically-matched, already-linked donor pages.

Deliberately NOT linking all 167 indexable orphans. Linking everything would spread
internal equity across pages with no demonstrated demand and dilute the pages that
already rank. Category A only:
    - route orphans  (slug contains '-to-')
    - head/service orphans (airport-transfer, airport-taxi, minibus, taxi-from-X ...)
The remaining ~101 are left orphaned pending Search Console data, which is the
honest trigger for consolidate-vs-link.

Matching uses the orphan's RAREST slug tokens, so a Chatham page is linked from
Chatham/Medway pages rather than from any page that happens to say 'gatwick'.
"""
import os, re, sys, json, collections

ROOT = '/var/www/rushxo.co.uk'
ORPH = '/root/px/rxorph_live.txt'
LOG  = '/root/px/rxorphlink1228.json'
APPLY = '--apply' in sys.argv
UNDO  = '--undo' in sys.argv

MAX_DONORS_PER_ORPHAN = 3     # inbound links each orphan gains
MAX_ADDED_PER_DONOR   = 4     # cap so no donor page becomes a link farm

STOP = set('''to the a of and taxi taxis transfer transfers airport airports london
from car cars service services hire price prices fare fares cheap book booking
html index uk co'''.split())

def tokens(slug):
    s = slug.lower().replace('.html', '').strip('/')
    return [t for t in re.split(r'[^a-z0-9]+', s) if t and t not in STOP and len(t) > 2]

def read(p):
    return open(p, encoding='utf-8', errors='replace').read()

if UNDO:
    if not os.path.exists(LOG):
        print('no log'); sys.exit(1)
    for path, orig in json.load(open(LOG)).items():
        if os.path.exists(path):
            open(path, 'w', encoding='utf-8').write(orig)
    print('reverted'); sys.exit(0)

orphans = [l.strip() for l in open(ORPH) if l.strip()]

# Category A filter
catA = []
for o in orphans:
    b = os.path.basename(o)
    if b.startswith(('admin', '404', 'whatsapp')):
        continue
    if '-to-' in b or re.match(r'^(airport|city-to|minibus|taxi-from|taxi-companies|executive|chauffeur)', b):
        catA.append(o)

# index every page: slug tokens, title, and whether it is itself an orphan
pages = {}
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in ('booking-logs', '_backup_promo', 'node_modules', '.git')]
    for f in fn:
        if not f.endswith('.html'):
            continue
        full = os.path.join(dp, f)
        rel = '/' + os.path.relpath(full, ROOT)
        pages[rel] = full

orphan_set = set(orphans)
df = collections.Counter()
tok_index = collections.defaultdict(list)
for rel in pages:
    ts = set(tokens(rel))
    for t in ts:
        df[t] += 1
        tok_index[t].append(rel)

def title_of(path):
    m = re.search(r'<title>([^<|]*)', read(path))
    return (m.group(1).strip() if m else os.path.basename(path).replace('.html', '').replace('-', ' ').title())

added = collections.defaultdict(list)   # donor rel -> [(orphan rel, anchor text)]
per_donor = collections.Counter()
no_donor = []

for o in sorted(catA):
    ts = sorted(set(tokens(o)), key=lambda t: df[t])     # rarest first
    if not ts:
        no_donor.append(o); continue
    cands = []
    seen = set()
    for t in ts[:3]:
        if df[t] > 400:          # too generic to be topical
            continue
        for rel in tok_index[t]:
            if rel == o or rel in orphan_set or rel in seen:
                continue
            if os.path.basename(rel).startswith(('admin', '404', 'whatsapp', 'index')):
                continue
            if per_donor[rel] >= MAX_ADDED_PER_DONOR:
                continue
            seen.add(rel)
            shared = len(set(tokens(rel)) & set(ts))
            cands.append((shared, -df[t], rel))
    if not cands:
        no_donor.append(o); continue
    cands.sort(reverse=True)
    anchor = title_of(pages[o])
    for _, _, rel in cands[:MAX_DONORS_PER_ORPHAN]:
        added[rel].append((o, anchor))
        per_donor[rel] += 1

# write
orig_map = {}
BLOCK_OPEN = '<section class="wrap rx-rel"><h2>Related transfers</h2><ul class="rx-rel-list">'
BLOCK_CLOSE = '</ul></section>\n'

for rel, items in added.items():
    path = pages[rel]
    h = read(path)
    if '<footer' not in h:
        continue
    lis = ''.join('<li><a href="%s">%s</a></li>' % (o, a.replace('&', '&amp;')) for o, a in items)
    if 'class="rx-rel-list"' in h:
        h2 = h.replace('</ul></section>', lis + '</ul></section>', 1)
    else:
        i = h.find('<footer')
        h2 = h[:i] + BLOCK_OPEN + lis + BLOCK_CLOSE + h[i:]
    if h2 != h:
        orig_map[path] = h
        if APPLY:
            open(path, 'w', encoding='utf-8').write(h2)

linked = set()
for items in added.values():
    for o, _ in items:
        linked.add(o)

print('%s' % ('APPLIED' if APPLY else 'DRY RUN'))
print('  indexable orphans           : %d' % len(orphans))
print('  Category A (eligible)       : %d' % len(catA))
print('  orphans that gained links   : %d' % len(linked))
print('  orphans with no good donor  : %d' % len(no_donor))
print('  donor pages edited          : %d' % len(orig_map))
print('  left orphaned on purpose    : %d  (pending Search Console)' % (len(orphans) - len(linked)))
if no_donor[:5]:
    print('  e.g. no donor: %s' % ', '.join(os.path.basename(x) for x in no_donor[:5]))
if APPLY:
    json.dump(orig_map, open(LOG, 'w'))
    print('  undo log: %s' % LOG)
