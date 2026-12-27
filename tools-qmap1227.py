#!/usr/bin/env python3
# qmap1227: map GSC route queries "A to B" to existing GLT pages; report MISSING and the matched page's title.
import os, re, sys
R = '/docker/getlondontransfer/html'
Q = sys.argv[1]
ALIAS = {'stratford avon': 'stratford-upon-avon', 'st albans': 'st-albans', "st john's wood": 'st-johns-wood',
         'london city': 'london-city', 'london city airport': 'london-city', 'excel centre': 'excel', 'albert hall': 'royal-albert-hall',
         'stratford international': 'stratford-international'}
STOP = r'\b(taxi|taxis|transfer|transfers|cab|from|airport|price|fare)\b'
def norm(s):
    s = s.lower().replace('’', "'").strip()
    s = ALIAS.get(s, s)
    return re.sub(r'[^a-z0-9]+', '-', s.replace("'", '')).strip('-')
files = [f for f in os.listdir(R) if f.endswith('.html') and '-to-' in f]
def title(f):
    h = open(os.path.join(R, f), encoding='utf-8', errors='ignore').read(80000)
    m = re.search(r'<title>([^<]*)', h); return (m.group(1) if m else '').strip()
for line in open(Q, encoding='utf-8'):
    q, imp, pos = line.strip().split('|')
    s = re.sub(STOP, ' ', q.lower()); s = re.sub(r'\s+', ' ', s).strip()
    if ' to ' not in s:
        print('NOROUTE\t%s\t%s\t%s' % (q, imp, pos)); continue
    a, b = [x.strip() for x in s.split(' to ', 1)]
    if a == 'london': a = 'london'
    A, B = norm(a), norm(b)
    cand = [f for f in files if f.startswith(A + '-') and ('-to-' + B) in f]
    if not cand: cand = [f for f in files if f.startswith(A + '-airport-to-' + B) or f.startswith(A + '-to-' + B + '-airport')]
    if not cand:
        print('MISSING\t%s\t%s\t%s\t%s>%s' % (q, imp, pos, A, B)); continue
    cand.sort(key=lambda f: (len(f), f))
    f = cand[0]; t = title(f)
    ok = all(w in t.lower() for w in a.split()[:1] + b.split()[:1])
    print('%s\t%s\t%s\t%s\t%s\t%s' % ('OK' if ok else 'TITLE?', q, imp, pos, f, t[:90]))
