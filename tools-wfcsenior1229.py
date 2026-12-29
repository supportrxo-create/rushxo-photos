#!/usr/bin/env python3
"""WFC: build /senior-assisted-chauffeur-transfers-airport-cruise/ from the
owner-supplied DeepSeek copy, cleaned to match what the site already publishes.

Verified against live WFC content before writing: phone +44 20 3667 8510,
Mercedes V-Class / S-Class fleet, 60 minutes' free arrival waiting, fixed
all-inclusive quotes incl. airport parking/pickup charges, Dock Gate 4 and
Dock Gate 10 at Southampton. Dropped: year tags, third-party fee figures,
unverified gate numbers, Google search links. Family WhatsApp confirmation
worded as on-request. Links the page from the homepage; appends sitemap.
"""
import os, re, sys, json, glob

ROOT = '/var/www/woodfordchauffeurcars.co.uk'
SLUG = 'senior-assisted-chauffeur-transfers-airport-cruise'
LOG = '/root/px/wfcsenior1229.jsonl'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv

if UNDO:
    import shutil
    d = os.path.join(ROOT, SLUG)
    if os.path.isdir(d):
        shutil.rmtree(d); print('removed page dir')
    n = 0
    for line in open(LOG, encoding='utf-8'):
        r = json.loads(line)
        if os.path.exists(r['p']):
            open(r['p'], 'w', encoding='utf-8').write(r['o']); n += 1
    print('reverted %d' % n); sys.exit(0)

# shell donor: a standard route page with visible FAQ (standard nav/foot)
donor = None
for p in sorted(glob.glob(ROOT + '/*/index.html')):
    h = open(p, encoding='utf-8', errors='replace').read()
    if 'wfc-faq-vis' in h and '<main' in h and '<footer' in h:
        donor = (p, h); break
assert donor, 'no donor page found'
dp, dh = donor
mhead = re.search(r'[\s\S]*?<main[^>]*>', dh)
mfoot = re.search(r'<footer[\s\S]*$', dh)
head, foot = mhead.group(0), mfoot.group(0)
cm = re.search(r'rel="canonical" href="(https?://[^/"]+)', dh)
BASE = cm.group(1) if cm else 'https://www.woodfordchauffeurcars.co.uk'
CANON = BASE + '/' + SLUG + '/'

TITLE = 'Senior &amp; Assisted Chauffeur Transfers | Airport, Cruise Port &amp; Medical Car Service | Woodford Chauffeur Cars'
DESC = 'Door-to-door assisted chauffeur service across Kent, Essex and London for older travellers. Patient, uniformed drivers in spacious Mercedes V-Class and S-Class cars for cruises, airports and appointments.'

head = re.sub(r'<title>[\s\S]*?</title>', '<title>%s</title>' % TITLE, head)
head = re.sub(r'(name="description" content=")[^"]*', r'\g<1>' + DESC, head)
head = re.sub(r'(rel="canonical" href=")[^"]*', r'\g<1>' + CANON, head)
head = re.sub(r'(property="og:title" content=")[^"]*', r'\g<1>' + TITLE, head)
head = re.sub(r'(property="og:description" content=")[^"]*', r'\g<1>' + DESC, head)
head = re.sub(r'(property="og:url" content=")[^"]*', r'\g<1>' + CANON, head)
head = re.sub(r'<script type="application/ld\+json">[\s\S]*?</script>', '', head)

faq = [
 ("Can the Mercedes V-Class take a folding wheelchair or walking frame alongside cruise luggage?",
  "Yes. The V-Class has wide sliding doors and a low step in, and its luggage bay takes a folded wheelchair or wheeled walker alongside full-size cruise cases."),
 ("Can I book a transfer on behalf of my elderly parents and get confirmation they have arrived?",
  "Yes. Many bookings are made by sons and daughters on their parents' behalf. Ask when you book and we will confirm the pickup and safe arrival to you by WhatsApp or text."),
 ("How long will the driver wait at the airport?",
  "Waiting time is free for the first 60 minutes after landing, which covers immigration and baggage reclaim. The driver meets your arrival in the hall with a name board."),
]

