#!/usr/bin/env python3
# qmap2: input tokens "a>b>impr>pos" (space separated). For each, find GLT page a-...-to-b...html; print status, page, title.
import os, re, sys
R = '/docker/getlondontransfer/html'
files = sorted(f for f in os.listdir(R) if f.endswith('.html') and '-to-' in f)
def title(f):
    h = open(os.path.join(R, f), encoding='utf-8', errors='ignore').read(120000)
    m = re.search(r'<title>([^<]*)', h); return (m.group(1) if m else '').strip()
AIR = {'heathrow', 'gatwick', 'stansted', 'luton', 'london-city', 'southend'}
def pat(x):
    return x + ('(-airport)?' if x in AIR else '')
for tok in open(sys.argv[1]).read().split():
    a, b, imp, pos = tok.split('>')
    rx = re.compile(r'^' + pat(a) + r'-to-' + pat(b) + r'(-airport)?(-taxi|-transfer|-transfers|-cruise.*|-port.*)?\.html$')
    c = [f for f in files if rx.match(f)]
    if not c:
        loose = [f for f in files if f.startswith(a + '-') and ('-to-' + b) in f][:2]
        print('MISSING\t%s>%s\t%s\t%s\t%s' % (a, b, imp, pos, ','.join(loose))); continue
    c.sort(key=len); f = c[0]; t = title(f)
    print('HAVE\t%s>%s\t%s\t%s\t%s\t%d\t%s' % (a, b, imp, pos, f, len(c), t[:80]))
