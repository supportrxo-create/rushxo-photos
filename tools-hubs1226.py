#!/usr/bin/env python3
# hubs1226: hub-and-spoke internal linking for WFC / ATH / Banbury.
# - Each route page gets a "More routes" block (marker relhub1226): link to its hub + 4 sibling routes.
# - Each hub page gets a full directory of its group's routes (marker hubidx1226).
# - Homepage gets links to any hubs it doesn't already link (marker hubhome1226).
# Dry run by default; --apply writes. Backups to /root/px/hubs1226/<site>/.
import os, re, sys, glob, shutil

APPLY = '--apply' in sys.argv
BK = '/root/px/hubs1226'

SITES = {
    'wfc':  {'root': '/var/www/woodfordchauffeurcars.co.uk', 'accent': '#c9a650', 'flat': True},
    'ath':  {'root': '/docker/airporttaxihire/site',         'accent': '#f97316', 'flat': False},
    'banb': {'root': '/docker/banburytaxis/site',            'accent': '#e5a040', 'flat': False},
}

# hubkey -> (url, label, relative file path)
HUBS = {
 'wfc': {
   'heathrow':    ('/heathrow-airport-chauffeur.html',    'Heathrow transfers',          'heathrow-airport-chauffeur.html'),
   'gatwick':     ('/gatwick-airport-chauffeur.html',     'Gatwick transfers',           'gatwick-airport-chauffeur.html'),
   'stansted':    ('/stansted-airport-chauffeur.html',    'Stansted transfers',          'stansted-airport-chauffeur.html'),
   'luton':       ('/luton-airport-chauffeur.html',       'Luton transfers',             'luton-airport-chauffeur.html'),
   'london-city': ('/london-city-airport-chauffeur.html', 'London City transfers',       'london-city-airport-chauffeur.html'),
   'cruise':      ('/southampton-cruise-transfers.html',  'Southampton cruise transfers','southampton-cruise-transfers.html'),
   'other':       ('/site-index.html',                    'routes A to Z',               'site-index.html'),
 },
 'ath': {
   'heathrow':    ('/heathrow-airport-taxi/',    'Heathrow taxi routes',    'heathrow-airport-taxi/index.html'),
   'gatwick':     ('/gatwick-airport-taxi/',     'Gatwick taxi routes',     'gatwick-airport-taxi/index.html'),
   'stansted':    ('/stansted-airport-taxi/',    'Stansted taxi routes',    'stansted-airport-taxi/index.html'),
   'luton':       ('/luton-airport-taxi/',       'Luton taxi routes',       'luton-airport-taxi/index.html'),
   'london-city': ('/london-city-airport-taxi/', 'London City taxi routes', 'london-city-airport-taxi/index.html'),
   'other':       ('/airport-transfers/',        'airport transfer routes', 'airport-transfers/index.html'),
 },
 'banb': {
   'airports': ('/airports/', 'airport transfer routes', 'airports/index.html'),
   'routes':   ('/routes/',   'taxi routes',             'routes/index.html'),
 },
}

AIRP = ('heathrow-', 'gatwick-', 'stansted-', 'luton-')

def group(site, s):
    if site == 'wfc':
        for k in ('london-city', 'heathrow', 'gatwick', 'stansted', 'luton'):
            if k in s: return k
        if 'southampton' in s or 'cruise' in s: return 'cruise'
        return 'other'
    if site == 'ath':
        if s.startswith('london-city-'): return 'london-city'
        for k in ('heathrow', 'gatwick', 'stansted', 'luton'):
            if s.startswith(k + '-'): return k
        return 'other'
    if ('airport' in s) or ('cruise' in s) or s.startswith(AIRP): return 'airports'
    return 'routes'

def routes(site, root):
    out = []
    if site == 'wfc':
        for f in sorted(glob.glob(os.path.join(root, '*-to-*.html'))):
            out.append(os.path.basename(f)[:-5])
        return out
    for d in sorted(os.listdir(root)):
        p = os.path.join(root, d)
        if not os.path.isdir(p) or not os.path.exists(os.path.join(p, 'index.html')): continue
        if d in ('airports', 'routes') or d.endswith('-airport-taxi') or d == 'airport-transfers': continue
        if site == 'ath' and ('-to-' in d or d == 'which-london-airport'): out.append(d)
        elif site == 'banb' and ('-to-' in d or d.endswith('-airport-transfers') or d.endswith('-taxi')): out.append(d)
    return out

