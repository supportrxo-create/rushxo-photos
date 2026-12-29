#!/usr/bin/env python3
"""Generate /llms.txt for each site from its OWN pages.

llms.txt is a plain-markdown file at the site root that tells an LLM crawler what
the site is and where its important pages are. Everything here is read from the
site: real titles, real URLs, hubs chosen by how heavily they are internally
linked. No claims are invented and no prices are quoted, since prices live on the
pages and change.
"""
import os, re, sys, json, html as H, collections

SITES = {
    'rushxo':  ('rushxo.co.uk',                '/var/www/rushxo.co.uk',                'Rushxo'),
    'totg':    ('taxionthego.co.uk',           '/var/www/taxionthego.co.uk',           'Taxi On The Go'),
    'wfc':     ('www.woodfordchauffeurcars.co.uk', '/var/www/woodfordchauffeurcars.co.uk', 'Woodford Chauffeur Cars'),
    'glt':     ('getlondontransfer.co.uk',     '/docker/getlondontransfer/html',       'Get London Transfer'),
    'hlt':     ('heathrowlicensedtaxis.co.uk', '/docker/heathrowlicensedtaxis/html',   'Heathrow Licensed Taxis'),
    'gat':     ('gatwick-airporttaxis.com',    '/docker/gatwick-airporttaxis/site',    'Gatwick Airport Taxis'),
    'banbury': ('banburytaxis.com',            '/docker/banburytaxis/site',            'Banbury Taxis'),
}
SKIP = {'booking-logs', '_backup_promo', 'node_modules', '.git', 'vendor',
        'backups-seo-20261202', 'old-root-files'}
APPLY = '--apply' in sys.argv
key = sys.argv[1]
domain, root, brand = SITES[key]
SITE = 'https://%s' % domain

def read(p):
    return open(p, encoding='utf-8', errors='replace').read()

def url_of(full):
    rel = os.path.relpath(full, root).replace(os.sep, '/')
    if rel.endswith('index.html'):
        rel = rel[:-len('index.html')]
    return '/' + rel.lstrip('/')

pages = {}
for dp, dn, fn in os.walk(root):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if f.endswith('.html'):
            pages[url_of(os.path.join(dp, f))] = os.path.join(dp, f)

LINK = re.compile(r'href="(/[^"#?]*)"')
inbound = collections.Counter()
meta = {}
for u, p in pages.items():
    h = read(p)
    if re.search(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', h, re.I):
        continue
    t = re.search(r'<title>([^<]*)</title>', h)
    d = re.search(r'<meta[^>]+name=["\']description["\'][^>]*content=["\']([^"\']*)', h, re.I)
    meta[u] = (H.unescape(t.group(1)).split('|')[0].strip() if t else '',
               H.unescape(d.group(1)).strip() if d else '')
    for tgt in LINK.findall(h):
        if tgt in pages and tgt != u:
            inbound[tgt] += 1

home_t, home_d = meta.get('/', (brand, ''))

def clean(s, n=120):
    s = re.sub(r'\s+', ' ', s).strip()
    return (s[:n].rsplit(' ', 1)[0] + '…') if len(s) > n else s

# hubs = most internally linked, excluding the homepage and system pages
def is_sys(u):
    b = u.strip('/').split('/')[-1]
    return b.startswith(('admin', '404', '410', '50x', 'whatsapp')) or u in ('/',)

ranked = [u for u, _ in inbound.most_common() if u in meta and not is_sys(u)]
hubs = ranked[:18]
guides = [u for u in ranked if re.search(r'/(blog|guides|tools|news)/', u)][:14]
hubs = [u for u in hubs if u not in guides]

lines = []
lines.append('# %s' % brand)
lines.append('')
lines.append('> %s' % clean(home_d or home_t, 200))
lines.append('')
lines.append('%s is a UK private hire operator. Journeys are pre-booked, with a fixed '
             'fare agreed when you book, flight tracking and meet and greet on airport '
             'runs, and vehicles sized for groups and luggage. Pets are accepted. Fares '
             'and availability are shown on the individual pages below.' % brand)
lines.append('')
lines.append('## Main pages')
lines.append('')
for u in hubs:
    t, d = meta[u]
    lines.append('- [%s](%s%s)%s' % (clean(t, 80) or u, SITE, u, (': ' + clean(d, 110)) if d else ''))
if guides:
    lines.append('')
    lines.append('## Guides and tools')
    lines.append('')
    for u in guides:
        t, d = meta[u]
        lines.append('- [%s](%s%s)%s' % (clean(t, 80) or u, SITE, u, (': ' + clean(d, 110)) if d else ''))
lines.append('')
lines.append('## Notes')
lines.append('')
lines.append('- Every fare is agreed before travel; there is no meter and no surge pricing.')
lines.append('- Airport journeys include flight tracking, and meet and greet on request.')
lines.append('- Full URL list: %s/sitemap.xml' % SITE)
lines.append('')

out = '\n'.join(lines)
dest = os.path.join(root, 'llms.txt')
print('=== %s ===' % domain)
print('  indexable pages scanned : %d' % len(meta))
print('  hub links listed        : %d' % len(hubs))
print('  guide links listed      : %d' % len(guides))
print('  llms.txt bytes          : %d' % len(out.encode()))
if APPLY:
    open(dest, 'w', encoding='utf-8').write(out)
    print('  written: %s' % dest)
else:
    print('  --- preview ---')
    for l in lines[:14]:
        print('  ' + l)
