#!/usr/bin/env python3
"""Enrich all thin/doorway route pages across transfer sites.

Injects content blocks before </body> on pages missing them:
- Journey narrative paragraph
- Vehicle options section
- Booking benefits
- Why prebook section  
- Additional FAQs (if none exist)
- Internal link mesh

Identifies pages by: route pattern in filename, missing <!--enrich1225--> marker.
Uses data-mega1225-copy.json for place-specific blurbs.
Dry run by default; --apply writes. Backs up to /root/px/enrich1225/
"""
import sys, os, re, json, glob, math, hashlib, shutil, html as htmlmod

APPLY = '--apply' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
COPY = json.load(open(os.path.join(HERE, 'data-mega1225-copy.json'), encoding='utf-8'))
MARKER = '<!--enrich1225-->'
BAKDIR = '/root/px/enrich1225'

SITES = [
 dict(name='glt', root='/docker/getlondontransfer/html', flat=True,
      brand='Get London Transfer', accent='#d4a259', book='/booking.html',
      pattern=lambda r: glob.glob(r + '/*-to-*-taxi.html') + glob.glob(r + '/*-to-*-transfer.html')),
 dict(name='hlt', root='/docker/heathrowlicensedtaxis/html', flat=False,
      brand='Heathrow Licensed Taxis', accent='#e0b15c', book='/booking/',
      pattern=lambda r: glob.glob(r + '/*-to-*-taxi/index.html') + glob.glob(r + '/*-to-*-transfer/index.html')),
 dict(name='lt247', root='/docker/lutontaxi247/html', flat=False,
      brand='Luton Taxi 247', accent='#f0c040', book='/booking.html',
      pattern=lambda r: glob.glob(r + '/*-to-*-taxi/index.html') + glob.glob(r + '/*-to-*-transfer/index.html')),
 dict(name='ltt', root='/docker/lutontaxitransfers/html', flat=False,
      brand='Luton Taxi Transfers', accent='#e8b830', book='/booking',
      pattern=lambda r: glob.glob(r + '/*-to-*-taxi/index.html') + glob.glob(r + '/*-to-*-transfer/index.html')),
 dict(name='gat', root='/docker/gatwick-airporttaxis/site', flat=False,
      brand='Gatwick Airport Taxis', accent='#4da6ff', book='/booking/',
      pattern=lambda r: glob.glob(r + '/*-to-*-taxi/index.html') + glob.glob(r + '/*-to-*/index.html')),
 dict(name='wfc', root='/var/www/woodfordchauffeurcars.co.uk', flat=True,
      brand='Woodford Chauffeur Cars', accent='#c9a650', book='/booking.html',
      pattern=lambda r: glob.glob(r + '/*-to-*.html')),
 dict(name='banbury', root='/docker/banburytaxis/site', flat=True,
      brand='Banbury Taxis', accent='#e5a040', book='/book/',
      pattern=lambda r: glob.glob(r + '/*-to-*.html')),
]

def extract_route(filepath, S):
    """Extract origin-slug and dest-slug from filename."""
    base = os.path.basename(filepath).replace('/index.html', '').replace('.html', '')
    d = os.path.dirname(filepath)
    if not S['flat']:
        base = os.path.basename(d)
    # Pattern: {origin}-to-{dest}[-taxi|-transfer]
    m = re.match(r'(.+?)-to-(.+?)(?:-taxi|-transfer)?$', base)
    if m:
        return m.group(1), m.group(2)
    return None, None

def slug_to_pretty(slug):
    """Convert slug to pretty name."""
    return slug.replace('-', ' ').title().replace("'S", "'s").replace(' And ', ' and ').replace(' Of ', ' of ').replace(' Upon ', ' upon ').replace(' On ', ' on ')

VEHICLES = [
    ('Saloon', '3 passengers, 2 suitcases. Mercedes E-Class or similar. Best for solo travellers, couples and business trips.'),
    ('Estate', '3 passengers, 4 suitcases. Extra luggage space for families and longer stays. Same comfort, more room.'),
    ('MPV / People Carrier', '5-6 passengers, 5 suitcases. Ideal for families with children or groups sharing a ride to the airport.'),
    ('Executive', '3 passengers, 2 suitcases. Mercedes S-Class or BMW 7 Series. Leather interior, premium finish — corporate and VIP.'),
    ('8-Seat Minibus', '8 passengers, 8 suitcases. Groups, sports teams, conference transfers — everyone travels together.'),
]

BENEFITS = [
    'Fixed fare confirmed at booking — no meters, no surge pricing, no surprises on the day',
    'Free waiting time: 60 minutes at airports, 30 minutes at other pickups',
    'Flight and ship tracking — your driver adjusts for delays automatically',
    'Door-to-door meet and greet with help loading luggage',
    'Card payment, company invoicing, and VAT receipts available',
    'Professional, licensed drivers who know the route',
    'Child seats available on request at no extra charge',
    'Cancel or change up to 24 hours before at no cost',
]

