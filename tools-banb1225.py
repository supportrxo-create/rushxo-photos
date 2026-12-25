#!/usr/bin/env python3
"""Banbury on-page pass: Tier-3 title/meta rewrites, station-page boost,
/book/ landing title, and an internal-link mesh from route/locality pages
to the head-term hubs. Backups in /root/px/banb1225/."""
import re, os, glob, shutil

R = '/docker/banburytaxis/site'
BK = '/root/px/banb1225'
os.makedirs(BK, exist_ok=True)

T = {
 'bloxham-taxi': ("Bloxham Taxis — Fixed Fares to Banbury, Stations & Airports", "Local Bloxham taxi, 24/7. Fixed fare quoted upfront for village runs, Banbury, stations and airport transfers. Card payments, book in 60 seconds."),
 'bodicote-taxi': ("Bodicote Taxi — Local & Airport Runs, Fixed Fare 24/7", "Bodicote taxi with fixed fares agreed upfront. Banbury town, stations, hospitals and all UK airports, day or night. Card payments accepted."),
 'brackley-taxi': ("Brackley Taxis — Fixed Fares to Banbury, Silverstone & Airports", "24/7 Brackley taxi. Fixed upfront fares to Banbury, Silverstone, stations and every UK airport. No meter, no surge — book in 60 seconds."),
 'banbury-to-john-radcliffe-hospital-taxi': ("Banbury to John Radcliffe Hospital Taxi — Door to Entrance, Fixed Fare", "Direct taxi from Banbury to the John Radcliffe, Oxford. Fixed fare, drop at the right entrance, wait-and-return for appointments. 24/7."),
 'banbury-to-cotswolds-taxi': ("Banbury to Cotswolds Taxi — Day Trips, Tours & One-Ways, Fixed Price", "Private taxi from Banbury into the Cotswolds. Fixed price one-ways, half-day and full-day tours with a local driver. Book in 60 seconds."),
 'banbury-to-warwick-taxi': ("Banbury to Warwick Taxi — Castle, Town & University, Fixed Fare", "Fixed-fare taxi Banbury to Warwick. Castle visits, business trips and station runs, 24/7 with card payments. Price agreed before you ride."),
 'banbury-to-warwick-parkway-station-taxi': ("Banbury to Warwick Parkway Station Taxi — On Time for Your Train", "Fixed-fare taxi from Banbury to Warwick Parkway station. Train-time aware pickups, luggage help, 24/7. Book online in 60 seconds."),
 'banbury-to-solihull-taxi': ("Banbury to Solihull Taxi — NEC, JLR & Town Centre, Fixed Fare", "Direct taxi Banbury to Solihull, the NEC and business parks. Fixed fare upfront, 24/7, card payments. Book online in 60 seconds."),
 'banbury-to-nottingham-taxi': ("Banbury to Nottingham Taxi — Direct, Fixed Price, Any Hour", "Long-distance taxi Banbury to Nottingham with a fixed price agreed upfront. Door to door, 24/7, card payments. Book in 60 seconds."),
 'banbury-to-stratford-upon-avon-taxi': ("Banbury to Stratford-upon-Avon Taxi — Theatre & Day Trips, Fixed Fare", "Fixed-fare taxi Banbury to Stratford-upon-Avon. Theatre nights, day trips and hotel transfers with wait-and-return available. 24/7."),
 'banbury-to-leicester-taxi': ("Banbury to Leicester Taxi — Direct Door to Door, Fixed Price", "Private taxi Banbury to Leicester at a fixed upfront price. Business, university and hospital runs, 24/7 with card payments."),
 'banbury-to-bicester-village-taxi': ("Banbury to Bicester Village Taxi — Shopping Trips, Wait & Return", "Taxi from Banbury to Bicester Village with fixed fares, drop at the entrance and wait-and-return while you shop. 24/7, card payments."),
 'banbury-to-silverstone-taxi': ("Banbury to Silverstone Taxi — Race Days & GP Transfers, Fixed Fare", "Fixed-fare taxi Banbury to Silverstone circuit. Race-day drop-off points, early starts and group MPVs. Book your slot in 60 seconds."),
 'birmingham-airport-to-banbury-taxi': ("Birmingham Airport to Banbury Taxi — Arrivals Meet & Greet, Fixed Fare", "Taxi from Birmingham Airport to Banbury with flight tracking, arrivals meet and greet and a fixed fare agreed before you fly. 24/7."),
 'banbury-station-taxi': ("Banbury Station Taxis — At the Station in Minutes, Fixed Fares", "Banbury station taxis 24/7: pickups outside the station entrance, train-delay aware, fixed fares to anywhere in town or any UK airport."),
 'book': ("Book a Taxi in Banbury — Fixed Price Quote in 60 Seconds", "Book your Banbury taxi online. Fixed price shown before you confirm, card payments, local and airport journeys, 24/7."),
}

