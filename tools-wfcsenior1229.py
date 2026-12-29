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
    f = os.path.join(ROOT, SLUG + '.html')
    if os.path.isfile(f):
        os.remove(f); print('removed page file')
    n = 0
    for line in open(LOG, encoding='utf-8'):
        r = json.loads(line)
        if os.path.exists(r['p']):
            open(r['p'], 'w', encoding='utf-8').write(r['o']); n += 1
    print('reverted %d' % n); sys.exit(0)

# shell donor: a standard route page with visible FAQ (standard nav/foot)
donor = None
for pp in sorted(glob.glob(ROOT + '/*-to-*.html')):
    h = open(pp, encoding='utf-8', errors='replace').read()
    if '<footer' in h and ('<main' in h or '<h1' in h) and 'rel="canonical"' in h:
        donor = (pp, h); break
assert donor, 'no donor page found'
dp, dh = donor
mhead = re.search(r'[\s\S]*?<main[^>]*>', dh)
HAS_MAIN = bool(mhead)
if not HAS_MAIN:
    mhead = re.search(r'[\s\S]*?(?=<h1)', dh)
mfoot = re.search(r'<footer[\s\S]*$', dh)
head, foot = mhead.group(0), mfoot.group(0)
cfull = re.search(r'rel="canonical" href="([^"]+)"', dh)
cm = re.search(r'rel="canonical" href="(https?://[^/"]+)', dh)
BASE = cm.group(1) if cm else 'https://www.woodfordchauffeurcars.co.uk'
EXT = '.html' if (cfull and cfull.group(1).endswith('.html')) else ''
CANON = BASE + '/' + SLUG + EXT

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

faq_ents = []
for q, a in faq:
    faq_ents.append({"@type": "Question", "name": q,
                     "acceptedAnswer": {"@type": "Answer", "text": a}})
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
 {"@type": "FAQPage", "mainEntity": faq_ents}
]}, ensure_ascii=False)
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

<h2>Plan the journey: two quick tools</h2>
<div class="sx-tool"><h3>Which car suits the trip?</h3>
<p class="sx-muted">Answer three questions and we'll suggest the right Mercedes.</p>
<label>Passengers <select id="sxp"><option>1</option><option>2</option><option selected>3</option><option>4</option><option>5</option><option>6</option></select></label>
<label>Large cases <select id="sxc"><option>0</option><option>1</option><option selected>2</option><option>3</option><option>4</option><option>5</option><option>6</option><option>7</option><option>8</option></select></label>
<label class="sx-chk"><input type="checkbox" id="sxw"> Folding wheelchair or walker coming along</label>
<p id="sxout" class="sx-out" role="status">Suggested car: <strong>Mercedes S-Class</strong> &mdash; quiet comfort for a couple with light luggage.</p>
</div>
<div class="sx-tool"><h3>Assisted travel day checklist</h3>
<p class="sx-muted">Tick items off as you prepare &mdash; then print it for the hallway table.</p>
<div id="sxlist">
<label class="sx-chk"><input type="checkbox"> Passports, tickets or boarding passes in the day bag</label>
<label class="sx-chk"><input type="checkbox"> Medication and glasses in hand luggage, not the big case</label>
<label class="sx-chk"><input type="checkbox"> Wheelchair or walker mentioned on the booking</label>
<label class="sx-chk"><input type="checkbox"> Phone charged, with our number saved</label>
<label class="sx-chk"><input type="checkbox"> A family member set up for the arrival confirmation</label>
<label class="sx-chk"><input type="checkbox"> Cases closed and by the front door for the chauffeur</label>
<label class="sx-chk"><input type="checkbox"> Keys, coat and comfortable shoes for the terminal</label>
</div>
<div class="sx-bar"><div id="sxfill"></div></div>
<p><span id="sxpct">0 of 7 done</span> &nbsp; <button type="button" class="btn" onclick="window.print()">Print checklist</button></p>
</div>
<script>
(function(){
var p=document.getElementById('sxp'),c=document.getElementById('sxc'),w=document.getElementById('sxw'),o=document.getElementById('sxout');
function pick(){var np=+p.value,nc=+c.value,wh=w.checked;
var v=wh||np>3||nc>3;
o.innerHTML='Suggested car: <strong>'+(v?'Mercedes V-Class':'Mercedes S-Class')+'</strong> &mdash; '+(v?'wide sliding doors, a low step in, and boot room for '+(wh?'the wheelchair or walker plus ':'')+'full-size cases.':'quiet comfort for a couple with light luggage.');}
[p,c,w].forEach(function(e){e.addEventListener('change',pick)});
var boxes=document.querySelectorAll('#sxlist input'),fill=document.getElementById('sxfill'),pct=document.getElementById('sxpct');
boxes.forEach(function(b){b.addEventListener('change',function(){var n=0;boxes.forEach(function(x){if(x.checked)n++});
fill.style.width=(n/boxes.length*100)+'%';pct.textContent=n+' of '+boxes.length+' done';})});
})();
</script>

<h2>Questions families ask</h2>
<div class="wfc-faq-vis">__FAQ__</div>

<p><a href="/">Woodford Chauffeur Cars home</a> &middot; <a href="/booking/">Book an assisted transfer</a></p>
</div>
""".replace("__FAQ__", faq_html)

page = head + body + ('</main>' if HAS_MAIN else '') + foot
# ensure wfc-q style exists
if 'wfc-q' not in head:
    pass
page = page.replace('</head>', '<style>.wfc-q{border:1px solid rgba(125,125,125,.3);border-radius:8px;margin:.5rem 0;padding:.2rem .8rem}.wfc-q summary{cursor:pointer;font-weight:600;padding:.5rem 0}'
    '.sx-tool{border:1px solid rgba(125,125,125,.3);border-radius:14px;padding:1rem 1.1rem;margin:1rem 0}'
    '.sx-tool label{display:inline-block;margin:.3rem 1rem .3rem 0}'
    '.sx-tool select{padding:.35rem .5rem;border-radius:8px}'
    '.sx-chk{display:block!important;padding:.3rem 0;cursor:pointer}'
    '.sx-muted{opacity:.75;font-size:.95rem}'
    '.sx-out{border-left:4px solid #16a34a;padding:.5rem .8rem;background:rgba(22,163,74,.07);border-radius:6px}'
    '.sx-bar{height:10px;border-radius:999px;background:rgba(125,125,125,.25);overflow:hidden;margin:.5rem 0}'
    '#sxfill{height:100%;width:0;background:#16a34a;transition:width .25s}'
    '@media print{header,footer,nav,.btn{display:none!important}}'
    '</style></head>', 1)

print('donor shell:', dp)
print('canonical:', CANON)
print('page length:', len(page))

if APPLY:
    logfh = open(LOG, 'w', encoding='utf-8')
    open(os.path.join(ROOT, SLUG + '.html'), 'w', encoding='utf-8').write(page)
    # homepage link
    hp = os.path.join(ROOT, 'index.html')
    hh = open(hp, encoding='utf-8', errors='replace').read()
    if SLUG not in hh and '<footer' in hh:
        box = ('<div class="wrap" style="margin:1.2rem auto;max-width:900px"><p><strong>Travelling with older parents?</strong> '
               '<a href="/%s.html">Senior &amp; assisted door-to-door transfers</a> &mdash; arm-to-door help, easy step-in V-Class, and the fare fixed when you book.</p></div>' % SLUG)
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
