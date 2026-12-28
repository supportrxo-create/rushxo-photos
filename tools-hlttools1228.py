#!/usr/bin/env python3
"""hlttools1228: Heathrow tools on heathrowlicensedtaxis.co.uk
  /tools/                                   hub
  /tools/heathrow-taxi-cost-calculator.html fare calculator (rewritten: prices taken from HLT's own route pages, so they match)
  /tools/when-to-leave-for-heathrow/        leave-time planner
  /tools/heathrow-vehicle-size-checker/     passengers + luggage -> vehicle (capacities from HLT's own fare tables)
  /tools/heathrow-departure-checklist/      printable tick sheet
  /tools/heathrow-arrivals-checklist/       printable tick sheet
Copy: /root/px/hlttools1228.json (DeepSeek, checked). Links to the tools are added to a few related HLT pages.
Usage: python3 hlttools1228.py [--apply]
"""
import os, re, sys, json, shutil, html as H, collections
from urllib.parse import urlparse
APPLY = '--apply' in sys.argv
ROOT, DOM = '/docker/heathrowlicensedtaxis/html', 'https://heathrowlicensedtaxis.co.uk'
MARK = '<!--hlttools1228-->'; BAK = '/root/px/hlttools1228'; os.makedirs(BAK, exist_ok=True)
C = json.load(open('/root/px/hlttools1228.json', encoding='utf-8'))
PL = {}; exec(open('/root/px/places1227.py', encoding='utf-8').read(), PL); info = PL['info']
IDX = json.load(open('/root/px/routeindex.json'))['hlt']
e = H.escape
# ---------------- data from HLT's own route pages ----------------
def vkey(lab):
    l = lab.lower()
    if 'exec' in l: return 'exec'
    if 'v-class' in l or 'v class' in l: return 'vclass'
    if 'minibus' in l or '9 seater' in l or '8' in l and 'seater' in l: return 'mini'
    if 'mpv' in l or 'people' in l or 'estate' in l: return 'mpv'
    if 'saloon' in l: return 'saloon'
    return None
CAP = {}; LABEL = {}
dest = {}
for r in IDX:
    a, b = info(r['os']), info(r['ds'])
    ha = a['type'] == 'airport' and a.get('sub') == 'Heathrow'; hb = b['type'] == 'airport' and b.get('sub') == 'Heathrow'
    if ha == hb: continue
    other = b if ha else a
    if other['type'] in ('junk', 'foreign') or other['county'] in (None, 'Other'): continue
    p = os.path.join(ROOT, r['rel'])
    try: t = open(p, encoding='utf-8', errors='replace').read()
    except OSError: continue
    if re.search(r'<meta[^>]+noindex', t, re.I): continue
    prices = {}
    for row in re.findall(r'<tr[^>]*>(.*?)</tr>', t, re.S):
        txt = re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', row))).strip()
        m = re.search(r'from £\s?(\d{2,4})', txt)
        if not m: continue
        lab = txt[:m.start()].strip(); k = vkey(lab)
        if not k or k in prices: continue
        prices[k] = int(m.group(1))
        mc = re.match(r'(.*?)\s+(\d{1,2})\s+(\d{1,2})\s*$', lab)
        if mc and k not in CAP: CAP[k] = (int(mc.group(2)), int(mc.group(3))); LABEL[k] = mc.group(1).strip()
    mm = re.search(r'about (\d{1,3}(?:\.\d)?) miles', t)
    if len(prices) < 3 or not mm or 'saloon' not in prices: continue
    key = other['name']
    url = '/' + (r['rel'][:-10] if r['rel'].endswith('index.html') else r['rel'])
    cand = {'n': key, 'c': 'London' if other['county'] == 'London' else other['county'], 'mi': float(mm.group(1)), 'u': url, 'p': prices, 'o': 1 if ha else 0}
    if key not in dest or (cand['o'] and not dest[key]['o']): dest[key] = cand
DEST = sorted(dest.values(), key=lambda d: d['n'])
ORDER = ['saloon', 'mpv', 'exec', 'mini', 'vclass']
for k, (lab, cap) in {'saloon': ('Standard Saloon', (4, 2)), 'exec': ('Executive Saloon', (3, 2)), 'mpv': ('MPV People Carrier', (6, 4)), 'vclass': ('Mercedes V-Class', (7, 6)), 'mini': ('8-9 Seater Minibus', (8, 8))}.items():
    LABEL.setdefault(k, lab); CAP.setdefault(k, cap)   # fallback only; the HLT tables were parsed first
print('destinations with prices', len(DEST), 'vehicles', {k: (LABEL[k], CAP[k]) for k in ORDER})
# ---------------- shell ----------------
SHELL = open(os.path.join(ROOT, 'taxis-from-fulham/index.html'), encoding='utf-8', errors='replace').read()
bk = collections.Counter(h for h in re.findall(r'href="([^"#?]*book[^"]*)"', SHELL, re.I) if not h.startswith('http'))
BOOK = bk.most_common(1)[0][0] if bk else '/booking/'
CSS = ('<style id="ht1228">.ht1228{max-width:1060px;margin:0 auto;padding:120px 20px 40px;line-height:1.6}.ht1228 .crumb{font-size:.9rem;opacity:.8}.ht1228 .crumb a{text-decoration:none}'
       '.ht1228 h1{margin:8px 0 10px}.ht1228 .lead{font-size:1.07rem;max-width:860px}.ht1228 h2{margin:30px 0 10px}.ht1228 h3{margin:16px 0 6px;font-size:1.04rem}'
       '.ht1228 .box{border:1px solid rgba(127,127,127,.3);border-radius:14px;padding:18px;margin:16px 0;background:rgba(127,127,127,.04)}'
       '.ht1228 label{display:block;font-weight:600;margin:10px 0 4px}.ht1228 input,.ht1228 select{width:100%;max-width:420px;padding:10px 12px;border:1px solid rgba(127,127,127,.45);border-radius:8px;font-size:1rem}'
       '.ht1228 .row{display:flex;flex-wrap:wrap;gap:14px}.ht1228 .row>div{flex:1 1 200px}'
       '.ht1228 .cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:12px;margin:14px 0}.ht1228 .card{border:1px solid rgba(127,127,127,.3);border-radius:12px;padding:14px}'
       '.ht1228 .card b{display:block;font-size:1.35rem;margin:4px 0}.ht1228 .card.best{outline:2px solid #1a73e8}.ht1228 .card.no{opacity:.45}.ht1228 .small{font-size:.9rem;opacity:.8}'
       '.ht1228 .btn{display:inline-block;margin:8px 8px 0 0;padding:11px 18px;border-radius:8px;background:#0b1b33;color:#fff;text-decoration:none;font-weight:700;border:0;cursor:pointer;font-size:1rem}'
       '.ht1228 .btn.alt{background:transparent;color:inherit;border:1px solid rgba(127,127,127,.5)}.ht1228 .out{font-size:1.1rem;margin-top:12px}.ht1228 .out strong{font-size:1.3rem}'
       '.ht1228 table{border-collapse:collapse;width:100%}.ht1228 th,.ht1228 td{padding:7px 8px;border-bottom:1px solid rgba(127,127,127,.25);text-align:left}.ht1228 td.r{text-align:right}'
       '.ht1228 ul.tick{list-style:none;padding:0}.ht1228 ul.tick li{padding:6px 0;border-bottom:1px dashed rgba(127,127,127,.3)}.ht1228 ul.tick input{width:auto;margin-right:10px;transform:scale(1.2)}'
       '.ht1228 ul.grid{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}.ht1228 ul.grid li{border:1px solid rgba(127,127,127,.3);border-radius:12px;padding:14px}'
       '.ht1228 .share{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:12px 0 6px}.ht1228 .share .btn{margin:0;padding:8px 12px;font-size:.92rem}.ht1228 .share .lab{font-weight:600;margin-right:4px}'
       '.ht1228 .share .dl{background:#1a73e8}'
       '.ht1228 h1{font-size:clamp(1.55rem,4.6vw,2.4rem);line-height:1.2}.ht1228 .lead{font-size:clamp(1rem,2.6vw,1.12rem)}'
       '.ht1228 .box{background:#fff;color:#14213d;border:1px solid rgba(11,27,51,.12);border-top:4px solid #ecc94b;border-radius:16px;box-shadow:0 10px 30px rgba(11,27,51,.08);padding:20px}'
       '.ht1228 .box input,.ht1228 .box select{background:#fff;color:#14213d;min-height:46px;font-size:16px}.ht1228 .box a{color:#0b5bd3}'
       '.ht1228 .card{background:#fff;color:#14213d;box-shadow:0 4px 14px rgba(11,27,51,.06)}.ht1228 ul.grid li{background:#fff;color:#14213d;transition:transform .15s,box-shadow .15s}'
       '.ht1228 ul.grid li:hover{transform:translateY(-2px);box-shadow:0 10px 24px rgba(11,27,51,.12)}.ht1228 .btn{min-height:46px}'
       '@media (max-width:640px){.ht1228{padding:92px 14px 32px}.ht1228 .row>div{flex:1 1 100%%}.ht1228 ul.tl li{flex-direction:column;gap:2px}.ht1228 ul.tl b{min-width:0}'
       '.ht1228 table{display:block;overflow-x:auto;-webkit-overflow-scrolling:touch;white-space:nowrap}.ht1228 .cards,.ht1228 ul.grid{grid-template-columns:1fr}'
       '.ht1228 .box{padding:16px}.ht1228 .out .btn,.ht1228 p.noprint .btn{display:block;width:100%%;text-align:center;margin:10px 0 0}.ht1228 .share{gap:8px}.ht1228 .share .lab{width:100%%}}'
       '@media print{header,footer,nav,.noprint,.ht1228 .btn{display:none!important}.ht1228{padding-top:0}}</style>').replace('%%', '%')
