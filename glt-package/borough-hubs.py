#!/usr/bin/env python3
"""Build 33 borough hub pages, repoint the homepage grid to them, add to sitemap."""
import re, glob, os, time

ROOT = '/var/www/rushxo.co.uk'
donor = open(ROOT + '/barnet-to-heathrow-taxi.html', encoding='utf-8', errors='ignore').read()

B = [  # slug, display, council domain, wikipedia title
 ('barnet','Barnet','www.barnet.gov.uk','London_Borough_of_Barnet'),
 ('barking-and-dagenham','Barking and Dagenham','www.lbbd.gov.uk','London_Borough_of_Barking_and_Dagenham'),
 ('bexley','Bexley','www.bexley.gov.uk','London_Borough_of_Bexley'),
 ('brent','Brent','www.brent.gov.uk','London_Borough_of_Brent'),
 ('bromley','Bromley','www.bromley.gov.uk','London_Borough_of_Bromley'),
 ('camden','Camden','www.camden.gov.uk','London_Borough_of_Camden'),
 ('croydon','Croydon','www.croydon.gov.uk','London_Borough_of_Croydon'),
 ('ealing','Ealing','www.ealing.gov.uk','London_Borough_of_Ealing'),
 ('enfield','Enfield','www.enfield.gov.uk','London_Borough_of_Enfield'),
 ('greenwich','Greenwich','www.royalgreenwich.gov.uk','Royal_Borough_of_Greenwich'),
 ('hackney','Hackney','hackney.gov.uk','London_Borough_of_Hackney'),
 ('hammersmith-and-fulham','Hammersmith and Fulham','www.lbhf.gov.uk','London_Borough_of_Hammersmith_and_Fulham'),
 ('haringey','Haringey','www.haringey.gov.uk','London_Borough_of_Haringey'),
 ('harrow','Harrow','www.harrow.gov.uk','London_Borough_of_Harrow'),
 ('havering','Havering','www.havering.gov.uk','London_Borough_of_Havering'),
 ('hillingdon','Hillingdon','www.hillingdon.gov.uk','London_Borough_of_Hillingdon'),
 ('hounslow','Hounslow','www.hounslow.gov.uk','London_Borough_of_Hounslow'),
 ('islington','Islington','www.islington.gov.uk','London_Borough_of_Islington'),
 ('kensington-and-chelsea','Kensington and Chelsea','www.rbkc.gov.uk','Royal_Borough_of_Kensington_and_Chelsea'),
 ('kingston-upon-thames','Kingston upon Thames','www.kingston.gov.uk','Royal_Borough_of_Kingston_upon_Thames'),
 ('lambeth','Lambeth','www.lambeth.gov.uk','London_Borough_of_Lambeth'),
 ('lewisham','Lewisham','lewisham.gov.uk','London_Borough_of_Lewisham'),
 ('merton','Merton','www.merton.gov.uk','London_Borough_of_Merton'),
 ('newham','Newham','www.newham.gov.uk','London_Borough_of_Newham'),
 ('redbridge','Redbridge','www.redbridge.gov.uk','London_Borough_of_Redbridge'),
 ('richmond-upon-thames','Richmond upon Thames','www.richmond.gov.uk','London_Borough_of_Richmond_upon_Thames'),
 ('southwark','Southwark','www.southwark.gov.uk','London_Borough_of_Southwark'),
 ('sutton','Sutton','www.sutton.gov.uk','London_Borough_of_Sutton'),
 ('tower-hamlets','Tower Hamlets','www.towerhamlets.gov.uk','London_Borough_of_Tower_Hamlets'),
 ('waltham-forest','Waltham Forest','www.walthamforest.gov.uk','London_Borough_of_Waltham_Forest'),
 ('wandsworth','Wandsworth','www.wandsworth.gov.uk','London_Borough_of_Wandsworth'),
 ('westminster','Westminster','www.westminster.gov.uk','City_of_Westminster'),
 ('city-of-london','City of London','www.cityoflondon.gov.uk','City_of_London'),
]

chip = ('display:inline-block;background:rgba(212,169,74,.14);border:1px solid #d4a94a;'
        'padding:.35rem .8rem;border-radius:999px;margin:.22rem;font-size:.85rem;white-space:nowrap')
BADGES = ('<div class="rx-trust" style="max-width:1080px;margin:1rem auto;padding:0 1rem;text-align:center">'
          + ''.join(f'<span style="{chip}">{t}</span>' for t in
                    ['TfL-licensed', 'Fixed fares', 'Flight tracking', 'Meet &amp; greet', '24/7']) + '</div>')

def label(fn, slug):
    n = os.path.basename(fn).replace('.html', '').replace('-', ' ')
    n = re.sub(r'\btaxi$', '', n).strip().title().replace(' To ', ' to ')
    return n

m1, m2 = re.search(r'<h1', donor), re.search(r'<footer', donor)
head, foot = donor[:m1.start()], donor[m2.start():]

