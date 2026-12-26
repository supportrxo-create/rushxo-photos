#!/usr/bin/env python3
"""Rebuild getlondontransfer sitemap.xml: only indexable, self-canonical, UK commercial pages
(airports, cruise ports, major stations, core service pages, airport<->town routes). Excludes suburb<->suburb
permutations, foreign folders, EU airports, noindex and canonicalised-away pages. lastmod = real file mtime.
Also writes /sitemap-pages.html (crawlable HTML index of the kept URLs) and links it from the footer.
Usage: python3 gltsitemap.py [--apply]   Backup: /root/px/gltsitemap1226/"""
import os, re, sys, shutil, time, html as H
R = '/docker/getlondontransfer/html'; B = 'https://getlondontransfer.co.uk'; APPLY = '--apply' in sys.argv
HUB = r'(heathrow|gatwick|stansted|luton|london-city|southend|airport|cruise|southampton|dover|tilbury|harwich|portsmouth|paddington|euston|kings-cross|st-pancras|victoria|waterloo|liverpool-street|london-bridge|6-8-seater|8-seater|mpv|minibus|child-seat|pet-friendly|us-visitors)'
CORE = {'index.html', 'about.html', 'contact.html', 'faq.html', 'fleet.html', 'our-fleet.html', 'reviews.html', 'corporate.html', 'all-routes.html'}
EXDIR = re.compile(r'^(ar|de|es|fr|it|zh|ja|pt|nl|pl|ru|tr|blog|assets|img|images|booking|newtour|admin)/')
EU = re.compile(r'(paris|milan|madrid|munich|frankfurt|brussels|amsterdam|geneva|dublin|zurich|barcelona|rome|beauvais|orly|cdg|disneyland)')
keep = []
for dp, dn, fn in os.walk(R):
    for f in fn:
        if not f.endswith('.html') or '.bak' in f or f.startswith('google') or f in ('404.html', 'sitemap-pages.html'): continue
        p = os.path.join(dp, f); rel = os.path.relpath(p, R)
        if EXDIR.match(rel) or EU.search(rel) or re.search(r'crl\d|-copy|test', rel): continue
        url = '/' + (rel[:-10] if rel.endswith('index.html') else rel)
        top = rel.split('/')[0]
        ok = rel in CORE or rel.startswith('areas-we-cover/') or re.search(HUB, rel)
        if not ok: continue
        t = open(p, encoding='utf-8', errors='replace').read(400000)
        if re.search(r'<meta[^>]+robots[^>]+noindex', t, re.I): continue
        c = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', t)
        if c and re.sub(r'^https?://[^/]+', '', c.group(1)).rstrip('/') != url.rstrip('/') and url != '/': continue
        if len(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)\b.*?</\1>', '', t, flags=re.S)).split()) < 250: continue
        ti = (re.search(r'<title>(.*?)</title>', t, re.S) or [None, url])[1].split('|')[0].strip()
        keep.append((url, time.strftime('%Y-%m-%d', time.gmtime(os.path.getmtime(p))), ti))
keep.sort(key=lambda x: (x[0] != '/', 'airport-transfer' not in x[0], x[0]))
xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n' % (B, H.escape(u), m) for u, m, _ in keep) + '</urlset>\n'
idx = open(os.path.join(R, 'index.html'), encoding='utf-8', errors='replace').read()
head = re.search(r'^(.*?<body[^>]*>)', idx, re.S).group(1)
head = re.sub(r'<title>.*?</title>', '<title>All transfer pages | Get London Transfer</title>', head, flags=re.S)
head = re.sub(r'<link[^>]+rel=["\']canonical["\'][^>]*>', '<link rel="canonical" href="%s/sitemap-pages.html">' % B, head)
head = re.sub(r'<script[^>]*ld\+json.*?</script>', '', head, flags=re.S)
groups = {}
for u, m, ti in keep:
    g = next((a for a in ('heathrow', 'gatwick', 'stansted', 'luton', 'london-city', 'southend', 'cruise') if a in u), 'other')
    groups.setdefault(g, []).append((u, ti))
names = {'heathrow': 'Heathrow transfers', 'gatwick': 'Gatwick transfers', 'stansted': 'Stansted transfers', 'luton': 'Luton transfers', 'london-city': 'London City Airport transfers', 'southend': 'Southend transfers', 'cruise': 'Cruise port transfers', 'other': 'Stations, areas and services'}
body = '<main style="max-width:1100px;margin:0 auto;padding:24px 20px"><h1>All Get London Transfer pages</h1>' + ''.join('<h2>%s</h2><ul style="columns:2;gap:24px">%s</ul>' % (names[g], ''.join('<li><a href="%s">%s</a></li>' % (H.escape(u), H.escape(ti)) for u, ti in groups[g])) for g in names if g in groups) + '</main></body></html>'
print('sitemap urls', len(keep), {k: len(v) for k, v in groups.items()})
if APPLY:
    os.makedirs('/root/px/gltsitemap1226', exist_ok=True)
    sm = os.path.join(R, 'sitemap.xml')
    if os.path.exists(sm) and not os.path.exists('/root/px/gltsitemap1226/sitemap.xml'): shutil.copy2(sm, '/root/px/gltsitemap1226/sitemap.xml')
    open(sm, 'w').write(xml); open(os.path.join(R, 'sitemap-pages.html'), 'w', encoding='utf-8').write(head + body)
    rb = os.path.join(R, 'robots.txt'); rt = open(rb).read() if os.path.exists(rb) else 'User-agent: *\nAllow: /\n'
    if 'Sitemap: %s/sitemap.xml' % B not in rt: open(rb, 'w').write(rt.rstrip() + '\nSitemap: %s/sitemap.xml\n' % B)
    n = 0
    for dp, dn, fn in os.walk(R):
        for f in fn:
            if not f.endswith('.html') or '.bak' in f: continue
            p = os.path.join(dp, f); t = open(p, encoding='utf-8', errors='replace').read()
            if 'sitemap-pages.html' in t or '</footer>' not in t: continue
            t = t.replace('</footer>', '<p style="text-align:center;margin:8px 0"><a href="/sitemap-pages.html">All transfer pages</a></p></footer>', 1)
            open(p, 'w', encoding='utf-8').write(t); n += 1
    print('APPLIED; footer link added to', n, 'pages')