PAGES = []
PDF, CSVD = '/tools/pdf/', '/tools/data/'
DLS = {'tools/heathrow-taxi-cost-calculator.html': [('Price list PDF', PDF + 'heathrow-taxi-fares-price-list.pdf'), ('Fares CSV', CSVD + 'heathrow-taxi-fares.csv')],
       'tools/when-to-leave-for-heathrow/index.html': [('Worksheet PDF', PDF + 'heathrow-pickup-and-drop-off-worksheet.pdf'), ('Departure tick sheet PDF', PDF + 'heathrow-departure-checklist.pdf')],
       'tools/heathrow-departure-checklist/index.html': [('Tick sheet PDF', PDF + 'heathrow-departure-checklist.pdf'), ('Packing list PDF', PDF + 'heathrow-hand-luggage-rules-and-packing-list.pdf')],
       'tools/heathrow-arrivals-checklist/index.html': [('Tick sheet PDF', PDF + 'heathrow-arrivals-checklist.pdf')],
       'tools/heathrow-pickup-time-calculator/index.html': [('Worksheet PDF', PDF + 'heathrow-pickup-and-drop-off-worksheet.pdf'), ('Arrivals tick sheet PDF', PDF + 'heathrow-arrivals-checklist.pdf')],
       'tools/how-far-in-advance-to-book-heathrow-taxi/index.html': [('Departure tick sheet PDF', PDF + 'heathrow-departure-checklist.pdf')],
       'tools/heathrow-terminal-tick-sheets/index.html': [('T%d PDF' % n, PDF + 'heathrow-terminal-%d-tick-sheet.pdf' % n) for n in (2, 3, 4, 5)],
       'tools/heathrow-hand-luggage-rules/index.html': [('Rules and packing list PDF', PDF + 'heathrow-hand-luggage-rules-and-packing-list.pdf')],
       'tools/nearest-airport-to-london-attractions/index.html': [('Table PDF', PDF + 'closest-airport-to-london-venues.pdf'), ('Data CSV', CSVD + 'nearest-airport-to-london-venues.csv')]}
ALLDL = [('Heathrow taxi fares: price list (PDF)', PDF + 'heathrow-taxi-fares-price-list.pdf'), ('Heathrow taxi fares (CSV spreadsheet)', CSVD + 'heathrow-taxi-fares.csv'),
         ('Heathrow departure tick sheet (PDF)', PDF + 'heathrow-departure-checklist.pdf'), ('Heathrow arrivals tick sheet (PDF)', PDF + 'heathrow-arrivals-checklist.pdf')] + [
         ('Terminal %d tick sheet (PDF)' % n, PDF + 'heathrow-terminal-%d-tick-sheet.pdf' % n) for n in (2, 3, 4, 5)] + [
         ('Pickup and drop-off time worksheet (PDF)', PDF + 'heathrow-pickup-and-drop-off-worksheet.pdf'),
         ('Hand luggage rules and packing list (PDF)', PDF + 'heathrow-hand-luggage-rules-and-packing-list.pdf'),
         ('Closest airport to London venues (PDF)', PDF + 'closest-airport-to-london-venues.pdf'), ('Closest airport to London venues (CSV)', CSVD + 'nearest-airport-to-london-venues.csv')]
