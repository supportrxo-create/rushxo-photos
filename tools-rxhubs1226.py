#!/usr/bin/env python3
# Build crawlable hub/directory pages on rushxo.co.uk so every rebuilt page is
# reachable by internal links (not only the sitemap), and link the hubs from
# already-indexed pages (site-index.html, routes.html).
# Hubs: /all-routes.html (master, also fixes the breadcrumb target on the new
# route pages), /routes-a-to-l.html, /routes-m-to-z.html, /local-taxi-areas.html,
# /travel-guides-advice.html, /venues-hotels-transfers.html
# Dry run by default; --apply writes. Backups: /root/px/rxhubs1226/
import json, os, re, sys, glob, time, html, shutil
RX = '/var/www/rushxo.co.uk'; HERE = os.path.dirname(os.path.abspath(__file__))
APPLY = '--apply' in sys.argv
BK = '/root/px/rxhubs1226'; os.makedirs(BK, exist_ok=True)
MARK = '<!--rxhubs1226-->'

p1 = json.load(open('/root/px/rxbuild1226/plan.json'))
p2 = json.load(open('/root/px/rxbuild1226/plan2.json'))
types = {}
for l in open(os.path.join(HERE, 'guide-slugs.txt')):
    if '|' in l:
        s, t = l.strip().split('|'); types[s] = t
GUIDE_T = {'advice','compare','guide','event','daytrip','rental','trade','lang-ru','lang-es','lang-ar','routeguide'}
PLACE_T = {'venue','hotel','hospital','campus','station','corporate','airport','service'}
routes, areas, guides, places = [], [], [], []
for s in sorted(set(p1['built']) | set(p1['kept']) | set(p2['built'])):
    t = types.get(s)
    if t in GUIDE_T: guides.append(s)
    elif t in PLACE_T: places.append(s)
    elif t == 'area': areas.append(s)
    elif s.startswith(('taxi-from-', 'routes-from-')) or re.search(r'-(taxi|transfers)$', s) and '-to-' not in s: areas.append(s)
    elif '-to-' in s: routes.append(s)
    else: guides.append(s)

def pretty(s):
    s = re.sub(r'-(taxi|transfers?)$', '', s)
    for pre in ('taxi-from-', 'routes-from-'):
        if s.startswith(pre): s = s[len(pre):] + ' (pickups)'
    w = s.replace('-to-', ' \u2192 ').replace('-', ' ').title()
    w = re.sub(r'\b([A-Z][a-z]?\d{1,2}[A-Za-z]?)\b', lambda m: m[1].upper(), w)
    return w.replace(' \u2192 ', ' to ')

def esc(x): return html.escape(x, quote=True)
def template():
    for cand in ('bath-to-heathrow-taxi.html', 'oxford-to-heathrow-taxi.html'):
        p = os.path.join(RX, cand)
        if os.path.exists(p):
            s = open(p, encoding='utf-8', errors='replace').read()
            m = re.search(r'(?s)^(.*?)<main\b[^>]*>.*</main>(.*)$', s)
            if m: return m[1], m[2]
    raise SystemExit('no template')
def head_swap(head, title, desc, slug):
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % esc(title), head, flags=re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m[1] + esc(desc), head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m[1] + 'https://rushxo.co.uk/%s.html' % slug, head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + esc(title), head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m[1] + esc(desc), head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m[1] + 'https://rushxo.co.uk/%s.html' % slug, head)
    head = re.sub(r'(?s)<script type="application/ld\+json">.*?</script>', '', head)
    return head

HUBS = {
 'all-routes': ('All Routes & Directory | Rushxo', 'Every Rushxo route, area, venue and travel guide in one directory: fixed-fare private hire across London and the UK.'),
 'routes-a-to-l': ('UK Taxi Routes Directory A\u2013L | Rushxo', 'Fixed-fare private transfer routes starting A to L: airports, cruise terminals, stations and venues across the UK.'),
 'routes-m-to-z': ('UK Taxi Routes Directory M\u2013Z | Rushxo', 'Fixed-fare private transfer routes starting M to Z: airports, cruise terminals, stations and venues across the UK.'),
 'local-taxi-areas': ('Local Taxi Areas We Cover | Rushxo', 'Towns, boroughs and postcodes with pre-booked Rushxo pickups: fixed per-vehicle fares, 24/7, airport and cruise runs.'),
 'travel-guides-advice': ('Travel Guides & Taxi Advice | Rushxo', 'Honest guides and advice: airport transfer costs, pre-booking vs apps, day trips, strike days and travelling with luggage.'),
 'venues-hotels-transfers': ('Venues, Hotels & Transfers | Rushxo', 'Transfers for venues, hotels, hospitals, universities and stations: pre-booked, fixed fare, meet and greet.'),
}
NAV = '<p class="hubnav1226">Browse: ' + ' \u00b7 '.join('<a href="/%s.html">%s</a>' % (k, t.split('|')[0].strip()) for k, t in [(k, v[0]) for k, v in HUBS.items()]) + '</p>'
def linklist(slugs):
    return '<ul style="columns:2;column-gap:2.5rem;list-style:none;padding:0">%s</ul>' % ''.join(
        '<li style="margin:0 0 .45rem"><a href="/%s.html">%s</a></li>' % (s, esc(pretty(s))) for s in slugs)
