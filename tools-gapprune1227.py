#!/usr/bin/env python3
"""gapprune1227: drop gap1227 pages that the live site redirects (the site already has a consolidated page for that pair).
Removes our file (marker checked), and its URL from created.txt, sitemap.xml and sitemap-gap1227.xml.  Usage: python3 gapprune1227.py --site=X [--apply]"""
import os, re, sys, subprocess
from urllib.parse import urlparse
ARGS = dict(a[2:].split('=', 1) if '=' in a else (a[2:], '1') for a in sys.argv[1:] if a.startswith('--'))
ROOTS = {'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html', 'gat': '/docker/gatwick-airporttaxis/site', 'totg': '/var/www/taxionthego.co.uk',
         'wfc': '/var/www/woodfordchauffeurcars.co.uk', 'ban': '/docker/banburytaxis/site', 'lt247': '/docker/lutontaxi247/html', 'ltt': '/docker/lutontaxitransfers/html'}
site = ARGS['site']; ROOT = ROOTS[site]; APPLY = 'apply' in ARGS
PASS = ARGS.get('pass', '')
cf = '/root/px/gap1227/%s%s/created.txt' % (site, '-' + PASS if PASS else '')
urls = open(cf).read().split()
drop = []
for u in urls:
    c = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code} %{redirect_url}', u + '?chk=1'], capture_output=True, text=True).stdout
    if not c.startswith('200'): drop.append(u); print('DROP', u, c)
for u in drop:
    p = urlparse(u).path.strip('/')
    for cand in (p + '.html', p + '/index.html', p):
        fp = os.path.join(ROOT, cand)
        if os.path.isfile(fp) and '<!--gap1227-->' in open(fp, encoding='utf-8', errors='replace').read():
            if APPLY:
                os.remove(fp)
                if fp.endswith('/index.html'):
                    try: os.rmdir(os.path.dirname(fp))
                    except OSError: pass
            break
if APPLY and drop:
    keep = [u for u in urls if u not in drop]; open(cf, 'w').write('\n'.join(keep))
    for sm in ('sitemap.xml', 'sitemap-gap1227.xml', 'sitemap-gap1227stn.xml'):
        f = os.path.join(ROOT, sm)
        if os.path.exists(f):
            s = open(f, encoding='utf-8').read()
            for u in drop: s = s.replace('<url><loc>%s</loc></url>\n' % u, '')
            open(f, 'w', encoding='utf-8').write(s)
print(site, 'checked', len(urls), 'dropped', len(drop), 'APPLIED' if APPLY else 'DRY')
