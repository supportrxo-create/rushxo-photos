#!/usr/bin/env python3
"""hubfrom10: add the town's DeepSeek place profile to 'taxis-from-<town>' hub pages on GLT, LT247, LTT, GAT
(HLT hubs already carry theirs). Same sections as the route/city pages, no prices, no phone numbers.
Inserted before the page's FAQ / related-routes block (or before <footer>), wrapped in .o10 like route pages.
Usage: python3 hubfrom10.py --site=glt|lt247|ltt|gat [--apply]   Backups: /root/px/hubfrom10/<site>/
"""
import os, re, sys, shutil, html as H
APPLY = '--apply' in sys.argv[1:]
site = [a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--site=')][0]
src = open('/root/px/orig10.py', encoding='utf-8').read()
argv = sys.argv; sys.argv = ['orig10', '--site=' + site]
ns = {}; exec(src[:src.index('def main')], ns); sys.argv = argv
PROF, slugify, clean, add_faq_ld, BADRX, CSS, SPOT, ROOT = ns['PROF'], ns['slugify'], ns['clean'], ns['add_faq_ld'], ns['BADRX'], ns['CSS'], ns['SPOT'], ns['ROOT']
BAK = '/root/px/hubfrom10/' + site; MARK = '<!--hubfrom10-->'
e = H.escape
def sec(t, b): return '<h2>%s</h2>%s' % (t, b)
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
    if faqs: out.append(sec('Questions about %s' % n, ''.join('<h3>%s</h3><p>%s</p>' % (e(q), e(a)) for q, a in faqs)))
    return MARK + CSS + '<section class="o10">' + ''.join(out) + '</section>', faqs
built = nop = unsafe = skip = 0
for dp, dn, fn in os.walk(ROOT):
    for f in fn:
        if not f.endswith('.html') or '.bak' in f: continue
        p = os.path.join(dp, f); rel = os.path.relpath(p, ROOT)
        base = os.path.basename(dp) if f == 'index.html' else f[:-5]
        m = re.match(r'taxis-from-([a-z0-9-]+)$', base)
        if not m or rel.startswith(('guides/', 'blog/', 'news/')): continue
        t = open(p, encoding='utf-8', errors='replace').read()
        if MARK in t or re.search(r'>About [A-Z]', t): skip += 1; continue
        key = slugify(m.group(1)); prof = clean(PROF.get(key or '', {}))
        if not prof: nop += 1; print('NOPROF', rel); continue
        mh = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
        h1 = H.unescape(re.sub(r'<[^>]+>', ' ', mh.group(1))) if mh else ''
        mn = re.search(r'Taxis? from ([A-Z][A-Za-z\' .&-]+?)(?:\s*[|,:\u2013\u2014(-]|\s+to\s|\s+Airport\s|$)', h1)
        name = mn.group(1).strip() if mn else m.group(1).replace('-', ' ').title()
        block, faqs = build(name, prof)
        if BADRX.search(block): unsafe += 1; print('UNSAFE', rel); continue
        b0 = mh.end() if mh else 0
        ms = SPOT.search(t, b0)
        at = ms.start() if ms else t.rfind('<footer')
        if at < 0: print('NOANCHOR', rel); continue
        page = t[:at] + block + t[at:]
        if faqs: page = add_faq_ld(page, faqs)
        built += 1
        if APPLY:
            bp = os.path.join(BAK, rel); os.makedirs(os.path.dirname(bp), exist_ok=True)
            if not os.path.exists(bp): shutil.copy2(p, bp)
            open(p, 'w', encoding='utf-8').write(page)
        else: print('WOULD', rel, '|', name, '|', key)
print('hubfrom10 %s: built=%d skipped=%d noprofile=%d unsafe=%d %s' % (site, built, skip, nop, unsafe, 'APPLIED' if APPLY else 'DRY'))
