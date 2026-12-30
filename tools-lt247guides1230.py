#!/usr/bin/env python3
"""LT247: publish 4 new original guides (DeepSeek-drafted, fact-audited).
Clones the head/shell of guides/early-flight-luton-hotel-or-taxi/index.html,
swaps title/meta/canonical/og, replaces <main> content, writes each to
/guides/<slug>/index.html, appends sitemap entries and links the guides hub.
Idempotent: existing slugs are skipped. Undo not needed (new files only);
created paths logged to /root/px/lt247guides1230.jsonl"""
import os, re, json, sys, datetime

APPLY = '--apply' in sys.argv
ROOT = '/docker/lutontaxi247/html'
TPL = ROOT + '/guides/early-flight-luton-hotel-or-taxi/index.html'
BASE = 'https://lutontaxi247.com'

CTA = ('<p><strong>Flying from Luton at any hour?</strong> '
       '<a href="/">Get your fixed price in seconds</a> or call '
       '<a href="tel:+441234639882">01234 639882</a> &mdash; we run around the clock.</p>')

A = {}
A['luton-to-birmingham-taxi-train-or-coach'] = dict(
 title='Luton to Birmingham: Taxi, Train or Coach? | Luton Taxi 247',
 h1='Luton to Birmingham: taxi, train or coach?',
 desc='An honest comparison of taxi, train and coach between Luton and Birmingham: door-to-door, luggage, group costs and timetables.',
 body='''<p>Birmingham is roughly a two-hour drive from Luton, following the M1 north and then the M6, and there are three sensible ways to make the trip: a pre-booked taxi, the train, or a coach. Each has a clear set of advantages, and the right one depends on how many of you are travelling, how much luggage you have, and how much you value your time. This guide sets out the honest comparison.</p>
<h2>The drive: straightforward motorway running</h2>
<p>By road, the journey is mostly motorway. You head up the M1, join the M6 and continue into the Birmingham area, with the usual caveat that traffic around the M6 junctions can slow things down at peak times. A pre-booked car covers the whole distance door to door: you are collected from your address, your luggage is loaded once, and you are dropped at your destination in Birmingham. You can arrange this through our <a href="/luton-to-birmingham-taxi/">Luton to Birmingham taxi</a> page.</p>
<h2>Rail and coach: what to expect</h2>
<p>On the railway, there is usually no direct train between Luton and Birmingham, so most journeys involve at least one change. That means hauling cases between platforms and keeping an eye on connections. Coaches do link the two, but they run to fixed timetables, so your departure time is set by the operator rather than by you. Both are perfectly workable for a solo traveller with a rucksack; both are less comfortable with a family and several suitcases.</p>
<h2>The three options compared</h2>
<div class="tw"><table><thead><tr><th scope="col">Factor</th><th scope="col">Pre-booked taxi</th><th scope="col">Train</th><th scope="col">Coach</th></tr></thead><tbody>
<tr><td>Door to door</td><td>Yes &mdash; your door to your destination</td><td>No &mdash; station to station, plus getting to and from stations</td><td>No &mdash; usually coach station to coach station</td></tr>
<tr><td>Luggage handling</td><td>Loaded once; you sit back</td><td>Self-carry, often with a change of trains</td><td>Self-carry to and from the coach, stowed in the hold</td></tr>
<tr><td>Group cost logic</td><td>One fixed price for the whole car, agreed when you book &mdash; splits well across a group</td><td>Per-person tickets, so costs multiply with numbers</td><td>Per-person tickets, usually cheapest for a solo traveller</td></tr>
<tr><td>Timetable dependence</td><td>You choose the time; runs around the clock</td><td>Fixed departures; connections to consider</td><td>Fixed departures; less frequent</td></tr>
</tbody></table></div>
<h2>Which suits whom?</h2>
<ul><li><strong>Solo, light luggage, flexible timing:</strong> the coach is often the simplest option; the train is quicker when connections line up.</li>
<li><strong>Two or more travelling together:</strong> a single fixed price for the whole car, agreed at booking, is easy to split and removes the per-person multiplication.</li>
<li><strong>Heavy luggage, families, or a tight arrival time:</strong> the pre-booked car avoids platform changes and timetable risk entirely.</li></ul>
<p>Whichever you choose, check timetables on the day, as engineering works and service patterns can vary. For more comparisons like this, see <a href="/guides/">all guides</a>.</p>''')

