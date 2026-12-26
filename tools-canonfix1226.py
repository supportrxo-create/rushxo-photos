#!/usr/bin/env python3
"""Fix route cannibalisation: for each same-route group (from /root/px/cannibal-<site>.json), ignoring
blog posts, language folders and hub folders, keep the strongest page (most words) as primary and point
the others' rel=canonical at it. Also fixes 'index | ...' titles from the H1, and broken /book.html links.
Usage: python3 canonfix.py [--apply]  Backups /root/px/canonfix1226/<site>/"""
import os, re, sys, json, shutil, html as H
SITES = {'glt': ('/docker/getlondontransfer/html', 'https://getlondontransfer.co.uk'), 'hlt': ('/docker/heathrowlicensedtaxis/html', 'https://heathrowlicensedtaxis.co.uk'),
 'lt247': ('/docker/lutontaxi247/html', 'https://lutontaxi247.com'), 'ltt': ('/docker/lutontaxitransfers/html', 'https://lutontaxitransfers.co.uk'),
 'gat': ('/docker/gatwick-airporttaxis/site', 'https://gatwick-airporttaxis.com'), 'wfc': ('/var/www/woodfordchauffeurcars.co.uk', 'https://woodfordchauffeurcars.co.uk'),
 'ban': ('/docker/banburytaxis/site', 'https://banburytaxis.com')}
APPLY = '--apply' in sys.argv
EXCL = re.compile(r'^/(blog|de|zh|es|fr|it|ar|ja|pt|intl|areas-we-cover|airports|long-distance-taxis|guides?)/')
def fpath(root, url):
    for c in (url, url.rstrip('/') + '/index.html', url + 'index.html'):
        p = os.path.join(root, c.lstrip('/'))
        if os.path.isfile(p): return p
def words(t): return len(re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)\b.*?</\1>', '', t, flags=re.S)).split())
def save(site, root, p, t):
    b = os.path.join('/root/px/canonfix1226', site, os.path.relpath(p, root)); os.makedirs(os.path.dirname(b), exist_ok=True)
    if not os.path.exists(b): shutil.copy2(p, b)
    open(p, 'w', encoding='utf-8').write(t)
def set_canon(t, href):
    tag = '<link rel="canonical" href="%s">' % href
    if re.search(r'<link[^>]+rel=["\']canonical["\'][^>]*>', t): return re.sub(r'<link[^>]+rel=["\']canonical["\'][^>]*>', tag, t, count=1)
    return t.replace('</head>', tag + '</head>', 1)
for site, (root, base) in SITES.items():
    jf = '/root/px/cannibal-%s.json' % site
    if not os.path.exists(jf): continue
    J = json.load(open(jf)); groups = fixed = titles = books = 0; ex = []
    for k, urls in J['route'].items():
        cand = [u for u in urls if not EXCL.match(u)]
        if len(cand) < 2: continue
        pages = [(u, fpath(root, u)) for u in cand]; pages = [(u, p) for u, p in pages if p]
        if len(pages) < 2: continue
        scored = sorted(pages, key=lambda x: -words(open(x[1], encoding='utf-8', errors='replace').read()))
        prim = scored[0][0]; groups += 1
        if len(ex) < 4: ex.append((prim, [u for u, _ in scored[1:]]))
        for u, p in scored[1:]:
            t = open(p, encoding='utf-8', errors='replace').read(); t2 = set_canon(t, base + prim)
            if t2 != t:
                fixed += 1
                if APPLY: save(site, root, p, t2)
    # index titles + broken /book.html
    book = next((c for c in ('/booking/', '/booking.html', '/book/', '/quote/', '/contact/') if fpath(root, c)), None)
    for dp, dn, fn in os.walk(root):
        if any(x in dp for x in ('/assets', '/img', '/images', '/wp-', 'node_modules')): continue
        for f in fn:
            if not f.endswith('.html') or '.bak' in f: continue
            p = os.path.join(dp, f); t = open(p, encoding='utf-8', errors='replace').read(); t2 = t
            m = re.search(r'<title>\s*index\s*\|([^<]*)</title>', t, re.I)
            h1 = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
            if m and h1:
                t2 = t2.replace(m.group(0), '<title>%s |%s</title>' % (H.escape(H.unescape(re.sub(r'<[^>]+>', '', h1.group(1)).strip()), quote=False), m.group(1)), 1); titles += 1
            if book and not fpath(root, '/book.html') and re.search(r'href=["\']/book\.html', t2):
                t2 = re.sub(r'href=(["\'])/book\.html', r'href=\1' + book, t2); books += 1
            if t2 != t and APPLY: save(site, root, p, t2)
    print('%s groups=%d canonicalised=%d titlesfixed=%d bookfixed=%d(->%s) %s' % (site, groups, fixed, titles, books, book, 'APPLIED' if APPLY else 'DRY'))
    for e in ex: print('   keep', e[0], '<-', e[1][:3])
