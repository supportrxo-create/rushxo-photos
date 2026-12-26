#!/usr/bin/env python3
# dilaudit1226: per site, list the external domains and internal links that appear on many route pages
# (sitewide link blocks), plus links to retired pages and "Index" anchors.
import os, re, sys, random, collections
SITES = {'ath': '/docker/airporttaxihire/site', 'banb': '/docker/banburytaxis/site', 'gat': '/docker/gatwick-airporttaxis/site',
         'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html', 'lt247': '/docker/lutontaxi247/html',
         'ltt': '/docker/lutontaxitransfers/html', 'totg': '/docker/taxionthego/html', 'wfc': '/var/www/woodfordchauffeurcars.co.uk', 'don': '/docker/taxidoncaster/site'}
OWN = {'ath': 'airporttaxihire', 'banb': 'banburytaxis', 'gat': 'gatwick-airporttaxis', 'glt': 'getlondontransfer', 'hlt': 'heathrowlicensedtaxis',
       'lt247': 'lutontaxi247', 'ltt': 'lutontaxitransfers', 'totg': 'taxionthego', 'wfc': 'woodfordchauffeurcars', 'don': 'taxidoncaster'}
only = sys.argv[1].split(',') if len(sys.argv) > 1 else list(SITES)
random.seed(2)
for k in only:
    root = SITES[k]; ps = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(('.', 'assets', 'img', 'images', 'css', 'js', '_retired', 'wp-'))]
        ps += [os.path.join(dp, f) for f in fn if f.endswith('.html') and '.bak' not in f]
    smp = random.sample(ps, min(80, len(ps)))
    ext = collections.Counter(); intl = collections.Counter(); retired = idx = 0
    for p in smp:
        h = open(p, encoding='utf-8', errors='ignore').read()
        links = re.findall(r'<a\b[^>]*href="([^"#]+)"[^>]*>(.*?)</a>', h, re.S)
        seen_e = set(); seen_i = set()
        for href, txt in links:
            t = re.sub(r'<[^>]+>|\s+', ' ', txt).strip()[:40]
            if href.startswith('http') and OWN[k] not in href:
                seen_e.add(re.sub(r'^https?://(www\.)?', '', href).split('/')[0] + ' | ' + t)
            elif not href.startswith(('http', 'tel:', 'mailto:')):
                seen_i.add(href.split('?')[0] + ' | ' + t)
            if '_retired' in href: retired += 1
            if t.lower() == 'index': idx += 1
        ext.update(seen_e); intl.update(seen_i)
    n = len(smp)
    print(f'## {k} sample={n} retired_links={retired} index_anchors={idx}')
    print('  EXT on >=30% pages:', [f'{a} ({c})' for a, c in ext.most_common(40) if c >= 0.3 * n][:25])
    print('  INT on >=60% pages:', [f'{a} ({c})' for a, c in intl.most_common(80) if c >= 0.6 * n][:40])
