#!/usr/bin/env python3
# gltpl1226: GetLondonTransfer route-template clean-up.
#  1) one price per route: the "PUBLISHED FARES · ONE CAR  £X fixed." box is the source of truth; title/H1/meta/og/JSON-LD
#     "from £Y" on that page -> £X, and other pages' link text "...from £Y" pointing to that page -> £X
#  2) route pages: generic "From &pound;55 fixed fare." -> "Fixed fare agreed before you travel."
#  3) remove empty "Stops & Sightseeing" section
#  4) remove the stray second copyright span (other area's footer text)
import os, re, sys, tarfile, collections
R = '/docker/getlondontransfer/html'; APPLY = '--apply' in sys.argv
FIN = re.compile(r'PUBLISHED FARES[^<]*</span>\s*<h2>\s*£(\d+) fixed\.')
EMPTY = re.compile(r'<section id="journey-stops"><div class="wrap"><h2>[^<]*</h2>\s*<div class="es-v1"[^>]*>\s*</div>\s*</div></section>\s*')
STRAY = re.compile(r'<span>&copy; Get London Transfer &middot; getlondontransfer\.co\.uk &middot; [^<]*</span>\s*')
files = []
for dp, dn, fn in os.walk(R):
    dn[:] = [d for d in dn if not d.startswith(('.', '_retired', 'assets', 'img', 'images', 'css', 'js', 'amp'))]
    files += [os.path.join(dp, f) for f in fn if f.endswith('.html') and '.bak' not in f]
price = {}; pages = {}
for p in files:
    h = open(p, encoding='utf-8', errors='ignore').read(); pages[p] = h
    m = FIN.search(h)
    if m: price['/' + os.path.relpath(p, R)] = m.group(1)
st = collections.Counter(); out = {}
for p, h in pages.items():
    rel = '/' + os.path.relpath(p, R); h2 = h
    x = price.get(rel)
    if x:
        def fixhead(s):
            s = re.sub(r'(<title>[^<]*?from )£\d+', lambda m: m.group(1) + '£' + x, s, 1)
            s = re.sub(r'(<h1[^>]*>[^<]*?from )£\d+', lambda m: m.group(1) + '£' + x, s, 1)
            s = re.sub(r'(<meta (?:name="description"|property="og:(?:title|description)") content="[^"]*?from )(?:£|&pound;)\d+', lambda m: m.group(1) + '£' + x, s)
            s = re.sub(r'("price":\s*")(\d+)(?:\.00)?"', lambda m: m.group(1) + x + '.00"' if m.group(2) != x else m.group(0), s)
            return s
        h3 = fixhead(h2)
        if h3 != h2: st['price-unified'] += 1; h2 = h3
    if '-to-' in rel:
        h3 = h2.replace('From &pound;55 fixed fare.', 'Fixed fare agreed before you travel.')
        if h3 != h2: st['generic-55'] += 1; h2 = h3
    h3 = EMPTY.sub('', h2)
    if h3 != h2: st['empty-section'] += 1; h2 = h3
    if h2.count('&copy;') + h2.count('©') > 1:
        h3 = STRAY.sub('', h2, 1)
        if h3 != h2: st['stray-copyright'] += 1; h2 = h3
    # link text on any page pointing to a priced route
    def lk(m):
        u = m.group(2); x2 = price.get(u)
        return m.group(1) + re.sub(r'from £\d+', 'from £' + x2, m.group(3)) + m.group(4) if x2 else m.group(0)
    h3 = re.sub(r'(<a\b[^>]*href="(?:https://getlondontransfer\.co\.uk)?(/[^"#?]+\.html)"[^>]*>)([^<]*from £\d+[^<]*)(</a>)', lk, h2)
    if h3 != h2: st['link-text'] += 1; h2 = h3
    if h2 != h: out[p] = h2
print('routes with published fare', len(price), dict(st), 'files changed', len(out))
if APPLY:
    with tarfile.open('/root/px/gltpl1226.tgz', 'w:gz') as t:
        for p in out: t.add(p)
    for p, h2 in out.items(): open(p, 'w', encoding='utf-8').write(h2)
    print('APPLIED')
else:
    p = R + '/heathrow-to-islington-taxi.html'
    if p in out: open('/root/px/glt-islington-sample.html', 'w').write(out[p])
