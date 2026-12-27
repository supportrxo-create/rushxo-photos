#!/usr/bin/env python3
# sua1227: reprice heathrow-to-stratford-upon-avon-taxi.html from the site's own fare engine (fare-engine.js, 95 road miles)
# one-way: Saloon 197, MPV 221, Executive 296, V Class/8-seater 335 ; return (x1.9): 374, 421, 563, 636
# fixes "24 miles" -> "95 miles". Only touches the page body before the related-routes blocks + JSON-LD offer prices.
import re, sys, shutil
P = '/docker/getlondontransfer/html/heathrow-to-stratford-upon-avon-taxi.html'; APPLY = '--apply' in sys.argv
h = open(P, encoding='utf-8').read()
cut = len(h)
for pat in ('More transfers via', 'Related Routes', 'Other airports from', 'More pickups for'):
    i = h.find(pat)
    if i != -1: cut = min(cut, i)
body, tail = h[:cut], h[cut:]
MAP = {180: 197, 86: 197, 109: 221, 156: 296, 144: 335, 188: 335, 522: 563, 446: 636, 90: 99, 51: 55}
n = {'money': 0, 'miles': 0, 'ld': 0}
def money(m):
    v = int(m.group(2))
    if v in MAP: n['money'] += 1; return m.group(1) + str(MAP[v])
    return m.group(0)
body = re.sub(r'(£|&pound;|&#163;)(\d+)(?!\d)', money, body)
body, k = re.subn(r'\b24 miles\b', '95 miles', body); n['miles'] = k
def ld(m):
    v = int(m.group(2))
    if v in MAP: n['ld'] += 1; return m.group(1) + str(MAP[v])
    return m.group(0)
body = re.sub(r'("price":\s*"?)(\d+)(?![\d.])', ld, body)
out = body + tail
print(n)
for s in re.findall(r'(?:£|&pound;)\d+[^<]{0,40}', out[:cut])[:30]: print(' ', s)
if APPLY:
    shutil.copy(P, '/root/px/sua1227.bak.html'); open(P, 'w', encoding='utf-8').write(out); print('APPLIED')
