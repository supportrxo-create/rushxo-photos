#!/usr/bin/env python3
"""Refocus rushxo homepage: London-areas-first copy, cruise demoted, areas grid populated."""
import re, os, shutil, time

ROOT = '/var/www/rushxo.co.uk'
F = ROOT + '/index.html'
s = open(F, encoding='utf-8', errors='ignore').read()
shutil.copy(F, F + '.bak-focus-' + time.strftime('%Y%m%d'))

# 1) Rewrite enriched intro paragraphs (cruise-first -> London-first)
p1_new = ('<p>Rushxo is a licensed London chauffeur service covering every London borough and postcode. '
          'We run fixed-fare executive transfers to Heathrow, Gatwick, Stansted, Luton and London City Airport, '
          'corporate travel across the capital, and city-to-city journeys across the UK.</p>')
s, n1 = re.subn(r'<p>Rushxo is a Licensed private hire operator.*?</p>', p1_new, s, count=1, flags=re.S)

p2_new = ('<p><strong>Rushxo covers all of London:</strong> airport transfers from any area, '
          'executive cars for business travel, and major stations including King\u2019s Cross, Euston and Paddington. '
          'Heading to the coast? We also serve Southampton, Dover, Tilbury and Portsmouth cruise terminals.</p>')
s, n2 = re.subn(r'<p><strong>Rushxo is a Southampton cruise chauffeur service.*?</p>', p2_new, s, count=1, flags=re.S)

# 2) Populate "London Areas We Cover" with borough links (anchor: -to-heathrow pages)
boroughs = ['barnet','barking-and-dagenham','bexley','brent','bromley','camden','croydon','ealing','enfield',
            'greenwich','hackney','hammersmith-and-fulham','haringey','harrow','havering','hillingdon','hounslow',
            'islington','kensington-and-chelsea','kingston-upon-thames','lambeth','lewisham','merton','newham',
            'redbridge','richmond-upon-thames','southwark','sutton','tower-hamlets','waltham-forest','wandsworth',
            'westminster','city-of-london']
links = []
for b in boroughs:
    for cand in (f'{b}-to-heathrow-taxi.html', f'{b}-to-gatwick-taxi.html', f'{b}-taxi.html'):
        if os.path.isfile(os.path.join(ROOT, cand)):
            label = ' '.join(w.capitalize() if w not in ('and','upon','of') else w for w in b.split('-'))
            links.append(f'<li><a href="/{cand}">{label}</a></li>')
            break
grid = ('<ul class="rl" style="columns:3;max-width:900px;margin:0 auto;list-style:none;padding:0;line-height:2">'
        + ''.join(links) + '</ul>')

m = re.search(r'(<h2[^>]*>London Areas We Cover</h2>)(.*?)(<h2)', s, re.S)
n3 = 0
if m:
    seg = m.group(2)
    if '<a ' not in seg:
        s = s[:m.start(2)] + seg + grid + s[m.end(2):]
        n3 = len(links)

open(F, 'w', encoding='utf-8').write(s)
print('intro rewritten:', n1, '| strong rewritten:', n2, '| area links added:', n3)
