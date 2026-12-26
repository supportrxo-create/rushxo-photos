#!/usr/bin/env python3
# Woodford: "<origin> to Southampton cruise terminal" pages for missing origins. --apply writes.
import os, re, sys, math, json, html, tarfile, datetime
APPLY = '--apply' in sys.argv
R = '/var/www/woodfordchauffeurcars.co.uk'; SITE = 'https://www.woodfordchauffeurcars.co.uk'; E = html.escape
T = open(R + '/birmingham-to-southampton-cruise-terminal.html', encoding='utf-8').read()
SOU = (50.8966, -1.4049)
# slug, name, lat, lon, roads to Southampton, note about the pickup area
D = [
("manchester","Manchester",53.4808,-2.2426,"M6, M42, M40 and A34, then the M3 and M27","From Manchester it is a long run, so for a midday sailing we usually set off around 6am and plan a comfort stop."),
("leeds","Leeds",53.8008,-1.5491,"M1, M42, M40, A34 and M3","From Leeds we take the M1 south; for a midday sailing an early start with a comfort stop works best."),
("sheffield","Sheffield",53.3811,-1.4701,"M1, M42/M40 or the M1 and M25, then the M3","Sheffield is on the M1, so the route south is straightforward."),
("leicester","Leicester",52.6369,-1.1398,"M1, M45 or A43, M40, A34 and M3","Leicester to Southampton is a steady motorway run via the M40 and A34."),
("nottingham","Nottingham",52.9548,-1.1581,"M1, A43, M40, A34 and M3","Nottingham passengers are collected door to door and taken down the M1 and A34."),
("coventry","Coventry",52.4068,-1.5197,"A46, M40, A34 and M3","Coventry is a quick start onto the M40 for the A34 south."),
("derby","Derby",52.9225,-1.4746,"A50, M1, M42, M40, A34 and M3","Derby passengers join the M1 or M42 for the run south."),
("wolverhampton","Wolverhampton",52.5862,-2.1288,"M6, M42, M40, A34 and M3","Wolverhampton is a straightforward run via the M42 and M40."),
("stoke-on-trent","Stoke-on-Trent",53.0027,-2.1794,"M6, M42, M40, A34 and M3","From Stoke we take the M6 south to the M42 and M40."),
("worcester","Worcester",52.1920,-2.2200,"M5, M4 and A34, or the M5 and A417, A419 and A34","Worcester has a cross-country route via Swindon and Newbury."),
("gloucester","Gloucester",51.8642,-2.2382,"A417, A419, A34 and M3","Gloucester passengers go via Swindon and the A34."),
("swindon","Swindon",51.5558,-1.7797,"A346, A338 and A34, or the M4 and A34","Swindon is about an hour and a half from the docks."),
("bath","Bath",51.3811,-2.3590,"A36 via Salisbury","From Bath the A36 runs straight through Salisbury to Southampton."),
("exeter","Exeter",50.7184,-3.5339,"A30, A303 and M3, or the M5 and A35 via Dorchester","Exeter has two good routes; we choose on the day by traffic."),
("york","York",53.9600,-1.0873,"A64, A1(M), M1, M40, A34 and M3","York is one of the longest runs we do to Southampton; book an early start for a midday sailing."),
("lincoln","Lincoln",53.2307,-0.5406,"A46, A1, M1, M40 and A34","Lincoln passengers go via the A46 and M1."),
("peterborough","Peterborough",52.5695,-0.2405,"A1(M), M25 and M3, or the A14, M1 and A34","Peterborough has a choice of the A1 and M25 or the M1 and A34."),
("northampton","Northampton",52.2405,-0.9027,"A43, M40, A34 and M3","Northampton is a direct run down the A43 and M40."),
("kettering","Kettering",52.3966,-0.7290,"A14, A43, M40, A34 and M3","Kettering passengers join the A43 for the M40."),
("norwich","Norwich",52.6309,1.2974,"A11, M11, M25 and M3","From Norwich we go via the A11, M11 and M25."),
("ipswich","Ipswich",52.0567,1.1482,"A12, M25 and M3, or the A14 and M11","Ipswich passengers go round the M25 to the M3."),
("east-midlands-airport","East Midlands Airport",52.8311,-1.3281,"M1, A43, M40, A34 and M3","We meet you in arrivals at East Midlands Airport with a name board and track your flight."),
("manchester-airport","Manchester Airport",53.3537,-2.2750,"M56, M6, M42, M40 and A34","We meet you in arrivals at Manchester Airport with a name board and track your flight, so a fly-cruise connection is covered."),
]
def miles(lat, lon):
    a = math.radians
    d = 2 * 3958.8 * math.asin(math.sqrt(math.sin(a(lat - SOU[0]) / 2) ** 2 + math.cos(a(SOU[0])) * math.cos(a(lat)) * math.sin(a(lon - SOU[1]) / 2) ** 2))
    return round(d * 1.22)
