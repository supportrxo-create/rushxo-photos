#!/usr/bin/env python3
# duptitle1226: per site, find indexable pages sharing the same <title> (true cannibalisation candidates).
import os, re, collections
SITES = {'lt247': '/docker/lutontaxi247/html', 'ltt': '/docker/lutontaxitransfers/html', 'gat': '/docker/gatwick-airporttaxis/site',
         'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html', 'ath': '/docker/airporttaxihire/site',
         'banb': '/docker/banburytaxis/site', 'don': '/docker/taxidoncaster/site', 'wfc': '/var/www/woodfordchauffeurcars.co.uk'}
for k, root in SITES.items():
    d = collections.defaultdict(list)
    for dp, dn, fn in os.walk(root):
        dn[:] = [x for x in dn if not x.startswith(('.', '_retired', 'assets', 'img', 'css', 'js', 'amp'))]
        for f in fn:
            if not f.endswith('.html') or '.bak' in f: continue
            p = os.path.join(dp, f); h = open(p, encoding="utf-8", errors="ignore").read()
            if re.search(r'name="robots"[^>]*noindex', h) or 'http-equiv="refresh"' in h: continue
            m = re.search(r'<title>(.*?)</title>', h, re.S)
            c = re.search(r'rel="canonical" href="https?://[^/]+(/[^"]*)"', h)
            rel = '/' + os.path.relpath(p, root).replace('index.html', '')
            if c and c.group(1) not in (rel, rel.replace('.html', '')): continue  # already canonicalised elsewhere
            if m: d[re.sub(r'\s+', ' ', m.group(1)).strip().lower()].append(rel)
    dup = {t: v for t, v in d.items() if len(v) > 1}
    print(f'## {k} duplicate-title groups: {len(dup)}, pages: {sum(len(v) for v in dup.values())}')
    for t, v in list(dup.items())[:6]: print('  ', t[:70], '|', ' , '.join(v[:3]))
