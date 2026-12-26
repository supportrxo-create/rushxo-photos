#!/usr/bin/env python3
"""Read-only survey for the 2026-12-26 improvement pass."""
import re, glob, os
H = '/docker/taxionthego/html'; U = '/var/www/taxionthego.co.uk'; W = '/var/www/woodfordchauffeurcars.co.uk'; R = '/var/www/rushxo.co.uk'
rd = lambda p: open(p, encoding='utf-8', errors='replace').read()
foot = [f for f in glob.glob(H + '/*.html') + glob.glob(U + '/*.html') + glob.glob(U + '/*/index.html') if 'fa-solid fa-phone"></i></li>' in rd(f)]
print('FOOTER empty phone in', len(foot), foot[:4])
for f in foot[:1]:
    s = rd(f); i = s.find('fa-solid fa-phone"></i></li>'); print(' ctx:', s[i-200:i+250].replace('\n', ' '))
old = [f for f in glob.glob(W + '/*.html') if '<header class="hd"' in rd(f)]
print('WFC old header pages', len(old))
s = rd(W + '/reading-to-heathrow-taxi.html'); m = re.search(r'<header class="hd">.*?</header>', s, re.S); print(' hdr:', m.group(0)[:900] if m else None)
for f in (W + '/reading-to-heathrow-taxi.html', W + '/routes/chigwell-to-heathrow-chauffeur/index.html', W + '/oxford-to-southampton-cruise-terminal.html', R + '/oxford-to-heathrow-taxi.html', R + '/brighton-to-gatwick-taxi.html'):
    if os.path.isfile(f):
        t = re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', rd(f)); t = re.sub(r'<[^>]+>', ' ', t); t = re.sub(r'\s+', ' ', t)
        print('PRICE', f.split('/')[-1] if not f.endswith('index.html') else f.split('/')[-2], [x for x in re.findall(r'.{45}\u00a3\s?\d[\d,]*.{20}', t)][:3])
q = open('/root/px/indexq/queue.tsv').read().splitlines(); print('QUEUE', len(q), 'done', open('/root/px/indexq/done.count').read().strip(), q[:2])
