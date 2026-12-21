#!/usr/bin/env python3
"""Build /eurostar-transfers.html (premium fleet only) from the barnet shell,
link Eurostar on the homepage, add to sitemap."""
import re, glob, os, time, shutil

ROOT = '/var/www/rushxo.co.uk'
donor = open(ROOT + '/barnet-to-heathrow-taxi.html', encoding='utf-8', errors='ignore').read()

def label(fn):
    n = os.path.basename(fn).replace('.html', '').replace('-', ' ')
    n = re.sub(r'\btaxi$', '', n).strip()
    return n.title().replace(' To ', ' to ').replace('St Pancras', 'St Pancras')

to_e, from_e = [], []
for f in sorted(glob.glob(ROOT + '/*-to-st-pancras*.html')):
    to_e.append(f'<li><a href="/{os.path.basename(f)}">{label(f)}</a></li>')
for f in sorted(glob.glob(ROOT + '/st-pancras-to-*.html')):
    from_e.append(f'<li><a href="/{os.path.basename(f)}">{label(f)}</a></li>')

fleet = '''
<section style="max-width:1080px;margin:2.5rem auto;padding:0 1rem">
<h2>Eurostar transfers &mdash; executive fleet only</h2>
<p>Eurostar journeys with Rushxo are served exclusively by our premium vehicles: an executive
Mercedes E-Class, the Mercedes V-Class (Vito) people carrier, or a spacious MPV. Your chauffeur
tracks the train, meets you at the St Pancras International arrivals barrier with a name board,
and helps with luggage to the car.</p>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:1.2rem;margin-top:1rem">
<div><img src="/img/car-exec-v2.jpg" alt="Executive Mercedes E-Class chauffeur car" loading="lazy" style="width:100%;border-radius:10px"><h3>Executive E-Class</h3><p>Up to 3 passengers, 2 large cases. Quiet, premium cabin for business travel.</p></div>
<div><img src="/img/car-mpv-v2.jpg" alt="Mercedes V-Class Vito people carrier" loading="lazy" style="width:100%;border-radius:10px"><h3>V-Class (Vito)</h3><p>Up to 7 passengers, 6 large cases. The family and group favourite for Eurostar.</p></div>
<div><img src="/img/car-mpv.jpg" alt="Executive MPV" loading="lazy" style="width:100%;border-radius:10px"><h3>Executive MPV</h3><p>Up to 6 passengers, 4 large cases. Extra room for buggies and ski bags.</p></div>
</div>
<p style="margin-top:1.2rem"><a class="btn" href="/book/" style="display:inline-block;background:#d4a94a;color:#101a2e;padding:.8rem 1.6rem;border-radius:8px;font-weight:700;text-decoration:none">Get a fixed Eurostar fare</a></p>
</section>
<section style="max-width:1080px;margin:2.5rem auto;padding:0 1rem">
<h2>Routes to Eurostar (St Pancras International)</h2>
<ul class="rl" style="columns:2;list-style:none;padding:0;line-height:2">__TO__</ul>
</section>
<section style="max-width:1080px;margin:2.5rem auto;padding:0 1rem">
<h2>Routes from Eurostar</h2>
__FROMBLOCK__
<p>Arriving on Eurostar? We cover every London borough and the whole UK from St Pancras &mdash;
<a href="/city-to-city-transfers.html">browse all routes by county</a> or
<a href="/book/">get an instant fixed quote</a>.</p>
</section>'''
fleet = fleet.replace('__TO__', ''.join(to_e))
fleet = fleet.replace('__FROMBLOCK__',
                      ('<ul class="rl" style="columns:2;list-style:none;padding:0;line-height:2">' + ''.join(from_e) + '</ul>') if from_e else '')

s = donor
s = re.sub(r'<title>.*?</title>', '<title>Eurostar Chauffeur Transfers | St Pancras International | Rushxo</title>', s, flags=re.S)
s = re.sub(r'(<meta name="description" content=")[^"]*(")',
           r'\1Executive chauffeur transfers to and from Eurostar at St Pancras International. E-Class, V-Class and MPV only, fixed fares, train tracking and meet and greet.\2', s)
s = re.sub(r'(<link rel="canonical" href=")[^"]*(")', r'\1https://rushxo.co.uk/eurostar-transfers.html\2', s)
s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)

m1 = re.search(r'<h1', s)
m2 = re.search(r'<footer', s)
if not (m1 and m2):
    print('shell anchors missing'); raise SystemExit(1)
head_end = m1.start()
hero = ('<h1 style="max-width:1080px;margin:1.5rem auto .5rem;padding:0 1rem">Eurostar Chauffeur Transfers &mdash; St Pancras International</h1>'
        '<p style="max-width:1080px;margin:0 auto 1rem;padding:0 1rem">Premium-only private transfers to and from Eurostar: '
        'executive E-Class, V-Class (Vito) and MPV, with fixed fares agreed before you travel.</p>')
s = s[:head_end] + hero + fleet + s[m2.start():]

open(ROOT + '/eurostar-transfers.html', 'w', encoding='utf-8').write(s)
print('hub built: to-routes', len(to_e), 'from-routes', len(from_e))

# homepage link
IDX = ROOT + '/index.html'
h = open(IDX, encoding='utf-8', errors='ignore').read()
if '/eurostar-transfers.html' not in h:
    h2, n = re.subn(r'(?<![>/"])\bEurostar\b', '<a href="/eurostar-transfers.html">Eurostar</a>', h, count=1)
    if n == 0:
        h2 = h.replace('major stations including', 'major stations and <a href="/eurostar-transfers.html">Eurostar at St Pancras</a>, including', 1)
    open(IDX, 'w', encoding='utf-8').write(h2)
    print('homepage linked')

# sitemap
SM = ROOT + '/sitemap-pages.xml'
x = open(SM, encoding='utf-8', errors='ignore').read()
u = 'https://rushxo.co.uk/eurostar-transfers.html'
if u not in x:
    x = x.replace('</urlset>', f'<url><loc>{u}</loc><lastmod>{time.strftime("%Y-%m-%d")}</lastmod></url></urlset>')
    open(SM, 'w', encoding='utf-8').write(x)
    print('sitemap updated')
