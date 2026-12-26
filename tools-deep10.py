#!/usr/bin/env python3
"""deep10: add the 10x place-profile sections (DeepSeek, /root/px/place-profiles.json)
into the existing rx1226 route block on HLT, LT247, LTT and GAT, using plain h2/p/ul/details
so each site's own rx1226 styling applies. Adds no prices, no phone numbers.
Usage: python3 deep10.py --site=hlt|lt247|ltt|gat [--only=path1,path2] [--apply]
Backups: /root/px/deep10/<site>/
"""
import os, re, sys, json, shutil, html as H

SITES = {'hlt': '/docker/heathrowlicensedtaxis/html', 'lt247': '/docker/lutontaxi247/html',
         'ltt': '/docker/lutontaxitransfers/html', 'gat': '/docker/gatwick-airporttaxis/site'}
ARGS = dict(a[2:].split('=', 1) if '=' in a else (a[2:], '1') for a in sys.argv[1:] if a.startswith('--'))
SITE = ARGS.get('site'); APPLY = 'apply' in ARGS
ONLY = set(ARGS['only'].split(',')) if 'only' in ARGS else None
ROOT = SITES[SITE]; BAK = '/root/px/deep10/' + SITE
MARK = '<!--deep10-->'
PROF = json.load(open('/root/px/place-profiles.json', encoding='utf-8'))
ALIAS = {'heathrow': 'heathrow-airport', 'gatwick': 'gatwick-airport', 'luton': 'luton', 'stansted': 'stansted-airport',
         'london-city': 'london-city-airport', 'the-o2': 'the-o2-arena', 'o2-arena': 'the-o2-arena', 'excel': 'excel-london',
         'kings-cross': 'kings-cross-station', 'st-pancras': 'st-pancras-international', 'southampton-cruise-terminal': 'southampton-cruise-port',
         'dover': 'dover-cruise-port', 'tilbury': 'tilbury-cruise-terminal', 'wembley': 'wembley-stadium', 'twickenham-rugby-stadium': 'twickenham-stadium',
         'kingston': 'kingston-upon-thames', 'staines': 'staines-upon-thames', 'sunbury': 'sunbury-on-thames', 'walton': 'walton-on-thames',
         'southend': 'southend-airport', 'harwich': 'harwich-port', 'portsmouth-international-port': 'portsmouth-port', 'gillingham': 'gillingham-kent',
         'ashford': 'ashford-kent', 'victoria': 'victoria-station', 'paddington': 'paddington-station', 'waterloo': 'waterloo-station',
         'euston': 'euston-station', 'liverpool-street': 'liverpool-street-station'}

def slugify(n):
    s = re.sub(r'[^a-z0-9]+', '-', H.unescape(n).lower().replace("'", '').replace('&', 'and')).strip('-')
    if s in PROF: return s
    for k in (s, re.sub(r'-(airport|station|taxi|town|centre|city)$', '', s), s.replace('-airport', '')):
        if k in ALIAS: return ALIAS[k]
        if k in PROF: return k
    return None

