#!/usr/bin/env python3
# gltq1227 (from GSC query review):
#  1) self-canonical "-to-" pages titled "X to Y Transfer | ..." (no 'taxi') -> "X to Y Taxi & Transfer | ..."  (title + og:title)
#     also fixes the doubled word "Transfer Transfer".
#  2) london-city-airport-to-heathrow.html canonical pointed at city-of-london-to-heathrow-taxi.html (City of London, wrong place)
#     -> point it at london-city-to-heathrow-transfer.html (the LCY page).
import os, re, sys, tarfile
R = '/docker/getlondontransfer/html'; APPLY = '--apply' in sys.argv
ch = []; st = {'title': 0, 'dbl': 0, 'lcy': 0}
TT = re.compile(r'(<title>)([^<|]*?\bto\b[^<|]*?) Transfer( \|[^<]*</title>)')
OG = re.compile(r'(<meta property="og:title" content=")([^"|]*?\bto\b[^"|]*?) Transfer( \|[^"]*")')
for f in os.listdir(R):
    if not f.endswith('.html') or '-to-' not in f or '.bak' in f: continue
    p = os.path.join(R, f); h = open(p, encoding='utf-8', errors='ignore').read(); h0 = h
    if 'Transfer Transfer' in h:
        h = h.replace('Transfer Transfer', 'Transfer'); st['dbl'] += 1
    m = re.search(r'<link rel="canonical" href="https://getlondontransfer\.co\.uk/([^"]*)"', h)
    selfcanon = (m is None) or m.group(1) == f
    t = re.search(r'<title>([^<]*)', h)
    if selfcanon and t and 'taxi' not in t.group(1).lower():
        h2 = TT.sub(lambda mm: mm.group(1) + mm.group(2) + ' Taxi & Transfer' + mm.group(3), h, 1)
        if h2 != h:
            h2 = OG.sub(lambda mm: mm.group(1) + mm.group(2) + ' Taxi & Transfer' + mm.group(3), h2, 1)
            h = h2; st['title'] += 1
    if f == 'london-city-airport-to-heathrow.html' and os.path.exists(os.path.join(R, 'london-city-to-heathrow-transfer.html')):
        h3 = h.replace('href="https://getlondontransfer.co.uk/city-of-london-to-heathrow-taxi.html"', 'href="https://getlondontransfer.co.uk/london-city-to-heathrow-transfer.html"')
        if h3 != h: h = h3; st['lcy'] += 1
    if h != h0: ch.append((p, h))
print(st, 'files', len(ch))
for p, h in ch[:5]:
    print(os.path.basename(p), '|', re.search(r'<title>([^<]*)', h).group(1)[:90])
if APPLY:
    with tarfile.open('/root/px/gltq1227.tgz', 'w:gz') as t:
        for p, _ in ch: t.add(p)
    for p, h in ch: open(p, 'w', encoding='utf-8').write(h)
    print('APPLIED')
