#!/usr/bin/env python3
"""hub10: GLT city hub pages (cities/<slug>/index.html).
1) removes the stray 'All London & UK Taxi Routes: A to Z Directory' hero header that was injected above
   each city's own hero (gave every city page two H1s and the wrong heading);
2) adds the city's DeepSeek place profile (same sections as the route pages) before the footer links,
   with FAQPage JSON-LD. No prices, no phone numbers (sentences with them are dropped; block is re-checked).
Usage: python3 hub10.py [--apply]   Backups: /root/px/hub10/glt/
"""
import os, re, sys, shutil, html as H
APPLY = '--apply' in sys.argv[1:]
src = open('/root/px/orig10.py', encoding='utf-8').read()
sys.argv = ['orig10', '--site=glt']
ns = {}; exec(src[:src.index('def main')], ns)
PROF, slugify, clean, add_faq_ld, BADRX = ns['PROF'], ns['slugify'], ns['clean'], ns['add_faq_ld'], ns['BADRX']
ROOT = '/docker/getlondontransfer/html/cities'; BAK = '/root/px/hub10/glt'; MARK = '<!--hub10-->'
e = H.escape
def sec(t, b): return '<section class="ch-sec"><h2>%s</h2>%s</section>' % (t, b)
def ul(xs): return '<ul>%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in xs if isinstance(x, str) and x)
def build(n, p):
    out = []; n = e(n)
    if p.get('overview'): out.append(sec('About %s' % n, ''.join('<p>%s</p>' % e(p[k]) for k in ('overview', 'history', 'character') if p.get(k))))
    for k, t in (('transport', 'Getting around %s'), ('airport_notes', 'Airport transfers from %s')):
        if p.get(k): out.append(sec(t % n, '<p>%s</p>' % e(p[k])))
    for k, t in (('pickups', 'Pickup points in %s'), ('dropoffs', 'Drop-off points in %s'), ('landmarks', 'Popular places in %s'),
                 ('hotels', 'Hotels in %s we serve'), ('healthcare', 'Hospitals and clinics near %s'), ('education', 'Schools and universities in %s'),
                 ('shopping', 'Shopping in %s')):
        if p.get(k): out.append(sec(t % n, ul(p[k])))
    for k, t in (('events', 'Events and busy days in %s'), ('timing', 'Best times to travel from %s'), ('access', 'Accessibility and stopping rules in %s'),
                 ('parking', 'Parking and waiting in %s'), ('luggage', 'Luggage and vehicle advice for %s')):
        if p.get(k): out.append(sec(t % n, '<p>%s</p>' % e(p[k])))
    if p.get('local_tips'): out.append(sec('Local tips for %s' % n, ul(p['local_tips'])))
    faqs = [qa for qa in p.get('faqs', []) if isinstance(qa, list) and len(qa) == 2]
    if faqs: out.append(sec('Frequently asked questions about %s' % n, ''.join('<h3>%s</h3><p>%s</p>' % (e(q), e(a)) for q, a in faqs)))
    return MARK + '<style>.ch-sec ul{padding-left:20px}.ch-sec li{margin:4px 0}.ch-sec h3{font-size:1.05em;margin:14px 0 4px}</style>' + ''.join(out), faqs
fixed = built = nop = unsafe = 0
for d in sorted(os.listdir(ROOT)):
    p = os.path.join(ROOT, d, 'index.html') if d != 'index.html' else os.path.join(ROOT, d)
    if not os.path.isfile(p): continue
    t0 = t = open(p, encoding='utf-8', errors='replace').read()
    m = re.search(r'<header class="hub-head">.*?</header>', t, re.S)
    if m and 'A to Z Directory' in m.group(0) and t.count('<h1') >= 2:
        t = t[:m.start()] + t[m.end():]; fixed += 1
    if d != 'index.html' and MARK not in t:
        key = slugify(d) or slugify(d.replace('-', ' '))
        prof = clean(PROF.get(key or '', {}))
        mh = re.search(r'<h1>(.*?)\s+transfers</h1>', t, re.S)
        name = H.unescape(re.sub(r'<[^>]+>', '', mh.group(1))).strip() if mh else d.replace('-', ' ').title()
        anchor = t.find('<section class="ch-sec"><p><a href="/cities/">')
        if not prof: nop += 1
        elif anchor < 0: print('NOANCHOR', d)
        else:
            block, faqs = build(name, prof)
            if BADRX.search(block): unsafe += 1; print('UNSAFE', d)
            else:
                t = t[:anchor] + block + t[anchor:]
                if faqs: t = add_faq_ld(t, faqs)
                built += 1
    if t != t0 and APPLY:
        bp = os.path.join(BAK, os.path.relpath(p, ROOT)); os.makedirs(os.path.dirname(bp), exist_ok=True)
        if not os.path.exists(bp): shutil.copy2(p, bp)
        open(p, 'w', encoding='utf-8').write(t)
print('hub10 glt cities: header_fixed=%d profile_added=%d noprofile=%d unsafe=%d %s' % (fixed, built, nop, unsafe, 'APPLIED' if APPLY else 'DRY'))
