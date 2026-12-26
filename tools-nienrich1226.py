#!/usr/bin/env python3
"""Inject DeepSeek route-knowledge blocks into the not-indexed pages of
WFC / AirportTaxiHire / BanburyTaxis (GSC crawled- and discovered-not-indexed
lists, 2026-12-26). Replaces the generic enrich1225 boilerplate that was
stripped from WFC the same day.

Content: ds1226/*.json in the repo, merged (slug -> {p1,p2,q,a}).
Marker <!--ds1226--> guards reruns. Also adds a self-referencing canonical
when a page has none. Dry run by default; --apply writes.
Backups to /root/px/nienrich1226/<site>/.
"""
import sys, os, re, json, glob, shutil, html as H

APPLY = '--apply' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
BAK = '/root/px/nienrich1226'
MARK = '<!--ds1226-->'

DATA = {}
for f in sorted(glob.glob(os.path.join(HERE, 'ds1226', '*.json'))):
    DATA.update(json.load(open(f, encoding='utf-8')))
print('content entries', len(DATA))

SITES = {
 'wfc':  dict(root='/var/www/woodfordchauffeurcars.co.uk', base='https://www.woodfordchauffeurcars.co.uk', accent='#c9a650', suffix='.html'),
 'ath':  dict(root='/docker/airporttaxihire/site',          base='https://airporttaxihire.com',             accent='#f97316', suffix='/'),
 'banb': dict(root='/docker/banburytaxis/site',             base='https://banburytaxis.com',                accent='#e5a040', suffix='/'),
}

def pretty(slug):
    s = slug.replace('-', ' ')
    s = re.sub(r'\btaxi\b|\btransfer(s)?\b', '', s).strip()
    s = re.sub(r'\s+', ' ', s)
    t = s.title().replace(' To ', ' to ').replace(' Upon ', '-upon-')
    return t

def block(site, slug, d):
    a = SITES[site]['accent']
    t = pretty(slug)
    return (MARK +
      '<section style="max-width:860px;margin:1.6rem auto;padding:0 1.3rem">' +
      '<h2 style="color:%s;font-size:1.15rem">On the road: %s</h2>' % (a, H.escape(t)) +
      '<p>%s</p>' % H.escape(d['p1']) +
      '<h2 style="color:%s;font-size:1.15rem">Pickup and drop-off</h2>' % a +
      '<p>%s</p>' % H.escape(d['p2']) +
      '<h3 style="color:%s;font-size:1.02rem">%s</h3>' % (a, H.escape(d['q'])) +
      '<p>%s</p>' % H.escape(d['a']) +
      '</section>')

def find_file(root, slug):
    for c in (os.path.join(root, slug + '.html'), os.path.join(root, slug, 'index.html')):
        if os.path.exists(c):
            return c
    return None

# slug -> site assignment comes from which queue list it was on
ASSIGN_FILE = os.path.join(HERE, 'ds1226', 'assign.json')
ASSIGN = json.load(open(ASSIGN_FILE, encoding='utf-8'))

done = skip = miss = canon_added = 0
for slug, d in sorted(DATA.items()):
    site = ASSIGN.get(slug)
    if not site:
        print('UNASSIGNED', slug); continue
    cfg = SITES[site]
    f = find_file(cfg['root'], slug)
    if not f:
        print('NOFILE', site, slug); miss += 1; continue
    txt = open(f, encoding='utf-8', errors='replace').read()
    if MARK in txt:
        skip += 1; continue
    if '</body>' not in txt:
        print('NOBODY', f); miss += 1; continue
    add = block(site, slug, d)
    new = txt.replace('</body>', add + '</body>', 1)
    if 'rel="canonical"' not in new and "rel='canonical'" not in new:
        url = cfg['base'] + '/' + slug + cfg['suffix']
        if site == 'wfc':
            url = cfg['base'] + '/' + slug + '.html'
        new = new.replace('</head>', '<link rel="canonical" href="%s">\n</head>' % url, 1)
        canon_added += 1
    if APPLY:
        bdir = os.path.join(BAK, site); os.makedirs(bdir, exist_ok=True)
        b = os.path.join(bdir, slug.replace('/', '_') + '.html')
        if not os.path.exists(b):
            shutil.copy2(f, b)
        open(f, 'w', encoding='utf-8').write(new)
    done += 1
print('enriched', done, 'already', skip, 'missing', miss, 'canonical-added', canon_added,
      'APPLIED' if APPLY else 'DRY')
