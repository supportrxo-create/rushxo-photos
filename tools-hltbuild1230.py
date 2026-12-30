#!/usr/bin/env python3
# hltbuild1230: build 27 missing HLT destinations in BOTH directions (54 pages),
# cloned from the live route-page shell. No invented fares: quote CTA instead.
# Interlinks: reverse route, up to 3 related existing routes, destinations hub.
# Also: hub section with the new routes + sitemap entries.
import os, re, json, sys

APPLY = '--apply' in sys.argv
ROOT = '/docker/heathrowlicensedtaxis/html'
HOST = 'https://heathrowlicensedtaxis.co.uk'
DONOR = ROOT + '/heathrow-to-cambridge/index.html'
TEL = '+442033940595'
TELTXT = '+44 20 3394 0595'

existing = set(x.strip() for x in open('/root/px/hlt_h2x.txt') if x.strip())

D = {
 'the-o2': dict(n='The O2', at='on the Greenwich Peninsula in south-east London', drop="The arena's signed drop-off is Car Park 1; on big nights the stewards direct cars, so agree the exact return point with your driver before you go in.", pick="For the trip to Heathrow we collect from the Car Park 1 area or a quieter agreed point on Millennium Way, clear of the post-show crush.", run="The drive crosses London west to east, usually the M4 and A4 into town and then down to the river for the Greenwich Peninsula; the Blackwall Tunnel approaches decide how the last stretch feels.", who='Concert-goers, event crews and touring parties use this run constantly, often with instruments and cases that need a properly sized car.', rel=['greenwich','canary-wharf','lewisham']),
 'excel-london': dict(n='ExCeL London', at='in the Royal Docks in east London', drop='We set down at the Western Gateway or Eastern Gateway entrance, whichever is closer to your hall and event.', pick='Pickups meet at the Western or Eastern Gateway, with the exact gateway agreed in advance because the halls stretch for a kilometre.', run='The route runs through central London or around the North Circular depending on traffic, finishing through Docklands on the A13 and A1020 Royal Docks approach.', who='Exhibitors with stands and sample cases, conference delegates and event staff make up most passengers, many on fixed set-up deadlines.', rel=['canary-wharf','stratford','greenwich']),
 'royal-albert-hall': dict(n='the Royal Albert Hall', at='in South Kensington', drop='Set-down is close to the hall on Kensington Gore or Prince Consort Road, with the door number agreed so you step out beside the right entrance.', pick='After a performance we meet on Prince Consort Road or a nearby agreed corner, away from the red-route restrictions in front of the hall.', run='This is one of the most direct central runs from Heathrow: the M4 becomes the A4 and leads almost straight to South Kensington.', who='Prom-goers, concert audiences, graduation families and visitors to the South Kensington museums all share this corridor.', rel=['kensington','westminster','hammersmith']),
 'alexandra-palace': dict(n='Alexandra Palace', at='on its hilltop in north London', drop='We drop at the palace entrance closest to your event rather than the park gates, which stand a steep walk below the building.', pick='Pickups after shows meet at the main palace entrance; the park gates close at night, so the meeting point matters.', run='From Heathrow the run usually takes the M4 and A40 into north London, then up through Muswell Hill or Wood Green to the hilltop.', who='Gig-goers, exhibition visitors, darts and snooker crowds and fireworks-night groups keep this route busy through the colder months.', rel=['haringey','barnet','islington']),
 'kia-oval': dict(n='the Kia Oval', at='in Kennington, just south of the Thames', drop='On match days the streets beside the ground close, so we set down on an agreed street near Harleyford Road and you walk the last stretch.', pick='Collections after play meet on a designated event-day street or by Vauxhall, clear of the tightest residential corners.', run='The A4 brings you into central London, then the route crosses the river at Vauxhall Bridge for Kennington.', who='Test-match tourists, corporate hospitality guests and touring supporters use this run through the cricket season.', rel=['lambeth','southwark','wandsworth']),
 'olympia': dict(n='Olympia London', at='in West Kensington', drop='We set down on Hammersmith Road by the exhibition entrances, as close to your hall as the event-day arrangements allow.', pick='Pickups meet on Hammersmith Road or a side street agreed in advance when a big show is loading out.', run='Few London venues sit closer to the Heathrow corridor: the M4 and A4 run almost to the door.', who='Trade-show exhibitors, buyers and conference visitors are the regulars here, often with display kit in the boot.', rel=['hammersmith','kensington','fulham']),
 'ascot': dict(n='Ascot Racecourse', at='in Berkshire, west of London', drop='On racedays we follow the signed approach and set down at the course entrance your tickets name; for Royal Ascot the traffic plan changes daily.', pick='Return pickups are agreed before racing ends, at a set point on the signed exit routes, because the course empties in one wave.', run='This is a short, mostly motorway-free hop from Heathrow: the M4 or the back way through Windsor Great Park country on the A332.', who='Racegoers, hospitality parties and overseas visitors in for the big meetings make up the bulk of this route.', rel=['windsor','bracknell','reading']),
 'tower-of-london': dict(n='the Tower of London', at='on Tower Hill at the eastern edge of the City', drop='We set down by Tower Hill, a short level walk from the ticket gates, rather than fighting the coach bays.', pick='Pickups meet on Tower Hill or Minories at an agreed corner, away from the one-way loops around the moat.', run='The A4 and Embankment carry you through the middle of London, with the Tower appearing right where the City meets the river.', who='Sightseeing families and overseas visitors dominate, often pairing the Tower with Tower Bridge and a river trip.', rel=['tower-hamlets','city-of-london','greenwich']),
 'british-museum': dict(n='the British Museum', at='in Bloomsbury', drop='Set-down works best on Great Russell Street by the main gates, or Montague Place for the rear entrance.', pick='We collect from Great Russell Street or Montague Place, agreed in advance, as parking around Bloomsbury is tight.', run='The M4 and A4 lead in through Kensington and the West End; Bloomsbury sits just beyond Oxford Street.', who='Museum visitors, researchers and school groups ride this route, often as the first stop of a London stay.', rel=['camden','westminster','islington']),
 'madame-tussauds': dict(n='Madame Tussauds', at='on Marylebone Road', drop='We set down on Marylebone Road close to the entrance, past the queue that wraps the building at peak times.', pick='Pickups meet just off Marylebone Road on an agreed side street, simpler than stopping on the red route itself.', run='From Heathrow the A40 Westway drops you almost onto Marylebone Road, one of the easier central destinations to reach.', who='Families and tourist groups are the staple, usually combining the waxworks with Regent&#x27;s Park or Baker Street next door.', rel=['westminster','camden','paddington']),
 'natural-history-museum': dict(n='the Natural History Museum', at='in South Kensington', drop='Set-down is on Cromwell Road for the main entrance or Exhibition Road for the side entrance and the other museums.', pick='We collect on Exhibition Road or a quieter agreed spot behind the museum quarter.', run='The M4 and A4 run straight to South Kensington, making this one of the quickest central museum runs from Heathrow.', who='Families with children, school parties and exhibition visitors fill this route, especially in school holidays.', rel=['kensington','hammersmith','westminster']),
 'st-pauls': dict(n="St Paul's Cathedral", at='in the City of London', drop='We set down near St Paul&#x27;s Churchyard at an agreed corner, as the immediate surroundings are largely pedestrianised.', pick='Pickups meet on an agreed City street nearby, away from the cathedral&#x27;s traffic-free precinct.', run='The route follows the A4 and Embankment east until the dome rises over the City skyline.', who='Sightseers, service-goers and wedding parties use this run, often linking St Paul&#x27;s with the Tower or the South Bank.', rel=['city-of-london','southwark','islington']),
 'thorpe-park': dict(n='Thorpe Park', at='near Chertsey in Surrey', drop='We drop at the resort&#x27;s main entrance drop-off area, right by the gates.', pick='Return pickups meet at the same entrance drop-off, timed for park closing or whenever the group has had enough.', run='This is one of the shortest leisure runs from Heathrow, looping around the M25 between junctions 11 and 13.', who='Families and groups of friends on day trips make up this route, with school-holiday mornings the rush hour.', rel=['staines','woking','guildford']),
 'chessington': dict(n='Chessington World of Adventures', at='in south-west London&#x27;s Surrey fringe', drop='We set down at the resort drop-off by the main entrance, close to the ticket lines.', pick='Pickups meet at the resort drop-off area, agreed for park close or your chosen time.', run='The run follows the M25 or cuts across Kingston way on the A3, a straightforward hop around London&#x27;s south-west corner.', who='Families with young children dominate, often heading straight from a flight to a resort stay.', rel=['kingston-upon-thames','sutton','guildford']),
 'kew-gardens': dict(n='Kew Gardens', at='in Richmond, west London', drop='We drop at Victoria Gate or Elizabeth Gate, whichever suits your plan for the gardens.', pick='Collections meet outside the gate you choose; Victoria Gate is the usual landmark.', run='Kew is practically on the way in from Heathrow: a short run along the M4 or A4 and over Kew Bridge.', who='Garden visitors, botanists and families on a gentle day out use this short hop all year round.', rel=['richmond','hounslow','ealing']),
 'stonehenge': dict(n='Stonehenge', at='on Salisbury Plain in Wiltshire', drop='We drop at the visitor centre, from where the shuttle runs to the stones themselves.', pick='Pickups collect from the visitor centre at your agreed time, with the car waiting as the site empties.', run='The classic route runs down the M3 and along the A303 until the stones appear beside the road.', who='Overseas visitors on day trips are the heart of this route, often pairing the stones with Salisbury or Bath.', rel=['salisbury','winchester','bath']),
 'west-sussex': dict(n='West Sussex', at='between the North Downs and the Channel coast', drop='We run door to door across the county, from Crawley and Horsham to Chichester, Arundel and the Witterings.', pick='Collections work from any West Sussex address, with the pickup time built around your flight.', run='Routes head south around the M25 and down the M23 and A23, or by the A3 and A27 for the county&#x27;s west side.', who='Holidaymakers heading home, business travellers for the Gatwick belt and visitors to Goodwood and the South Downs all use this corridor.', rel=['brighton','guildford','crawley']),
 'east-sussex': dict(n='East Sussex', at='along the Channel coast east of Brighton', drop='We cover the whole county door to door, from Lewes and Eastbourne to Hastings, Rye and the villages between.', pick='Pickups collect from any East Sussex address, timed to your departure with room for the motorway.', run='The usual road is the M23 and A23 towards Brighton, then the A27 east along the coast.', who='Returning holidaymakers, second-homers and visitors to the South Downs and 1066 country make up this route.', rel=['brighton','eastbourne','hastings']),
 'harwich': dict(n='Harwich', at='on the Essex coast, home of Harwich International Port', drop='Cruise passengers are set down right at the Harwich International terminal, with the driver timing the run to your boarding window.', pick='After a cruise we meet in arrivals at the terminal, track the ship&#x27;s arrival and load the cases for the run back to Heathrow.', run='The route runs clockwise on the M25 and out on the A12 and A120 through Essex to the coast.', who='Cruise passengers connecting between a flight and a sailing are the mainstay, usually with serious luggage.', rel=['colchester','chelmsford','southend']),
 'crawley': dict(n='Crawley', at='in West Sussex, beside Gatwick', drop='We run door to door across Crawley, from Manor Royal&#x27;s offices to Three Bridges and the neighbourhoods.', pick='Pickups collect from any Crawley address, with commuter-hour traffic on the M23 built into the plan.', run='The run rounds the M25 and drops down the M23, the standard airport-to-airport-town corridor.', who='Business travellers for Manor Royal, airline crews and families connecting between the airports use this route.', rel=['brighton','guildford','croydon']),
 'eastbourne': dict(n='Eastbourne', at='on the East Sussex coast under the South Downs', drop='We go door to door: seafront hotels, the conference centres or any home address in town.', pick='Collections work from any Eastbourne address, with the run timed generously for the A27 and M23.', run='The drive rounds the M25, heads down the M23 and A23 and then east on the A27, or takes the A22 straight down.', who='Conference visitors, language students and seaside holidaymakers are the regulars on this run.', rel=['brighton','hastings','lewes']),
 'hastings': dict(n='Hastings', at='on the East Sussex coast in 1066 country', drop='We drop door to door across Hastings and St Leonards, from the Old Town to the seafront.', pick='Pickups collect anywhere in Hastings or St Leonards, leaving margin for the single-carriageway stretches.', run='The usual road is the M25 then the A21 down through the Weald to the coast.', who='Holidaymakers, homecoming locals and visitors to the Old Town and castle country ride this route.', rel=['eastbourne','brighton','tunbridge-wells']),
 'waterloo': dict(n='London Waterloo', at='on the South Bank, Britain&#x27;s busiest station', drop='We set down on the station approach by the main entrances, following the signed taxi route onto Cab Road where open.', pick='Pickups meet at an agreed entrance; the station has several, so the exact door saves a loop of the one-way system.', run='The A4 leads into central London and across the river, with Waterloo just over Westminster Bridge.', who='Rail passengers connecting to the South West main line, South Bank visitors and theatre-goers use this run.', rel=['lambeth','southwark','westminster']),
 'charing-cross': dict(n='London Charing Cross', at='on the Strand by Trafalgar Square', drop='We set down at the station forecourt off the Strand, steps from the concourse.', pick='Pickups meet at the forecourt or on an agreed corner by Trafalgar Square when the Strand is slow.', run='The run follows the M4 and A4 right into the West End, finishing on the Strand.', who='Passengers connecting to Kent services, West End theatre-goers and central London visitors share this route.', rel=['westminster','city-of-london','camden']),
 'marylebone': dict(n='London Marylebone', at='in Marylebone, north of Oxford Street', drop='We drop at the Melcombe Place forecourt, directly outside the station entrance.', pick='Pickups meet on the Melcombe Place forecourt, one of the calmer station pickups in central London.', run='The A40 Westway makes this one of the smoothest central station runs from Heathrow.', who='Chiltern line passengers for Oxfordshire, Buckinghamshire and Birmingham make up most of this route.', rel=['westminster','camden','paddington']),
 'southend-airport': dict(n='London Southend Airport', at='in Rochford, Essex', drop='We drop on the airport forecourt a short walk from the terminal doors, with time built in for bag drop.', pick='For arrivals we track the flight and meet in the terminal, then run back around the M25 to Heathrow or beyond.', run='The transfer rounds the M25 and heads out on the A127 through south Essex.', who='Passengers connecting between flights, crews and travellers repositioning between London&#x27;s airports use this run.', rel=['southend','chelmsford','basildon']),
 'biggin-hill': dict(n='London Biggin Hill Airport', at='on the Kent edge of south-east London', drop='We set down at the terminal or your named FBO, with the driver cleared on the exact entrance in advance.', pick='Collections meet your aircraft&#x27;s arrival at the named FBO, timed to the handling agent&#x27;s advice.', run='The run rounds the M25 to the south-east and approaches through Bromley&#x27;s edge on the A233.', who='Private aviation passengers, crews and support staff transferring between Biggin Hill and Heathrow&#x27;s long-haul network.', rel=['bromley','croydon','sevenoaks']),
}