def retitle(p, ti, de):
    s = open(p, encoding='utf-8', errors='replace').read()
    s2 = re.sub(r'<title>[^<]*</title>', '<title>' + ti + ' | Banbury Taxis</title>', s, count=1)
    s2 = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + de + m.group(2), s2, count=1)
    if s2 != s:
        shutil.copy2(p, os.path.join(BK, p.replace('/', '_')))
        open(p, 'w', encoding='utf-8').write(s2)
        return True
    return False

n = 0
for slug, (ti, de) in T.items():
    p = f'{R}/{slug}/index.html'
    if not os.path.exists(p):
        print('MISS', slug); continue
    if retitle(p, ti, de): n += 1
print('retitled', n)

# Station page: add station-specific content section once
sp = f'{R}/banbury-station-taxi/index.html'
MARKS = '<!--bstn1225-->'
s = open(sp, encoding='utf-8', errors='replace').read()
if MARKS not in s and '</body>' in s:
    blk = ('<section style="max-width:900px;margin:2rem auto;padding:1.4rem;background:#f7f5f0;border-radius:14px;color:#222;line-height:1.55">' + MARKS +
    '<h2 style="margin:0 0 .5rem">Banbury station taxis — how pickup works</h2>'
    '<p>Trains into Banbury station arrive on Chiltern and CrossCountry services; our drivers wait at the station forecourt, right outside the main entrance — no car park trek with your luggage. If your train is late, we track it and adjust your pickup at no charge.</p>'
    '<ul><li><b>From the station:</b> fixed fares to any Banbury address and the surrounding villages — Bloxham, Bodicote, Adderbury, Brackley, Chipping Norton.</li>'
    '<li><b>To the station:</b> tell us your train time and we plan the pickup so you are on the platform with time to spare.</li>'
    '<li><b>Onward travel:</b> direct fixed fares from Banbury station to Heathrow, Birmingham, Gatwick and Luton airports, Oxford, Bicester Village and Silverstone.</li></ul>'
    '<p>Popular from here: <a href="/banbury-to-birmingham-airport-taxi/">Birmingham Airport</a> · <a href="/banbury-to-heathrow-airport-taxi/">Heathrow</a> · <a href="/banbury-to-oxford-taxi/">Oxford</a> · <a href="/banbury-to-bicester-village-taxi/">Bicester Village</a> · <a href="/airports/">all airport taxis from Banbury</a></p></section>')
    i = s.rfind('</body>')
    shutil.copy2(sp, os.path.join(BK, 'banbury-station-taxi_index.html.pre-bstn'))
    open(sp, 'w', encoding='utf-8').write(s[:i] + blk + s[i:])
    print('station block added')
else:
    print('station block skipped')

# Internal-link mesh: compact hub-links row on every route/locality page
NAV = '<!--bnav1225-->'
navblk = ('<nav style="max-width:900px;margin:1.6rem auto;padding:.9rem 1.2rem;background:#14213d;border-radius:12px;font-size:.95rem;line-height:1.9">' + NAV +
 '<b style="color:#fca311">Banbury Taxis:</b> '
 '<a href="/" style="color:#fff;margin-right:1rem">Banbury taxis home</a>'
 '<a href="/airports/" style="color:#fff;margin-right:1rem">Airport taxis from Banbury</a>'
 '<a href="/banbury-station-taxi/" style="color:#fff;margin-right:1rem">Banbury station taxis</a>'
 '<a href="/routes/" style="color:#fff;margin-right:1rem">All routes</a>'
 '<a href="/book/" style="color:#fff">Book a taxi in Banbury</a></nav>')
m = 0
for p in sorted(glob.glob(R + '/*/index.html')):
    slug = p.split('/')[-2]
    if not ('-taxi' in slug or '-transfers' in slug or slug in ('airports', 'routes')):
        continue
    s = open(p, encoding='utf-8', errors='replace').read()
    if NAV in s or '</body>' not in s:
        continue
    i = s.rfind('</body>')
    shutil.copy2(p, os.path.join(BK, slug + '.pre-nav'))
    open(p, 'w', encoding='utf-8').write(s[:i] + navblk + s[i:])
    m += 1
print('nav mesh added to', m, 'pages')
print('BANB_DONE')
