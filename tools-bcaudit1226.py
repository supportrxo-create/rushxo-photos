#!/usr/bin/env python3
# Audit breadcrumb/category structure on route pages per site.
import os, re, sys, json, collections
SITES = {'gat': '/docker/gatwick-airporttaxis/site', 'hlt': '/docker/heathrowlicensedtaxis/html',
         'lt247': '/docker/lutontaxi247/html', 'ltt': '/docker/lutontaxitransfers/html',
         'totg': '/docker/taxionthego/html', 'don': '/docker/taxidoncaster/site'}
for k, root in SITES.items():
    if sys.argv[1:] and k not in sys.argv[1]: continue
    c = collections.Counter(); ex = {}
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(('.', 'assets', 'wp-', 'img', 'images', 'css', 'js'))]
        for f in fn:
            if not f.endswith('.html') or '.bak' in f: continue
            p = os.path.join(dp, f); rel = p[len(root):]
            if not re.search(r'-to-', rel): continue
            h = open(p, encoding='utf-8', errors='ignore').read(400000)
            c['route'] += 1
            ld = re.search(r'"BreadcrumbList".*?"itemListElement"\s*:\s*\[(.*?)\]\s*}', h, re.S)
            if ld:
                n = len(re.findall(r'"position"', ld.group(1))); c[f'ld{n}'] += 1
                ex.setdefault(f'ld{n}', (rel, re.findall(r'"name"\s*:\s*"([^"]*)"', ld.group(1))))
            else: c['noLD'] += 1; ex.setdefault('noLD', rel)
            vis = re.search(r'<(nav|ol|div|p)[^>]*(breadcrumb|crumb|bc\b|bd)[^>]*>', h, re.I)
            c['vis' if vis else 'novis'] += 1
            if not vis: ex.setdefault('novis', rel)
    print(k, dict(c)); [print('   ', a, b) for a, b in ex.items()]