A['luton-dart-or-taxi'] = dict(
 title='Luton DART or Taxi to the Terminal? | Luton Taxi 247',
 h1='Luton DART or taxi to the terminal?',
 desc='The Luton DART shuttle or a pre-booked car: tickets, luggage, early flights and when each option wins.',
 body='''<p>If you are arriving at Luton Airport Parkway station by train, you have a choice for the final leg to the terminal: the Luton DART, or a pre-booked car. The DART is the automated shuttle that links the station to the terminal in a few minutes, replacing the old shuttle bus. It is quick and frequent, but it is not the whole journey &mdash; and for some travellers a car is the simpler answer.</p>
<h2>How the DART works</h2>
<p>The DART runs from Luton Airport Parkway to the terminal in a few minutes. You need a DART ticket on top of your train ticket &mdash; check the current fares before you travel, as they are set separately. The key practical point is luggage: with the DART you self-carry your bags from the train, onto the shuttle, and then from the shuttle into the terminal. That is fine with a rucksack and a small case; it is less appealing with a family&rsquo;s worth of luggage.</p>
<h2>How a pre-booked car works</h2>
<p>A pre-booked car collects you from your door and takes you straight to the terminal drop-off in one go. Your luggage is loaded once, the price is fixed when you book and covers the whole car, and the driver meets you at the agreed point. The service runs around the clock, which matters for flights at awkward hours. If you are weighing up a late landing, our guide to <a href="/guides/landing-at-luton-after-midnight/">landing at Luton after midnight</a> covers the practicalities.</p>
<h2>DART versus car</h2>
<div class="tw"><table><thead><tr><th scope="col">Factor</th><th scope="col">Luton DART</th><th scope="col">Pre-booked car</th></tr></thead><tbody>
<tr><td>Journey</td><td>Station to terminal, a few minutes</td><td>Your door to the terminal in one go</td></tr>
<tr><td>Tickets</td><td>Needs its own fare on top of the train ticket &mdash; check current fares</td><td>One fixed price for the whole car, agreed at booking</td></tr>
<tr><td>Luggage</td><td>Self-carry from train to shuttle to terminal</td><td>Loaded once; you sit back</td></tr>
<tr><td>Best for</td><td>Solo travellers, light luggage, anyone already on a Thameslink train</td><td>Families, groups, several cases, early or late flights</td></tr>
</tbody></table></div>
<h2>When each wins</h2>
<ul><li><strong>The DART wins</strong> if you are travelling alone with light luggage and are coming off a Thameslink train anyway &mdash; you are already at the station, and the shuttle is a few minutes&rsquo; hop.</li>
<li><strong>A car wins</strong> if you are a family or a group travelling together, have several cases, or have an early or late flight when you would rather not be hauling bags between modes.</li>
<li><strong>The car also wins on certainty:</strong> one fixed price agreed at booking, for the whole car, with no separate shuttle fare to think about.</li></ul>
<p>If your flight is very early, it is worth reading <a href="/guides/early-flight-luton-hotel-or-taxi/">early flight: hotel or night taxi</a> before deciding. Check DART fares and train times on the day, as these can change.</p>''')