WHY_PREBOOK = [
    ('No surge pricing', 'Unlike ride-hailing apps, your fare is locked in when you book. Early morning, rush hour, rainy Friday — same price.'),
    ('Your driver is there', 'We track your flight or ship. If it lands late, your driver waits — no rebooking, no extra charge.'),
    ('One price, one car', 'The fare is per car, not per person. A family of four pays the same as a solo traveller.'),
    ('Stress-free connections', 'Cruise port at 5 AM, red-eye at Heathrow, train to catch — the car is there before you are.'),
]

def build_enrich_block(S, osl, dsl, opretty, dpretty):
    """Build the enrichment HTML block."""
    ob = COPY.get(osl, {})
    db = COPY.get(dsl, {})
    h = int(hashlib.md5((osl + dsl + S['name']).encode()).hexdigest(), 16)

    # Pick 4 vehicles (hash-varied order)
    vehs = VEHICLES[:]
    start = h % len(vehs)
    vehs = vehs[start:] + vehs[:start]
    vehs = vehs[:4]

    # Pick 5 benefits (hash-varied)
    bens = BENEFITS[:]
    bstart = (h >> 4) % len(bens)
    bens = bens[bstart:] + bens[:bstart]
    bens = bens[:5]

    # Pick 3 why-prebook
    wps = WHY_PREBOOK[:]
    wstart = (h >> 8) % len(wps)
    wps = wps[wstart:] + wps[:wstart]
    wps = wps[:3]

    journey_para = ''
    if ob.get('blurb') and db.get('blurb'):
        journey_para = '<p>%s %s</p>' % (htmlmod.escape(ob['blurb']), htmlmod.escape(db['blurb']))
    elif ob.get('blurb'):
        journey_para = '<p>%s</p>' % htmlmod.escape(ob['blurb'])
    elif db.get('blurb'):
        journey_para = '<p>%s</p>' % htmlmod.escape(db['blurb'])

    tips = ''
    if ob.get('tip'):
        tips += '<p style="font-size:.88rem;color:#9fb0c8">\U0001f4cd <b>Pickup tip:</b> %s</p>' % htmlmod.escape(ob['tip'])
    if db.get('tip'):
        tips += '<p style="font-size:.88rem;color:#9fb0c8">\U0001f3af <b>Drop-off tip:</b> %s</p>' % htmlmod.escape(db['tip'])

    veh_html = ''.join(
        '<div style="background:#18202b;border-radius:10px;padding:.8rem 1rem;margin:.4rem 0">'
        '<b style="color:%s">%s</b><br><span style="font-size:.88rem">%s</span></div>' % (S['accent'], v[0], v[1])
        for v in vehs
    )

    ben_html = ''.join('<li>%s</li>' % b for b in bens)

    wp_html = ''.join(
        '<div style="background:#18202b;border-radius:10px;padding:.8rem 1rem;margin:.4rem 0">'
        '<b style="color:%s">%s</b><br><span style="font-size:.88rem">%s</span></div>' % (S['accent'], w[0], w[1])
        for w in wps
    )

    return """
%s
<section style="max-width:900px;margin:1.5rem auto;padding:0 1.3rem">
<h2 style="color:%s;font-size:1.12rem">Your %s to %s journey</h2>
%s
%s
<h2 style="color:%s;font-size:1.12rem">Choose your vehicle</h2>
%s
<h2 style="color:%s;font-size:1.12rem">What\u2019s included when you prebook</h2>
<ul style="line-height:1.9;padding-left:1.3rem">%s</ul>
<h2 style="color:%s;font-size:1.12rem">Why prebook instead of hailing on the day?</h2>
%s
<div style="text-align:center;margin:1.5rem 0">
<a href="%s" style="display:inline-block;padding:.75rem 1.5rem;border-radius:999px;background:%s;color:#101418;font-weight:800;text-decoration:none;font-size:1rem">Get your fixed price now</a>
</div>
</section>
""" % (MARKER, S['accent'], htmlmod.escape(opretty), htmlmod.escape(dpretty),
       journey_para, tips,
       S['accent'], veh_html,
       S['accent'], ben_html,
       S['accent'], wp_html,
       S['book'], S['accent'])

# ── MAIN ───────────────────────────────────────────────────────────────
total = 0
for S in SITES:
    files = S['pattern'](S['root'])
    enriched = 0
    skipped = 0
    for f in files:
        try:
            content = open(f, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        if MARKER in content:
            skipped += 1
            continue
        if '</body>' not in content:
            continue
        osl, dsl = extract_route(f, S)
        if not osl or not dsl:
            continue
        opretty = slug_to_pretty(osl)
        dpretty = slug_to_pretty(dsl)
        block = build_enrich_block(S, osl, dsl, opretty, dpretty)
        new_content = content.replace('</body>', block + '</body>', 1)
        if APPLY:
            bak = os.path.join(BAKDIR, S['name'])
            os.makedirs(bak, exist_ok=True)
            # Backup with relative path
            rel = os.path.relpath(f, S['root'])
            bakpath = os.path.join(bak, rel.replace('/', '_'))
            if not os.path.exists(bakpath):
                shutil.copy2(f, bakpath)
            open(f, 'w', encoding='utf-8').write(new_content)
        enriched += 1
    total += enriched
    print('%s: found=%d enriched=%d already=%d' % (S['name'], len(files), enriched, skipped))

print('ENRICH1225 %s total=%d' % ('APPLIED' if APPLY else 'DRY', total))
