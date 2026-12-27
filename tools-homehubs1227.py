#!/usr/bin/env python3
"""homehubs1227: add a 'Browse every route' link block (own-site links only) to each site's home page, before the footer.
Usage: python3 homehubs1227.py [--apply]   Backups: /root/px/homehubs1227/<site>/index.html"""
import os, re, sys, shutil
APPLY = '--apply' in sys.argv[1:]
SITES = {'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html', 'lt247': '/docker/lutontaxi247/html',
         'ltt': '/docker/lutontaxitransfers/html', 'gat': '/docker/gatwick-airporttaxis/site', 'wfc': '/var/www/woodfordchauffeurcars.co.uk', 'ban': '/docker/banburytaxis/site'}
MARK = '<!--homehubs1227-->'
LINKS = [('All route hubs', '/hubs/'), ('London airports', '/hubs/london-airports/'), ('Southampton cruise', '/hubs/southampton-cruise/'),
         ('Cruise ports', '/hubs/cruise-ports/'), ('London stations', '/hubs/london-stations/'), ('London by area', '/hubs/london/'),
         ('Towns and cities', '/hubs/cities/'), ('Events in London', '/hubs/events-london/'), ('Events outside London', '/hubs/events-outside-london/')]
for s, r in SITES.items():
    p = os.path.join(r, 'index.html'); t = open(p, encoding='utf-8', errors='replace').read()
    if MARK in t: print(s, 'already'); continue
    ls = [(n, u) for n, u in LINKS if os.path.exists(os.path.join(r, u.strip('/'), 'index.html'))]
    blk = (MARK + '<section style="max-width:1120px;margin:28px auto;padding:0 20px"><h2 style="margin:0 0 10px">Browse every route</h2>'
           '<p style="line-height:2">%s</p></section>' % ' &middot; '.join('<a href="%s">%s</a>' % (u, n) for n, u in ls))
    m = t.rfind('</main>'); at = m if m > 0 else t.find('<footer')
    if at < 0: print(s, 'NOANCHOR'); continue
    print(s, 'links', len(ls), 'at', 'main' if m > 0 else 'footer')
    if APPLY:
        b = '/root/px/homehubs1227/%s' % s; os.makedirs(b, exist_ok=True)
        if not os.path.exists(b + '/index.html'): shutil.copy2(p, b + '/index.html')
        open(p, 'w', encoding='utf-8').write(t[:at] + blk + t[at:])
print('APPLIED' if APPLY else 'DRY')