def render(o, dd, po, pd):
    e = H.escape
    out = []
    def ul(xs): return '<ul>%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in xs if isinstance(x, str))
    if po.get('pickups'): out.append('<h2>Pickup points in %s</h2>%s' % (e(o), ul(po['pickups'])))
    if pd.get('dropoffs'): out.append('<h2>Drop-off points at %s</h2>%s' % (e(dd), ul(pd['dropoffs'])))
    g = []
    def gp(h, body): g.append('<h3>%s</h3>%s' % (h, body))
    for n, p_ in ((o, po), (dd, pd)):
        if p_.get('overview'): gp('About %s' % e(n), ''.join('<p>%s</p>' % e(p_[k]) for k in ('overview', 'character') if p_.get(k)))
        if p_.get('transport'): gp('Getting around %s' % e(n), '<p>%s</p>' % e(p_['transport']))
        if p_.get('airport_notes'): gp('Airport runs from %s' % e(n), '<p>%s</p>' % e(p_['airport_notes']))
        if p_.get('parking'): gp('Parking and waiting in %s' % e(n), '<p>%s</p>' % e(p_['parking']))
        if p_.get('timing'): gp('Best times to travel in %s' % e(n), '<p>%s</p>' % e(p_['timing']))
        if p_.get('access'): gp('Accessibility in %s' % e(n), '<p>%s</p>' % e(p_['access']))
        if p_.get('events'): gp('Busy days in %s' % e(n), '<p>%s</p>' % e(p_['events']))
        if p_.get('local_tips'): gp('Local tips for %s' % e(n), ul(p_['local_tips']))
    if pd.get('landmarks'): gp('Popular places in %s' % e(dd), ul(pd['landmarks']))
    if g: out.append('<details class="local-guide"><summary><h2 style="display:inline">Local guide to %s and %s</h2></summary>%s</details>' % (e(o), e(dd), ''.join(g)))
    faqs = [qa for p_ in (po, pd) for qa in p_.get('faqs', [])[:2] if len(qa) == 2]
    if faqs: out.append('<h2>More questions about %s to %s</h2>%s' % (e(o), e(dd), ''.join('<details><summary>%s</summary><p>%s</p></details>' % (e(q), e(a)) for q, a in faqs)))
    return MARK + ''.join(out), faqs

def add_faq_ld(page, faqs):
    m = re.search(r'(<script[^>]*ld\+json[^>]*>)(\s*\{[^<]*?"FAQPage".*?)(</script>)', page, re.S)
    if not m:
        ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": []}
        pre, post = None, None
    else:
        try: ld = json.loads(m.group(2))
        except Exception: return page
    ents = ld.setdefault('mainEntity', [])
    have = {x.get('name') for x in ents if isinstance(x, dict)}
    for q, a in faqs:
        if q not in have: ents.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}})
    js = json.dumps(ld, ensure_ascii=False)
    if m: return page[:m.start(2)] + js + page[m.end(2):]
    return page.replace('</head>', '<script type="application/ld+json">%s</script></head>' % js, 1)

def main():
    done = skip = miss = 0
    for dp, dn, fn in os.walk(ROOT):
        for f in fn:
            if not f.endswith('.html'): continue
            p = os.path.join(dp, f); rel = os.path.relpath(p, ROOT)
            if ONLY and rel not in ONLY: continue
            t = open(p, encoding='utf-8', errors='replace').read()
            if 'class="rx1226"' not in t or MARK in t: skip += 1; continue
            h1 = re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S).group(1) if re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S) else '')
            mm = re.match(r'\s*(.+?) to (.+?) (?:Taxi|Transfer|Cab|Minicab)', H.unescape(h1))
            if not mm: miss += 1; continue
            o, dd = mm.group(1).strip(), re.sub(r'\s*[\u2014-].*$', '', mm.group(2)).strip()
            po, pd = PROF.get(slugify(o) or '', {}), PROF.get(slugify(dd) or '', {})
            if not po and not pd: miss += 1; print('NOPROF', rel, o, '|', dd); continue
            block, faqs = render(o, dd, po, pd)
            i = t.find('<h2>Good to know</h2>', t.find('class="rx1226"'))
            if i < 0:
                m = re.search(r'</div>\s*(?:<footer|<div class="max-clicks-cta|<div class="glt-mobile|<div class="mbar|<div class="bk1224|</body>)', t[t.find('class="rx1226"'):], re.S)
                if not m: miss += 1; print('NOSPOT', rel); continue
                i = t.find('class="rx1226"') + m.start()
            page = t[:i] + block + t[i:]
            page = add_faq_ld(page, faqs)
            if re.search(r'\+44\s?\d|£\d', block): miss += 1; print('UNSAFE', rel); continue
            if APPLY:
                bp = os.path.join(BAK, rel); os.makedirs(os.path.dirname(bp), exist_ok=True)
                if not os.path.exists(bp): shutil.copy2(p, bp)
                open(p, 'w', encoding='utf-8').write(page)
            done += 1
            if ONLY: print('BUILT', rel, o, '|', dd, 'o' if po else '-', 'd' if pd else '-', len(page))
    print('deep10 %s: built=%d skipped=%d miss=%d %s' % (SITE, done, skip, miss, 'APPLIED' if APPLY else 'DRY'))

main()
