#!/usr/bin/env python3
# totgmap1227: map every Taxi On The Go page (all 3 roots) to the closest Get London Transfer page (like for like).
# Writes /root/px/totgmap.tsv  (totg_path \t glt_path \t how). Read only on the sites.
import os, re, difflib
ROOTS = ['/docker/taxionthego/html', '/var/www/taxionthego.co.uk', '/var/www/taxionthego.com']
G = '/docker/getlondontransfer/html'
glt = {}
for dp, dn, fn in os.walk(G):
    dn[:] = [d for d in dn if not d.startswith(('.', 'amp', 'assets', 'img', 'images'))]
    for f in fn:
        if f.endswith('.html') and '.bak' not in f and not f.startswith('_tmp'):
            rel = os.path.relpath(os.path.join(dp, f), G)
            glt[rel[:-5]] = rel
gkeys = list(glt)
MANUAL = {
 'index': '', 'book': 'booking.html', 'site-map': 'site-map.html', 'whatsapp': '', 'tools/currency-trip-cost-converter': '',
 'london-to-paris-door-to-door': 'eurostar-station-transfers.html', 'eurostar-st-pancras-transfers': 'eurostar-station-transfers.html',
 'paris-cdg-airport-transfers': 'paris-airport-transfer.html', 'paris-orly-airport-transfers': 'paris-airport-transfer.html',
 'milan-linate-airport-transfers': 'milan-airport-transfer.html', 'milan-malpensa-airport-transfers': 'milan-airport-transfer.html',
}
def norm(s):
    s = s.replace('south-east-london', 'london').replace('-transfers', '-transfer').replace('-taxis', '-taxi')
    return re.sub(r'-(taxi|transfer|cab|minicab)$', '', s)
gnorm = {}
for k in gkeys: gnorm.setdefault(norm(k), k)
HUBS = [('heathrow', 'heathrow-airport-transfers.html'), ('gatwick', 'gatwick-airport-transfers.html'), ('stansted', 'stansted-airport-transfers.html'),
        ('luton', 'luton-airport-transfers.html'), ('london-city', 'london-city-airport-transfers.html'), ('cruise', 'southampton-cruise-transfers.html'),
        ('southampton', 'southampton-cruise-transfers.html'), ('dover', 'southampton-cruise-transfers.html'), ('corporate', 'corporate.html'),
        ('minibus', 'luxury-minibus-hire-london.html'), ('chauffeur', 'chauffeur-hire-london.html'), ('airport', 'airport-transfers.html')]
rows = []; seen = set()
for root in ROOTS:
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(('.', 'taxionthego-booking', 'assets', 'img', 'images', 'css', 'js'))]
        for f in fn:
            if not f.endswith('.html') or '.bak' in f or f == '404.html': continue
            rel = os.path.relpath(os.path.join(dp, f), root)[:-5]
            if rel.endswith('/index'): rel = rel[:-6]
            if rel in seen: continue
            seen.add(rel); key = rel.split('/')[-1] if rel != 'index' else 'index'
            if rel in MANUAL: rows.append((rel, MANUAL[rel], 'manual')); continue
            if rel in glt: rows.append((rel, glt[rel], 'same')); continue
            n = norm(rel)
            if n in gnorm: rows.append((rel, glt[gnorm[n]], 'norm')); continue
            m = re.match(r'^(.+?)-to-(.+?)(?:-taxi|-transfers?|-cab)?$', key)
            hit = ''
            if m:
                a, b = m.group(1), m.group(2)
                bs = [b, re.sub(r'^the-', '', b), re.sub(r'-airport$', '', b), b + '-airport']
                for bb in bs:
                    for k in (a + '-to-' + bb, a + '-to-' + bb + '-taxi', a + '-to-' + bb + '-transfer'):
                        if k in glt: hit = glt[k]; break
                    if hit: break
                if hit: rows.append((rel, hit, 'route')); continue
                for bb in bs:
                    for k in (bb, bb + '-taxi', bb + '-transfers', bb + '-transfer', 'taxi-to-' + bb, bb + '-airport-transfers'):
                        if k in glt: hit = glt[k]; break
                    if hit: break
                if hit: rows.append((rel, hit, 'dest')); continue
            loc = re.sub(r'-(taxi|taxis|cabs?|minicabs?)$', '', key)
            for k in ('taxis-from-' + loc, loc + '-taxi', loc + '-area-taxi'):
                if k in glt: hit = glt[k]; break
            if hit: rows.append((rel, hit, 'area')); continue
            hub = next((h for k, h in HUBS if k in rel and os.path.exists(os.path.join(G, h))), '')
            rows.append((rel, hub, 'hub' if hub else 'home'))
with open('/root/px/totgmap.tsv', 'w') as fh:
    for r in rows: fh.write('\t'.join(r) + '\n')
from collections import Counter
print(Counter(r[2] for r in rows), len(rows))
for how in ('dest', 'area', 'hub', 'home'):
    for r in [x for x in rows if x[2] == how][:8]: print(how, r[0], '->', r[1] or '/')