def hubpage(slug, title, desc, inner):
    head, tail = TPL
    hero = '<div class="hero"><div class="wrap"><p style="letter-spacing:.14em;text-transform:uppercase;font-size:.8rem;font-weight:800">Directory</p><h1>%s</h1><p>%s</p>%s</div></div>' % (esc(title.split('|')[0].strip()), esc(desc), NAV)
    return head_swap(head, title, desc, slug) + '<main>' + hero + inner + '</main>' + tail

def sec(h2, body, alt=False):
    return '<section class="s%s"><div class="wrap"><h2>%s</h2>%s</div></section>' % (' alt' if alt else '', esc(h2), body)

def main():
    global TPL
    TPL = template()
    ra = [s for s in routes if s[0] <= 'l']; rz = [s for s in routes if s[0] > 'l']
    pages = {
     'routes-a-to-l': hubpage('routes-a-to-l', *HUBS['routes-a-to-l'], sec('Routes A\u2013L (%d)' % len(ra), linklist(ra))),
     'routes-m-to-z': hubpage('routes-m-to-z', *HUBS['routes-m-to-z'], sec('Routes M\u2013Z (%d)' % len(rz), linklist(rz))),
     'local-taxi-areas': hubpage('local-taxi-areas', *HUBS['local-taxi-areas'], sec('Areas we cover (%d)' % len(areas), linklist(areas))),
     'travel-guides-advice': hubpage('travel-guides-advice', *HUBS['travel-guides-advice'], sec('Guides & advice (%d)' % len(guides), linklist(guides))),
     'venues-hotels-transfers': hubpage('venues-hotels-transfers', *HUBS['venues-hotels-transfers'], sec('Venues, hotels & services (%d)' % len(places), linklist(places))),
    }
    master = ''.join([
        sec('Route directory', '<p>Fixed-fare, pre-booked private transfers on %d routes.</p><ul><li><a href="/routes-a-to-l.html">Routes A\u2013L</a></li><li><a href="/routes-m-to-z.html">Routes M\u2013Z</a></li></ul>' % len(routes)),
        sec('Local areas', '<p><a href="/local-taxi-areas.html">%d towns, boroughs and postcodes we pick up from</a>.</p>' % len(areas), True),
        sec('Venues, hotels & services', '<p><a href="/venues-hotels-transfers.html">%d venue, hotel, hospital and station transfer pages</a>.</p>' % len(places)),
        sec('Guides & advice', '<p><a href="/travel-guides-advice.html">%d honest guides</a> on fares, pre-booking vs apps, day trips and more.</p>' % len(guides), True),
        sec('Main services', '<ul><li><a href="/airport-transfers.html">Airport transfers</a></li><li><a href="/routes.html">Popular routes</a></li><li><a href="/site-index.html">Full site index</a></li><li><a href="/rushxo-booking.html">Book now</a></li></ul>'),
    ])
    pages['all-routes'] = hubpage('all-routes', *HUBS['all-routes'], master)
    for slug, pg in pages.items():
        print(('APPLY ' if APPLY else 'DRY '), slug, len(pg))
        if APPLY:
            p = os.path.join(RX, slug + '.html'); open(p, 'w', encoding='utf-8').write(pg); shutil.chown(p, 'www-data', 'www-data')
    # link hubs from indexed pages
    for anchor in ('site-index.html', 'routes.html'):
        p = os.path.join(RX, anchor)
        if not os.path.exists(p): print('no', anchor); continue
        s = open(p, encoding='utf-8', errors='replace').read()
        if MARK in s: print('already linked', anchor); continue
        block = '<section class="s">%s<div class="wrap"><h2>Browse the full directory</h2>%s</div></section>' % (MARK, NAV)
        tgt = '</main>' if '</main>' in s else '<footer'
        s2 = s.replace(tgt, block + tgt, 1)
        print(('APPLY ' if APPLY else 'DRY '), 'link block ->', anchor)
        if APPLY:
            shutil.copy2(p, os.path.join(BK, anchor + '.bak')); open(p, 'w', encoding='utf-8').write(s2)
    if not APPLY:
        print('counts: routes=%d (%d/%d) areas=%d guides=%d places=%d' % (len(routes), len(ra), len(rz), len(areas), len(guides), len(places))); return
    # serving + sitemap
    mp = '/etc/apache2/rushxo-couk/restored-pages.map'
    rp = open(mp).read()
    add = ['/%s.html 1' % s for s in pages if ('/%s.html' % s) not in rp]
    open(mp, 'a').write('\n# rxhubs1226\n' + '\n'.join(add) + '\n')
    json.dump({'built': sorted(pages)}, open('/root/px/rxbuild1226/plan3.json', 'w'))
    sp = os.path.join(RX, 'sitemap-1226.xml')
    old = set(re.findall(r'<loc>([^<]+)</loc>', open(sp).read()))
    allu = sorted(old | {'https://rushxo.co.uk/%s.html' % s for s in pages})
    open(sp, 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>' % ''.join('<url><loc>%s</loc><lastmod>%s</lastmod></url>' % (u, time.strftime('%Y-%m-%d')) for u in allu))
    shutil.chown(sp, 'www-data', 'www-data')
    print('map +%d, sitemap urls=%d' % (len(add), len(allu)))
main()