def fil(slugs):
    return [s for s in slugs if s in existing][:3]

s = open(DONOR, encoding='utf-8', errors='surrogateescape').read()
mi = s.find('<main>')
head = s[:mi + 6]
fi = s.find('<footer>')
tail = s[fi:]

# strip donor-specific ld+json (any block mentioning Cambridge) from head/tail
LD = re.compile(r'<script type="application/ld\+json">.*?</script>', re.S)
head = LD.sub(lambda m: '' if 'Cambridge' in m.group(0) else m.group(0), head)
tail = LD.sub(lambda m: '' if 'Cambridge' in m.group(0) else m.group(0), tail)

def mkhead(title, desc, url):
    h = head
    h = re.sub(r'<title>.*?</title>', '<title>' + title + '</title>', h, count=1, flags=re.S)
    h = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), h, count=1)
    h = re.sub(r'(rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + url + m.group(2), h, count=1)
    h = re.sub(r'(property="og:title" content=")[^"]*(")', lambda m: m.group(1) + title + m.group(2), h, count=1)
    h = re.sub(r'(property="og:description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), h, count=1)
    h = re.sub(r'(property="og:url" content=")[^"]*(")', lambda m: m.group(1) + url + m.group(2), h, count=1)
    h = h.replace('Cambridge', '').replace('cambridge', '')
    return h

def ld(page_title, url, name, faqs):
    crumb = {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"Home","item":HOST+"/"},
        {"@type":"ListItem","position":2,"name":"Destinations","item":HOST+"/heathrow-destinations/"},
        {"@type":"ListItem","position":3,"name":page_title,"item":url}]}
    svc = {"@context":"https://schema.org","@type":"Service","name":page_title,
        "description":"Fixed-fare, pre-booked private hire between London Heathrow and " + name + ".",
        "provider":{"@id":HOST+"/#business"},"areaServed":"London and the South East","url":url}
    faq = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
        {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]}
    out = ''
    for o in (crumb, svc, faq):
        out += '<script type="application/ld+json">' + json.dumps(o) + '</script>\n'
    return out