def HAS(u): return os.path.exists(os.path.join(ROOT, u.lstrip('/')))
SHAREJS = r'''<script>(function(){var b=document.querySelector('.ht1228 .share');if(!b)return;var T=b.getAttribute('data-t');
var wa=b.querySelector('[data-sh=wa]'),em=b.querySelector('[data-sh=em]');
function upd(){var u=location.href;if(wa)wa.href='https://wa.me/?text='+encodeURIComponent(T+' '+u);if(em)em.href='mailto:?subject='+encodeURIComponent(T)+'&body='+encodeURIComponent(T+'\n'+u)}
b.addEventListener('mousedown',upd);b.addEventListener('touchstart',upd,{passive:true});b.addEventListener('focusin',upd);upd();
var n=b.querySelector('[data-sh=native]');if(n){if(navigator.share){n.addEventListener('click',function(){navigator.share({title:T,url:location.href}).catch(function(){})})}else{n.style.display='none'}}
var c=b.querySelector('[data-sh=copy]');if(c)c.addEventListener('click',function(){var u=location.href;function ok(){c.textContent='Link copied'}
function old(){var t=document.createElement('textarea');t.value=u;t.style.position='fixed';t.style.opacity='0';document.body.appendChild(t);t.select();try{document.execCommand('copy');ok()}catch(x){}t.remove()}
if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(u).then(ok,old)}else{old()}});
var p=b.querySelector('[data-sh=print]');if(p)p.addEventListener('click',function(){window.print()});
var F=[].slice.call(document.querySelectorAll('.ht1228 .box input[id],.ht1228 .box select[id]')).filter(function(x){return !x.closest('ul.tick')});if(!F.length)return;
var h=location.hash.slice(1);if(h.indexOf('=')>0){try{var q=new URLSearchParams(h);F.forEach(function(x){if(!q.has(x.id))return;var v=q.get(x.id);if(x.type==='checkbox'){x.checked=v==='1'}else{x.value=v}
x.dispatchEvent(new Event('input',{bubbles:true}));x.dispatchEvent(new Event('change',{bubbles:true}))})}catch(x){}}
function save(){var q=new URLSearchParams();F.forEach(function(x){var v=x.type==='checkbox'?(x.checked?'1':'0'):x.value;if(v!=='')q.set(x.id,v)});try{history.replaceState(null,'','#'+q.toString())}catch(x){}upd()}
F.forEach(function(x){x.addEventListener('change',save);x.addEventListener('input',save)})})();</script>'''
def sharebar(rel, title, body):
    m = re.search(r'<h1>(.*?)</h1>', body, re.S); t = re.sub(r'<[^>]+>', '', m.group(1)) if m else title
    dl = ''.join('<a class="btn dl" href="%s" download>%s</a>' % (u, e(l)) for l, u in DLS.get(rel, []) if HAS(u))
    pr = '' if 'window.print()' in body else '<button class="btn alt" type="button" data-sh="print">Print</button>'
    return ('<div class="share noprint" data-t="%s"><span class="lab">Share or save:</span><button class="btn alt" type="button" data-sh="native">Share</button>'
            '<a class="btn alt" data-sh="wa" href="https://wa.me/" rel="noopener" target="_blank">WhatsApp</a><a class="btn alt" data-sh="em" href="mailto:">Email</a>'
            '<button class="btn alt" type="button" data-sh="copy">Copy link</button>%s%s</div>') % (t.replace('"', '&quot;'), pr, dl)
def page(rel, title, desc, crumbs, body, faqs=None, extra_ld=None):
    bar = sharebar(rel, title, body)
    body = re.sub(r'(<p class="lead">.*?</p>)', lambda m: m.group(1) + bar, body, count=1, flags=re.S) if '<p class="lead">' in body else bar + body
    body += SHAREJS
    t = SHELL; url = DOM + '/' + (rel[:-10] if rel.endswith('index.html') else rel)
    t = re.sub(r'<title>.*?</title>', '<title>%s</title>' % e(title), t, count=1, flags=re.S)
    for rx in (r'<meta[^>]+name="description"[^>]*>', r'<link[^>]+rel="canonical"[^>]*>', r'<link[^>]+hreflang=[^>]*>', r'<meta[^>]+name="robots"[^>]*>',
               r'<meta[^>]+property="og:(?:title|description|url)"[^>]*>', r'<meta[^>]+name="twitter:(?:title|description)"[^>]*>'):
        t = re.sub(rx, '', t, flags=re.I)
    t = re.sub(r'<script[^>]*application/ld\+json[^>]*>.*?</script>', '', t, flags=re.S | re.I)
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": DOM + u} for i, (n, u) in enumerate(crumbs)]}]
    if faqs: ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]})
    if extra_ld: ld.append(extra_ld)
    head = ('<meta name="description" content="%s"><link rel="canonical" href="%s"><meta name="robots" content="index,follow"><meta property="og:title" content="%s">'
            '<meta property="og:description" content="%s"><meta property="og:url" content="%s">%s%s') % (e(desc), url, e(title), e(desc), url,
            ''.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld), CSS)
    t = t.replace('</head>', head + '</head>', 1)
    cr = ' &rsaquo; '.join('<a href="%s">%s</a>' % (u, e(n)) for n, u in crumbs[:-1]) + ' &rsaquo; ' + e(crumbs[-1][0])
    inner = MARK + '<div class="ht1228"><nav class="crumb noprint" aria-label="Breadcrumb">%s</nav>%s</div>' % (cr, body)
    m = re.search(r'<main[^>]*>', t); end = t.find('</main>', m.end())
    t = t[:m.end()] + inner + t[end:]
    if re.search(r'(?:\+44|\b0\d{3,4})[\s\d]{6,}', re.sub(r'<script.*?</script>', '', inner, flags=re.S)): raise SystemExit('phone-like text in ' + rel)
    PAGES.append((rel, url, t))
def faq_html(faqs): return '<h2>Questions</h2>' + ''.join('<h3>%s</h3><p>%s</p>' % (e(q), e(a)) for q, a in faqs)
def ul(xs): return '<ul>%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in xs)
def ol(xs): return '<ol>%s</ol>' % ''.join('<li>%s</li>' % e(x) for x in xs)
TOOLS = [('heathrow-taxi-cost-calculator.html', 'Heathrow taxi fare calculator', 'Fixed fares from our route pages for every place we cover, by vehicle.'),
         ('when-to-leave-for-heathrow/', 'When to leave for Heathrow', 'Work back from your flight time to a pickup time.'),
         ('heathrow-vehicle-size-checker/', 'Vehicle size checker', 'Passengers and luggage in, the right car out.'),
         ('heathrow-departure-checklist/', 'Heathrow departure tick sheet', 'Printable checklist from two weeks out to the terminal.'),
         ('heathrow-arrivals-checklist/', 'Heathrow arrivals tick sheet', 'Printable checklist for landing and meeting your driver.'),
         ('heathrow-pickup-time-calculator/', 'Arrivals pickup time calculator', 'Landing time plus your own allowances gives the pickup time to book.'),
         ('how-far-in-advance-to-book-heathrow-taxi/', 'How far ahead to book', 'Travel date and vehicle in, a suggested booking date out.'),
         ('heathrow-terminal-tick-sheets/', 'Terminal 2, 3, 4 and 5 tick sheets', 'Printable pickup and drop-off checks for your terminal.'),
         ('nearest-airport-to-london-attractions/', 'Nearest airport to London attractions', 'Road distance and drive time from all six London airports to venues and attractions.'),
         ('heathrow-hand-luggage-rules/', 'Hand luggage rules and banned items', 'Search any item: hand luggage, hold luggage or banned. Printable packing tick sheet.'),
         ('heathrow-check-in-times/', 'Check-in times by airline and flight type', 'When check-in opens and closes for UK, European, transatlantic and long-haul flights.'),
         ('/blog/which-heathrow-terminal/', 'Which terminal? Airline terminal finder', 'Type your airline or destination to find your Heathrow terminal.'),
         ('heathrow-connection-planner/', 'Connection planner', 'Connecting at Heathrow, or onwards from Gatwick, Stansted, Luton or City: is there time?'),
         ('heathrow-airline-baggage-allowance/', 'Airline baggage allowance checker', 'Will your cabin bag fit? BA, Virgin, Emirates, Qatar and more.'),
         ('heathrow-taxi-fare-splitter/', 'Fare splitter: share the taxi', 'Cost per person in a saloon, MPV, V-Class or minibus.'),
         ('day-trips-from-heathrow/', 'Day trips from Heathrow', 'Windsor, Oxford, Bath, Stonehenge and more, with fares and miles.'),
         ('heathrow-step-free-access/', 'Step-free access planner', 'Each terminal by taxi, Elizabeth line, Heathrow Express, Tube and coach.'),
         ('flying-with-pets-heathrow/', 'Flying with pets', 'Pet entry checklist, Animal Reception Centre and taxi pickup time.'),
         ('pre-book-heathrow-taxi-from-abroad/', 'Why pre-book from abroad', 'Risk checker: touts, metered fares, no data, late landings.'),
         ('flights-to-heathrow-from/', 'Flying in from abroad', 'Type your departure airport: airlines, your Heathrow terminal and your transfer fare.')]
