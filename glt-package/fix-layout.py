#!/usr/bin/env python3
"""Fix generated hubs (borough, city, eurostar): close the hero properly, use the hub's
photo as the hero background, clean breadcrumb/eyebrow, content full-width below.
Also move station grid + money-page badges/tables out of hero blocks."""
import re, glob, os

ROOT = '/var/www/rushxo.co.uk'
donor = open(ROOT + '/barnet-to-heathrow-taxi.html', encoding='utf-8', errors='ignore').read()

# exact hero-closing string from donor: after the row div closes, up to first <section class="s">
h1e = donor.find('</h1>')
row = donor.find('<div class="row">', h1e)
row_end = donor.find('</div>', row) + len('</div>')
sec = donor.find('<section class="s">', row_end)
HERO_CLOSE = donor[row_end:sec]
ROW = donor[row:row_end]
fpos = donor.find('<footer')
last_sec = donor.rfind('</section>', 0, fpos)
TAIL = donor[last_sec + len('</section>'):fpos]   # e.g. </main>
print('hero-close:', repr(HERO_CLOSE), '| tail:', repr(TAIL[:60]))

def photo_for(slug):
    for ext in ('.jpg', '.jpeg', '.webp'):
        if os.path.isfile(f'{ROOT}/photos/{slug}{ext}'):
            return f'/photos/{slug}{ext}'
    return None

def rebuild(path, slug, crumb_mid, crumb_mid_href, eyebrow, photo):
    s = open(path, encoding='utf-8', errors='ignore').read()
    if 'data-rx-shell="2"' in s:
        return False
    i = s.find('<h1')
    j = s.find('</h1>', i) + 5
    if i < 0 or j < 5:
        return False
    pre = s[:i]
    h1 = re.sub(r'<h1[^>]*>', '<h1 data-rx-shell="2">', s[i:j], count=1)
    m = re.match(r'\s*<p[^>]*>(.*?)</p>', s[j:], re.S)
    lead, rest_start = ('', j)
    if m:
        lead = f'<p class="lead">{m.group(1)}</p>'
        rest_start = j + m.end()
    f = s.find('<footer', rest_start)
    body = s[rest_start:f]
    foot = s[f:]
    # breadcrumb + eyebrow
    name = re.sub(r'<[^>]+>', '', h1)
    nav = (f'<nav class="bc" aria-label="Breadcrumb"><a href="/">Home</a><span class="sep">&rsaquo;</span>'
           f'<a href="{crumb_mid_href}">{crumb_mid}</a><span class="sep">&rsaquo;</span>'
           f'<span aria-current="page">{eyebrow.title()}</span></nav>')
    pre = re.sub(r'<nav class="bc".*?</nav>', nav, pre, count=1, flags=re.S)
    pre = re.sub(r'<span class="ey">.*?</span>', f'<span class="ey">{eyebrow.upper()} &middot; FIXED FARES &middot; 24/7</span>', pre, count=1, flags=re.S)
    if photo:
        pre = re.sub(r'(<div class="heroimg">.*?<img src=")[^"]*(")', rf'\g<1>{photo}\g<2>', pre, count=1, flags=re.S)
    out = pre + h1 + lead + ROW + HERO_CLOSE + '<section class="s"><div class="wrap">' + body + '</div></section>' + TAIL + foot
    open(path, 'w', encoding='utf-8').write(out)
    return True

done = 0
BOROUGHS = set('''barnet barking-and-dagenham bexley brent bromley camden croydon ealing enfield greenwich
hackney hammersmith-and-fulham haringey harrow havering hillingdon hounslow islington kensington-and-chelsea
kingston-upon-thames lambeth lewisham merton newham redbridge richmond-upon-thames southwark sutton tower-hamlets
waltham-forest wandsworth westminster city-of-london'''.split())

for path in glob.glob(ROOT + '/*-transfers.html'):
    s = open(path, encoding='utf-8', errors='ignore').read()
    # only pages we generated from the barnet shell
    if 'Barnet' not in s and 'ALL JOURNEYS' not in s and 'eurostar-transfers' not in path:
        continue
    if 'ALL JOURNEYS' not in s and 'eurostar-transfers' not in path:
        continue
    slug = os.path.basename(path)[:-len('-transfers.html')]
    disp = slug.replace('-', ' ')
    if slug == 'eurostar':
        ok = rebuild(path, slug, 'Train stations', '/train-station-transfers.html', 'Eurostar', '/photos/st-pancras.jpg')
    elif slug in BOROUGHS:
        ok = rebuild(path, slug, 'London boroughs', '/', disp, photo_for(slug))
    else:
        ok = rebuild(path, slug, 'City to city', '/city-to-city-transfers.html', disp, photo_for(slug))
    done += ok
print('hubs reshelled:', done)

# move station grid + money boosters out of the hero
moved = 0
for path in glob.glob(ROOT + '/*.html'):
    s = open(path, encoding='utf-8', errors='ignore').read()
    if 'data-rx-shell="2"' in s:
        continue
    o = s
    for pat in (r'<section class="rx-stations".*?</div></section>',
                r'<div class="rx-trust".*?</div>(?:<section class="rx-compare".*?</section>)?'):
        m = re.search(pat, s, re.S)
        if not m:
            continue
        blk = m.group(0)
        target = s.find('<section class="s"', m.end())
        if target < 0:
            continue
        s = s[:m.start()] + s[m.end():]
        target = s.find('<section class="s"', m.start())
        s = s[:target] + f'<section class="s"><div class="wrap">{blk}</div></section>' + s[target:]
    if s != o:
        open(path, 'w', encoding='utf-8').write(s)
        moved += 1
print('pages with blocks moved out of hero:', moved)

# station cards: readable text + King's Cross fallback photo
S = ROOT + '/train-station-transfers.html'
s = open(S, encoding='utf-8', errors='ignore').read()
s = s.replace('<h3 style="margin:.2rem 0">', '<h3 style="margin:.2rem 0;color:#ffffff">')
s = s.replace('<p style="font-size:.88rem;opacity:.8;margin:.2rem 0 .6rem">', '<p style="font-size:.9rem;color:#d6dbe6;margin:.2rem 0 .6rem">')
kc = photo_for('kings-cross') or photo_for('central-london')
if kc and "King's Cross station transfers" not in s:
    s = s.replace('<div style="padding:1rem"><h3 style="margin:.2rem 0;color:#ffffff">King\'s Cross',
                  f'<img src="{kc}" alt="King\'s Cross station transfers" loading="lazy" style="width:100%;height:170px;object-fit:cover;border-radius:10px 10px 0 0">'
                  '<div style="padding:1rem"><h3 style="margin:.2rem 0;color:#ffffff">King\'s Cross', 1)
open(S, 'w', encoding='utf-8').write(s)
print('station cards readable')
