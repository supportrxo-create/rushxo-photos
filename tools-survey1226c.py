#!/usr/bin/env python3
"""Read-only survey of taxionthego + getlondontransfer for city hubs."""
import os, re, glob, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'data-cityhubs1226.json'), encoding='utf-8'))
S = {'tg': ['/docker/taxionthego/html', '/var/www/taxionthego.co.uk'], 'glt': ['/docker/getlondontransfer/html']}
def rd(p): return open(p, encoding='utf-8', errors='replace').read()
for site, roots in S.items():
    R = roots[0]
    print('=' * 20, site, roots)
    sms = sorted(set(glob.glob(R + '/sitemap*.xml')))
    rb = R + '/robots.txt'
    if os.path.isfile(rb):
        print('robots sitemaps:', re.findall(r'(?im)^sitemap:\s*(\S+)', rd(rb)))
    urls = []
    for sm in sms:
        u = re.findall(r'<loc>\s*([^<]+?)\s*</loc>', rd(sm))
        print(' ', os.path.basename(sm), len(u), u[:2])
        urls += [x for x in u if not x.endswith('.xml')]
    paths = sorted(set(re.sub(r'^https?://[^/]+', '', x) for x in urls))
    print('urls', len(paths), 'html-ending', sum(p.endswith('.html') for p in paths), 'slash', sum(p.endswith('/') for p in paths))
    def f_of(p):
        for r in roots:
            for c in ([r + p + 'index.html'] if p.endswith('/') else [r + p, r + p + '.html', r + p + '/index.html']):
                if os.path.isfile(c): return c
    miss = [p for p in paths if not f_of(p)]
    print('sitemap urls without file', len(miss), miss[:5])
    disk = set()
    for r in roots:
        for f in glob.glob(r + '/**/*.html', recursive=True):
            disk.add(f[len(r):])
    print('html files on disk', len(disk), '| cities/ exists', any(x.startswith('/cities/') for x in disk))
    st = lambda p: p.rstrip('/').split('/')[-1].replace('.html', '')
    org = collections.Counter(); towns = set()
    for p in paths:
        parts = st(p).split('-to-')
        if len(parts) == 2:
            for x in parts:
                towns.add(re.sub(r'-(taxi|taxis|transfers?|cab|chauffeur|airport-taxi|cruise-taxi)$', '', x))
            org[re.sub(r'-(taxi|transfers?)$', '', parts[0])] += 1
    print('route pages', sum(org.values()), 'top origins', org.most_common(40))
    hit = sorted(c for c in D if c in towns)
    print('towns with copy in data json', len(hit), hit)
    nocopy = sorted(t for t, n in org.items() if n >= 2 and t not in D)
    print('origins (>=2 routes) without copy', len(nocopy), nocopy[:80])
    for cand in ['/routes/index.html', '/all-routes.html', '/routes.html', '/heathrow-airport-transfers.html', '/index.html']:
        f = f_of(cand.replace('index.html', '')) if cand.endswith('index.html') and cand != '/index.html' else f_of(cand)
        if f:
            h = rd(f)
            print('shell?', cand, 'main:', '<main' in h, 'header:', re.findall(r'<header[^>]*>', h)[:1], 'canon:', re.findall(r'<link rel="canonical" href="[^"]*"', h)[:1])
    h = rd(f_of('/index.html'))
    nav = re.search(r'<(?:nav|header)[^>]*>.*?</(?:nav|header)>', h, re.S)
    print('home nav hrefs:', re.findall(r'href="([^"]+)"', nav.group(0))[:25] if nav else None)
    print('book links:', collections.Counter(re.findall(r'href="(/[^"]*(?:book|quote|contact)[^"]*)"', h)).most_common(5))