def hm(m):
    h, r = divmod(m, 60); return f'{r} minutes' if not h else f'{h} hour{"s" if h > 1 else ""}' + (f' {r} minutes' if r else '')
TERMS = ['Ocean Cruise Terminal', 'Mayflower Cruise Terminal', 'City Cruise Terminal', 'QEII Cruise Terminal', 'Horizon Cruise Terminal']
i0 = T.find('<main'); k0 = T.find('<footer')
new = []
for slug, name, lat, lon, roads, note in D:
    fn = f'{slug}-to-southampton-cruise-terminal.html'
    if os.path.exists(f'{R}/{fn}') or any(e.startswith(slug + '-to-southampton') for e in os.listdir(R)): continue
    mi = miles(lat, lon); m = round((mi * 1.1 + 15) / 5) * 5
    title = f'{name} to Southampton Cruise Terminal Taxi | Door to Door | Woodford Chauffeur Cars'
    desc = f'Private chauffeur transfer from {name} to Southampton cruise terminals: about {mi} miles, {hm(m)}. Door to door, room for cruise luggage, fixed fare.'
    head = T[:i0].replace('birmingham-to-southampton-cruise-terminal', slug + '-to-southampton-cruise-terminal').replace('Birmingham', name)
    head = re.sub(r'<title>.*?</title>', f'<title>{E(title)}</title>', head, 1, re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda x: x.group(1) + E(desc), head, 1)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda x: x.group(1) + E(desc), head, 1)
    head = re.sub(r'<script type="application/ld\+json">\s*\{"@context": ?"https://schema.org", ?"@type": ?"FAQPage".*?</script>', '', head, flags=re.S)
    faq = [(f'How long does it take from {name} to Southampton cruise terminal?', f'About {mi} miles, usually {hm(m)} in normal traffic via the {roads}. For a typical midday boarding window we plan to arrive in good time, with a margin for traffic.'),
           ('Which cruise terminal will you take us to?', 'Tell us your ship when you book and we drive straight to the right terminal: Ocean, Mayflower, City, QEII or Horizon.'),
           ('How much luggage can we bring?', 'Cruise luggage is bulky, so choose the vehicle by cases: an estate or MPV for 4 to 6 large cases, a minibus for groups.'),
           ('Can you collect us when the ship returns?', 'Yes. We track the ship and collect you from the terminal on disembarkation day, then drive you home.'),
           (f'How much is a taxi from {name} to Southampton cruise port?', 'You get one fixed fare for the whole car when you book, with no meter. Enter your journey on the booking page to see it.')]
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}
    head = head.replace('</head>', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script></head>', 1)
    fq = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq)
    main = (f'<main id="main"><style>.rt h2{{margin:1.6rem 0 .5rem}}</style><div class="rt" style="display:block;max-width:960px;margin:0 auto;padding:1.5rem 1rem">'
      f'<nav class="crumbs"><a href="/">Home</a> › <a href="/cruise-transfers/">Cruise Transfers</a> › <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> › {E(name)} to Southampton Cruise Terminal</nav>'
      f'<h1>{E(name)} to Southampton cruise terminal</h1><p>~{mi} miles · around {hm(m)} door to door</p>'
      f'<p><a href="/booking/" style="display:inline-block;padding:.75rem 1.4rem;border-radius:999px;background:#c9a95c;color:#0f1a2e;font-weight:800;text-decoration:none">Get your fixed fare</a></p>'
      f'<h2>The journey from {E(name)}</h2><p>It is about {mi} miles from {E(name)} to the Port of Southampton, normally {hm(m)} in light traffic, usually via the {E(roads)}. {E(note)}</p>'
      f'<h2>Which terminal?</h2><p>Southampton has five cruise terminals: {", ".join(TERMS)}. Tell us your ship when you book and we drop you at the right one, next to the luggage drop.</p>'
      f'<h2>Cruise luggage and vehicles</h2><p>Choose the car by the number of large cases: a saloon takes two, an estate or MPV takes four to six, and a minibus suits groups. Tell us about wheelchairs or mobility scooters so we send a suitable vehicle.</p>'
      f'<h2>Coming home</h2><p>We track your ship and meet you at the terminal on disembarkation day, then drive you back to {E(name)}.</p>'
      f'<h2>Frequently asked questions</h2>{fq}'
      f'<p><a href="/southampton-cruise-transfers.html">All Southampton cruise transfers</a> · <a href="/site-map.html">Site map</a></p></div>'
      f'<section style="max-width:980px;margin:1.8rem auto;padding:0 1.3rem"><h2>Route map: {E(name)} to Southampton cruise port</h2>'
      f'<iframe title="Map of the route from {E(name)} to Southampton cruise port" src="https://maps.google.com/maps?saddr={E(name.replace(" ", "+"))}%2C+UK&amp;daddr=Port+of+Southampton&amp;output=embed" width="100%" height="340" style="border:0;border-radius:12px;display:block" loading="lazy" allowfullscreen></iframe></section></main>')
    new.append((fn, head + main + T[k0:], mi, m, name))
