#!/usr/bin/env python3
"""Builds TOTG England-first sections: /stations/, /events/, /cruise/ + sitemap update.
No street addresses, no links to any other website. Run on the VPS as root."""
import re, json, glob, os

ROOT = '/var/www/taxionthego.co.uk'
donor = open(ROOT + '/airports/heathrow/index.html', encoding='utf-8').read()

enrich = {}
for f in glob.glob('/docker/getlondontransfer/enrichment-data/*.json'):
    for e in json.load(open(f)):
        enrich[e['slug']] = e

def r5(n): return max(5, round(n / 5) * 5)

def fig(o, d):
    for s in (f'{o}-to-{d}-taxi', f'{o}-to-{d}-airport-taxi'):
        e = enrich.get(s)
        if e and e.get('distance_miles') and e.get('typical_minutes'):
            return round(e['distance_miles']), r5(round(e['typical_minutes'] * 0.95)), r5(round(e['typical_minutes'] * 1.3))
    return None

AIR = [('heathrow', 'Heathrow'), ('gatwick', 'Gatwick'), ('stansted', 'Stansted'),
       ('luton', 'Luton'), ('london-city', 'London City')]

def page(path, title, desc, h1, body):
    s = donor
    s = re.sub(r'<title>[^<]*</title>', '<title>' + title + '</title>', s, 1)
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + desc, s, 1)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + 'https://taxionthego.co.uk' + path, s, 1)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
    main = '<main class="w"><h1>' + h1 + '</h1>' + body + \
           '<p><a class="btn" href="/taxionthego-booking/">Get an instant quote and book online</a></p></main>'
    s = re.sub(r'<main class="w">.*?</main>', lambda m: main, s, 1, flags=re.S)
    out = ROOT + path + ('index.html' if path.endswith('/') else '')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(s)
    return path

made = []

# ---------------- Stations ----------------
STN = {'kings-cross': 'King\u2019s Cross & St Pancras', 'euston': 'Euston', 'paddington': 'Paddington',
       'victoria': 'Victoria', 'waterloo': 'Waterloo', 'liverpool-street': 'Liverpool Street',
       'london-bridge': 'London Bridge'}
for slug, name in STN.items():
    rows = ''
    for a, an in AIR:
        f3 = fig(slug, a) or (fig('st-pancras', a) if slug == 'kings-cross' else None)
        if f3:
            rows += f'<tr><td>{an} Airport</td><td>about {f3[0]} miles</td><td>{f3[1]}\u2013{f3[2]} min off-peak</td></tr>'
    tbl = f'<table><tr><th>Airport</th><th>Road distance</th><th>Typical time</th></tr>{rows}</table>' if rows else ''
    body = (f'<p>Arriving at {name} with luggage, or heading out to catch a flight? A pre-booked taxi from {name} '
            f'takes the guesswork out of the trip: your driver tracks the timetable, meets you at the station taxi point, '
            f'and the fare is fixed before you travel.</p>{tbl}'
            f'<p>Every booking covers all London boroughs and the whole of England, with child seats, larger vehicles for '
            f'groups, and meet-and-greet on request. See also our <a href="/airports/">airport transfer hub</a> and '
            f'<a href="/stations/">other London stations</a>.</p>')
    made.append(page(f'/stations/{slug}/',
                     f'{name} Station Taxi & Airport Transfers | Taxi On The Go',
                     f'Fixed-fare taxis from London {name} to Heathrow, Gatwick, Stansted, Luton and London City. Pre-book with flight and train tracking.',
                     f'Taxis from London {name}: Fixed Fares to Every Airport', body))
links = ''.join(f'<li><a href="/stations/{s}/">{n}</a></li>' for s, n in STN.items())
made.append(page('/stations/', 'London Station Taxi Transfers | Taxi On The Go',
                 'Pre-booked taxis from every major London rail station: fixed fares, train tracking, airport connections across England.',
                 'London Station Taxi Transfers',
                 f'<p>From the Eurostar at St Pancras to the south-coast services out of Waterloo, we cover every major '
                 f'London terminus with fixed-fare, pre-booked taxis. Pick your station:</p><ul>{links}</ul>'
                 f'<p>Travelling beyond London? We run station pickups to anywhere in England \u2013 see '
                 f'<a href="/routes/">our route pages</a>.</p>'))