def others(cur):
    return '<h2 class="noprint">More Heathrow tools</h2><ul class="grid noprint">%s</ul>' % ''.join(
        '<li><a href="%s"><strong>%s</strong></a><br><span class="small">%s</span></li>' % (HREF(u), e(n), e(d)) for u, n, d in TOOLS if u != cur and LIVE(u))
def HREF(u): return u if u.startswith('/') else '/tools/' + u
CATS = [('plan', 'Plan your trip'), ('fares', 'Fares and groups'), ('pack', 'Packing'), ('airport', 'At the airport'), ('explore', 'Explore'), ('print', 'Printables')]
META = {'heathrow-taxi-cost-calculator.html': ('💷', 'fares', 'price cost fare quote'), 'heathrow-taxi-fare-splitter/': ('👥', 'fares', 'share group mpv minibus per person rideshare'),
        'heathrow-vehicle-size-checker/': ('🚐', 'fares', 'suitcases luggage mpv v-class minibus'), '/blog/heathrow-to-london-taxi-or-train/': ('🚆', 'fares', 'train heathrow express elizabeth line tube compare'),
        'when-to-leave-for-heathrow/': ('⏰', 'plan', 'how early leave departure'), 'heathrow-check-in-times/': ('🛂', 'plan', 'check in bag drop close european transatlantic long haul'),
        'how-far-in-advance-to-book-heathrow-taxi/': ('📅', 'plan', 'book ahead advance'), 'heathrow-connection-planner/': ('🔀', 'airport', 'connection transfer self connect gatwick stansted luton city'),
        'heathrow-pickup-time-calculator/': ('🛬', 'airport', 'arrivals landing pickup'), '/blog/which-heathrow-terminal/': ('🏢', 'airport', 'terminal airline t2 t3 t4 t5'),
        'heathrow-hand-luggage-rules/': ('🧳', 'pack', 'liquids banned items security power bank lighter'), 'heathrow-airline-baggage-allowance/': ('🎒', 'pack', 'cabin bag size weight ba virgin emirates'),
        'heathrow-departure-checklist/': ('✅', 'print', 'departure checklist tick sheet pdf'), 'heathrow-arrivals-checklist/': ('📝', 'print', 'arrivals checklist tick sheet pdf'),
        'heathrow-terminal-tick-sheets/': ('🖨️', 'print', 'terminal tick sheet pdf'), 'nearest-airport-to-london-attractions/': ('📍', 'explore', 'nearest airport venue attraction stadium'),
        'day-trips-from-heathrow/': ('🏰', 'explore', 'day trip tour sightseeing windsor oxford bath stonehenge layover'),
        'heathrow-step-free-access/': ('♿', 'airport', 'step free wheelchair accessible assistance mobility lift'), 'flying-with-pets-heathrow/': ('🐾', 'plan', 'pet dog cat animal reception centre assistance dog'),
        'pre-book-heathrow-taxi-from-abroad/': ('🛡️', 'plan', 'pre-book abroad touts safety minicab black cab risk'),
        'flights-to-heathrow-from/': ('🌍', 'plan', 'flying from abroad departure airport airline direct flights country')}
TKCSS = ('<style id="tk1228">.tk{--n:#0b1d3b;--g:#ecc94b}.tk .tkbar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 14px}'
         '.tk .tkq{flex:1 1 260px;min-height:48px;padding:10px 14px;border-radius:999px;border:1px solid rgba(11,29,59,.25);font-size:16px;background:#fff;color:#14213d}'
         '.tk .tkc{border:1px solid rgba(11,29,59,.25);background:#fff;color:#0b1d3b;border-radius:999px;padding:9px 14px;font-weight:600;cursor:pointer;min-height:42px;font-size:.95rem}'
         '.tk .tkc.on{background:var(--n);color:#fff;border-color:var(--n)}.tk .tkg{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px}'
         '.tk .tkg li{margin:0}.tk .tkg a{display:flex;gap:12px;height:100%;box-sizing:border-box;padding:16px;border-radius:16px;background:#fff;color:#14213d;text-decoration:none;border:1px solid rgba(11,29,59,.1);box-shadow:0 6px 18px rgba(11,29,59,.07);transition:transform .15s,box-shadow .15s}'
         '.tk .tkg a:hover,.tk .tkg a:focus{transform:translateY(-3px);box-shadow:0 14px 30px rgba(11,29,59,.16)}.tk .tki{flex:0 0 48px;height:48px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:1.5rem;background:linear-gradient(135deg,#fff6d6,#ffe9a3)}'
         '.tk .tkt{font-weight:700;display:block;margin-bottom:2px}.tk .tkd{font-size:.9rem;opacity:.8;display:block}.tk .tkk{font-size:.72rem;text-transform:uppercase;letter-spacing:.05em;color:#8a6d00;font-weight:700}'
         '.tk .tkh{display:none}.tk .tkmore{margin-top:14px}.tk .tkpdf{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}.tk .tkpdf a{padding:10px 14px;border-radius:10px;background:#0b1d3b;color:#fff;text-decoration:none;font-weight:600;font-size:.92rem}'
         '.tkhook{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:0 0 18px;padding:0;list-style:none}.tkhook li{background:rgba(255,255,255,.08);border:1px solid rgba(236,201,75,.45);border-radius:14px;padding:12px 14px;font-size:.95rem}'
         '.tkhook b{display:block;color:#ecc94b}@media (max-width:640px){.tkhook{grid-template-columns:1fr 1fr;gap:8px}.tkhook li{padding:9px 10px;font-size:.84rem}.tk .tkg{grid-template-columns:1fr}.tk .tkc{flex:1 1 auto}.tk .tkg a{padding:14px}}</style>')
HOOK = [('🚪', 'Door to door', 'No changes with suitcases.'), ('💷', 'Fixed fare', 'Agreed when you book, per vehicle not per person.'), ('✈️', 'Flight tracking', 'Your driver follows your landing time.'),
        ('🤝', 'Meet and greet', 'In arrivals, with your name.'), ('👨‍👩‍👧', 'Room for everyone', 'Cars for groups and luggage.')]
