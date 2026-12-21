#!/usr/bin/env python3
"""Deploy named photos and wire them into hubs, airport/station/cruise pages, Eurostar."""
import os, re, glob, shutil

ROOT = '/var/www/rushxo.co.uk'
SRC = '/root/c2cfix/glt-package/photos-opt'
P = ROOT + '/photos'
os.makedirs(P, exist_ok=True)
names = []
for f in os.listdir(SRC):
    shutil.copy(os.path.join(SRC, f), os.path.join(P, f))
    names.append(f[:-4])
print('deployed', len(names))

def img(src, alt, h=280, cls='rx-photo'):
    return (f'<img class="{cls}" src="{src}" alt="{alt}" loading="lazy" style="width:100%;max-width:820px;'
            f'display:block;margin:1.2rem auto;border-radius:12px;height:{h}px;object-fit:cover">')

stats = {'airport': 0, 'hub': 0, 'cruise': 0}
AIR = [('london-city', 'london-city-airport'), ('heathrow', 'heathrow'), ('gatwick', 'gatwick'),
       ('stansted', 'stansted'), ('luton', 'luton')]

for f in glob.glob(ROOT + '/*.html'):
    base = os.path.basename(f)
    s = open(f, encoding='utf-8', errors='ignore').read()
    o = s
    # airport-specific photo instead of generic terminal shot (pick airport named in filename)
    if '/img/airport-terminal-800.webp' in s:
        for key, ph in AIR:
            if key in base:
                s = s.replace('src="/img/airport-terminal-800.webp"', f'src="/photos/{ph}.jpg"')
                break
        if s != o: stats['airport'] += 1
    # cruise pages
    if ('cruise' in base) and 'rx-photo' not in s:
        ph = 'dover-cruise' if 'dover' in base else 'southampton-cruise'
        m = re.search(r'<h1.*?</h1>\s*(?:<p.*?</p>)?', s, re.S)
        if m:
            s = s[:m.end()] + img(f'/photos/{ph}.jpg', 'Chauffeur at the cruise terminal') + s[m.end():]
            stats['cruise'] += 1
    # hubs lacking a photo
    if base.endswith('-transfers.html') and 'rx-photo' not in s and '/photos/' not in s:
        slug = base[:-len('-transfers.html')]
        if slug in names or os.path.isfile(f'{P}/{slug}.jpg'):
            m = re.search(r'<div class="rx-trust".*?</div>', s, re.S) or re.search(r'<h1.*?</h1>', s, re.S)
            if m:
                s = s[:m.end()] + img(f'/photos/{slug}.jpg', slug.replace('-', ' ').title() + ' transfers', 280) + s[m.end():]
                stats['hub'] += 1
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)

# Eurostar: St Pancras hero + V-Class interior
E = ROOT + '/eurostar-transfers.html'
s = open(E, encoding='utf-8', errors='ignore').read()
if 'st-pancras.jpg' not in s:
    s = s.replace('<h2>Eurostar transfers &mdash; executive fleet only</h2>',
                  img('/photos/st-pancras.jpg', 'Chauffeur V-Class outside St Pancras International', 320)
                  + '<h2>Eurostar transfers &mdash; executive fleet only</h2>', 1)
if 'vito-interior.jpg' not in s:
    s = s.replace('<h2>Routes to Eurostar',
                  img('/photos/vito-interior.jpg', 'Mercedes V-Class leather interior', 320)
                  + '<h2>Routes to Eurostar', 1)
open(E, 'w', encoding='utf-8').write(s)

# Station page: rebuild cards so new station photos appear
S = ROOT + '/train-station-transfers.html'
if os.path.exists(S + '.bak-stations'):
    shutil.copy(S + '.bak-stations', S)
print(stats)
