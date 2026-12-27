#!/usr/bin/env python3
"""routeindex: read-only. Index every route page on every site -> /root/px/routeindex.json
{site: [{"rel","url","o","d","os","ds","h1"}]} and print the unique endpoint slugs (for county mapping)."""
import os, re, json, html as H
SITES = {'glt': ('/docker/getlondontransfer/html', 'https://getlondontransfer.co.uk'),
         'hlt': ('/docker/heathrowlicensedtaxis/html', 'https://heathrowlicensedtaxis.co.uk'),
         'lt247': ('/docker/lutontaxi247/html', 'https://lutontaxi247.com'),
         'ltt': ('/docker/lutontaxitransfers/html', 'https://lutontaxitransfers.co.uk'),
         'gat': ('/docker/gatwick-airporttaxis/site', 'https://gatwick-airporttaxis.com'),
         'totg': ('/var/www/taxionthego.co.uk', 'https://taxionthego.co.uk'),
         'wfc': ('/var/www/woodfordchauffeurcars.co.uk', 'https://woodfordchauffeurcars.co.uk'),
         'ban': ('/docker/banburytaxis/site', 'https://banburytaxis.com')}
SKIPDIR = ('/assets', '/img', '/images', '/wp-', '/blog', '/news', '/guides', '/hubs', '/cities', '/counties', '/boroughs', '/areas')
def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
out = {}; ends = {}
for s, (r, dom) in SITES.items():
    rows = []
    for dp, dn, fn in os.walk(r):
        if any(x in dp for x in SKIPDIR): continue
        for f in fn:
            if not f.endswith('.html') or '.bak' in f or f.startswith('404'): continue
            p = os.path.join(dp, f); rel = os.path.relpath(p, r)
            base = os.path.basename(dp) if f == 'index.html' else f[:-5]
            if re.search(r'(taxis-from-|-area-taxis|hub)', rel): continue
            m = re.match(r'(.+?)-to-(.+?)(?:-(?:airport-)?(?:taxi|taxis|transfer|transfers|cab|minicab|chauffeur|car|executive-car|minibus))?$', base)
            if not m: continue
            t = open(p, encoding='utf-8', errors='replace').read(60000)
            if re.search(r'<meta[^>]+name="robots"[^>]+noindex', t, re.I): continue
            mc = re.search(r'rel="canonical"\s+href="([^"]+)"', t)
            url = dom + '/' + (rel[:-10] if f == 'index.html' else rel)
            if mc:
                from urllib.parse import urlparse
                cp = urlparse(mc.group(1)).path.rstrip('/'); up = urlparse(url).path.rstrip('/')
                if cp.replace('.html', '') != up.replace('.html', ''): continue   # secondary (canonicalised away)
            mh = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
            h1 = re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', mh.group(1)))).strip() if mh else ''
            os_, ds = m.group(1), m.group(2)
            rows.append({'rel': rel, 'url': url, 'os': os_, 'ds': ds, 'h1': h1[:140]})
            for e in (os_, ds): ends[e] = ends.get(e, 0) + 1
    out[s] = rows
    print(s, 'routes', len(rows))
json.dump(out, open('/root/px/routeindex.json', 'w'))
json.dump(sorted(ends), open('/root/px/routeends.json', 'w'))
print('unique endpoints', len(ends))