schema = json.dumps({"@context": "https://schema.org", "@graph": [
 {"@type": "LimousineBusService", "@id": BASE + "/#senior",
  "name": "Woodford Chauffeur Cars \u2014 Senior & Assisted Chauffeur Service",
  "url": CANON, "telephone": "+44 20 3667 8510", "priceRange": "\u00a3\u00a3\u00a3",
  "areaServed": [{"@type": "City", "name": "London"}, {"@type": "City", "name": "Dartford"},
                 {"@type": "AdministrativeArea", "name": "Kent"},
                 {"@type": "AdministrativeArea", "name": "Essex"},
                 {"@type": "AdministrativeArea", "name": "Surrey"}]},
 {"@type": "BreadcrumbList", "itemListElement": [
   {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
   {"@type": "ListItem", "position": 2, "name": "Senior & Assisted Transfers", "item": CANON}]},
 {"@type": "FAQPage", "mainEntity": [
   {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
   for q, a in faq]}
], ensure_ascii=False)
head = head.replace('</head>', '<script type="application/ld+json">%s</script></head>' % schema, 1)

faq_html = ''.join('<details class="wfc-q"><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in faq)

body = """
<div class="wrap">
<h1>Senior &amp; Assisted Door-to-Door Chauffeur Transfers Across Kent, Essex &amp; London</h1>
<p>Travelling to Southampton Cruise Port, Heathrow Airport, or a central London hospital or theatre matinee shouldn't mean navigating fast motorways, multi-storey car park shuttle buses or heavy luggage on your own. Our uniformed, patient chauffeurs provide thoughtful door-to-door assisted travel across Dartford, Woodford, Kent, Essex, Surrey and Greater London.</p>
<p><a class="btn" href="/booking/">Get a fixed quote</a> &nbsp; <a class="btn" href="https://wa.me/442036678510">WhatsApp us</a></p>

<h2>How our assisted service supports older travellers and their families</h2>
<ul>
<li><strong>Arm-to-door and check-in assistance.</strong> We don't simply stop at the kerb: your chauffeur collects the suitcases from your hallway, helps you settle into the car, and walks with you to the cruise terminal luggage drop, the airport check-in desk or the hospital reception.</li>
<li><strong>Easy step-in Mercedes fleet.</strong> The Mercedes V-Class has wide sliding doors, supportive seating and a luggage bay with room for a folding wheelchair or wheeled walker alongside full-size cruise cases, while the Mercedes S-Class suits couples who want quiet, unhurried comfort.</li>
<li><strong>Updates for family, on request.</strong> If a son or daughter is booking on their parents' behalf, ask us to confirm the pickup and the safe arrival at the ship, terminal or front door by WhatsApp or text.</li>
<li><strong>One all-inclusive fixed fare.</strong> The price is agreed when you book and covers the whole journey &mdash; crossings and road charges on the route, ULEZ and the Congestion Charge where they apply, and airport parking and pickup charges &mdash; so there is nothing to sort out on the day.</li>
</ul>

<h2>Assisted journeys we cover</h2>
<ul>
<li><strong>Southampton, Dover &amp; Tilbury cruise terminals.</strong> Direct drop-offs at the terminal &mdash; at Southampton that means Dock Gate 4 or Dock Gate 10, depending on your ship &mdash; for Cunard, P&amp;O Cruises, Fred. Olsen, Saga and Princess sailings, with no long motorway drive or port parking to arrange.</li>
<li><strong>Heathrow, Gatwick, Stansted &amp; London City.</strong> Meet and greet in the arrivals hall with a printed name board, help with the trolley, and the first 60 minutes of arrival waiting free.</li>
<li><strong>Harley Street and private hospital appointments.</strong> Discreet, unhurried return transfers with flexible waiting while you attend outpatient procedures, eye clinics or specialist consultations.</li>
<li><strong>West End matinees and family lunches.</strong> Door-to-door afternoon and evening hire, so older guests step from the lobby straight into a warm, waiting car.</li>
</ul>

<h2>Questions families ask</h2>
<div class="wfc-faq-vis">%s</div>

<p><a href="/">Woodford Chauffeur Cars home</a> &middot; <a href="/booking/">Book an assisted transfer</a></p>
</div>
""" % faq_html

page = head + body + '</main>' + foot
# ensure wfc-q style exists
if 'wfc-q' not in head:
    page = page.replace('</head>', '<style>.wfc-q{border:1px solid rgba(125,125,125,.3);border-radius:8px;margin:.5rem 0;padding:.2rem .8rem}.wfc-q summary{cursor:pointer;font-weight:600;padding:.5rem 0}</style></head>', 1)

print('donor shell:', dp)
print('canonical:', CANON)
print('page length:', len(page))

if APPLY:
    logfh = open(LOG, 'w', encoding='utf-8')
    d = os.path.join(ROOT, SLUG)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page)
    # homepage link
    hp = os.path.join(ROOT, 'index.html')
    hh = open(hp, encoding='utf-8', errors='replace').read()
    if SLUG not in hh and '<footer' in hh:
        box = ('<div class="wrap" style="margin:1.2rem auto;max-width:900px"><p><strong>Travelling with older parents?</strong> '
               '<a href="/%s/">Senior &amp; assisted door-to-door transfers</a> &mdash; arm-to-door help, easy step-in V-Class, and the fare fixed when you book.</p></div>' % SLUG)
        logfh.write(json.dumps({'p': hp, 'o': hh}) + '\n'); logfh.flush()
        open(hp, 'w', encoding='utf-8').write(hh.replace('<footer', box + '<footer', 1))
        print('homepage linked')
    sm = os.path.join(ROOT, 'sitemap.xml')
    if os.path.exists(sm):
        s = open(sm, encoding='utf-8').read()
        if SLUG not in s:
            logfh.write(json.dumps({'p': sm, 'o': s}) + '\n'); logfh.flush()
            open(sm, 'w', encoding='utf-8').write(s.replace('</urlset>', '<url><loc>%s</loc></url></urlset>' % CANON))
            print('sitemap appended')
    logfh.close()
    print('APPLIED')