def hookstrip(): return '<ul class="tkhook">' + ''.join('<li><b>%s %s</b>%s</li>' % (i, e(t), e(d)) for i, t, d in HOOK) + '</ul>'
def TOOLKIT(rid, featured=None, pdfs=True):
    items = [(u, n, d) for u, n, d in TOOLS if LIVE(u)]
    if '/blog/heathrow-to-london-taxi-or-train/' in META and os.path.exists(os.path.join(ROOT, 'blog/heathrow-to-london-taxi-or-train/index.html')):
        items.insert(1, ('/blog/heathrow-to-london-taxi-or-train/#taxi-vs-train', 'Taxi vs train calculator', 'Heathrow Express, Elizabeth line or Tube against a fixed-fare taxi for your group.'))
    def mk(u, n, d):
        ic, cat, kw = META.get(u.split('#')[0], ('🧭', 'plan', ''))
        return ic, cat, ('<li data-c="%s" data-k="%s"%s><a href="%s"><span class="tki" aria-hidden="true">%s</span><span><span class="tkk">%s</span><span class="tkt">%s</span><span class="tkd">%s</span></span></a></li>' % (
            cat, e((n + ' ' + d + ' ' + kw).lower()), '%s', HREF(u), ic, e(dict(CATS)[cat]), e(n), e(d)))
    lis = []
    for i, (u, n, d) in enumerate(items):
        ic, cat, h = mk(u, n, d); lis.append(h % (' class="tkh"' if featured and i >= featured else ''))
    chips = '<button type="button" class="tkc on" data-c="">All</button>' + ''.join('<button type="button" class="tkc" data-c="%s">%s</button>' % (k, e(v)) for k, v in CATS)
    pdf = ('<div class="tkpdf">' + ''.join('<a href="%s" download>⬇ %s</a>' % (u, e(l.replace(' (PDF)', '').replace(' (CSV)', ' CSV'))) for l, u in ALLDL if HAS(u) and u.endswith('.pdf')) + '</div>') if pdfs else ''
    more = ('<p class="tkmore"><button type="button" class="tkc" data-more="1">Show all %d tools</button></p>' % len(items)) if featured and len(items) > featured else ''
    js = ('<script>(function(){var r=document.getElementById("%s");if(!r)return;var q=r.querySelector(".tkq"),cs=[].slice.call(r.querySelectorAll(".tkc[data-c]")),li=[].slice.call(r.querySelectorAll(".tkg li")),c="",all=%s;'
          'function run(){var v=(q.value||"").trim().toLowerCase(),f=v||c||all;li.forEach(function(x){var ok=(!c||x.getAttribute("data-c")===c)&&(!v||x.getAttribute("data-k").indexOf(v)>-1);x.style.display=ok&&(f||!x.classList.contains("tkh"))?"":"none"})}'
          'cs.forEach(function(b){b.addEventListener("click",function(){c=b.getAttribute("data-c");cs.forEach(function(x){x.classList.toggle("on",x===b)});run()})});q.addEventListener("input",run);'
          'var m=r.querySelector("[data-more]");if(m)m.addEventListener("click",function(){all=true;m.parentNode.style.display="none";run()});run()})();</script>') % (rid, 'false' if featured else 'true')
    return (TKCSS + '<div class="tk" id="%s"><div class="tkbar"><input class="tkq" type="search" placeholder="What do you need? e.g. liquids, terminal, check-in, MPV" aria-label="Search the tools">%s</div>'
            '<ul class="tkg">%s</ul>%s%s</div>' % (rid, chips, ''.join(lis), more, pdf) + js)
def LIVE(u):
    if u.startswith('/'): return os.path.exists(os.path.join(ROOT, u.strip('/'), 'index.html'))
    return os.path.exists(os.path.join(ROOT, 'tools', u, 'index.html') if u.endswith('/') else os.path.join(ROOT, 'tools', u)) or u in NEWTOOLS
NEWTOOLS = set()
CR = [('Home', '/'), ('Tools', '/tools/')]
SAFE = lambda s: s.replace('</', '<\\/')
if globals().get('LIBONLY'): raise SystemExit
# ---------------- 1. fare calculator ----------------
fc = C['fare_calculator']
data = [{'n': d['n'], 'c': d['c'], 'mi': d['mi'], 'u': d['u'], 'p': [d['p'].get(k) for k in ORDER]} for d in DEST]
VEH = [{'k': k, 'l': LABEL[k], 'pax': CAP[k][0], 'bags': CAP[k][1]} for k in ORDER]
calc = ('<div class="box"><label for="fdest">Where are you travelling between Heathrow and?</label><input id="fdest" list="fdl" placeholder="Start typing a town or London area" autocomplete="off">'
        '<datalist id="fdl">%s</datalist><div id="fout" class="out" aria-live="polite"></div></div>') % ''.join('<option value="%s">' % e(d['n']) for d in DEST)
js = '''<script>(function(){var D=%s,V=%s,i=document.getElementById('fdest'),o=document.getElementById('fout');
function f(n){n=n.trim().toLowerCase();for(var j=0;j<D.length;j++)if(D[j].n.toLowerCase()===n)return D[j];return null}
function show(){var d=f(i.value);if(!d){o.innerHTML=i.value.length>2?'<p class="small">Pick a place from the list. Not listed? <a href="%s">Get a fixed fare in the booking form</a>.</p>':'';return}
var h='<p>Heathrow and <strong>'+d.n+'</strong> ('+d.c+'), about '+d.mi+' miles by road. One-way fixed fares from:</p><div class="cards">';
for(var k=0;k<V.length;k++){if(d.p[k]==null)continue;h+='<div class="card"><span>'+V[k].l+'</span><b>from &pound;'+d.p[k]+'</b><span class="small">up to '+V[k].pax+' passengers, '+V[k].bags+' large cases</span></div>'}
h+='</div><a class="btn" href="%s">Book this journey</a><a class="btn alt" href="'+d.u+'">See the '+d.n+' route page</a>';o.innerHTML=h}
i.addEventListener('input',show);i.addEventListener('change',show)})();</script>''' % (SAFE(json.dumps(data, ensure_ascii=False)), SAFE(json.dumps(VEH)), e(BOOK), e(BOOK))
groups = collections.defaultdict(list)
for d in DEST: groups[d['c']].append(d)
order = (['London'] if 'London' in groups else []) + sorted(g for g in groups if g != 'London')
table = ''.join('<details%s><summary><strong>%s</strong> <span class="small">(%d)</span></summary><table><thead><tr><th>Place</th><th>Miles</th><th class="r">Saloon</th><th class="r">MPV</th><th class="r">Executive</th></tr></thead><tbody>%s</tbody></table></details>' % (
    ' open' if g == 'London' else '', e(g), len(groups[g]), ''.join('<tr><td><a href="%s">%s</a></td><td>%s</td><td class="r">%s</td><td class="r">%s</td><td class="r">%s</td></tr>' % (
        e(d['u']), e(d['n']), d['mi'], ('£%d' % d['p']['saloon']) if d['p'].get('saloon') else '-', ('£%d' % d['p']['mpv']) if d['p'].get('mpv') else '-', ('£%d' % d['p']['exec']) if d['p'].get('exec') else '-') for d in groups[g])) for g in order)
