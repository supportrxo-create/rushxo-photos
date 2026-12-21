#!/usr/bin/env python3
"""City hubs: build /<slug>-transfers.html for every c2c origin with >=4 routes,
link each 'From X' heading to its hub, drop groups with <=1 route (e.g. Cardiff),
remove emptied county sections and stale chips."""
import re, glob, os, time, shutil

ROOT = '/var/www/rushxo.co.uk'
HUB = ROOT + '/city-to-city-transfers.html'
donor = open(ROOT + '/barnet-to-heathrow-taxi.html', encoding='utf-8', errors='ignore').read()
m1, m2 = re.search(r'<h1', donor), re.search(r'<footer', donor)
HEAD, FOOT = donor[:m1.start()], donor[m2.start():]

chip = ('display:inline-block;background:rgba(212,169,74,.14);border:1px solid #d4a94a;'
        'padding:.35rem .8rem;border-radius:999px;margin:.22rem;font-size:.85rem;white-space:nowrap')
BADGES = ('<div class="rx-trust" style="max-width:1080px;margin:1rem auto;padding:0 1rem;text-align:center">'
          + ''.join(f'<span style="{chip}">{t}</span>' for t in
                    ['TfL-licensed', 'Fixed fares', 'Any UK journey', 'Meet &amp; greet', '24/7']) + '</div>')

def slugify(name):
    s = name.lower()
    s = re.sub(r'\s+[a-z]{1,2}\d{1,2}[a-z]?$', '', s)
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def label(fn):
    n = os.path.basename(fn).replace('.html', '').replace('-', ' ')
    n = re.sub(r'\btaxi$', '', n).strip().title().replace(' To ', ' to ')
    return n

def photo_for(slug, name):
    for ext in ('.jpg', '.jpeg', '.webp'):
        if os.path.isfile(ROOT + f'/photos/{slug}{ext}'):
            return (f'<img src="/photos/{slug}{ext}" alt="{name} transfers" loading="lazy" '
                    'style="width:100%;max-width:760px;display:block;margin:1rem auto;border-radius:12px;'
                    'height:260px;object-fit:cover">')
    return ''