made = []
for slug, name, gov, wiki in B:
    out = ROOT + f'/{slug}-transfers.html'
    routes = sorted(glob.glob(ROOT + f'/{slug}-to-*.html'))
    air = [f for f in routes if re.search(r'heathrow|gatwick|stansted|luton|london-city', f)]
    other = [f for f in routes if f not in air]
    li = lambda fs: ''.join(f'<li><a href="/{os.path.basename(f)}">{label(f, slug)}</a></li>' for f in fs)
    photo = ''
    for ext in ('.jpg', '.jpeg', '.webp'):
        p = f'/photos/{slug}{ext}'
        if os.path.isfile(ROOT + p):
            photo = (f'<img src="{p}" alt="{name} chauffeur transfers" loading="lazy" '
                     'style="width:100%;max-width:760px;display:block;margin:1rem auto;border-radius:12px;'
                     'height:260px;object-fit:cover">')
            break
    hero = (f'<h1 style="max-width:1080px;margin:1.5rem auto .4rem;padding:0 1rem">{name} Taxi &amp; Chauffeur Transfers</h1>'
            f'<p style="max-width:1080px;margin:0 auto;padding:0 1rem">Fixed-fare private hire across {name}: '
            'airport transfers, stations, cruise ports and city-to-city journeys, with a licensed chauffeur '
            'and the price agreed before you travel.</p>')
    body = BADGES + photo
    if air:
        body += (f'<section style="max-width:1080px;margin:2rem auto;padding:0 1rem"><h2>Airport transfers from {name}</h2>'
                 f'<ul class="rl" style="columns:15rem;list-style:none;padding:0;line-height:2">{li(air)}</ul></section>')
    if other:
        body += (f'<section style="max-width:1080px;margin:2rem auto;padding:0 1rem"><h2>More journeys from {name}</h2>'
                 f'<ul class="rl" style="columns:15rem;list-style:none;padding:0;line-height:2">{li(other)}</ul></section>')
    body += (f'<section style="max-width:1080px;margin:2rem auto;padding:0 1rem"><h2>Book a {name} chauffeur</h2>'
             '<p><a class="btn" href="/book/" style="display:inline-block;background:#d4a94a;color:#101a2e;'
             'padding:.8rem 1.6rem;border-radius:8px;font-weight:700;text-decoration:none">Get a fixed price</a>'
             '&nbsp;&nbsp;<a href="/city-to-city-transfers.html">Browse all routes</a> &middot; '
             '<a href="/eurostar-transfers.html">Eurostar transfers</a></p></section>'
             f'<section style="max-width:1080px;margin:2rem auto;padding:0 1rem"><h2>Useful {name} links</h2>'
             f'<ul class="rl" style="list-style:none;padding:0;line-height:2">'
             f'<li><a href="https://{gov}/" target="_blank" rel="noopener">{name} Council (official site)</a></li>'
             f'<li><a href="https://en.wikipedia.org/wiki/{wiki}" target="_blank" rel="noopener">{name} on Wikipedia</a></li>'
             '<li><a href="https://tfl.gov.uk/" target="_blank" rel="noopener">Transport for London</a></li></ul></section>')

    s = head + hero + body + foot
    s = re.sub(r'<title>.*?</title>', f'<title>{name} Taxi &amp; Chauffeur Transfers | Fixed Fares | Rushxo</title>', s, flags=re.S)
    s = re.sub(r'(<meta name="description" content=")[^"]*(")',
               rf'\g<1>Fixed-fare taxi and chauffeur transfers across {name}: Heathrow, Gatwick, Stansted, Luton, London City, stations and cruise ports. TfL-licensed, price agreed in advance.\g<2>', s)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*(")', rf'\g<1>https://rushxo.co.uk/{slug}-transfers.html\g<2>', s)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
    s = re.sub(r'BARNET[^<]*22 MILES', name.upper() + ' \u00b7 ALL JOURNEYS', s)
    s = s.replace('Barnet to Heathrow Airport', name + ' transfers')
    open(out, 'w', encoding='utf-8').write(s)
    made.append(slug)

# homepage grid repoint
IDX = ROOT + '/index.html'
h = open(IDX, encoding='utf-8', errors='ignore').read()
n = 0
for slug, name, _, _ in B:
    for old in (f'/{slug}-to-heathrow-taxi.html', f'/{slug}-to-gatwick-taxi.html', f'/{slug}-taxi.html'):
        if f'href="{old}">{name}<' in h:
            h = h.replace(f'href="{old}">{name}<', f'href="/{slug}-transfers.html">{name}<')
            n += 1
            break
open(IDX, 'w', encoding='utf-8').write(h)

# sitemap
SM = ROOT + '/sitemap-pages.xml'
x = open(SM, encoding='utf-8', errors='ignore').read()
ins = ''.join(f'<url><loc>https://rushxo.co.uk/{s2}-transfers.html</loc><lastmod>{time.strftime("%Y-%m-%d")}</lastmod></url>'
              for s2 in made if f'/{s2}-transfers.html</loc>' not in x)
if ins:
    x = x.replace('</urlset>', ins + '</urlset>')
    open(SM, 'w', encoding='utf-8').write(x)

print('hubs built:', len(made), '| homepage repointed:', n, '| sitemap +', ins.count('<url>'))
