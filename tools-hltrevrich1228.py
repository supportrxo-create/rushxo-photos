#!/usr/bin/env python3
"""hltrevrich1228: add DeepSeek departure content (checked) to the 'X to Heathrow' pages. Reads /root/px/revrich/*.json. Usage: python3 hltrevrich1228.py [--apply]"""
import os, re, sys, json, glob, html
ROOT = '/docker/heathrowlicensedtaxis/html'; APPLY = '--apply' in sys.argv; M = '<!--revrich1228-->'
BAD = re.compile(r'£|\$|€|\d+\s*(?:min|minute|hour|hr|%|mph|km)|\b0\d{3,4}\s?\d{3}|\+44|\d{5,}', re.I)
def ok(t): return isinstance(t, str) and t.strip() and not BAD.search(t)
def e(t): return html.escape(t.strip(), quote=False)
data = {}
for f in sorted(glob.glob('/root/px/revrich/*.json')):
    try: data.update(json.load(open(f, encoding='utf-8')))
    except Exception as x: print('bad json', f, x)
done = skip = 0
for slug, v in data.items():
    p = os.path.join(ROOT, slug + '-to-heathrow', 'index.html')
    if not os.path.exists(p): skip += 1; continue
    s = open(p, encoding='utf-8', errors='replace').read()
    name = re.search(r'<h1>(.*?) to Heathrow', s); name = html.unescape(name.group(1)) if name else slug.replace('-', ' ').title()
    b = M + '<section class="revrich">'
    if ok(v.get('intro')): b += '<h2>Leaving %s for Heathrow</h2><p>%s</p>' % (e(name), e(v['intro']))
    if ok(v.get('about')): b += '<h2>About %s</h2><p>%s</p>' % (e(name), e(v['about']))
    pk = [x for x in v.get('pickups', []) if ok(x)]
    if pk: b += '<h2>Where we pick up in %s</h2><ul>%s</ul>' % (e(name), ''.join('<li>%s</li>' % e(x) for x in pk))
    if ok(v.get('route')): b += '<h2>The road to Heathrow</h2><p>%s</p>' % e(v['route'])
    tp = [x for x in v.get('tips', []) if ok(x)]
    if tp: b += '<h2>Departure tips</h2><ul>%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in tp)
    fq = [q for q in v.get('faqs', []) if isinstance(q, list) and len(q) == 2 and ok(q[0]) and ok(q[1])]
    if fq: b += '<h2>More questions about %s to Heathrow</h2>%s' % (e(name), ''.join('<h3>%s</h3><p>%s</p>' % (e(q), e(a)) for q, a in fq))
    b += '</section>'
    if M in s: s2 = re.sub(re.escape(M) + r'<section class="revrich">.*?</section>', lambda m: b, s, count=1, flags=re.S)
    else:
        i = s.find('<h2>Plan your departure</h2>'); s2 = s[:i] + b + s[i:] if i > 0 else s
    if s2 != s:
        done += 1
        if APPLY: open(p, 'w', encoding='utf-8').write(s2)
print('enriched', done, 'missing pages', skip, 'APPLIED' if APPLY else 'DRY')