def build_city(slug, name):
    out = ROOT + f'/{slug}-transfers.html'
    if os.path.exists(out):
        return True  # borough hub or already built
    frm = sorted(glob.glob(ROOT + f'/{slug}-to-*.html'))
    to = sorted(glob.glob(ROOT + f'/*-to-{slug}-taxi.html')) + sorted(glob.glob(ROOT + f'/*-to-{slug}.html'))
    to = [f for f in to if not os.path.basename(f).startswith(slug + '-')]
    if len(frm) + len(to) < 4:
        return False
    li = lambda fs: ''.join(f'<li><a href="/{os.path.basename(f)}">{label(f)}</a></li>' for f in fs)
    hero = (f'<h1 style="max-width:1080px;margin:1.5rem auto .4rem;padding:0 1rem">{name} Taxi Transfers &mdash; Fixed Fares</h1>'
            f'<p style="max-width:1080px;margin:0 auto;padding:0 1rem">Private hire to and from {name}: airports, '
            'stations, cruise ports and long-distance journeys, with the price agreed before you travel.</p>')
    body = BADGES + photo_for(slug, name)
    if frm:
        body += (f'<section style="max-width:1080px;margin:2rem auto;padding:0 1rem"><h2>Journeys from {name}</h2>'
                 f'<ul class="rl" style="columns:15rem;list-style:none;padding:0;line-height:2">{li(frm)}</ul></section>')
    if to:
        body += (f'<section style="max-width:1080px;margin:2rem auto;padding:0 1rem"><h2>Journeys to {name}</h2>'
                 f'<ul class="rl" style="columns:15rem;list-style:none;padding:0;line-height:2">{li(to)}</ul></section>')
    wiki = name.replace(' ', '_')
    body += ('<section style="max-width:1080px;margin:2rem auto;padding:0 1rem">'
             '<p><a class="btn" href="/book/" style="display:inline-block;background:#d4a94a;color:#101a2e;'
             'padding:.8rem 1.6rem;border-radius:8px;font-weight:700;text-decoration:none">Get a fixed price</a>'
             '&nbsp;&nbsp;<a href="/city-to-city-transfers.html">All UK routes</a></p>'
             f'<p style="font-size:.9rem;opacity:.85">About {name}: '
             f'<a href="https://en.wikipedia.org/wiki/{wiki}" target="_blank" rel="noopener">{name} on Wikipedia</a> &middot; '
             '<a href="https://www.nationalrail.co.uk/" target="_blank" rel="noopener">National Rail</a></p></section>')
    s = HEAD + hero + body + FOOT
    s = re.sub(r'<title>.*?</title>', f'<title>{name} Taxi Transfers | Fixed Fares | Rushxo</title>', s, flags=re.S)
    s = re.sub(r'(<meta name="description" content=")[^"]*(")',
               rf'\g<1>Fixed-fare taxi transfers to and from {name}: airports, stations, cruise ports and city-to-city, with a licensed driver and the price agreed in advance.\g<2>', s)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*(")', rf'\g<1>https://rushxo.co.uk/{slug}-transfers.html\g<2>', s)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
    s = re.sub(r'BARNET[^<]*22 MILES', name.upper() + ' \u00b7 ALL JOURNEYS', s)
    s = s.replace('Barnet to Heathrow Airport', name + ' transfers')
    open(out, 'w', encoding='utf-8').write(s)
    return True

s = open(HUB, encoding='utf-8', errors='ignore').read()
shutil.copy(HUB, HUB + '.bak-cityhubs')
GRP = re.compile(r'<h3 class="grp">From (.+?) <span class="cnt">\((\d+)\)</span></h3>((?:<img[^>]*>)?)<ul class="rl">(.*?)</ul>', re.S)

built = dropped = linked = 0
new_pages = []
pieces = []
for mm in reversed(list(GRP.finditer(s))):
    name, cnt, img, body = mm.group(1), int(mm.group(2)), mm.group(3), mm.group(4)
    if cnt <= 1:
        s = s[:mm.start()] + s[mm.end():]
        dropped += 1
        continue
    slug = slugify(name)
    hub_exists = os.path.exists(ROOT + f'/{slug}-transfers.html')
    if not hub_exists:
        if build_city(slug, name):
            hub_exists = True
            built += 1
            new_pages.append(slug)
    if hub_exists:
        h3 = (f'<h3 class="grp"><a href="/{slug}-transfers.html" style="color:inherit">From {name}</a> '
              f'<span class="cnt">({cnt})</span></h3>')
        blk = h3 + img + f'<ul class="rl">{body}</ul>'
        s = s[:mm.start()] + blk + s[mm.end():]
        linked += 1

# drop county sections that lost all their groups
s = re.sub(r'<h2 class="cty"[^>]*>(?:(?!</h2>).)*</h2>(?=\s*(?:<h2 class="cty"|<h2(?! class="cty")|<section|<footer))', '', s, flags=re.S)
# refresh chips: remove chips pointing to missing county ids
ids = set(re.findall(r'<h2 class="cty" id="([a-z-]+)"', s))
s = re.sub(r'<a href="#([a-z-]+)"[^>]*>[^<]*</a>', lambda m: m.group(0) if m.group(1) in ids else '', s)

open(HUB, 'w', encoding='utf-8').write(s)

# sitemap for new city hubs
SM = ROOT + '/sitemap-pages.xml'
x = open(SM, encoding='utf-8', errors='ignore').read()
ins = ''.join(f'<url><loc>https://rushxo.co.uk/{p}-transfers.html</loc><lastmod>{time.strftime("%Y-%m-%d")}</lastmod></url>'
              for p in new_pages if f'/{p}-transfers.html</loc>' not in x)
if ins:
    open(SM, 'w', encoding='utf-8').write(x.replace('</urlset>', ins + '</urlset>'))

print('city hubs built:', built, '| headings linked:', linked, '| thin groups dropped:', dropped, '| sitemap +', ins.count('<url>'))
