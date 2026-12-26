#!/usr/bin/env python3
"""Read-only: which sitemap URLs can be reached by following links from the homepage, and how deep.
Usage: python3 tools-reach1226.py tg|glt|wfc|rx [out.json]"""
import os, re, sys, glob, json, collections
from urllib.parse import urljoin, urlparse
SITES = {
 'tg':  (['/docker/taxionthego/html', '/var/www/taxionthego.co.uk'], 'taxionthego.co.uk', True),
 'glt': (['/docker/getlondontransfer/html'], 'getlondontransfer.co.uk', False),
 'wfc': (['/var/www/woodfordchauffeurcars.co.uk'], 'www.woodfordchauffeurcars.co.uk', False),
 'rx':  (['/var/www/rushxo.co.uk'], 'rushxo.co.uk', False)}
site = sys.argv[1]; ROOTS, HOST, EXTLESS = SITES[site]
def rd(f): return open(f, encoding='utf-8', errors='replace').read()
def fileof(p):
    for r in ROOTS:
        for c in ([r + p + 'index.html'] if p.endswith('/') else [r + p, r + p + '.html', r + p + '/index.html']):
            if os.path.isfile(c): return c
def norm(p):
    p = p.split('#')[0].split('?')[0] or '/'
    if EXTLESS and p.endswith('.html'): p = p[:-5]
    if p.endswith('/index'): p = p[:-5]
    return p
# sitemap urls
sm_files = []
for r in ROOTS:
    sm_files += glob.glob(r + '/sitemap*.xml')
rb = fileof('/robots.txt')
SM = set(); seen_sm = set()
queue = [urlparse(u).path for u in (re.findall(r'(?im)^sitemap:\s*(\S+)', rd(rb)) if rb else [])] + ['/' + os.path.basename(f) for f in sm_files]
while queue:
    s = queue.pop()
    if s in seen_sm: continue
    seen_sm.add(s); f = fileof(s)
    if not f: continue
    for u in re.findall(r'<loc>\s*([^<]+?)\s*</loc>', rd(f)):
        p = urlparse(u).path
        (queue.append(p) if p.endswith('.xml') else SM.add(norm(p)))
# BFS
depth = {'/': 0}; q = collections.deque(['/']); inlinks = collections.Counter()
while q:
    p = q.popleft(); f = fileof(p)
    if not f or not f.endswith('.html'): continue
    h = rd(f)
    for href in set(re.findall(r'<a\b[^>]*href="([^"]+)"', h)):
        u = urlparse(urljoin('https://' + HOST + p, href))
        if u.netloc not in (HOST, 'www.' + HOST, HOST.replace('www.', '')) or u.scheme not in ('http', 'https'): continue
        n = norm(u.path)
        inlinks[n] += 1
        if n not in depth:
            depth[n] = depth[p] + 1; q.append(n)
reach = set(depth)
un = sorted(SM - reach)
dd = collections.Counter(min(depth[p], 9) for p in SM & reach)
print(site, 'sitemap urls', len(SM), '| reachable', len(SM & reach), '| NOT reachable', len(un))
print('depth of reachable sitemap urls:', sorted(dd.items()))
print('unreachable sample:', un[:15])
pat = collections.Counter()
for p in un:
    s = p.rstrip('/').split('/')[-1].replace('.html', '')
    parts = s.split('-to-')
    pat[(p.rsplit('/', 1)[0] + '/', re.sub(r'-(taxi|transfers?|airport-taxi)$', '', parts[0]) if len(parts) == 2 else 'single')] += 1
print('unreachable by folder/origin:', pat.most_common(30))
if len(sys.argv) > 2:
    json.dump({'unreachable': un, 'depth': {p: depth[p] for p in SM & reach}}, open(sys.argv[2], 'w'))
