#!/usr/bin/env python3
"""GLT: rebuild reskinned (rx1226) route pages into the NATIVE GLT route layout
(section.hero > .rxh > .rxh-l, .answer, pricing table, alternating sections,
ul.ticks, FAQ details, pills) using ONLY each page's own data parsed from its
current rx1226 block. Exemplar (poplar-to-heathrow) supplies head/CSS, header,
site-wide blocks and footer; its route-specific blocks are dropped.

Usage: python3 native1226.py [--only=slug1,slug2] [--apply]
Backups: /root/px/native1226/glt/
"""
import os, re, sys, glob, json, shutil, html as H

APPLY = '--apply' in sys.argv
ONLY = None
for a in sys.argv[1:]:
    if a.startswith('--only='): ONLY = set(a.split('=', 1)[1].split(','))
ROOT = '/docker/getlondontransfer/html'
EX = ROOT + '/poplar-to-heathrow-taxi.html'
BASE = 'https://getlondontransfer.co.uk'
BAK = '/root/px/native1226/glt'
MARK = '<!--native1226-->'
PROF = {}
if os.path.exists('/root/px/place-profiles.json'):
    PROF = json.load(open('/root/px/place-profiles.json', encoding='utf-8'))
CAP = {'saloon': 'up to 4 passengers, 2 large cases', 'mpv': 'up to 6 passengers, 4 large cases',
       'v class': 'up to 7 passengers, 7 large cases'}

def rx(p, t, g=1, flags=re.S):
    m = re.search(p, t, flags)
    return m.group(g) if m else ''

def strip_tags(s):
    return re.sub(r'<[^>]+>', '', s).strip()

def load_shell():
    ex = open(EX, encoding='utf-8', errors='replace').read()
    i = ex.find('<main')
    j = ex.find('</main>')
    head = ex[:i]
    after = ex[j + len('</main>'):]
    # drop route-specific blocks after main
    for cls in ['glt-comparison-block', 'glt-origin-info', 'glt-airport-info']:
        after = re.sub(r'<(div|section)[^>]*class="[^"]*\b' + cls + r'\b[^"]*"[^>]*>.*?</\1>\s*', '', after, count=1, flags=re.S)
    # drop any enrich/deep blocks carried in exemplar
    after = re.sub(r'\s*<!--enrich1225-->\s*<section[^>]*>.*?</section>\s*', '\n', after, flags=re.S)
    after = re.sub(r'\s*<!--deep1226-->\s*<section[^>]*>.*?</section>\s*', '\n', after, flags=re.S)
    return head, after

def swap_head(head, title, desc, canon, jsonlds, crumb_html):
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, head, count=1, flags=re.S)
    h = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), h, count=1)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + canon + m.group(2), h, count=1)
    for prop in ['og:title', 'twitter:title']:
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % prop, lambda m: m.group(1) + title + m.group(2), h, count=1)
    for prop in ['og:description', 'twitter:description']:
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % prop, lambda m: m.group(1) + desc + m.group(2), h, count=1)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + canon + m.group(2), h, count=1)
    def drop(m):
        s = m.group(0)
        return '' if ('FAQPage' in s or 'BreadcrumbList' in s or 'TaxiService' in s and 'Poplar' in s or 'Poplar' in s) else s
    h = re.sub(r'<script[^>]*ld\+json[^>]*>.*?</script>', drop, h, flags=re.S)
    h = h.replace('</head>', ''.join('<script type="application/ld+json">%s</script>' % j for j in jsonlds) + '</head>', 1)
    h = re.sub(r'<nav class="crumbs"[^>]*>.*?</nav>', crumb_html, h, count=1, flags=re.S)
    return h