byname = {d['n'].lower(): d for d in DEST}
POP = ['Central London', 'Westminster', 'Mayfair', 'Kensington', 'Paddington', "King's Cross", 'St Pancras International', 'Euston', 'Victoria', 'Waterloo', 'London Bridge',
       'Canary Wharf', 'Greenwich', 'Wembley', 'Wimbledon', 'Richmond', 'Hammersmith', 'Ealing', 'Croydon', 'Watford', 'Windsor', 'Slough', 'Reading', 'Oxford', 'Cambridge',
       'Brighton', 'Guildford', 'Woking', 'Basingstoke', 'Milton Keynes', 'Bath', 'Bristol', 'Southampton', 'Portsmouth', 'Birmingham', 'Leicester', 'Nottingham', 'Northampton',
       'Gatwick Airport', 'Stansted Airport', 'Luton Airport', 'London City Airport']
pop = [byname[x.lower()] for x in POP if x.lower() in byname][:32]
def fr(d, k): return ('£%d' % d['p'][k]) if d['p'].get(k) else '-'
poptab = ('<h2>Heathrow taxi fares to popular destinations</h2><p>Taxi fare from Heathrow to the places people search for most, one way, from:</p><table><thead><tr><th>Heathrow to</th><th>Miles</th><th class="r">Saloon</th><th class="r">MPV</th><th class="r">Executive</th></tr></thead><tbody>%s</tbody></table>' % ''.join(
    '<tr><td><a href="%s">%s</a></td><td>%s</td><td class="r">%s</td><td class="r">%s</td><td class="r">%s</td></tr>' % (e(d['u']), e(d['n']), d['mi'], fr(d, 'saloon'), fr(d, 'mpv'), fr(d, 'exec')) for d in pop)) if pop else ''
cen = byname.get('central london') or byname.get('westminster') or byname.get('mayfair')
kwfaq = []
if cen: kwfaq.append(['What is the taxi fare from Heathrow to central London?', 'Our fixed fare from Heathrow to %s starts from £%d in a saloon and £%s in an MPV, one way, about %s miles by road. Your exact fixed fare is confirmed in the booking form.' % (cen['n'], cen['p']['saloon'], cen['p'].get('mpv', '-'), cen['mi'])])
kwfaq += [['How much is a taxi to Heathrow?', 'It depends on where you start and the vehicle you need. Type your town or London area into the calculator above to see the fixed fare for every vehicle, or browse the fares by area below.'],
          ['Is a Heathrow taxi a fixed price?', 'With us, yes. Every journey is pre-booked private hire and the fare is fixed when you book, so it does not change with traffic or the route.'],
          ['How do I get a Heathrow taxi quote?', 'Use the calculator for the fixed fare by vehicle, then enter your exact pickup address, terminal and time in the booking form to confirm your quote before you pay.'],
          ['What is the taxi fare to Heathrow Terminal 2, 3, 4 or 5?', 'The fares shown are for Heathrow. Choose Terminal 2, 3, 4 or 5 in the booking form and your exact fixed fare is confirmed there before you pay.'],
          ['Can you get a taxi from Heathrow Airport?', 'Yes. Heathrow has taxi ranks at its terminals, and you can pre-book private hire like ours: your driver meets you in arrivals and the fare is fixed in advance.']]
fc['faqs'] = kwfaq + [q for q in fc['faqs'] if not q[0].startswith('How accurate')][:5]
body = ('<h1>%s</h1><p class="lead">%s</p>%s%s<h2>How it works</h2>%s<h2>What your fixed fare includes</h2>%s'
        '<p class="small">Prices are the same &ldquo;from&rdquo; fares shown on each route page, one way at standard times. Your exact fixed fare is confirmed in the booking form before you pay.</p>'
        '%s<h2>Taxi fare to Heathrow Terminal 2, 3, 4 and 5</h2><p>The fares above are for Heathrow Airport. Choose Terminal 2, 3, 4 or 5 in the booking form; your exact fixed fare is confirmed there before you pay. Terminal guides: <a href="/heathrow-terminal-2-taxi/">Terminal 2</a> &middot; <a href="/heathrow-terminal-3-taxi/">Terminal 3</a> &middot; <a href="/heathrow-terminal-4-taxi/">Terminal 4</a> &middot; <a href="/heathrow-terminal-5-taxi/">Terminal 5</a>.</p>'
        '<h2>All Heathrow taxi fares by area</h2><p>Every place we cover, grouped by county. Open a place for its full route page.</p>%s%s%s') % (
    e(fc['h1']), e(fc['intro']), calc, js, ol(fc['how_it_works']), ul(fc['whats_included']), poptab, table, faq_html(fc['faqs']), others('heathrow-taxi-cost-calculator.html'))
page('tools/heathrow-taxi-cost-calculator.html', 'Heathrow Taxi Fare Calculator | Taxi Prices to & from Heathrow',
     'Heathrow taxi fare calculator: fixed taxi prices to and from Heathrow for %d places, incl. central London, by car size. See your fare, then book.' % len(DEST),
     CR + [('Fare calculator', '/tools/heathrow-taxi-cost-calculator.html')], body, fc['faqs'],
     {"@context": "https://schema.org", "@type": "WebApplication", "name": "Heathrow taxi fare calculator", "applicationCategory": "TravelApplication", "operatingSystem": "Any", "url": DOM + '/tools/heathrow-taxi-cost-calculator.html'})
# ---------------- 2. leave-time planner ----------------
lt = C['leave_time_calculator']
calc = '''<div class="box"><div class="row"><div><label for="lft">Flight departure time</label><input id="lft" type="time" value="10:00"></div>
<div><label for="lty">Flight type</label><select id="lty"><option value="120">UK domestic</option><option value="120" selected>Europe (short-haul)</option><option value="180">International long-haul (USA, Asia, Middle East)</option></select></div>
<div><label for="lat">Be at the terminal this long before take-off</label><select id="lat"><option>90</option><option selected>120</option><option>150</option><option>180</option><option>210</option></select></div></div>
<div class="row"><div><label for="ljt">Journey time to Heathrow (minutes)</label><input id="ljt" type="number" min="5" max="400" value="45"></div>
<div><label for="lbu">Traffic buffer</label><select id="lbu"><option value="15">15 minutes</option><option value="30" selected>30 minutes</option><option value="45">45 minutes</option><option value="60">60 minutes</option></select></div></div>
<div id="lout" class="out" aria-live="polite"></div><p class="small">The terminal time starts from common airline advice; your airline's own advice always comes first.</p></div>
<script>(function(){function g(x){return document.getElementById(x)}function hm(m){m=((m%%1440)+1440)%%1440;var h=Math.floor(m/60),n=m%%60;return (h<10?'0':'')+h+':'+(n<10?'0':'')+n}
function run(){var t=g('lft').value.split(':');if(t.length<2)return;var dep=(+t[0])*60+(+t[1]),at=+g('lat').value,j=Math.max(0,+g('ljt').value||0),b=+g('lbu').value;
var arr=dep-at,leave=arr-j-b;g('lout').innerHTML='<p>Be at the terminal by <strong>'+hm(arr)+'</strong>.</p><p>Book your pickup for <strong>'+hm(leave)+'</strong>'+(leave<0?' the day before':'')+'.</p><p class="small">'+at+' minutes before take-off + '+j+' minutes on the road + '+b+' minutes for traffic.</p><a class="btn" href="%s">Book a pickup for this time</a><a class="btn alt" href="/tools/heathrow-taxi-cost-calculator.html">Check the fare</a>'}
g('lty').addEventListener('change',function(){g('lat').value=g('lty').value;run()});['lft','lat','ljt','lbu'].forEach(function(x){g(x).addEventListener('input',run);g(x).addEventListener('change',run)});run()})();</script>''' % e(BOOK)
lt['h1'] = 'How Early to Get to Heathrow: Departure Time Calculator'
lt['faqs'] = [['How early should I get to Heathrow for an international flight?', 'Airlines commonly suggest arriving around three hours before a long-haul international flight, but your airline sets its own check-in and bag drop deadlines, so check them first. Set the long-haul option above and the calculator works back to your pickup time.'],
              ['How early should I get to Heathrow for a European flight?', 'Many airlines suggest around two hours before a European short-haul flight. Check your airline, then choose Europe above to see when to be picked up.'],
              ['How early should I get to Heathrow for a domestic flight?', 'Check your airline: domestic flights often have shorter check-in deadlines, but allow time for bag drop and security. Choose UK domestic and adjust the minutes to your airline advice.'],
              ['How early should I get to Heathrow Terminal 5, 2, 3 or 4?', 'The time you need depends on your airline more than the terminal. Confirm your terminal with your airline or the official Heathrow site, then use the calculator; terminal guides: Terminal 2, 3, 4 and 5 are linked below.'],
              ['How do I get to Heathrow early in the morning?', 'A pre-booked private hire car collects you at the time you book, however early, with the fare fixed in advance. Work out the pickup time here, then book it.']] + lt['faqs'][:5]