print('NEW', len(new)); [print(f'{x[2]:4} mi {hm(x[3]):>20} {x[0]}') for x in new]
if APPLY:
    hub = R + '/southampton-cruise-transfers.html'
    os.makedirs('/root/px/wfcnew', exist_ok=True)
    with tarfile.open('/root/px/wfcnew/pre.tgz', 'w:gz') as t:
        for p in ['sitemap.xml', 'southampton-cruise-transfers.html']: t.add(f'{R}/{p}')
    for fn, page, mi, m, name in new: open(f'{R}/{fn}', 'w', encoding='utf-8').write(page)
    sm = open(R + '/sitemap.xml', encoding='utf-8').read(); today = datetime.date.today().isoformat()
    sm = sm.replace('</urlset>', ''.join(f'<url><loc>{SITE}/{fn}</loc><lastmod>{today}</lastmod></url>' for fn, *_ in new if f'/{fn}<' not in sm) + '</urlset>')
    open(R + '/sitemap.xml', 'w', encoding='utf-8').write(sm)
    h = open(hub, encoding='utf-8').read()
    if 'wfcnew1226' not in h:
        blk = '<!--wfcnew1226--><section style="max-width:960px;margin:1.5rem auto;padding:0 1rem"><h2>From the Midlands, the North and East Anglia</h2><ul>' + ''.join(f'<li><a href="/{fn}">{E(name)} to Southampton cruise terminal</a></li>' for fn, page, mi, m, name in new) + '</ul></section>'
        i = h.rfind('</main>'); h = h[:i] + blk + h[i:] if i > 0 else h.replace('<footer', blk + '<footer', 1)
        open(hub, 'w', encoding='utf-8').write(h)
    print('APPLIED')
else:
    open('/root/px/wfc-sample.html', 'w').write(new[0][1] if new else '')