def page(slug, d, forward):
    n = d['n']
    if forward:
        url = HOST + '/heathrow-to-' + slug + '/'
        t = 'Heathrow to ' + n + ' Taxi | Fixed Fare, 24/7'
        h1 = 'Heathrow to ' + n + ' Taxi'
        desc = 'Pre-booked, fixed-fare taxi from London Heathrow to ' + n + '. Licensed drivers, flight tracking and a price agreed before you travel, 24/7.'
        rev_href = '/' + slug + '-to-heathrow/'
        rev_txt = n + ' to Heathrow'
        local = d['drop']
        localh = 'Where we drop off at ' + n
        intro2 = 'Your driver tracks the flight, waits in arrivals and meets you with a name board, then takes the ' + ('route described below' if d['run'] else 'best route on the day') + ' with the fare already settled.'
    else:
        url = HOST + '/' + slug + '-to-heathrow/'
        t = n + ' to Heathrow Taxi | Fixed Fare, 24/7'
        h1 = n + ' to Heathrow Taxi'
        desc = 'Pre-booked, fixed-fare taxi from ' + n + ' to London Heathrow. Licensed drivers, a price agreed before you travel and pickups timed to your flight, 24/7.'
        rev_href = '/heathrow-to-' + slug + '/'
        rev_txt = 'Heathrow to ' + n
        local = d['pick']
        localh = 'Where we pick up'
        intro2 = 'The pickup is timed around your flight, with the fare agreed in writing when you book, so an early start or a late finish changes nothing.'
    faqs = [
        ('Is the fare fixed?', 'Yes. The fare is agreed when you book, one price for the whole car, and it does not change on the day.'),
        ('How do I get an exact price?', 'Quotes are free and take about a minute: book online or call ' + TELTXT + ' with your date, time and addresses.'),
        ('Do you track flights?', 'Yes. On airport pickups the driver follows the actual landing time and waits in arrivals with a name board.'),
        ('Can you take a group with luggage?', 'Yes. Tell us the headcount and bags when booking and we size the vehicle to the party.'),
    ]
    rels = fil(d['rel'])
    relblock = ''.join('<li><a href="/heathrow-to-%s/">Heathrow to %s taxi</a></li>' % (r, r.replace('-', ' ').title()) for r in rels)
    body = '''
<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> &rsaquo; <a href="/heathrow-destinations/">Destinations</a> &rsaquo; <span>%(h1)s</span></nav>
<h1>%(h1)s</h1>
<p>%(n)s sits %(at)s. We run pre-booked, fixed-fare private hire %(dirline)s, 24 hours a day: licensed drivers, a price agreed before you travel and a car sized to your group and luggage.</p>
<p>%(intro2)s</p>
<section><h2>Your fare for this route</h2><p>Every journey is one fixed price for the whole car, agreed when you book and confirmed in writing, with nothing added on the day. Quotes are free and take about a minute.</p><p><a class="btn sol" href="/booking/">Get your fixed price</a> <a class="btn out" href="tel:%(tel)s">Call %(teltxt)s</a></p></section>
<section><h2>The route</h2><p>%(run)s Your driver plans around live traffic on the day, and the fixed fare means delays cost you nothing extra.</p></section>
<section><h2>%(localh)s</h2><p>%(local)s</p></section>
<section><h2>Who travels this route</h2><p>%(who)s</p></section>
<section><h2>Your questions answered</h2>%(faqhtml)s</section>
<section><h2>Related routes</h2><ul><li><a href="%(rev_href)s">%(rev_txt)s taxi</a> &mdash; the same route in the other direction</li>%(relblock)s<li><a href="/heathrow-destinations/">All Heathrow destinations</a></li></ul></section>
''' % dict(h1=h1, n=n, at=d['at'],
        dirline=('from Heathrow to ' + n) if forward else ('from ' + n + ' to Heathrow'),
        intro2=intro2, tel=TEL, teltxt=TELTXT, run=d['run'], localh=localh, local=local,
        who=d['who'], rev_href=rev_href, rev_txt=rev_txt, relblock=relblock,
        faqhtml=''.join('<h3>%s</h3><p>%s</p>' % qa for qa in faqs))
    wrap = '<!--hltgaps1230-page--><div style="max-width:1050px;margin:0 auto;padding:110px 20px 48px">' + body + '</div>'
    html = mkhead(t, desc, url) + wrap + '</main>\n' + ld(h1, url, n, faqs) + tail
    return url, html