A['student-moves-luton-oxford-cambridge'] = dict(
 title='Student Moves: Luton Area to Oxford or Cambridge | Luton Taxi 247',
 h1='Student moves: Luton area to Oxford or Cambridge',
 desc='Start and end of term between Luton and Oxford or Cambridge: luggage, splitting a whole-car price between housemates, and moving-day tips.',
 body='''<p>The start and end of term are the busiest days in any university calendar, and students moving between the Luton area and Oxford or Cambridge carry far more than a weekend bag: suitcases, boxes, bedding, kitchen kit, and sometimes a bike. This guide looks at how to make the move sensibly, whether you are travelling alone or sharing the cost with housemates.</p>
<h2>What students actually travel with</h2>
<p>A full term move means cases, boxes, and often a bike. On the train, that is all self-carry, and with a change of trains on the way to Oxford or Cambridge it can mean hauling everything across a platform. A pre-booked car takes you door to door: collected from your address in the Luton area, luggage loaded once, and dropped at your college or halls. You can arrange the run through our <a href="/luton-to-oxford-taxi/">Luton to Oxford taxi</a> and <a href="/luton-to-cambridge-taxi/">Luton to Cambridge taxi</a> pages.</p>
<h2>Splitting the cost between housemates</h2>
<p>The useful thing about a pre-booked car is that the price is fixed when you book and covers the whole car, not per person. If three or four of you are heading to the same college or the same street, that one price splits neatly between you. Parents often book the run themselves &mdash; it removes the worry of a student managing several changes with a bike and three boxes. If you are moving alone, the per-person logic of rail may suit better; if you are a group, the whole-car price is where the sense lies.</p>
<h2>Light traveller versus full term move</h2>
<div class="tw"><table><thead><tr><th scope="col">Factor</th><th scope="col">Light traveller</th><th scope="col">Full term move</th></tr></thead><tbody>
<tr><td>Luggage</td><td>Backpack and one case</td><td>Cases, boxes, bedding, sometimes a bike</td></tr>
<tr><td>Rail</td><td>Workable; self-carry, changes to manage</td><td>Hard work; everything carried between trains</td></tr>
<tr><td>Pre-booked car</td><td>Simple but perhaps more than you need alone</td><td>Door to door; loaded once; one fixed price for the whole car</td></tr>
<tr><td>Group sharing</td><td>Not applicable</td><td>Price splits between housemates on one fixed basis</td></tr>
</tbody></table></div>
<h2>Practical tips for moving day</h2>
<ul><li><strong>Book the quiet mid-morning window</strong> if you can &mdash; it usually avoids the worst of the traffic.</li>
<li><strong>Label your boxes</strong> with your name and room or college so nothing goes astray at the drop.</li>
<li><strong>Confirm the entrance</strong> &mdash; colleges and halls often have a specific arrival point for vehicles, so check where the drop should be.</li>
<li><strong>Book ahead</strong> for the first and last weekends of term, which are the busiest.</li></ul>
<p>Plan the timing around your college&rsquo;s arrival arrangements, and check train times on the day if you are going by rail. More advice is in <a href="/guides/">all guides</a>.</p>''')

A['bedfordshire-villages-to-luton-airport'] = dict(
 title='Reaching Luton Airport from Bedfordshire Towns | Luton Taxi 247',
 h1='Reaching Luton Airport from Bedfordshire towns and villages',
 desc='Dunstable, Houghton Regis, Toddington, Flitwick, Ampthill and Leighton Buzzard to Luton Airport: early flights, parking costs and door-to-door cars.',
 body='''<p>Luton Airport serves a wide patch of Bedfordshire, and plenty of passengers come from Dunstable, Houghton Regis, Toddington, Flitwick, Ampthill and Leighton Buzzard. Bus and rail links from these towns vary, and early flights often depart before the first services run &mdash; so it is worth checking timetables before you rely on public transport. A pre-booked car runs around the clock, collects at your door and drops at the terminal, and is local to the airport.</p>
<h2>Why early flights change the calculation</h2>
<p>Many flights from Luton leave in the early morning, often before the first buses and trains of the day. Check timetables for your town on the day you travel, as service patterns differ and can change. The alternative to an early public-transport start &mdash; or to driving yourself and paying for airport parking for a week away, which adds up &mdash; is a pre-booked car that collects from your door at whatever hour you need and takes you straight to the terminal drop-off. Our <a href="/guides/early-flight-luton-hotel-or-taxi/">early flight guide</a> covers the hotel-versus-taxi question.</p>
<h2>Towns and their approach to the airport</h2>
<p>Approaches vary by town, but broadly:</p>
<div class="tw"><table><thead><tr><th scope="col">Town or village</th><th scope="col">Approach</th></tr></thead><tbody>
<tr><td>Dunstable and Houghton Regis</td><td>From the west, via the A505 corridor</td></tr>
<tr><td>Toddington</td><td>Just off the M1 north of the town, a short run down to the airport spur</td></tr>
<tr><td>Flitwick and Ampthill</td><td>From the north via the A507 and M1</td></tr>
<tr><td>Leighton Buzzard</td><td>From the south-west, via the A505 through Dunstable</td></tr>
</tbody></table></div>
<p>Distances are modest from all of these, so a pre-booked car is a straightforward run rather than a long haul.</p>
<h2>What a pre-booked car gives you</h2>
<ul><li><strong>Door-to-terminal service:</strong> collected at your address, luggage loaded once, dropped at the terminal.</li>
<li><strong>Around the clock:</strong> works for flights at any hour, including before the first bus or train.</li>
<li><strong>One fixed price for the whole car</strong>, agreed when you book &mdash; useful for families and groups from the same village.</li>
<li><strong>Local knowledge:</strong> the firm is based at the airport, so the drivers know the drop-off points and the approaches.</li></ul>
<p>If you are comparing options from a village with a sparse service, it is usually worth checking the first and last bus or train, then deciding whether the convenience of a door-to-door car is worth it for your flight time. More advice for Bedfordshire travellers is in <a href="/guides/">all guides</a>.</p>''')

