#!/usr/bin/env python3
"""HLT: rebuild rx1226 town-to-town route pages in the NATIVE HLT route layout
(exemplar /heathrow-to-aylesbury/: section.phero hero, alternating section.px / .px.m blocks
with .g > .hd2 h2 + .ct, details FAQ, Related journeys, section.cta.pcta, route map).
Data: the page's own rx1226 content (+ DeepSeek place profiles). No fares are invented:
rx pages have no HLT fare, so the price block offers a written fixed quote, as the exemplar does.
Phone: each page keeps the call number it already used.
Usage: python3 hltnative.py [--only=rel1,rel2] [--apply]   Source: /root/px/deep10/hlt (pre-enrich copies)
"""
import os, re, sys, json, shutil, html as H, urllib.parse as U

ROOT = '/docker/heathrowlicensedtaxis/html'
SRC = '/root/px/deep10/hlt'
EX = ROOT + '/heathrow-to-aylesbury/index.html'
BASE = 'https://heathrowlicensedtaxis.co.uk'
BAK = '/root/px/hltnative1226'
MARK = '<!--hltnative1226-->'
APPLY = '--apply' in sys.argv
ONLY = None
for a in sys.argv[1:]:
    if a.startswith('--only='): ONLY = set(a.split('=', 1)[1].split(','))
PROF = json.load(open('/root/px/place-profiles.json', encoding='utf-8'))

def slugify(n):
    s = re.sub(r'[^a-z0-9]+', '-', H.unescape(n).lower().replace("'", '').replace('&', 'and')).strip('-')
    return s if s in PROF else None

def rx(p, t, flags=re.S):
    m = re.search(p, t, flags)
    return m.group(1) if m else ''

def st(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', H.unescape(s))).strip()

def shell():
    ex = open(EX, encoding='utf-8', errors='replace').read()
    i, j = ex.find('<main'), ex.find('</main>')
    head, after = ex[:i], ex[j + len('</main>'):]
    why = rx(r'<h2>Why book your[^<]*</h2></div><div class="ct">(.*?)</div></div></div></section>', ex)
    return head, after, why

def swap_head(head, title, desc, canon, lds):
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, head, count=1, flags=re.S)
    h = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), h, count=1)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + canon + m.group(2), h, count=1)
    for p in ('og:title', 'twitter:title'):
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % p, lambda m: m.group(1) + title + m.group(2), h, count=1)
    for p in ('og:description', 'twitter:description'):
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % p, lambda m: m.group(1) + desc + m.group(2), h, count=1)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + canon + m.group(2), h, count=1)
    h = re.sub(r'<script[^>]*ld\+json[^>]*>.*?</script>', lambda m: '' if re.search(r'Aylesbury|FAQPage|BreadcrumbList', m.group(0)) else m.group(0), h, flags=re.S)
    return h.replace('</head>', ''.join('<script type="application/ld+json">%s</script>' % j for j in lds) + '</head>', 1)