def title(s):
    t = s.replace('-', ' ').title()
    for a, b in ((' To ', ' to '), (' Nec ', ' NEC '), ('Qeii', 'QEII'), (' And ', ' and '), (' Upon ', ' upon ')):
        t = t.replace(a, b)
    return t

def url(site, s):
    return '/' + s + ('.html' if SITES[site]['flat'] else '/')

def read(p):
    return open(p, encoding='utf-8', errors='surrogateescape').read()

def save(site, p, html):
    bdir = os.path.join(BK, site); os.makedirs(bdir, exist_ok=True)
    b = os.path.join(bdir, os.path.basename(os.path.dirname(p)) + '-' + os.path.basename(p) if not SITES[site]['flat'] else os.path.basename(p))
    if not os.path.exists(b): shutil.copy2(p, b)
    open(p, 'w', encoding='utf-8', errors='surrogateescape').write(html)

def inject(html, block):
    if '</body>' not in html: return None
    return html.replace('</body>', block + '\n</body>', 1)

tot = {'rel': 0, 'hub': 0, 'home': 0, 'skip': 0, 'nofile': 0}
for site, cfg in SITES.items():
    root, acc = cfg['root'], cfg['accent']
    rs = routes(site, root)
    groups = {}
    for s in rs: groups.setdefault(group(site, s), []).append(s)
    print(f"[{site}] {len(rs)} route pages; groups: " + ', '.join(f"{k}={len(v)}" for k, v in sorted(groups.items())))
    # 1. related block on each route page
    for g, slugs in groups.items():
        hu, hl, _ = HUBS[site][g]
        n = len(slugs)
        for i, s in enumerate(slugs):
            p = os.path.join(root, s + '.html') if cfg['flat'] else os.path.join(root, s, 'index.html')
            if not os.path.exists(p): tot['nofile'] += 1; print('  NOFILE', s); continue
            html = read(p)
            if 'relhub1226' in html: tot['skip'] += 1; continue
            sibs = [slugs[(i + j) % n] for j in range(1, 5) if slugs[(i + j) % n] != s]
            links = ', '.join(f'<a href="{url(site, x)}">{title(x)}</a>' for x in sibs)
            block = (f'<!--relhub1226--><section style="max-width:860px;margin:1.6rem auto;padding:0 1.3rem">'
                     f'<h2 style="color:{acc};font-size:1.15rem">More routes</h2>'
                     f'<p>See all <a href="{hu}">{hl}</a>, or jump to a nearby route: {links}.</p></section>')
            out = inject(html, block)
            if out is None: print('  NOBODY', s); continue
            tot['rel'] += 1
            if APPLY: save(site, p, out)
    # 2. directory on each hub page
    for g, slugs in groups.items():
        hu, hl, hf = HUBS[site][g]
        p = os.path.join(root, hf)
        if not os.path.exists(p): tot['nofile'] += 1; print('  NOHUB', hf); continue
        html = read(p)
        if 'hubidx1226' in html: tot['skip'] += 1; continue
        lis = '\n'.join(f'<li><a href="{url(site, s)}">{title(s)}</a></li>' for s in slugs)
        block = (f'<!--hubidx1226--><section style="max-width:980px;margin:1.6rem auto;padding:0 1.3rem">'
                 f'<h2 style="color:{acc};font-size:1.15rem">All routes in this section</h2>'
                 f'<ul style="columns:2;column-gap:2rem;list-style:none;padding:0;line-height:1.9">{lis}</ul></section>')
        out = inject(html, block)
        if out is None: print('  NOBODY-HUB', hf); continue
        tot['hub'] += 1
        if APPLY: save(site, p, out)
    # 3. homepage links to hubs
    hp = os.path.join(root, 'index.html')
    if os.path.exists(hp):
        html = read(hp)
        if 'hubhome1226' not in html:
            missing = [(u, l) for k, (u, l, _) in HUBS[site].items() if k in groups and u not in html]
            if missing:
                links = ' &middot; '.join(f'<a href="{u}">{l.capitalize()}</a>' for u, l in missing)
                block = (f'<!--hubhome1226--><section style="max-width:860px;margin:1.6rem auto;padding:0 1.3rem">'
                         f'<h2 style="color:{acc};font-size:1.15rem">Browse our routes</h2><p>{links}</p></section>')
                out = inject(html, block)
                if out is not None:
                    tot['home'] += 1
                    if APPLY: save(site, hp, out)
print(f"rel-blocks {tot['rel']} hub-directories {tot['hub']} homepages {tot['home']} skipped {tot['skip']} missing {tot['nofile']} " + ('APPLIED' if APPLY else 'DRY'))
