#!/usr/bin/env python3
"""Generate 9 missing borough->Heathrow pages from barnet donor; wire into homepage grid,
heathrow hub and sitemap."""
import re, os, shutil, time

ROOT = '/var/www/rushxo.co.uk'
DONOR = ROOT + '/barnet-to-heathrow-taxi.html'
donor = open(DONOR, encoding='utf-8', errors='ignore').read()

# name, slug-part, road miles, off-peak minutes, saloon fare
NEW = [
    ('Hammersmith and Fulham', 'hammersmith-and-fulham', 14, 40, 92),
    ('Kensington and Chelsea', 'kensington-and-chelsea', 15, 45, 95),
    ('Kingston upon Thames',   'kingston-upon-thames',   13, 35, 95),
    ('Lambeth',                'lambeth',                17, 50, 99),
    ('Merton',                 'merton',                 15, 45, 95),
    ('Newham',                 'newham',                 25, 70, 119),
    ('Richmond upon Thames',   'richmond-upon-thames',   10, 30, 89),
    ('Southwark',              'southwark',              19, 55, 105),
    ('Tower Hamlets',          'tower-hamlets',          22, 65, 112),
]

# donor figures: 22 miles, 60 min offpeak, 80 peak, saloon 117 exec 193 mpv 141 vcl 245 bus 175
DON_F = {'s':117,'e':193,'m':141,'v':245,'b':175}
RET = lambda x: round(x*1.9)

def hm(total_min):
    h, m = divmod(total_min, 60)
    return f'{h}h{m:02d}'

made = []
for name, slug, mi, mn, sal in NEW:
    out = ROOT + f'/{slug}-to-heathrow-taxi.html'
    if os.path.exists(out):
        continue
    s = donor
    f = {'s':sal, 'e':round(sal*1.65), 'm':round(sal*1.20), 'v':round(sal*2.09), 'b':round(sal*1.50)}
    # fares: returns first (bigger strings), then singles
    for k in f:
        s = s.replace('£%d' % RET(DON_F[k]), '£%d' % RET(f[k]))
    for k in f:
        s = s.replace('£%d' % DON_F[k], '£%d' % f[k])
    peak = mn + 20
    s = s.replace('22 MILES', f'{mi} MILES').replace('22 miles', f'{mi} miles')
    s = s.replace('60 minutes', f'{mn} minutes').replace('80 minutes', f'{peak} minutes')
    s = s.replace('3h20', hm(120+peak)).replace('4h20', hm(180+peak))
    s = s.replace('barnet-to-heathrow-taxi.html', f'{slug}-to-heathrow-taxi.html')
    s = re.sub(r'\bBarnet\b', name, s)
    open(out, 'w', encoding='utf-8').write(s)
    made.append(slug)
print('pages made:', len(made))

# homepage grid: append links inside the areas <ul>
IDX = ROOT + '/index.html'
h = open(IDX, encoding='utf-8', errors='ignore').read()
m = re.search(r'(London Areas We Cover</h2>.*?<ul[^>]*>)(.*?)(</ul>)', h, re.S)
if m:
    body = m.group(2)
    addli = ''
    for name, slug, *_ in NEW:
        href = f'/{slug}-to-heathrow-taxi.html'
        if href not in body:
            addli += f'<li><a href="{href}">{name}</a></li>'
    if addli:
        shutil.copy(IDX, IDX + '.bak-grid9')
        h = h[:m.end(2)] + addli + h[m.end(2):]
        open(IDX, 'w', encoding='utf-8').write(h)
        print('homepage grid +', addli.count('<li'))

# heathrow hub: add to "Other pick-ups"-style list if present
HUB = ROOT + '/heathrow-airport-transfers.html'
if os.path.exists(HUB):
    g = open(HUB, encoding='utf-8', errors='ignore').read()
    mm = re.search(r'(<ul[^>]*>)((?:(?!</ul>).)*?barnet-to-heathrow-taxi\.html(?:(?!</ul>).)*?)(</ul>)', g, re.S)
    if mm:
        addli = ''
        for name, slug, *_ in NEW:
            href = f'/{slug}-to-heathrow-taxi.html'
            if href not in g:
                addli += f'<li><a href="{href}">{name} to Heathrow Airport taxi</a></li>'
        if addli:
            shutil.copy(HUB, HUB + '.bak-grid9')
            g = g[:mm.end(2)] + addli + g[mm.end(2):]
            open(HUB, 'w', encoding='utf-8').write(g)
            print('heathrow hub +', addli.count('<li'))

# sitemap
for sm in ('sitemap-pages.xml', 'sitemap.xml'):
    P = os.path.join(ROOT, sm)
    if not os.path.exists(P):
        continue
    x = open(P, encoding='utf-8', errors='ignore').read()
    if '<urlset' not in x:
        continue
    today = time.strftime('%Y-%m-%d')
    ins = ''
    for name, slug, *_ in NEW:
        u = f'https://rushxo.co.uk/{slug}-to-heathrow-taxi.html'
        if u not in x:
            ins += f'<url><loc>{u}</loc><lastmod>{today}</lastmod></url>'
    if ins:
        shutil.copy(P, P + '.bak-grid9')
        x = x.replace('</urlset>', ins + '</urlset>')
        open(P, 'w', encoding='utf-8').write(x)
        print(sm, '+', ins.count('<url>'))
    break
