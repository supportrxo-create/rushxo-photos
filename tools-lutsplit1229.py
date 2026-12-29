#!/usr/bin/env python3
"""Luton destination split: differential optimisation between lutontaxi247.com
(LT247) and lutontaxitransfers.co.uk (LTT). Each brand's OWNED destinations get
exact-match titles/H1/meta ("Taxi Luton to X - Fixed Price, Door-to-Door") on
its luton-to-X and X-to-luton pages; the other site's twin pages are left
untouched (no cross-canonical, no de-indexing - both companies stay live).
Ownership by geography + observed GSC strength. Undo: /root/px/lutsplit1229.jsonl"""
import os, re, json, sys

APPLY = '--apply' in sys.argv

LT247 = '/docker/lutontaxi247/html'
LTT = '/docker/lutontaxitransfers/html'

OWN = {
    LT247: ['london', 'birmingham', 'oxford', 'cambridge', 'manchester', 'leeds',
            'liverpool', 'nottingham', 'leicester', 'coventry', 'milton-keynes',
            'northampton', 'peterborough', 'sheffield', 'york', 'derby', 'stoke',
            'wolverhampton', 'bedford', 'st-albans', 'watford'],
    LTT: ['dover', 'southampton', 'portsmouth', 'salisbury', 'maidstone', 'andover',
          'brighton', 'canterbury', 'ashford', 'folkestone', 'hastings', 'eastbourne',
          'bournemouth', 'margate', 'ramsgate', 'chichester', 'worthing', 'winchester',
          'crewe', 'gravesend', 'tunbridge-wells', 'guildford', 'crawley'],
}
BRAND = {LT247: 'Luton Taxi 247', LTT: 'Luton Taxi Transfers'}

def pretty(slug):
    sp = {'milton-keynes': 'Milton Keynes', 'st-albans': 'St Albans',
          'tunbridge-wells': 'Tunbridge Wells'}
    return sp.get(slug, slug.replace('-', ' ').title())

undo = open('/root/px/lutsplit1229.jsonl', 'w') if APPLY else None
tot = 0
for root, dests in OWN.items():
    n = 0
    for dest in dests:
        dn = pretty(dest)
        for d, a, b in ((f'luton-to-{dest}-taxi', 'Luton', dn),
                        (f'{dest}-to-luton-taxi', dn, 'Luton')):
            p = os.path.join(root, d, 'index.html')
            if not os.path.isfile(p):
                continue
            s = open(p, encoding='utf-8').read()
            orig = s
            new_title = f'Taxi {a} to {b} &#8212; Fixed Price, Door-to-Door | {BRAND[root]}'
            new_h1 = f'Taxi {a} to {b} &#8212; fixed price, door-to-door'
            new_desc = (f'Fixed-price taxi from {a} to {b}. One price per car, '
                        f'pre-booked and door-to-door, any hour. Free quote in seconds.')
            tm = re.search(r'<title>.*?</title>', s, re.S)
            if tm:
                old_t = tm.group(0)
                s = s.replace(old_t, f'<title>{new_title}</title>', 1)
            hm = re.search(r'(<h1[^>]*>).*?(</h1>)', s, re.S)
            if hm:
                s = s[:hm.start()] + hm.group(1) + new_h1 + hm.group(2) + s[hm.end():]
            dm = re.search(r'(<meta name="description" content=")[^"]*(")', s)
            if dm:
                s = s[:dm.start()] + dm.group(1) + new_desc + dm.group(2) + s[dm.end():]
            # keep og:title/twitter:title in step where present
            s = re.sub(r'(<meta property="og:title" content=")[^"]*(")',
                       r'\g<1>' + new_title.replace('&#8212;', '-') + r'\g<2>', s)
            if s != orig:
                n += 1
                if APPLY:
                    undo.write(json.dumps({'path': p, 'title': (tm.group(0) if tm else '')},
                                          ensure_ascii=False) + '\n')
                    open(p, 'w', encoding='utf-8').write(s)
    print(('APPLIED ' if APPLY else 'DRY RUN ') + root + f': {n} pages retitled')
    tot += n
if undo:
    undo.close()
print('total:', tot)
