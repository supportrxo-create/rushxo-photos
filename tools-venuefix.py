#!/usr/bin/env python3
"""venuefix: tidy generated profile headings on venue/hotel/airport pages.
'Popular places in Kenilworth Road' -> 'Popular places near Kenilworth Road', 'Getting around X' -> 'Getting to X',
'Pickup points in X' -> 'Pickup points at X', etc., only when X is a venue-type name; and a second
'Local tips for X' heading on a page becomes 'More local tips for X'. Headings only; no other text touched.
Usage: python3 venuefix.py [--apply]   Backups: /root/px/venuefix/<site>/
"""
import os, re, sys, shutil
APPLY = '--apply' in sys.argv[1:]
SITES = {'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html', 'lt247': '/docker/lutontaxi247/html',
         'ltt': '/docker/lutontaxitransfers/html', 'gat': '/docker/gatwick-airporttaxis/site'}
VENUE = re.compile(r"\b(Stadium|Ground|Road|Park|Arena|Museum|Theatres?|Theatreland|Opera House|Academy|Cathedral|Abbey|Castle|College|"
                   r"University|School of Economics|Holloway|Hotel|Airport|Terminal|Port|Station|Racecourse|Racecourses|Circuit|Studios?|Studio Tour|"
                   r"Show|Centre|ExCeL|Olympia|Eye|Drumsheds|Roundhouse|Glyndebourne|Claridge|Caf[eé] Royal|Kimpton|Mandarin Oriental|Hoxton|"
                   r"The Ned|Corinthia|Langham|Savoy|Ritz|Dorchester|Connaught|Waldorf|Marriott|Hilton|Shangri-La|Four Seasons|Stoop|Lord'?s|"
                   r"Wembley Stadium|The O2|O2 Arena|Village|Outlet|Market|Bridge|Bletchley Park|Schiphol|Malpensa|Barajas|Champs)\b")
RULES = [('Getting around ', 'Getting to '), ('Pickup points in ', 'Pickup points at '), ('Drop-off points in ', 'Drop-off points at '),
         ('Popular places in ', 'Popular places near '), ('Schools and universities in ', 'Schools and universities near '),
         ('Shopping in ', 'Shopping near '), ('Events and busy days in ', 'Events and busy days at '),
         ('Parking and waiting in ', 'Parking and waiting at '), ('Accessibility and stopping rules in ', 'Accessibility and stopping rules at ')]
HOTELS = re.compile(r'(<h2[^>]*>)Hotels in (.+?) we serve(</h2>)')
tot = {}
for site, root in SITES.items():
    n = 0
    for dp, dn, fn in os.walk(root):
        if any(x in dp for x in ('/assets', '/img', '/images', '/wp-')): continue
        for f in fn:
            if not f.endswith('.html') or '.bak' in f: continue
            p = os.path.join(dp, f)
            t0 = t = open(p, encoding='utf-8', errors='replace').read()
            if not re.search(r'orig10|hub10|hubfrom10|deep10', t): continue
            for a, b in RULES:
                t = re.sub(r'(<h2[^>]*>)' + re.escape(a) + r'([^<]+)(</h2>)',
                           lambda m: m.group(1) + (b if VENUE.search(m.group(2)) else a) + m.group(2) + m.group(3), t)
            t = HOTELS.sub(lambda m: m.group(1) + ('Hotels near %s we serve' if VENUE.search(m.group(2)) else 'Hotels in %s we serve') % m.group(2) + m.group(3), t)
            seen = {}
            def lt(m):
                k = m.group(2); seen[k] = seen.get(k, 0) + 1
                return m.group(1) + ('More local tips for ' if seen[k] > 1 else 'Local tips for ') + k + m.group(3)
            t = re.sub(r'(<h2[^>]*>)Local tips for ([^<]+)(</h2>)', lt, t)
            if t != t0:
                n += 1
                if APPLY:
                    bp = os.path.join('/root/px/venuefix', site, os.path.relpath(p, root)); os.makedirs(os.path.dirname(bp), exist_ok=True)
                    if not os.path.exists(bp): shutil.copy2(p, bp)
                    open(p, 'w', encoding='utf-8').write(t)
                elif n <= 3: print('WOULD', site, os.path.relpath(p, root))
    tot[site] = n
print('venuefix', tot, 'APPLIED' if APPLY else 'DRY')