made = []
for slug, d in D.items():
    for fwd in (True, False):
        dirname = ('heathrow-to-' + slug) if fwd else (slug + '-to-heathrow')
        path = os.path.join(ROOT, dirname, 'index.html')
        if os.path.exists(path):
            prev = open(path, encoding='utf-8', errors='surrogateescape').read()
            ours = 'hltgaps1230-page' in prev or 'one fixed price for the whole car, agreed when you book and confirmed in writing' in prev
            if not ours:
                print('SKIP exists (not ours)', dirname)
                continue
        url, html = page(slug, d, fwd)
        if APPLY:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, 'w', encoding='utf-8', errors='surrogateescape').write(html)
        made.append(url)
        print(('WROTE ' if APPLY else 'would write ') + dirname, len(html), 'bytes')

# hub section
hub = os.path.join(ROOT, 'heathrow-destinations', 'index.html')
hs = open(hub, encoding='utf-8', errors='surrogateescape').read()
hs = re.sub(r'<section id="hltgaps1230">.*?</section>\s*', '', hs, flags=re.S)
links = ''.join('<li><a href="/heathrow-to-%s/">Heathrow to %s</a></li>' % (slug, D[slug]['n']) for slug in D)
sect = '<section id="hltgaps1230"><h2>More destinations</h2><ul>' + links + '</ul></section>'
i = hs.find('</main>')
if i > -1:
    hs = hs[:i] + sect + hs[i:]
    if APPLY:
        open(hub, 'w', encoding='utf-8', errors='surrogateescape').write(hs)
    print('hub updated with', len(D), 'links')

# sitemap
sm_path = os.path.join(ROOT, 'sitemap.xml')
sm = open(sm_path, encoding='utf-8', errors='surrogateescape').read()
added = 0
ent = ''
for u in made:
    if u not in sm:
        ent += '<url><loc>' + u + '</loc><lastmod>2026-12-30</lastmod></url>\n'
        added += 1
if ent:
    sm = sm.replace('</urlset>', ent + '</urlset>', 1)
    if APPLY:
        open(sm_path, 'w', encoding='utf-8', errors='surrogateescape').write(sm)
print('sitemap +%d | pages made: %d | MODE: %s' % (added, len(made), 'APPLIED' if APPLY else 'DRY-RUN'))
