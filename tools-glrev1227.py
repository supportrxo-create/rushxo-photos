#!/usr/bin/env python3
# glrev1227: build reverse-direction GLT route pages from their existing counterpart (same published fare).
# Swaps "A to B" -> "B to A" (all name variants), slugs, removes the two direction-specific pickup/arrival sections,
# adds the new URL to the sitemap file that lists the counterpart.
import os, re, sys, glob
R = '/docker/getlondontransfer/html'; APPLY = '--apply' in sys.argv
GAT = ['Gatwick Airport (LGW)', 'Gatwick Airport', 'Gatwick']
LHR = ['Heathrow Airport (LHR)', 'Heathrow Airport', 'Heathrow']
SUA = ['Stratford-upon-Avon', 'Stratford Upon Avon', 'Stratford upon Avon']
JOBS = [
    ('whetstone-to-gatwick-taxi', 'gatwick-to-whetstone-taxi', ['Whetstone'], GAT),
    ('hampstead-garden-suburb-to-gatwick-taxi', 'gatwick-to-hampstead-garden-suburb-taxi', ['Hampstead Garden Suburb'], GAT),
    ('fitzrovia-to-gatwick-taxi', 'gatwick-to-fitzrovia-taxi', ['Fitzrovia'], GAT),
    ('primrose-hill-to-gatwick-taxi', 'gatwick-to-primrose-hill-taxi', ['Primrose Hill'], GAT),
    ('heathrow-to-stratford-upon-avon-taxi', 'stratford-upon-avon-to-heathrow-taxi', LHR, SUA),
]
SEPS = [' to ', ' → ', ' &rarr; ', ' &#8594; ']
def build(src, dst, A, B):
    h = open(os.path.join(R, src + '.html'), encoding='utf-8').read()
    # slugs: counterpart -> NEW, existing links to dst -> counterpart
    h = h.replace(dst + '.html', '\x01OLD\x01').replace(src + '.html', '\x01NEW\x01')
    h = h.replace('\x01OLD\x01', src + '.html').replace('\x01NEW\x01', dst + '.html')
    n = 0; marks = []
    for a in A:
        for b in B:
            for s in SEPS:
                k = '\x02%d\x02' % len(marks)
                cnt = h.count(a + s + b)
                if cnt:
                    h = h.replace(a + s + b, k); marks.append((k, b + s + a)); n += cnt
    for k, v in marks: h = h.replace(k, v)
    # drop direction-specific pickup / arrival sections
    for hd in (r'Where we collect you in', r'Arriving at', r'Where will your driver be waiting'):
        h = re.sub(r'<section\b[^>]*>(?:(?!<section\b|</section>).)*?<h2[^>]*>\s*' + hd + r'(?:(?!<section\b|</section>).)*?</section>', '', h, flags=re.S)
    return h, n
for src, dst, A, B in JOBS:
    if not os.path.exists(os.path.join(R, src + '.html')): print('NO SRC', src); continue
    if os.path.exists(os.path.join(R, dst + '.html')): print('EXISTS', dst); continue
    h, n = build(src, dst, A, B)
    t = re.search(r'<title>([^<]*)', h).group(1); h1 = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    canon = re.search(r'rel="canonical" href="([^"]*)"', h)
    print(dst, 'swaps', n, '|', t[:80], '|', re.sub('<[^>]+>', '', h1.group(1))[:70] if h1 else '-', '|', canon.group(1)[-45:] if canon else '-')
    if APPLY:
        open(os.path.join(R, dst + '.html'), 'w', encoding='utf-8').write(h)
        for sm in glob.glob(os.path.join(R, 'sitemap*.xml')):
            x = open(sm, encoding='utf-8').read()
            u = 'https://getlondontransfer.co.uk/' + src + '.html'
            if u + '</loc>' in x and ('/' + dst + '.html</loc>') not in x:
                x = re.sub(r'(<url>\s*<loc>' + re.escape(u) + r'</loc>.*?</url>)', lambda m: m.group(1) + '\n<url><loc>https://getlondontransfer.co.uk/' + dst + '.html</loc></url>', x, 1, flags=re.S)
                open(sm, 'w', encoding='utf-8').write(x); print('  sitemap +', os.path.basename(sm))
                break
if APPLY: print('APPLIED')
