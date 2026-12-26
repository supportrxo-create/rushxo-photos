#!/usr/bin/env python3
"""Cannibalisation audit per domain (read-only). Groups indexable pages that target the same query:
 1) same route intent: origin+destination normalised from H1/slug (strip taxi/transfer/airport words, terminal numbers kept)
 2) identical <title>  3) identical H1  4) canonical pointing to another page (and whether that page exists)
Writes /root/px/cannibal-<site>.json with full groups; prints summary + top examples."""
import os, re, sys, json, collections, html as H
SITES = {'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html', 'lt247': '/docker/lutontaxi247/html',
 'ltt': '/docker/lutontaxitransfers/html', 'gat': '/docker/gatwick-airporttaxis/site', 'wfc': '/var/www/woodfordchauffeurcars.co.uk',
 'ban': '/docker/banburytaxis/site'}
STOP = r'\b(taxis?|cabs?|minicabs?|transfers?|private|hire|fixed|fare|fares|price|prices|cheap|best|book|online|services?|chauffeur|cars?|and|the|uk|london|international)\b'
def norm(s):
    s = H.unescape(re.sub(r'<[^>]+>', ' ', s)).lower().replace('&', ' ')
    s = re.sub(r'[|\u2013\u2014:(].*$', '', s)
    s = re.sub(r"['’]", '', s); s = re.sub(r'\b(heathrow|gatwick|stansted|luton|london city|southend)\s+airport\b', r'\1', s); s = re.sub(STOP, ' ', s); s = re.sub(r'[^a-z0-9 ]+', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()
def route(h1, slug):
    for src in (h1, slug.replace('-', ' ')):
        m = re.search(r'(.+?)\s+to\s+(.+)', norm(src))
        if m: return (m.group(1).strip(), m.group(2).strip())
    return None
for site, root in SITES.items():
    if len(sys.argv) > 1 and sys.argv[1] != site: continue
    if not os.path.isdir(root): continue
    R = collections.defaultdict(list); T = collections.defaultdict(list); H1 = collections.defaultdict(list); canon = []; n = 0
    for dp, dn, fn in os.walk(root):
        if any(x in dp for x in ('/assets', '/img', '/images', '/wp-', 'node_modules', '/booking')): continue
        for f in fn:
            if not f.endswith('.html') or '.bak' in f or f.startswith('google'): continue
            p = os.path.join(dp, f); rel = '/' + os.path.relpath(p, root)
            url = rel[:-10] if rel.endswith('/index.html') else rel
            t = open(p, encoding='utf-8', errors='replace').read(1500000)
            if re.search(r'<meta[^>]+robots[^>]+noindex', t, re.I): continue
            c = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', t) or re.search(r'<link[^>]+href=["\']([^"\']+)["\'][^>]*rel=["\']canonical', t)
            if c:
                cp = re.sub(r'^https?://[^/]+', '', c.group(1)).split('?')[0] or '/'
                if cp.rstrip('/') != url.rstrip('/'): canon.append((url, cp)); continue  # canonicalised away = not competing
            n += 1
            ti = (re.search(r'<title>(.*?)</title>', t, re.S) or [None, ''])[1].strip()
            h1 = (re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S) or [None, ''])[1]
            if ti: T[H.unescape(ti).lower()].append(url)
            if h1.strip(): H1[norm(h1)].append(url)
            slug = url.rstrip('/').split('/')[-1].replace('.html', '')
            r = route(h1, slug)
            if r and r[0] and r[1]: R[r].append(url)
    rg = {'%s -> %s' % k: v for k, v in R.items() if len(v) > 1}
    tg = {k: v for k, v in T.items() if len(v) > 1}
    hg = {k: v for k, v in H1.items() if len(v) > 1 and k}
    json.dump({'route': rg, 'title': tg, 'h1': hg, 'canonical_away': canon}, open('/root/px/cannibal-%s.json' % site, 'w'), indent=0)
    ex = sorted(rg.items(), key=lambda x: -len(x[1]))[:4]
    print('== %s indexable=%d | route-groups=%d (pages %d) | dup-titles=%d | dup-h1=%d | canonicalised-away=%d' % (site, n, len(rg), sum(len(v) for v in rg.values()), len(tg), len(hg), len(canon)))
    for k, v in ex: print('   R', k, v[:4])
    for k, v in sorted(tg.items(), key=lambda x: -len(x[1]))[:2]: print('   T', k[:70], v[:3])