body = '<h1>%s</h1><p class="lead">%s</p>%s<h2>How it works</h2>%s<h2>Tips for a calm departure</h2>%s%s<p><a href="/blog/how-early-to-leave-for-heathrow/">Read our full guide: how early to leave for Heathrow</a></p>%s' % (
    e(lt['h1']), e(lt['intro']), calc, ol(lt['how_it_works']), ul(lt['tips']), faq_html(lt['faqs']), others('when-to-leave-for-heathrow/'))
page('tools/when-to-leave-for-heathrow/index.html', 'How Early to Get to Heathrow? Departure Time Calculator',
     'How early to get to Heathrow for international, European or domestic flights: enter your flight time and journey to get your terminal time and taxi pickup time.',
     CR + [('When to leave for Heathrow', '/tools/when-to-leave-for-heathrow/')], body, lt['faqs'])
# ---------------- 3. vehicle size checker ----------------
vs = C['vehicle_selector']
calc = '''<div class="box"><div class="row"><div><label for="vp">Passengers</label><input id="vp" type="number" min="1" max="16" value="2"></div>
<div><label for="vl">Large suitcases</label><input id="vl" type="number" min="0" max="20" value="2"></div>
<div><label for="vc">Carry-on bags</label><input id="vc" type="number" min="0" max="20" value="2"></div></div>
<div id="vout" aria-live="polite"></div><p class="small">Two carry-on bags count as one large case. Capacities are the typical figures from our fare tables; tell us about prams, golf bags or skis when you book.</p></div>
<script>(function(){var V=%s;function g(x){return document.getElementById(x)}
function run(){var p=Math.max(1,+g('vp').value||1),l=Math.max(0,+g('vl').value||0),c=Math.max(0,+g('vc').value||0),need=l+Math.ceil(c/2),best=null,h='';
for(var k=0;k<V.length;k++){var ok=V[k].pax>=p&&V[k].bags>=need;if(ok&&!best&&V[k].k!=='exec')best=V[k].k}
h+='<div class="cards">';for(var k=0;k<V.length;k++){var ok=V[k].pax>=p&&V[k].bags>=need;h+='<div class="card'+(V[k].k===best?' best':'')+(ok?'':' no')+'"><span>'+V[k].l+'</span><b>'+(V[k].k===best?'Best fit':(ok?'Fits':'Too small'))+'</b><span class="small">up to '+V[k].pax+' passengers, '+V[k].bags+' large cases</span></div>'}
h+='</div>';if(!best)h+='<p><strong>Your group needs two vehicles</strong>, or a larger coach. Tell us the numbers in the booking form and we will split the group.</p>';
h+='<a class="btn" href="%s">Book this vehicle</a><a class="btn alt" href="/tools/heathrow-taxi-cost-calculator.html">Compare fares by vehicle</a>';g('vout').innerHTML=h}
['vp','vl','vc'].forEach(function(x){g(x).addEventListener('input',run)});run()})();</script>''' % (SAFE(json.dumps(VEH)), e(BOOK))
vs['h1'] = 'Heathrow Taxi Size Checker: How Many Suitcases Fit?'
vs['faqs'] = [['How many suitcases fit in a taxi to Heathrow?', 'Our standard saloon takes up to %d passengers and %d large cases, an MPV up to %d passengers and %d cases, and the 8 to 9 seater minibus up to %d passengers and %d cases, as typical guidance. Enter your numbers above for the best fit.' % (CAP['saloon'] + CAP['mpv'] + CAP['mini'])],
              ['What taxi do I need for 6, 7 or 8 passengers to Heathrow?', 'Six passengers usually fit an MPV, seven a Mercedes V-Class and eight the 8 to 9 seater minibus, depending on luggage. The checker shows which vehicles fit your group and bags.']] + vs['faqs'][:5]
body = '<h1>%s</h1><p class="lead">%s</p>%s<h2>Tips</h2>%s%s%s' % (e(vs['h1']), e(vs['intro']), calc, ul(vs['tips']), faq_html(vs['faqs']), others('heathrow-vehicle-size-checker/'))
page('tools/heathrow-vehicle-size-checker/index.html', 'Heathrow Taxi Size Checker: Suitcases & Passengers',
     'Which Heathrow taxi fits your group? Enter passengers, suitcases and cabin bags to compare saloon, MPV, V-Class and minibus for your Heathrow transfer.',
     CR + [('Vehicle size checker', '/tools/heathrow-vehicle-size-checker/')], body, vs['faqs'])
# ---------------- 4/5. printable tick sheets ----------------
def tick(key, d, rel, title, desc, crumb):
    secs = ''
    for si, s in enumerate(d['sections']):
        secs += '<h2>%s</h2><ul class="tick">%s</ul>' % (e(s['title']), ''.join('<li><label><input type="checkbox" data-k="%s-%d-%d">%s</label></li>' % (key, si, ii, e(it)) for ii, it in enumerate(s['items'])))
    ctl = ('<p class="noprint"><button class="btn" type="button" onclick="window.print()">Print this tick sheet</button><button class="btn alt" type="button" id="treset">Clear ticks</button></p>'
           '<script>(function(){var b=document.querySelectorAll(".ht1228 input[data-k]");function S(){try{return window.localStorage}catch(x){return null}}var s=S();'
           'b.forEach(function(c){try{if(s&&s.getItem(c.dataset.k)==="1")c.checked=true}catch(x){}c.addEventListener("change",function(){try{if(s)s.setItem(c.dataset.k,c.checked?"1":"0")}catch(x){}})});'
           'document.getElementById("treset").addEventListener("click",function(){b.forEach(function(c){c.checked=false;try{if(s)s.removeItem(c.dataset.k)}catch(x){}})})})();</script>')
    body = '<h1>%s</h1><p class="lead">%s</p>%s%s<p class="noprint"><a class="btn" href="%s">Book your Heathrow transfer</a></p>%s%s' % (
        e(d['h1']), e(d['intro']), ctl, secs, e(BOOK), faq_html(d['faqs']), others(rel.replace('index.html', '')))
    page('tools/' + rel, title, desc, CR + [(crumb, '/tools/' + rel.replace('index.html', ''))], body, d['faqs'])