tpl = open(TPL, encoding='utf-8').read()
i = tpl.find('<main')
j = tpl.find('</main>')
head, tail = tpl[:i], tpl[j + len('</main>'):]
log = open('/root/px/lt247guides1230.jsonl', 'a') if APPLY else None
made = []
today = datetime.date.today()
datestr = today.strftime('%d %B %Y').lstrip('0')
for slug, a in A.items():
    out = os.path.join(ROOT, 'guides', slug, 'index.html')
    if os.path.exists(out):
        print('exists, skip:', slug)
        continue
    url = f'{BASE}/guides/{slug}/'
    h = head
    h = re.sub(r'<title>.*?</title>', '<title>' + a['title'] + '</title>', h, 1, re.S)
    h = re.sub(r'(<meta name="description" content=")[^"]*(")', r'\g<1>' + a['desc'] + r'\g<2>', h, 1)
    h = re.sub(r'(rel="canonical" href=")[^"]*(")', r'\g<1>' + url + r'\g<2>', h, 1)
    h = re.sub(r'(href=")[^"]*(" rel="canonical")', r'\g<1>' + url + r'\g<2>', h, 1)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*(")', r'\g<1>' + a['title'] + r'\g<2>', h, 1)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*(")', r'\g<1>' + a['desc'] + r'\g<2>', h, 1)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*(")', r'\g<1>' + url + r'\g<2>', h, 1)
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', '', h, flags=re.S)
    main = ('<main id="top"><div class="nb29"><p class="cr"><a href="/">Home</a> / '
            '<a href="/guides/">Guides</a></p><h1>' + a['h1'] + '</h1>'
            '<p class="mt">Published ' + datestr + ' by Luton Taxi 247</p>'
            + a['body'] + CTA + '</div></main>')
    page = h + main + tail
    made.append((slug, out, len(page)))
    if APPLY:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w', encoding='utf-8').write(page)
        log.write(json.dumps({'created': out}) + '\n')

# guides hub + sitemap
hubp = ROOT + '/guides/index.html'
hub = open(hubp, encoding='utf-8').read()
anchor = 'href="/guides/early-flight-luton-hotel-or-taxi/"'
links = ''.join(f'<li><a href="/guides/{s}/">{A[s]["h1"]}</a></li>' for s, _, _ in made if f'/guides/{s}/' not in hub)
k = hub.find(anchor)
if k > 0 and links:
    # insert new <li> entries after the closing </li> of the anchor's list item
    li_end = hub.find('</li>', k)
    if li_end > 0:
        hub2 = hub[:li_end + 5] + links + hub[li_end + 5:]
        print('hub: adding', links.count('<li>'), 'links')
        if APPLY:
            open(hubp, 'w', encoding='utf-8').write(hub2)
else:
    print('hub: no anchor or nothing to add')

smp = ROOT + '/sitemap.xml'
if os.path.isfile(smp):
    sm = open(smp, encoding='utf-8').read()
    add = ''.join(f'<url><loc>{BASE}/guides/{s}/</loc><lastmod>{today.isoformat()}</lastmod></url>'
                  for s, _, _ in made if f'/guides/{s}/' not in sm)
    if add and '</urlset>' in sm:
        print('sitemap: adding entries')
        if APPLY:
            open(smp, 'w', encoding='utf-8').write(sm.replace('</urlset>', add + '</urlset>'))
else:
    print('sitemap: none found')

for s, o, n in made:
    print(('WROTE ' if APPLY else 'DRY ') + o, n, 'bytes')
print(('APPLIED' if APPLY else 'DRY RUN') + f' | new guides: {len(made)}')
