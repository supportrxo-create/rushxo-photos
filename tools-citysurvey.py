#!/usr/bin/env python3
"""citysurvey: read-only. Per site: route pages, towns (non-airport ends) with >=3 routes, existing hubs, sitemap files."""
import os, re, collections, json
SITES = {'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html', 'lt247': '/docker/lutontaxi247/html',
         'ltt': '/docker/lutontaxitransfers/html', 'gat': '/docker/gatwick-airporttaxis/site', 'totg': '/var/www/taxionthego.co.uk',
         'wfc': '/var/www/woodfordchauffeurcars.co.uk', 'ban': '/docker/banburytaxis/site'}
AIR = re.compile(r'(heathrow|gatwick|stansted|luton-airport|^luton$|london-city|southend|airport|cruise|port|terminal|station)')
for s, r in SITES.items():
    if not os.path.isdir(r): print(s, 'MISSING', r); continue
    towns = collections.Counter(); routes = 0; hubs = []; total = 0
    for dp, dn, fn in os.walk(r):
        if any(x in dp for x in ('/assets', '/img', '/images', '/wp-', '/blog', '/news', '/guides')): continue
        for f in fn:
            if not f.endswith('.html') or '.bak' in f: continue
            total += 1
            rel = os.path.relpath(os.path.join(dp, f), r)
            base = os.path.basename(dp) if f == 'index.html' else f[:-5]
            if re.search(r'(taxis-from-|-area-taxis|^areas?/|hub|^cities/|^boroughs/)', rel): hubs.append(rel); continue
            m = re.match(r'(.+?)-to-(.+?)(?:-(?:airport-)?(?:taxi|taxis|transfer|transfers|cab|minicab|chauffeur))?$', base)
            if not m: continue
            routes += 1
            for side in m.groups():
                if not AIR.search(side): towns[side] += 1
    big = [t for t, c in towns.items() if c >= 3]
    sm = [x for x in os.listdir(r) if x.startswith('sitemap') and x.endswith('.xml')]
    print(s, 'html', total, 'routes', routes, 'towns', len(towns), 'towns>=3', len(big), 'hubs', len(hubs), 'sitemaps', sm[:5])
    print('   hubs eg', hubs[:6]); print('   top towns', towns.most_common(12))