def parse(t):
    d = {}
    d['h1'] = st(rx(r'<h1[^>]*>(.*?)</h1>', t))
    m = re.match(r'(.+?) to (.+?) Taxi', d['h1'])
    if not m: return None
    d['o'], d['d'] = m.group(1), m.group(2)
    meta = st(rx(r'<p class="meta">(.*?)</p>', t))
    d['miles'] = rx(r'~(\d+) miles', meta); d['mins'] = rx(r'(\d+) minute', meta)
    if not d['mins']: d['mins'] = rx(r'[Aa]round (\d+) minutes', t)
    d['phone'] = rx(r'<a class="b2" href="tel:([+0-9]+)"', t)
    d['phone_txt'] = st(rx(r'<a class="b2" href="tel:[+0-9]+"[^>]*>(.*?)</a>', t)).replace('Call ', '')
    cards = re.findall(r'<div class="card">(.*?)</div>', t, re.S)
    d['pick'] = d['arr'] = d['pick_tip'] = d['arr_tip'] = ''
    for c in cards:
        hh = st(rx(r'<h[23][^>]*>(.*?)</h[23]>', c)); ps = [st(x) for x in re.findall(r'<p[^>]*>(.*?)</p>', c, re.S)]
        tip = next((p for p in ps if re.match(r'(Driver tip|Pickup tip|Tip)', p)), '')
        body = ' '.join(p for p in ps if p != tip)
        if hh.startswith('Picking up'): d['pick'], d['pick_tip'] = body, re.sub(r'^[^:]+:\s*', '', tip)
        elif hh.startswith('Arriving'): d['arr'], d['arr_tip'] = body, re.sub(r'^[^:]+:\s*', '', tip)
    gk = rx(r'<h2>Good to know</h2>(.*?)<h2>', t)
    d['faq'] = [(st(q), st(a)) for q, a in re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', gk, re.S)]
    d['rel'] = [(u, st(x)) for u, x in re.findall(r'<a href="([^"]+)">(.*?)</a>', rx(r'<p class="rel">(.*?)</p>', t))]
    rv = re.search(r'<a href="([^"]+)"[^>]*>\u21c4 Travelling the other way\? ([^<]*?) fares', t)
    d['rev'] = (rv.group(1), H.unescape(rv.group(2))) if rv else None
    en = rx(r'<!--enrich1225-->\s*<section[^>]*>(.*?)</section>', t)
    d['veh'] = [(st(a), st(b)) for a, b in re.findall(r'<b[^>]*>(.*?)</b><br><span[^>]*>(.*?)</span>', rx(r'Choose your vehicle</h2>(.*?)<h2', en))]
    d['incl'] = [st(x) for x in re.findall(r'<li>(.*?)</li>', rx(r'prebook</h2>\s*<ul[^>]*>(.*?)</ul>', en))]
    d['map'] = rx(r'(<!--rmap1226-->\s*<section.*?</section>)', t)
    d['title'] = rx(r'<title>(.*?)</title>', t)
    d['desc'] = rx(r'<meta name="description" content="([^"]*)"', t)
    d['canon'] = rx(r'<link rel="canonical" href="([^"]*)"', t)
    d['crumb'] = re.findall(r'<a href="([^"]+)"[^>]*>([^<]+)</a>', rx(r'<p class="sm">(<a href=.*?)</p>', t))[:2]
    return d

def build(d, rel, why_ex):
    e = H.escape
    o, dd = d['o'], d['d']
    po, pd = PROF.get(slugify(o) or '', {}), PROF.get(slugify(dd) or '', {})
    phone, ptxt = d['phone'] or '+442033940595', d['phone_txt'] or '020 3394 0595'
    alt = [False]; out = []
    def px(h2, ct):
        cls = 'px m' if alt[0] else 'px'; alt[0] = not alt[0]
        out.append('<section class="%s"><div class="wrap"><div class="g"><div class="hd2"><h2>%s</h2></div><div class="ct">%s</div></div></div></section>' % (cls, h2, ct))
    def ul(xs): return '<ul>%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in xs if isinstance(x, str))
    crumb = '<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a>%s<span class="sep">/</span><span>%s to %s</span></nav>' % (
        ''.join('<span class="sep">/</span><a href="%s">%s</a>' % (u, e(H.unescape(t))) for u, t in d['crumb'][:2]), e(o), e(dd))
    intro = '%s to %s is about %s miles%s. We collect you from your door at a fixed price agreed before you travel.' % (
        e(o), e(dd), d['miles'], (', usually around %s minutes' % d['mins']) if d['mins'] else '')
    hero = ('<section class="phero"><div class="ph" style="--img:var(--i-vcl)"></div><div class="wrap"><div class="pt">%s'
            '<div class="lab"><i></i>%s &rarr; %s &middot; Fixed fares, 24/7</div><h1>%s to %s Taxi</h1><p>%s</p>'
            '<div class="acts"><a class="btn sol" href="/booking/">Get a fixed-price quote</a><a class="btn out" href="tel:%s">Call %s</a></div></div></div></section>'
            % (crumb, e(o), e(dd), e(o), e(dd), intro, phone, e(ptxt)))
    caps = []
    for n, s in d['veh']:
        pa = re.search(r'(\d+(?:-\d+)?) passengers?', s); ca = re.search(r'(\d+) (?:large )?(?:suit)?cases?', s)
        caps.append('<tr><td>%s</td><td class="c">%s</td><td class="c">%s</td><td class="r">Fixed quote</td></tr>' % (e(n), pa.group(1) if pa else '', ca.group(1) if ca else ''))
    tbl = ('<table class="hlt-pt"><caption>%s &rarr; %s vehicles</caption><thead><tr><th>Vehicle</th><th class="c">Passengers</th><th class="c">Large cases</th><th class="r">Fare</th></tr></thead><tbody>%s</tbody></table>' % (e(o), e(dd), ''.join(caps))) if caps else ''
    px('%s to %s taxi prices' % (e(o), e(dd)), tbl + '<p><strong>Distance:</strong> about %s miles%s</p><p>Every fare is fixed per car and confirmed in writing before you book &ndash; no meter and no surge. <a href="/booking/">Get your fixed-price quote</a> in under a minute.</p>'
       % (d['miles'], (' &middot; <strong>Typical journey:</strong> around %s minutes' % d['mins']) if d['mins'] else ''))
    route = ''
    if d['pick']: route += '<p><strong>Collecting you in %s:</strong> %s</p>' % (e(o), e(d['pick'])) + (('<p>%s</p>' % e(d['pick_tip'])) if d['pick_tip'] else '')
    if d['arr']: route += '<p><strong>Arriving at %s:</strong> %s</p>' % (e(dd), e(d['arr'])) + (('<p>%s</p>' % e(d['arr_tip'])) if d['arr_tip'] else '')
    if route: px('The route to %s' % e(dd), route)
    if pd.get('overview'): px('About %s' % e(dd), '<p>%s</p>' % e(pd['overview']))
    pk = [x for x in po.get('pickups', []) if isinstance(x, str) and not re.search(r'airport|terminal', x, re.I)]
    if pk: px('Pickup points in %s' % e(o), ul(pk))
    if pd.get('dropoffs'): px('Drop-off points in %s' % e(dd), ul(pd['dropoffs']))
    if pd.get('landmarks'): px('Areas and places we cover in %s' % e(dd), ul(pd['landmarks']))
    if pd.get('local_tips'): px('Local tips for %s' % e(dd), ul(pd['local_tips'][:6]))
    if d['rev']: px('Heading back to %s from %s' % (e(o), e(dd)), '<p>Need the return trip? We run the same fixed-price service the other way: <a href="%s">%s</a>. We collect from your door and you only pay the fare we quote.</p>' % (d['rev'][0], e(d['rev'][1])))
    whyc = ('<ul>%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in d['incl'])) if d['incl'] else why_ex
    px('Why book your %s transfer with us' % e(dd), whyc)
    faqs = d['faq'] + [tuple(q) for q in (po.get('faqs', [])[:2] + pd.get('faqs', [])[:2]) if len(q) == 2]
    if faqs: px('%s to %s: your questions answered' % (e(o), e(dd)), ''.join('<details><summary>%s</summary><p>%s</p></details>' % (e(q), e(a)) for q, a in faqs))
    if d['rel']: px('Related journeys', '<p>Nearby: %s.</p>' % ', '.join('<a href="%s">%s</a>' % (u, e(x)) for u, x in d['rel']))
    out.append('<section class="cta pcta"><div class="ph" style="--img:var(--i-hero)"></div><div class="wrap"><h2>Book your %s to %s taxi</h2><p>Tell us your pickup time and address and we will confirm a fixed fare in writing.</p><div class="acts"><a class="btn sol" href="/booking/">Get a fixed-price quote</a><a class="btn out" href="tel:%s">Call %s</a></div></div></section>' % (e(o), e(dd), phone, e(ptxt)))
    mp = d['map'] or ('<!--rmap1226--><section style="max-width:980px;margin:1.8rem auto;padding:0 1.3rem" class="rmap1226"><h2 style="color:#2563eb;font-size:1.2rem;margin:0 0 .6rem">Route map: %s to %s</h2><iframe title="Map of the route from %s to %s" src="https://maps.google.com/maps?saddr=%s&amp;daddr=%s&amp;output=embed" width="100%%" height="340" style="border:0;border-radius:12px;display:block" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe><p style="font-size:.85rem;opacity:.75;margin:.5rem 0 0">Map for guidance; your driver follows live traffic on the day.</p></section>'
          % (e(o), e(dd), e(o), e(dd), U.quote_plus(o + ', UK'), U.quote_plus(dd + ', UK')))
    main = '<main>' + MARK + hero + ''.join(out) + mp + '</main>'
    faqld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]})
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"}] + [
        {"@type": "ListItem", "position": k + 2, "name": H.unescape(t), "item": BASE + u} for k, (u, t) in enumerate(d['crumb'][:2])]
    items.append({"@type": "ListItem", "position": len(items) + 1, "name": "%s to %s" % (o, dd)})
    bc = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items})
    return main, [faqld, bc]