tick('dep', C['departure_checklist'], 'heathrow-departure-checklist/index.html', 'Heathrow Departure Checklist: printable tick sheet | Heathrow Licensed Taxis',
     'Printable Heathrow departure checklist: what to do two weeks before, the night before, on the morning, in the car and at the terminal. Tick items off on screen or on paper.', 'Departure tick sheet')
tick('arr', C['arrivals_checklist'], 'heathrow-arrivals-checklist/index.html', 'Heathrow Arrivals Checklist: meet and greet tick sheet | Heathrow Licensed Taxis',
     'Printable Heathrow arrivals checklist: before you fly, on landing, baggage reclaim and meeting your driver with meet and greet.', 'Arrivals tick sheet')
# ---------------- hub ----------------
th = C['tools_hub']
body = ('<h1>Heathrow Travel Toolkit: Free Planners, Checkers and Printable Tick Sheets</h1>'
        '<p class="lead">Everything for a calm Heathrow journey in one place: fares, timings, terminals, luggage rules and printable checklists. Search or pick a category.</p>'
        '<div class="noprint" style="background:linear-gradient(135deg,#0b1d3b,#16305e);color:#fff;border-radius:18px;padding:18px 18px 6px;margin:16px 0 22px">'
        '<p style="margin:0 0 12px;font-weight:700;font-size:1.05rem">Why travellers pre-book a Heathrow taxi instead of the train</p>' + hookstrip() + '</div>'
        + TOOLKIT('tkhub') +
        ('<h2 id="downloads">Printable PDFs and downloads</h2><p>Free to print, save or send. The fare list shows our fixed fares from, as on our route pages; your exact fare is confirmed when you book.</p><ul class="grid">%s</ul>' % ''.join(
            '<li><a href="%s" download><strong>%s</strong></a></li>' % (u, e(l)) for l, u in ALLDL if HAS(u)) if any(HAS(u) for l, u in ALLDL) else '') +
        '<p><a href="/heathrow-taxi-prices/">Heathrow taxi prices</a> &middot; <a href="/heathrow-terminals/">Heathrow terminals</a> &middot; <a href="/heathrow-meet-and-greet/">Meet and greet</a> &middot; <a href="/hubs/">All routes</a></p>')
page('tools/index.html', 'Heathrow Travel Toolkit: Taxi Fare Calculator, Check-in Times, Luggage Rules',
     'Free Heathrow transfer tools: fare calculator, pickup and when-to-leave planners, vehicle size checker, printable PDF tick sheets and a downloadable fare list.', CR, body)
# ---------------- write ----------------
for rel, url, html in PAGES:
    p = os.path.join(ROOT, rel)
    if os.path.exists(p) and MARK not in open(p, encoding='utf-8', errors='replace').read():
        b = os.path.join(BAK, rel.replace('/', '__'))
        if APPLY and not os.path.exists(b): shutil.copy2(p, b)
        print('replacing (backed up)', rel)
    print(('WRITE ' if APPLY else 'DRY   ') + url, len(html))
    if APPLY: os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(html)
# links from related pages (one small block, own site only)
LINKBOX = MARK + '<section class="ht1228" style="padding-top:10px"><div class="box"><strong>Heathrow tools:</strong> <a href="/tools/heathrow-taxi-cost-calculator.html">fare calculator</a> &middot; <a href="/tools/when-to-leave-for-heathrow/">when to leave</a> &middot; <a href="/tools/heathrow-pickup-time-calculator/">arrivals pickup time</a> &middot; <a href="/tools/heathrow-hand-luggage-rules/">hand luggage rules and banned items</a> &middot; <a href="/tools/heathrow-check-in-times/">check-in times</a> &middot; <a href="/blog/which-heathrow-terminal/">terminal finder</a> &middot; <a href="/tools/heathrow-connection-planner/">connection planner</a> &middot; <a href="/tools/heathrow-airline-baggage-allowance/">airline baggage allowance</a> &middot; <a href="/tools/heathrow-taxi-fare-splitter/">fare splitter</a> &middot; <a href="/tools/day-trips-from-heathrow/">day trips</a> &middot; <a href="/tools/heathrow-step-free-access/">step-free access</a> &middot; <a href="/tools/flying-with-pets-heathrow/">pets</a> &middot; <a href="/tools/heathrow-vehicle-size-checker/">vehicle size checker</a> &middot; <a href="/tools/heathrow-departure-checklist/">departure tick sheet</a> &middot; <a href="/tools/heathrow-arrivals-checklist/">arrivals tick sheet</a> &middot; <a href="/tools/heathrow-terminal-tick-sheets/">terminal tick sheets</a> &middot; <a href="/tools/">all tools</a></div></section>'
for rel in ('heathrow-taxi-prices/index.html', 'heathrow-meet-and-greet/index.html', 'heathrow-terminals/index.html', 'blog/how-early-to-leave-for-heathrow/index.html', 'faqs/index.html') + tuple('heathrow-terminal-%d-taxi/index.html' % n for n in (2, 3, 4, 5)):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p): continue
    s = open(p, encoding='utf-8', errors='replace').read()
    if '</main>' not in s: continue
    rx = re.escape(MARK) + r'<section class="ht1228" style="padding-top:10px">.*?</section>'
    s2 = re.sub(rx, lambda m: LINKBOX, s, count=1, flags=re.S) if re.search(rx, s, re.S) else (s if MARK in s else s.replace('</main>', LINKBOX + '</main>', 1))
    if s2 == s: continue
    print('link box ->', rel)
    if APPLY:
        b = os.path.join(BAK, rel.replace('/', '__'))
        if not os.path.exists(b): shutil.copy2(p, b)
        open(p, 'w', encoding='utf-8').write(s2)
if APPLY:
    smi = os.path.join(ROOT, 'sitemap.xml'); urls = [u for r, u, h in PAGES]
    s = open(smi, encoding='utf-8').read()
    if not os.path.exists(os.path.join(BAK, 'sitemap.xml.bak')): shutil.copy2(smi, os.path.join(BAK, 'sitemap.xml.bak'))
    if '<sitemapindex' in s:
        open(os.path.join(ROOT, 'sitemap-tools1228.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % '\n'.join('<url><loc>%s</loc></url>' % u for u in urls))
        if 'sitemap-tools1228.xml' not in s: s = s.replace('</sitemapindex>', '<sitemap><loc>%s/sitemap-tools1228.xml</loc></sitemap>\n</sitemapindex>' % DOM)
    else:
        have = set(re.findall(r'<loc>([^<]+)</loc>', s)); s = s.replace('</urlset>', ''.join('<url><loc>%s</loc></url>\n' % u for u in urls if u not in have) + '</urlset>')
    open(smi, 'w', encoding='utf-8').write(s)
print('hlttools1228', 'APPLIED' if APPLY else 'DRY', 'pages', len(PAGES))
