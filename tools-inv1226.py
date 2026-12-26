#!/usr/bin/env python3
"""Inventory: per site, classify pages as generated route (rx/native builds), ORIGINAL route, hub, other.
Lists places used by original route pages that have no profile yet -> /root/px/need-places.txt"""
import os, re, json, html as H, collections
SITES = {'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html', 'lt247': '/docker/lutontaxi247/html',
         'ltt': '/docker/lutontaxitransfers/html', 'gat': '/docker/gatwick-airporttaxis/site'}
PROF = json.load(open('/root/px/place-profiles.json'))
ALIAS = {'heathrow': 'heathrow-airport', 'gatwick': 'gatwick-airport', 'stansted': 'stansted-airport', 'london-city': 'london-city-airport',
         'luton-airport': 'luton-airport', 'southend': 'southend-airport'}
def slug(n):
    s = re.sub(r'[^a-z0-9]+', '-', H.unescape(n).lower().replace("'", '').replace('&', 'and')).strip('-')
    s = re.sub(r'-(taxi|taxis|transfer|transfers|cab|cabs)$', '', s)
    return ALIAS.get(s, s)
need = collections.Counter(); needs = collections.defaultdict(collections.Counter); out = {}
for site, root in SITES.items():
    c = collections.Counter(); ex = {}
    for dp, dn, fn in os.walk(root):
        if any(x in dp for x in ('/blog', '/assets', '/img', '/images', '/hlt-assets', '/wp-')): continue
        for f in fn:
            if not f.endswith('.html'): continue
            p = os.path.join(dp, f); rel = os.path.relpath(p, root)
            if '.bak' in f: continue
            t = open(p, encoding='utf-8', errors='replace').read()
            h1 = re.sub(r'<[^>]+>', '', (re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S) or [None, ''])[1]).strip()
            gen = any(m in t for m in ('class="rx1226"', 'native1226', 'hltnative1226'))
            m = re.match(r'(.+?) to (.+?)(?: Taxi| Transfer| Cab| Minicab| taxi| transfer)', H.unescape(h1))
            if re.search(r'(taxis-from-|-area-taxis|/areas?/|hub)', rel) or re.match(r'(Taxis?|Cabs?) (from|in) ', h1):
                k = 'hub'
            elif m and not gen:
                k = 'orig_route'
                for n in (m.group(1), re.sub(r'\s*[\u2014|-].*$', '', m.group(2))):
                    s = slug(n)
                    if s not in PROF: need[s] += 1; needs[site][s] += 1
                ex.setdefault(k, rel)
            elif m and gen: k = 'gen_route'
            else: k = 'other'
            c[k] += 1
            ex.setdefault(k, rel)
    out[site] = dict(c); out[site + '_ex'] = ex
print(json.dumps(out))
open('/root/px/need-places.txt', 'w').write('\n'.join(s for s, _ in need.most_common()))
print('need places', len(need), [s for s, _ in need.most_common(40)])

for site in SITES:
    open('/root/px/need-%s.txt' % site, 'w').write('\n'.join(needs[site]))
small = sorted(set(k for st in ('hlt', 'lt247', 'ltt', 'gat') for k in needs[st]))
open('/root/px/need-small.txt', 'w').write(' '.join(small))
print('SMALL', len(small), ' '.join(small))