def main():
    head0, after, why_ex = shell()
    done = bad = 0
    for dp, dn, fn in os.walk(SRC):
        for f in fn:
            if f != 'index.html': continue
            src = os.path.join(dp, f); rel = os.path.relpath(src, SRC)
            if ONLY and rel not in ONLY: continue
            t = open(src, encoding='utf-8', errors='replace').read()
            if 'class="rx1226"' not in t: continue
            d = parse(t)
            if not d or not d['miles']: bad += 1; print('PARSE FAIL', rel); continue
            mainh, lds = build(d, rel, why_ex)
            canon = d['canon'] or BASE + '/' + os.path.dirname(rel) + '/'
            page = swap_head(head0, d['title'], d['desc'], canon, lds) + mainh + after
            if 'Aylesbury' in page and 'Aylesbury' not in d['o'] + d['d']: bad += 1; print('LEAK', rel); continue
            if re.search(r'\u00a3\d', mainh): bad += 1; print('PRICE?', rel); continue
            dst = os.path.join(ROOT, rel)
            if APPLY:
                bp = os.path.join(BAK, rel); os.makedirs(os.path.dirname(bp), exist_ok=True)
                if not os.path.exists(bp) and os.path.exists(dst): shutil.copy2(dst, bp)
                open(dst, 'w', encoding='utf-8').write(page)
            done += 1
            if ONLY: print('BUILT', rel, len(page), 'faq', page.count('<details>'), 'veh', len(d['veh']), 'pick', bool(d['pick']), 'phone', d['phone'])
    print('hlt native: built=%d bad=%d %s' % (done, bad, 'APPLIED' if APPLY else 'DRY'))

main()
