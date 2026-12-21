#!/usr/bin/env python3
import os, re, shutil
R = '/var/www/rushxo.co.uk'; P = R + '/photos'
ALIAS = {'hammersmith-and-fulham': 'hammersmith', 'southwark': 'borough'}
NEUTRAL = '/img/car-exec-v2.jpg'
B = ['ealing', 'hammersmith-and-fulham', 'hounslow', 'kensington-and-chelsea', 'kingston-upon-thames',
     'lewisham', 'redbridge', 'southwark', 'tower-hamlets']
def nice(b): return ' '.join(w if w in ('and', 'upon', 'of') else w.capitalize() for w in b.split('-'))
src = {}
for b in B:
    if not os.path.isfile(f'{P}/{b}.jpg') and b in ALIAS and os.path.isfile(f'{P}/{ALIAS[b]}.jpg'):
        shutil.copy(f'{P}/{ALIAS[b]}.jpg', f'{P}/{b}.jpg')
    src[b] = f'/photos/{b}.jpg' if os.path.isfile(f'{P}/{b}.jpg') else NEUTRAL
# 1) borough grid on the London borough page
F = R + '/london-borough-transfers.html'
s = open(F, encoding='utf-8').read(); n = 0
for b in B:
    pat = f'<a class="rx-bc" href="/{b}-transfers.html"><span class="ph"></span>'
    if pat in s:
        s = s.replace(pat, f'<a class="rx-bc" href="/{b}-transfers.html"><img src="{src[b]}" alt="{nice(b)} transfers" loading="lazy">'); n += 1
open(F, 'w', encoding='utf-8').write(s)
print('grid tiles filled:', n)
# 2) each borough hub: banner background + body photo
h = 0
for b in B:
    f = f'{R}/{b}-transfers.html'
    if not os.path.isfile(f): continue
    s = open(f, encoding='utf-8').read(); o = s
    s = re.sub(r'(<div class="heroimg">.*?<img src=")[^"]*(")', rf'\g<1>{src[b]}\g<2>', s, count=1, flags=re.S)
    if 'rx-photo' not in s:
        m = re.search(r'<div class="rx-trust".*?</div>', s, re.S)
        if m:
            s = s[:m.end()] + (f'<img class="rx-photo" src="{src[b]}" alt="{nice(b)} transfers" loading="lazy" '
                               'style="width:100%;max-width:820px;display:block;margin:1.2rem auto;border-radius:12px;'
                               'height:280px;object-fit:cover">') + s[m.end():]
    if s != o: open(f, 'w', encoding='utf-8').write(s); h += 1
print('borough hubs updated:', h, '|', {b: os.path.basename(v) for b, v in src.items()})