# ---------------- Events ----------------
EVT = {
 'wembley-stadium': ('Wembley Stadium', 'wembley-stadium'),
 'o2-arena': ('The O2 Arena', 'o2-arena'),
 'twickenham-stadium': ('Twickenham Stadium', 'twickenham-stadium'),
 'excel-london': ('ExCeL London', 'excel-london'),
 'ascot-racecourse': ('Ascot Racecourse', 'ascot-racecourse'),
 'silverstone-circuit': ('Silverstone Circuit', 'silverstone-circuit'),
 'royal-albert-hall': ('Royal Albert Hall', 'royal-albert-hall'),
}
root_pages = [os.path.basename(p) for p in glob.glob(ROOT + '/*.html')]
for slug, (name, key) in EVT.items():
    rel = sorted(p for p in root_pages if ('-to-' + key) in p or (key + '-to-') in p)[:6]
    rel_html = ''
    if rel:
        items = ''.join(f'<li><a href="/{p}">{p.replace(".html", "").replace("-", " ").title()}</a></li>' for p in rel)
        rel_html = f'<h2>Popular {name} taxi routes</h2><ul>{items}</ul>'
    body = (f'<p>Match days, concerts, race days and exhibitions all share one problem: getting away afterwards. '
            f'A pre-booked taxi to {name} means a set pickup point, a fixed fare agreed in advance, and a driver who '
            f'waits if the event runs over \u2013 no surge pricing, no taxi-rank queue.</p>'
            f'<p>We run event transfers to {name} from every London borough and from towns across England, '
            f'with saloons, executive cars and 8-seater minibuses for groups.</p>'
            f'{rel_html}'
            f'<p>Planning the rest of the day? Browse <a href="/events/">all event venues</a> or our '
            f'<a href="/airports/">airport transfer hub</a>.</p>')
    made.append(page(f'/events/{slug}/',
                     f'{name} Taxi & Event Transfers | Taxi On The Go',
                     f'Pre-booked, fixed-fare taxis to and from {name}: group minibuses, set pickup points and drivers who wait if the event runs late.',
                     f'{name} Taxi Transfers: Fixed Fares, No Post-Event Queues', body))
evlinks = ''.join(f'<li><a href="/events/{s}/">{n}</a></li>' for s, (n, _) in EVT.items())
made.append(page('/events/', 'Event Taxi Transfers Across England | Taxi On The Go',
                 'Fixed-fare taxis to stadiums, arenas, racecourses and exhibition centres across London and England. Pre-book your event transfer.',
                 'Event Taxi Transfers',
                 f'<p>From cup finals at Wembley to race weekends at Silverstone, we carry fans, visitors and corporate '
                 f'groups to the biggest venues in England \u2013 pre-booked, fixed fare, with pickup points agreed before you set off.</p>'
                 f'<ul>{evlinks}</ul>'))

# ---------------- Cruise hub (Southampton-first) ----------------
cruise_rel = sorted(p for p in root_pages if 'cruise' in p or 'tilbury' in p)[:6]
citems = ''.join(f'<li><a href="/{p}">{p.replace(".html", "").replace("-", " ").title()}</a></li>' for p in cruise_rel)
made.append(page('/cruise/', 'Cruise Port Taxi Transfers: Southampton, Dover, Tilbury | Taxi On The Go',
                 'Door-to-terminal taxi transfers to Southampton, Dover, Tilbury, Portsmouth and Harwich cruise ports. Fixed fares, luggage space, ship-day timing.',
                 'Cruise Port Taxi Transfers',
                 '<h2>Southampton</h2>'
                 '<p>Southampton handles more cruise departures than any other port in Britain, and the morning of a sailing '
                 'is not the time to gamble on trains. We run door-to-terminal transfers from London and across England to '
                 'every Southampton terminal, timed for check-in windows, with luggage space guaranteed and the fare fixed '
                 'when you book.</p>'
                 '<h2>Other English cruise ports</h2>'
                 '<p>We cover Dover, Tilbury, Portsmouth and Harwich the same way: one price agreed upfront, a driver who '
                 'tracks ship arrivals for the journey home, and larger vehicles for families travelling with cases.</p>'
                 + (f'<h2>Popular cruise routes</h2><ul>{citems}</ul>' if citems else '')))

# ---------------- Sitemap ----------------
sm = ROOT + '/sitemap.xml'
if os.path.exists(sm):
    x = open(sm, encoding='utf-8').read()
    add = ''
    for p in made:
        loc = 'https://taxionthego.co.uk' + p
        if loc not in x:
            add += f'<url><loc>{loc}</loc><changefreq>weekly</changefreq></url>'
    if add and '</urlset>' in x:
        open(sm + '.bak-sections-20261221', 'w').write(x)
        open(sm, 'w', encoding='utf-8').write(x.replace('</urlset>', add + '</urlset>'))
        print('sitemap: added', add.count('<url>'), 'urls')
print('pages built:', len(made))
for p in made: print(' ', p)
