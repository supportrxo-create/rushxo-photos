#!/usr/bin/env python3
"""Reorganise train-station-transfers.html: photo cards per station with route links."""
import re, glob, os, shutil

ROOT = '/var/www/rushxo.co.uk'
F = ROOT + '/train-station-transfers.html'
s = open(F, encoding='utf-8', errors='ignore').read()
if 'rx-stations' in s:
    print('already organised'); raise SystemExit

shutil.copy(F, F + '.bak-stations')

STATIONS = [
    ('st-pancras', 'St Pancras International', 'Eurostar, East Midlands and Thameslink'),
    ('kings-cross', "King's Cross", 'LNER services to the North and Scotland'),
    ('paddington', 'Paddington', 'GWR to the West Country and Heathrow Express'),
    ('victoria', 'Victoria', 'Southern and Gatwick Express'),
    ('waterloo', 'Waterloo', 'South Western services'),
    ('euston', 'Euston', 'Avanti West Coast to the North West'),
    ('liverpool-street', 'Liverpool Street', 'Greater Anglia and the Elizabeth line'),
    ('london-bridge', 'London Bridge', 'Southeastern and Thameslink'),
]

def label(fn):
    n = os.path.basename(fn).replace('.html', '').replace('-', ' ')
    n = re.sub(r'\btaxi$', '', n).strip().title().replace(' To ', ' to ')
    return n

cards = []
for slug, name, blurb in STATIONS:
    routes = sorted(glob.glob(ROOT + f'/*-to-{slug}-taxi.html'))[:6] + sorted(glob.glob(ROOT + f'/{slug}-to-*.html'))[:3]
    img = ''
    for cand in (slug, 'london-bridge' if slug == 'london-bridge' else None):
        if not cand: continue
        for ext in ('.jpg', '.jpeg', '.webp'):
            if os.path.isfile(ROOT + f'/photos/{cand}{ext}'):
                img = (f'<img src="/photos/{cand}{ext}" alt="{name} station transfers" loading="lazy" '
                       'style="width:100%;height:170px;object-fit:cover;border-radius:10px 10px 0 0">')
                break
        if img: break
    links = ''.join(f'<li><a href="/{os.path.basename(f)}">{label(f)}</a></li>' for f in routes)
    extra = ('<li><a href="/eurostar-transfers.html"><strong>Eurostar premium transfers &rarr;</strong></a></li>'
             if slug == 'st-pancras' else '')
    cards.append(
        '<div style="background:rgba(255,255,255,.05);border:1px solid rgba(212,169,74,.35);border-radius:10px;overflow:hidden">'
        + img +
        f'<div style="padding:1rem"><h3 style="margin:.2rem 0">{name}</h3>'
        f'<p style="font-size:.88rem;opacity:.8;margin:.2rem 0 .6rem">{blurb}</p>'
        f'<ul class="rl" style="list-style:none;padding:0;line-height:1.9;font-size:.92rem">{links}{extra}</ul>'
        '<p style="margin:.8rem 0 0"><a href="/book/" style="color:#d4a94a;font-weight:700">Get a fixed fare &rarr;</a></p>'
        '</div></div>')

grid = ('<section class="rx-stations" style="max-width:1150px;margin:2rem auto;padding:0 1rem">'
        '<h2>London stations we cover</h2>'
        '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(265px,1fr));gap:1.2rem;margin-top:1rem">'
        + ''.join(cards) + '</div></section>')

m = re.search(r'<h1.*?</h1>\s*(?:<p.*?</p>)?', s, re.S)
pos = m.end() if m else 0
s = s[:pos] + grid + s[pos:]
open(F, 'w', encoding='utf-8').write(s)
print('station cards:', len(cards))
