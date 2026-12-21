#!/usr/bin/env python3
"""1) Alias near-miss photos to hub slugs. 2) Insert a related photo on every route
page that has no body image (origin match, else destination, else airport shot).
3) Brighten the dull footer/citations text."""
import re, glob, os, shutil

ROOT = '/var/www/rushxo.co.uk'
P = ROOT + '/photos'
have = {os.path.splitext(f)[0] for f in os.listdir(P)}

# 1) aliases
ALIAS = {'kensington-and-chelsea': 'kensington', 'richmond-upon-thames': 'richmond',
         'city-of-london': 'city-of-london', 'tower-hamlets': 'whitechapel',
         'hammersmith-and-fulham': 'fulham', 'kingston-upon-thames': 'kingston',
         'st-pancras': 'kings-cross', 'waterloo': 'london-bridge'}
ali = 0
for dst, src in ALIAS.items():
    if dst not in have and src in have:
        shutil.copy(f'{P}/{src}.jpg', f'{P}/{dst}.jpg')
        have.add(dst)
        ali += 1

def pick(slug_part):
    if slug_part in have:
        return slug_part
    for h in have:
        if slug_part.startswith(h) or h.startswith(slug_part):
            return h
    return None

AIRPORT = re.compile(r'heathrow|gatwick|stansted|luton|london-city')
ins = skip = 0
for f in glob.glob(ROOT + '/*-to-*.html'):
    base = os.path.basename(f).replace('.html', '')
    base = re.sub(r'-(taxi|transfer|transfers)$', '', base)
    if '-to-' not in base:
        continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    if 'rx-photo' in s:
        continue
    # has a real content image already? (ignore logo/svg)
    if re.search(r'<img[^>]*(photos/|/img/|hero)', s):
        skip += 1
        continue
    o, d = base.split('-to-', 1)
    o = re.sub(r'-[a-z]{1,2}\d{1,2}[a-z]?$', '', o)
    d = re.sub(r'-[a-z]{1,2}\d{1,2}[a-z]?$', '', d)
    ph = pick(o) or pick(d)
    src = f'/photos/{ph}.jpg' if ph else ('/img/airport-terminal-800.webp' if AIRPORT.search(base) else None)
    if not src:
        skip += 1
        continue
    alt = (ph or 'airport').replace('-', ' ').title()
    tag = (f'<img class="rx-photo" src="{src}" alt="{alt} private hire" loading="lazy" '
           'style="width:100%;max-width:820px;display:block;margin:1.2rem auto;border-radius:12px;'
           'height:300px;object-fit:cover">')
    m = re.search(r'<h1.*?</h1>\s*(?:<p.*?</p>)?', s, re.S)
    if not m:
        skip += 1
        continue
    s = s[:m.end()] + tag + s[m.end():]
    open(f, 'w', encoding='utf-8').write(s)
    ins += 1

# 3) contrast fixes
fixed = 0
for f in glob.glob(ROOT + '/**/*.html', recursive=True):
    s = open(f, encoding='utf-8', errors='ignore').read()
    o = s
    s = s.replace('class="rx-citations" style="text-align:center;font-size:.85rem;opacity:.85;',
                  'class="rx-citations" style="text-align:center;font-size:.95rem;opacity:1;')
    s = s.replace('font-size:.9rem;opacity:.85">About', 'font-size:.95rem">About')
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)
        fixed += 1
print('aliases:', ali, '| route pages given photos:', ins, '| skipped(had img/none found):', skip, '| contrast fixed:', fixed)
