#!/usr/bin/env python3
# redir1227: for each transfer site, read every sitemap URL and request it (no redirect following).
# Reports any URL that does not return 200 (3xx with its Location, 4xx, 5xx). Read-only.
import re, sys, urllib.request, urllib.error, concurrent.futures as cf, os
SITES = {
 'lutontaxi247.co.uk': '/docker/lutontaxi247/html', 'lutontaxitransfers.co.uk': '/docker/lutontaxitransfers/html',
 'gatwick-airporttaxis.co.uk': '/docker/gatwick-airporttaxis/site', 'getlondontransfer.co.uk': '/docker/getlondontransfer/html',
 'heathrowlicensedtaxis.co.uk': '/docker/heathrowlicensedtaxis/html', 'airporttaxihire.co.uk': '/docker/airporttaxihire/site',
 'banburytaxis.co.uk': '/docker/banburytaxis/site', 'taxidoncaster.co.uk': '/docker/taxidoncaster/site',
 'taxionthego.com': '/docker/taxionthego/html', 'woodfordchauffeurcars.co.uk': '/var/www/woodfordchauffeurcars.co.uk',
}
only = sys.argv[1:] or list(SITES)
class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
op = urllib.request.build_opener(NoRedir)
def urls_for(root):
    out = set()
    for f in os.listdir(root):
        if f.startswith('sitemap') and f.endswith('.xml') or f in ('sitemap.xml',):
            try: x = open(os.path.join(root, f), encoding='utf-8', errors='ignore').read()
            except OSError: continue
            if '<sitemapindex' in x: continue
            out.update(re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', x))
    return sorted(out)
def check(u):
    try:
        r = op.open(urllib.request.Request(u, method='GET', headers={'User-Agent': 'Mozilla/5.0 redircheck'}), timeout=20)
        return u, r.status, ''
    except urllib.error.HTTPError as e:
        return u, e.code, e.headers.get('Location', '')
    except Exception as e:
        return u, 0, str(e)[:60]
for host in only:
    root = SITES[host]; us = urls_for(root)
    bad = []
    with cf.ThreadPoolExecutor(24) as ex:
        for u, c, loc in ex.map(check, us):
            if c != 200: bad.append((c, u, loc))
    print('== %s sitemap urls %d, not-200 %d' % (host, len(us), len(bad)))
    with open('/root/px/redir1227-%s.txt' % host, 'w') as fh:
        for b in bad: fh.write('%s\t%s\t%s\n' % b)
    for b in bad[:6]: print('  %s %s -> %s' % b)