def parse(page):
    m = re.search(r'<div class="rx1226"[^>]*>(.*?)</div>\s*(?:<footer|<div class="max-clicks-cta|<div class="glt-mobile|<div class="mbar|<div class="bk1224|</body>)', page, re.S)
    rxb = m.group(1) if m else page
    d = {}
    d['h1'] = strip_tags(rx(r'<h1>(.*?)</h1>', rxb))
    mm = re.match(r'(.+?) to (.+?) Taxi$', d['h1'])
    if not mm: return None
    d['o'], d['d'] = mm.group(1), mm.group(2)
    d['miles'] = int(rx(r'~(\d+) miles', rxb) or 0)
    d['mins'] = int(rx(r'around (\d+) minutes', rxb) or rx(r'[Aa]round (\d+) min', page) or 0)
    d['price'] = int(rx(r'from <b>\u00a3(\d+)</b>', rxb) or 0)
    d['rows'] = [(strip_tags(a), int(b)) for a, b in re.findall(r'<tr><td>(.*?)</td><td><b>\u00a3(\d+)</b></td></tr>', rxb)]
    pk = re.search(r'Picking up in [^<]*</h2><p>(.*?)</p><p class="sm">(.*?)</p>', rxb, re.S)
    d['pick'], d['pick_tip'] = (pk.group(1).strip(), strip_tags(pk.group(2))) if pk else ('', '')
    ar = re.search(r'Arriving at [^<]*</h2><p>(.*?)</p><p class="sm">Driver tip: (.*?)</p>', rxb, re.S)
    d['arr'], d['arr_tip'] = (ar.group(1).strip(), strip_tags(ar.group(2))) if ar else ('', '')
    gk = rx(r'<h2>Good to know</h2>(.*?)<h2>', rxb)
    d['faq'] = [(strip_tags(q), strip_tags(a)) for q, a in re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', gk, re.S)]
    d['rel'] = re.findall(r'<a href="([^"]+)">([^<]+)</a>', rx(r'<p class="rel">(.*?)</p>', rxb))
    crumb = rx(r'<p class="sm">(<a href=.*?)</p>', rxb)
    d['crumb'] = re.findall(r'<a href="([^"]+)"[^>]*>([^<]+)</a>', crumb)[:2]
    deep = rx(r'<!--deep1226-->(.*?)</section>', page)
    d['guide'] = strip_tags(rx(r'<p[^>]*>(.*?)</p>', deep)) if deep else ''
    dq = re.search(r'<summary[^>]*>(.*?)</summary>\s*<p[^>]*>(.*?)</p>', deep or '', re.S)
    if dq: d['faq'].append((strip_tags(dq.group(1)), strip_tags(dq.group(2))))
    en = rx(r'<!--enrich1225-->\s*<section[^>]*>(.*?)</section>', page)
    jp = re.search(r'journey</h2>\s*<p>(.*?)</p>', en, re.S)
    d['journey'] = strip_tags(jp.group(1)) if jp else ''
    d['veh'] = [(strip_tags(a), strip_tags(b)) for a, b in re.findall(r'<b[^>]*>(.*?)</b><br><span[^>]*>(.*?)</span>', rx(r'Choose your vehicle</h2>(.*?)<h2', en))]
    d['incl'] = [strip_tags(x) for x in re.findall(r'<li>(.*?)</li>', rx(r'prebook</h2>\s*<ul[^>]*>(.*?)</ul>', en))]
    d['why'] = [(strip_tags(a), strip_tags(b)) for a, b in re.findall(r'<b[^>]*>(.*?)</b><br><span[^>]*>(.*?)</span>', rx(r'hailing on the day\?</h2>(.*?)<div style="text-align', en))]
    rv = re.search(r'<a href="([^"]+)"[^>]*>\u21c4 Travelling the other way\? ([^<]*?) fares', page)
    d['rev'] = (rv.group(1), H.unescape(rv.group(2))) if rv else None
    d['title'] = rx(r'<title>(.*?)</title>', page)
    d['desc'] = rx(r'<meta name="description" content="([^"]*)"', page)
    d['canon'] = rx(r'<link rel="canonical" href="([^"]*)"', page)
    return d

def vname(n):
    return {'mpv': 'MPV', 'v class': 'V Class', 's class': 'S Class'}.get(n.lower(), n)

def img_for(dslug, oslug):
    for s in (dslug, oslug):
        for ext in ('webp', 'jpg'):
            p = '/images/locations/%s.%s' % (s, ext)
            if os.path.exists(ROOT + p): return p
    return ''


AIRWORDS = ('airport', 'terminal')
def design_sections(o, dd, po, pd, oslug='', h='h2', wrap=lambda s: s):
    e = H.escape
    out = []
    def sec(title, body): out.append(wrap('<%s>%s</%s>%s' % (h, title, h, body)))
    def ul(xs): return '<ul>%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in xs if isinstance(x, str))
    def place(n, p_, side, slug):
        if p_.get('overview'): sec('About %s' % e(n), ''.join('<p>%s</p>' % e(p_[k]) for k in ('overview', 'history', 'character') if p_.get(k)))
        if p_.get('transport'): sec('Getting around %s' % e(n), '<p>%s</p>' % e(p_['transport']))
        if side == 'o' and p_.get('pickups'):
            pk = [x for x in p_['pickups'] if isinstance(x, str) and ('airport' in slug or not any(w in x.lower() for w in AIRWORDS))]
            if pk: sec('Pickup points in %s' % e(n), ul(pk))
        if side == 'd' and p_.get('dropoffs'): sec('Drop-off points at %s' % e(n), ul(p_['dropoffs']))
        if side == 'd' and p_.get('landmarks'): sec('Popular places in %s' % e(n), ul(p_['landmarks']))
        for k, t in (('hotels', 'Hotels in %s we serve'), ('healthcare', 'Hospitals and clinics near %s'), ('education', 'Schools and universities in %s'), ('shopping', 'Shopping in %s')):
            if p_.get(k): sec(t % e(n), ul(p_[k]))
        if p_.get('events'): sec('Events and busy days in %s' % e(n), '<p>%s</p>' % e(p_['events']))
        if p_.get('airport_notes'): sec('Airport runs from %s' % e(n), '<p>%s</p>' % e(p_['airport_notes']))
        if p_.get('parking'): sec('Parking and waiting in %s' % e(n), '<p>%s</p>' % e(p_['parking']))
        if p_.get('local_tips'): sec('Local tips for %s' % e(n), ul(p_['local_tips']))
    place(o, po, 'o', oslug); place(dd, pd, 'd', '')
    tm = ''.join('<p><strong>%s:</strong> %s</p>' % (e(n), e(p_['timing'])) for n, p_ in ((o, po), (dd, pd)) if p_.get('timing'))
    if tm: sec('Best times to travel', tm)
    ac = ''.join('<p><strong>%s:</strong> %s</p>' % (e(n), e(p_['access'])) for n, p_ in ((o, po), (dd, pd)) if p_.get('access'))
    if ac: sec('Accessibility and stopping rules', ac)
    if po.get('luggage'): sec('Luggage and vehicle advice', '<p>%s</p>' % e(po['luggage']))
    faqs = [qa for p_ in (po, pd) for qa in p_.get('faqs', []) if len(qa) == 2]
    if faqs: sec('Frequently asked questions', ''.join('<h3>%s</h3><p>%s</p>' % (e(q), e(a)) for q, a in faqs))
    return out, faqs

def build(d, slug):
    e = H.escape
    o, dd = d['o'], d['d']
    oslug = slug.split('-to-')[0]
    dslug = re.sub(r'-taxi$', '', slug.split('-to-', 1)[1])
    price = d['price']
    pr_txt = ('a fixed \u00a3%d' % price) if price else 'a fixed fare agreed before you travel'
    chips = []
    if price: chips.append('From \u00a3%d' % price)
    if d['miles']: chips.append('Distance %d mi' % d['miles'])
    if d['mins']: chips.append('Around %d min' % d['mins'])
    chips.append('Meet &amp; greet')
    img = img_for(dslug, oslug)
    fig = ('<figure class="rxh-img"><img alt="Chauffeur car for %s to %s (illustration)" decoding="async" loading="eager" src="%s" width="960" height="640"></figure>' % (e(o), e(dd), img)) if img else ''
    hero = ('<section class="hero"><div class="rxh-host wrap"><div class="rxh"><div class="rxh-l">'
            '<p class="eyebrow">Private transfers \u00b7 fixed fares</p>'
            '<h1>%s to %s Taxi \u2014 %s</h1>'
            '<p class="glt-ai-summary"><strong>Door-to-door private hire.</strong> Licensed driver, fixed fare per car, meet &amp; greet and luggage help. Pre-book online, by phone or on WhatsApp.</p>'
            '<p class="lead">From %s to %s for %s per car. About %d miles%s.</p>'
            '<div class="chips" style="display:flex;flex-wrap:wrap;gap:8px">%s</div>'
            '<div class="cta"><a class="btn primary" href="/booking.html">Book this transfer</a><a class="btn ghost" href="tel:+442088889988">Call +44 20 8888 9988</a><a class="btn ghost" href="https://wa.me/442088889988" rel="nofollow noopener" target="_blank">WhatsApp</a></div>'
            '%s</div><div class="rxh-r"></div></div></div></section>'
            % (e(o), e(dd), ('Fixed Fare from \u00a3%d' % price) if price else 'Fixed Fare', e(o), e(dd), pr_txt, d['miles'], (', usually around %d minutes door to door' % d['mins']) if d['mins'] else '',
               ''.join('<span class="chip">%s</span>' % c for c in chips), fig))
    answer = ('<section><div class="wrap"><div class="answer"><span class="tag">In short</span>'
              '<p>A pre-booked private car from %s to %s costs %s per car, not per person. The trip is about %d miles%s; allow extra at peak times.</p></div></div></section>'
              % (e(o), e(dd), pr_txt, d['miles'], (' and usually takes around %d minutes' % d['mins']) if d['mins'] else ''))
    secs = [hero, answer]
    alt = [True]
    def sec(inner):
        cls = ' class="alt"' if alt[0] else ''
        alt[0] = not alt[0]
        secs.append('<section%s><div class="wrap">%s</div></section>' % (cls, inner))
    if d['rows']:
        rows = ''.join('<tr><td>%s</td><td>%s</td><td><b>\u00a3%d</b></td></tr>' % (e(vname(n)), CAP.get(n.lower(), '<a href="/fleet.html">see our fleet</a>'), v) for n, v in d['rows'])
        sec('<h2>%s to %s pricing</h2><div class="tablewrap"><table><thead><tr><th>Vehicle</th><th>Capacity</th><th>%s \u2192 %s</th></tr></thead><tbody>%s</tbody></table></div>'
            '<p class="note">Per car, not per person. The fare is fixed when you book: no meter, no surge.</p>'
            '<div class="cta"><a class="btn primary" href="/booking.html">Book %s to %s now</a><a class="btn ghost" href="tel:+442088889988">Call +44 20 8888 9988</a></div>' % (e(o), e(dd), e(o), e(dd), rows, e(o), e(dd)))
    # journey para = origin blurb + destination blurb, already shown under pickup/arrival
    route = '' if (d['pick'] or d['arr']) else ''.join('<p>%s</p>' % e(x) for x in (d['journey'],) if x)
    if route and not (PROF.get(oslug) or PROF.get(dslug)): sec('<h2>The route from %s to %s</h2>%s' % (e(o), e(dd), route))
    if d['pick']: sec('<h2>Where we collect you in %s</h2><p>%s</p>%s' % (e(o), d['pick'], ('<p><strong>Pickup tip:</strong> %s</p>' % e(d['pick_tip'])) if d['pick_tip'] else ''))
    if d['arr']: sec('<h2>Arriving at %s</h2><p>%s</p>%s' % (e(dd), d['arr'], ('<p><strong>Driver tip:</strong> %s</p>' % e(d['arr_tip'])) if d['arr_tip'] else ''))
    po = PROF.get(oslug, {}); pd = PROF.get(dslug, {})
    def ul(xs): return '<ul class="ticks">%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in xs)
    pout, pf = design_sections(o, dd, po, pd, oslug)
    for x in pout: sec(x)
    d['faq_profile'] = pf
    if d['faq']: sec('<h2>Good to know</h2>%s' % (''.join('<details><summary>%s</summary><p>%s</p></details>' % (e(q), e(a)) for q, a in d['faq'])))
    if d['incl']: sec('<h2>What the fare includes</h2><ul class="ticks">%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in d['incl']))
    if d['why']: sec('<h2>Why pre-book</h2><ul class="ticks">%s</ul>' % ''.join('<li><strong>%s</strong> %s</li>' % (e(a), e(b)) for a, b in d['why']))
    pills = ''.join('<a href="%s">%s</a>' % (u, e(H.unescape(t))) for u, t in d['rel'])
    if d['rev']: pills = '<a href="%s">%s</a>' % (d['rev'][0], e(d['rev'][1])) + pills
    if pills: sec('<h2>More routes from %s</h2><div class="pills">%s</div>' % (e(o), pills))
    if d['crumb']: sec('<h2>More pickup areas</h2><div class="pills">%s</div>' % ''.join('<a href="%s">%s</a>' % (u, e(H.unescape(t))) for u, t in d['crumb']))
    secs.append('<section><div class="wrap"><p class="note">Distances and times are planning estimates; your exact fixed fare is confirmed when you book.</p></div></section>')
    main = '<main id="main">' + MARK + ''.join(secs) + '</main>'
    crumb = '<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / %s%s / %s to %s</nav>' % (
        ''.join('<a href="%s">%s</a> / ' % (u, e(H.unescape(t))) for u, t in d['crumb'][:1]),
        ('<a href="%s">%s</a>' % (d['crumb'][1][0], e(H.unescape(d['crumb'][1][1])))) if len(d['crumb']) > 1 else '',
        e(o), e(dd))
    crumb = crumb.replace(' /  / ', ' / ')
    faqld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d['faq'] + d.get('faq_profile', [])]})
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"}]
    for k, (u, t) in enumerate(d['crumb'][:2]):
        items.append({"@type": "ListItem", "position": k + 2, "name": H.unescape(t), "item": BASE + u})
    items.append({"@type": "ListItem", "position": len(items) + 1, "name": "%s to %s" % (o, dd)})
    bcld = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items})
    return main, crumb, [faqld, bcld]

def main():
    head0, after = load_shell()
    files = sorted(glob.glob(ROOT + '/*-to-*.html'))
    done = skip = bad = 0
    for f in files:
        slug = os.path.basename(f)[:-5]
        if ONLY and slug not in ONLY: continue
        t = open(f, encoding='utf-8', errors='replace').read()
        if 'class="rx1226"' not in t or MARK in t:
            skip += 1; continue
        d = parse(t)
        if not d or not d['miles']:
            bad += 1; print('PARSE FAIL', slug); continue
        mainh, crumb, lds = build(d, slug)
        canon = d['canon'] or (BASE + '/' + slug + '.html')
        head = swap_head(head0, d['title'], d['desc'], canon, lds, crumb)
        page = head + mainh + after.replace('Poplar \u21c4 Heathrow Airport', '%s \u21c4 %s' % (H.escape(d['o']), H.escape(d['d'])))
        shell = re.sub(r'<script[^>]*ld\+json[^>]*>[^<]*FAQPage.*?</script>', '', page.replace(mainh, ''), flags=re.S)
        ok_names = H.escape(d['o']) + H.escape(d['d'])
        prof_txt = json.dumps(PROF.get(slug.split('-to-')[0], {})) + json.dumps(PROF.get(slug.split('-to-', 1)[-1][:-5] if slug.endswith('-taxi') else '', {}))
        if shell.count('Poplar') > shell.count(ok_names) * 0 + (2 * ok_names.count('Poplar') * 10) or ('Poplar' in mainh and 'Poplar' not in prof_txt + ok_names):
            bad += 1; print('POPLAR LEAK', slug); continue
        if APPLY:
            os.makedirs(BAK, exist_ok=True)
            bp = os.path.join(BAK, slug + '.html')
            if not os.path.exists(bp): shutil.copy2(f, bp)
            open(f, 'w', encoding='utf-8').write(page)
        done += 1
        if ONLY: print('BUILT', slug, 'len', len(page), 'faq', len(d['faq']), 'rows', len(d['rows']), 'img', bool(img_for(re.sub(r'-taxi$', '', slug.split('-to-', 1)[1]), slug.split('-to-')[0])))
    print('glt native: built=%d skipped=%d bad=%d' % (done, skip, bad))
    print('NATIVE1226', 'APPLIED' if APPLY else 'DRY')

main()
