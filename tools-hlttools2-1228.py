#!/usr/bin/env python3
"""hlttools2-1228: more Heathrow tools on HLT (shares shell/helpers with hlttools1228.py)
  /tools/heathrow-pickup-time-calculator/           arrivals: landing time + your own allowances -> pickup time to book
  /tools/how-far-in-advance-to-book-heathrow-taxi/  travel date + vehicle -> suggested booking date
  /tools/heathrow-terminal-tick-sheets/             one printable tick sheet with a Terminal 2/3/4/5 switch (one URL, no duplicate pages)
  /tools/nearest-airport-to-london-attractions/     road distance + drive time (OpenStreetMap) from the 6 London airports to venues
Copy: /root/px/hlttools2.json (DeepSeek, checked). Data: /root/px/attr1228.json. Usage: python3 hlttools2-1228.py [--apply]
"""
import os, re, sys, json, collections
G = {'LIBONLY': True, '__name__': 'lib'}
src = open('/root/px/hlttools1228.py', encoding='utf-8').read()
try: exec(compile(src, 'hlttools1228', 'exec'), G)
except SystemExit: pass
APPLY = '--apply' in sys.argv
e, page, PAGES, ul, ol, faq_html, others, CR, BOOK, SAFE, ROOT, DOM, MARK, BAK, LABEL, CAP, IDX, info = (G[k] for k in
    ('e', 'page', 'PAGES', 'ul', 'ol', 'faq_html', 'others', 'CR', 'BOOK', 'SAFE', 'ROOT', 'DOM', 'MARK', 'BAK', 'LABEL', 'CAP', 'IDX', 'info'))
G['NEWTOOLS'].update({'heathrow-pickup-time-calculator/', 'how-far-in-advance-to-book-heathrow-taxi/', 'heathrow-terminal-tick-sheets/', 'nearest-airport-to-london-attractions/'})
del PAGES[:]
C = json.load(open('/root/px/hlttools2.json', encoding='utf-8'))
ORDER = ['saloon', 'mpv', 'exec', 'mini', 'vclass']
VEH = [{'k': k, 'l': LABEL[k], 'pax': CAP[k][0], 'bags': CAP[k][1]} for k in ORDER]
def sel(id_, opts, default):
    return '<select id="%s">%s</select>' % (id_, ''.join('<option value="%s"%s>%s</option>' % (v, ' selected' if v == default else '', e(t)) for v, t in opts))
MINS = lambda xs: [(str(x), '%d minutes' % x if x else 'None') for x in xs]
# ---------------- 1. arrivals pickup time ----------------
c = C['pickup']
c['h1'] = 'Heathrow Arrivals Pick Up Time Calculator'
c['title'] = 'Heathrow Pick Up Time Calculator | Arrivals T2-T5'
c['meta'] = 'Heathrow arrivals pick up: what time to book your pickup after landing at Terminal 2, 3, 4 or 5. Add your own passport and baggage allowances, then book.'
c['faqs'] = [['How long after landing should I book my Heathrow pickup?', 'Add your own allowances for leaving the aircraft, passport control, baggage reclaim and the walk to the meeting point to your landing time; the calculator above does the sum. With flight tracking, the driver also follows your actual landing time.'],
             ['Where is the pick up point at Heathrow Terminal 2, 3, 4 or 5?', 'With meet and greet your driver meets you in the arrivals hall, and the meeting point for your terminal is in your booking confirmation. Layouts can change, so check the official Heathrow site too.'],
             ['Is there a charge for picking up at Heathrow?', 'Charges for picking up by car are set by Heathrow and can change, so check the official Heathrow site. With a pre-booked pickup you meet your driver in arrivals instead of finding a car park pickup point yourself.'],
             ['What if my flight to Heathrow is delayed?', 'We track your flight, so give us your flight number when you book and the pickup follows your actual landing time.']] + [f for f in c['faqs'] if 'delayed' not in f[0] and 'early or late' not in f[0]][:4]
calc = ('<div class="box"><div class="row"><div><label for="pl">Scheduled landing time</label><input id="pl" type="time" value="07:30"></div>'
        '<div><label for="pt">Terminal</label>' + sel('pt', [('2', 'Terminal 2'), ('3', 'Terminal 3'), ('4', 'Terminal 4'), ('5', 'Terminal 5')], '5') + '</div>'
        '<div><label for="ph">Luggage</label>' + sel('ph', [('1', 'Hold luggage to collect'), ('0', 'Cabin bags only')], '1') + '</div></div>'
        '<p class="small">Planning allowances: your own estimates. Change any of them.</p><div class="row">'
        '<div><label for="pa">Landing to leaving the aircraft</label>' + sel('pa', MINS([10, 15, 20, 30]), '15') + '</div>'
        '<div><label for="pp">Passport control</label>' + sel('pp', MINS([15, 30, 45, 60, 90]), '30') + '</div>'
        '<div><label for="pb">Baggage reclaim</label>' + sel('pb', MINS([0, 15, 30, 45, 60]), '30') + '</div>'
        '<div><label for="pw">Walk to the meeting point</label>' + sel('pw', MINS([5, 10, 15, 20]), '10') + '</div>'
        '<div><label for="px">Extra buffer</label>' + sel('px', MINS([0, 15, 30]), '0') + '</div></div>'
        '<div id="pout" class="out" aria-live="polite"></div></div>')
js = '''<script>(function(){function g(x){return document.getElementById(x)}function hm(m){m=((m%%1440)+1440)%%1440;var h=Math.floor(m/60),n=m%%60;return (h<10?'0':'')+h+':'+(n<10?'0':'')+n}
function run(){var t=g('pl').value.split(':');if(t.length<2)return;var land=(+t[0])*60+(+t[1]),a=+g('pa').value,p=+g('pp').value,b=+g('pb').value,w=+g('pw').value,x=+g('px').value,tot=a+p+b+w+x,T=g('pt').value;
g('pout').innerHTML='<p>Book your pickup for <strong>'+hm(land+tot)+'</strong>'+(land+tot>=1440?' (next day)':'')+' at Terminal '+T+'.</p><p class="small">Landing '+hm(land)+' + '+a+' + '+p+' + '+b+' + '+w+(x?' + '+x:'')+' = '+tot+' minutes of your own allowances. With flight tracking the driver follows your actual landing time, so give us your flight number when you book.</p>'+
'<a class="btn" href="%s">Book this pickup</a><a class="btn alt" href="/heathrow-terminal-'+T+'-taxi/">Terminal '+T+' taxi guide</a>'}
g('ph').addEventListener('change',function(){g('pb').value=g('ph').value==='1'?'30':'0';run()});['pl','pt','pa','pp','pb','pw','px'].forEach(function(x){g(x).addEventListener('input',run);g(x).addEventListener('change',run)});run()})();</script>''' % e(BOOK)
body = '<h1>%s</h1><p class="lead">%s</p>%s%s<h2>How it works</h2>%s<h2>Tips</h2>%s%s%s' % (e(c['h1']), e(c['intro']), calc, js, ol(c['how_it_works']), ul(c['tips']), faq_html(c['faqs']), others('heathrow-pickup-time-calculator/'))
page('tools/heathrow-pickup-time-calculator/index.html', c['title'] + ' | Heathrow Licensed Taxis', c['meta'], CR + [('Arrivals pickup time', '/tools/heathrow-pickup-time-calculator/')], body, c['faqs'])
# ---------------- 2. how far ahead to book ----------------
c = C['advance']
c['h1'] = 'How Far in Advance to Book a Heathrow Taxi'
c['title'] = 'How Far in Advance to Book a Heathrow Taxi?'
c['meta'] = 'How far in advance should you book a taxi to or from Heathrow? Enter your travel date and car size to get a suggested booking date, then book your Heathrow taxi.'
c['faqs'] = [['How do I book a taxi to Heathrow?', 'Choose your vehicle, enter your pickup address, terminal, date and time in the booking form and your fixed fare is confirmed before you pay. For arrivals, add your flight number so we can track it.']] + c['faqs'][:6]
vopts = [(v['k'], v['l']) for v in VEH]
calc = ('<div class="box"><div class="row"><div><label for="ad">Travel date</label><input id="ad" type="date"></div>'
        '<div><label for="aj">Journey</label>' + sel('aj', [('arr', 'Arrivals pickup at Heathrow'), ('dep', 'Drop-off at Heathrow')], 'arr') + '</div>'
        '<div><label for="av">Vehicle</label>' + sel('av', vopts, 'saloon') + '</div></div>'
        '<div class="row"><div><label for="ap">Travelling in a busy period (school holidays, bank holidays, big events)?</label>' + sel('ap', [('0', 'No'), ('1', 'Yes')], '0') + '</div>'
        '<div><label for="al">Book at least this far ahead</label>' + sel('al', [('1', '1 day'), ('3', '3 days'), ('7', '1 week'), ('14', '2 weeks'), ('28', '4 weeks')], '7') + '</div></div>'
        '<div id="aout" class="out" aria-live="polite"></div><p class="small">The lead time is our planning suggestion for the widest choice of vehicles; you can change it. Later bookings depend on availability.</p></div>')
js = '''<script>(function(){function g(x){return document.getElementById(x)}var M=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];function fd(d){return d.getDate()+' '+M[d.getMonth()]+' '+d.getFullYear()}
var today=new Date();today.setHours(0,0,0,0);var t0=new Date(today.getTime()+21*864e5);g('ad').value=t0.toISOString().slice(0,10);
function sug(){var v=g('av').value,big=(v==='mini'||v==='vclass'),busy=g('ap').value==='1';g('al').value=String(big&&busy?28:(big||busy?14:7));run()}
function run(){if(!g('ad').value)return;var d=new Date(g('ad').value+'T00:00:00'),lead=+g('al').value,by=new Date(d.getTime()-lead*864e5),days=Math.round((d-today)/864e5);
var h='<p>Your journey is <strong>'+(days<0?'in the past':days===0?'today':days+' day'+(days===1?'':'s')+' away')+'</strong>.</p>';
if(days>=0)h+=(by<=today?'<p><strong>Book now</strong>: you are inside the '+lead+'-day window.</p>':'<p>Suggested booking date: <strong>'+fd(by)+'</strong> or earlier.</p>');
h+='<p class="small">'+(g('aj').value==='arr'?'Have your flight number ready so we can track your flight.':'Use the when-to-leave calculator to choose your pickup time.')+'</p><a class="btn" href="%s">Book now</a><a class="btn alt" href="'+(g('aj').value==='arr'?'/tools/heathrow-pickup-time-calculator/':'/tools/when-to-leave-for-heathrow/')+'">'+(g('aj').value==='arr'?'Work out your pickup time':'Work out when to leave')+'</a>';g('aout').innerHTML=h}
g('av').addEventListener('change',sug);g('ap').addEventListener('change',sug);['ad','aj','al'].forEach(function(x){g(x).addEventListener('input',run);g(x).addEventListener('change',run)});sug()})();</script>''' % e(BOOK)
body = '<h1>%s</h1><p class="lead">%s</p>%s%s<h2>How it works</h2>%s<h2>Tips</h2>%s%s%s' % (e(c['h1']), e(c['intro']), calc, js, ol(c['how_it_works']), ul(c['tips']), faq_html(c['faqs']), others('how-far-in-advance-to-book-heathrow-taxi/'))
page('tools/how-far-in-advance-to-book-heathrow-taxi/index.html', c['title'] + ' | Heathrow Licensed Taxis', c['meta'], CR + [('How far ahead to book', '/tools/how-far-in-advance-to-book-heathrow-taxi/')], body, c['faqs'])
# ---------------- 3. terminal tick sheets (one page, terminal switch) ----------------
c = C['terminal']
c['h1'] = 'Heathrow Terminal 2, 3, 4 & 5 Taxi Tick Sheets'
c['title'] = 'Heathrow Terminal 2, 3, 4 & 5 Taxi Tick Sheets'
c['meta'] = 'Printable taxi tick sheet for Heathrow Terminal 2, 3, 4 or 5: checks for your drop-off and arrivals pick up. Choose your terminal, tick and print.'
def T(s): return e(s).replace('Terminal 2', '<span class="tn">Terminal 2</span>')
secs = ''
for si, s in enumerate(c['sections']):
    secs += '<h2>%s</h2><ul class="tick">%s</ul>' % (T(s['title']), ''.join('<li><label><input type="checkbox" data-k="term-%d-%d">%s</label></li>' % (si, ii, T(it)) for ii, it in enumerate(s['items'])))
sw = ('<div class="box noprint"><label for="tt">Your terminal</label>' + sel('tt', [('2', 'Terminal 2'), ('3', 'Terminal 3'), ('4', 'Terminal 4'), ('5', 'Terminal 5')], '2') +
      '<p class="small">Check your terminal with your airline or the official Heathrow site; terminals can change. <a id="tlink" href="/heathrow-terminal-2-taxi/">Terminal 2 taxi guide</a></p>'
      '<p><button class="btn" type="button" onclick="window.print()">Print this tick sheet</button><button class="btn alt" type="button" id="treset">Clear ticks</button></p></div>'
      '<p class="printonly" style="display:none">Terminal: <span class="tn">Terminal 2</span> &nbsp; Flight: ____________ &nbsp; Date: ____________</p>')
js = ('<script>(function(){var b=document.querySelectorAll(".ht1228 input[data-k]");function S(){try{return window.localStorage}catch(x){return null}}var s=S();'
      'function setT(n){document.querySelectorAll(".tn").forEach(function(x){x.textContent="Terminal "+n});var l=document.getElementById("tlink");l.href="/heathrow-terminal-"+n+"-taxi/";l.textContent="Terminal "+n+" taxi guide";try{if(s)s.setItem("term-n",n)}catch(x){}}'
      'var sel=document.getElementById("tt");try{var v=s&&s.getItem("term-n");if(v){sel.value=v}}catch(x){}var q=(location.hash||"").match(/t([2-5])/);if(q)sel.value=q[1];setT(sel.value);sel.addEventListener("change",function(){setT(sel.value)});'
      'b.forEach(function(c){try{if(s&&s.getItem(c.dataset.k)==="1")c.checked=true}catch(x){}c.addEventListener("change",function(){try{if(s)s.setItem(c.dataset.k,c.checked?"1":"0")}catch(x){}})});'
      'document.getElementById("treset").addEventListener("click",function(){b.forEach(function(c){c.checked=false;try{if(s)s.removeItem(c.dataset.k)}catch(x){}})})})();</script>'
      '<style>@media print{.printonly{display:block!important}}</style>')
links = '<p class="noprint">Terminal guides: ' + ' &middot; '.join('<a href="/heathrow-terminal-%d-taxi/">Terminal %d</a>' % (n, n) for n in (2, 3, 4, 5)) + '</p>'
body = '<h1>%s</h1><p class="lead">%s</p>%s%s%s<h2>How to use it</h2>%s<h2>Tips</h2>%s<p class="noprint"><a class="btn" href="%s">Book your Heathrow transfer</a></p>%s%s' % (
    e(c['h1']), T(c['intro']), sw, secs, js + links, ol(c['how_it_works']), ul(c['tips']), e(BOOK), faq_html(c['faqs']), others('heathrow-terminal-tick-sheets/'))
page('tools/heathrow-terminal-tick-sheets/index.html', c['title'] + ' | Heathrow Licensed Taxis', c['meta'], CR + [('Terminal tick sheets', '/tools/heathrow-terminal-tick-sheets/')], body, c['faqs'])
# ---------------- 4. nearest airport to attractions ----------------
c = C['nearest']
c['h1'] = 'Closest Airport to London Venues & Attractions'
c['title'] = 'Closest Airport to London Venues & Attractions'
c['meta'] = 'Which London airport is closest? Road miles and drive time from Heathrow, Gatwick, Stansted, Luton, London City and Southend to 60+ venues and attractions.'
A = json.load(open('/root/px/attr1228.json', encoding='utf-8'))
AIRS = ['Heathrow', 'Gatwick', 'Stansted', 'Luton', 'London City', 'Southend']
# HLT route pages for venues
def sl(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
vroute = {}
for r in IDX:
    a, b = info(r['os']), info(r['ds'])
    for x, y in ((a, b), (b, a)):
        if x['type'] == 'venue' and y['type'] == 'airport' and y.get('sub') == 'Heathrow':
            vroute.setdefault(x['name'], '/' + (r['rel'][:-10] if r['rel'].endswith('index.html') else r['rel']))
rows = []
for n, v in sorted(A.items()):
    if not v.get('ll') or len(v.get('air', {})) < 6: continue
    air = {k: (round(v['air'][k][0] / 1609.344, 1), round(v['air'][k][1] / 60)) for k in AIRS}
    near = min(AIRS, key=lambda k: air[k][0])
    rows.append({'n': n, 'w': ('London' + (', ' + v['sub'] if v.get('sub') else '')) if v['county'] == 'London' else v['county'], 'a': [air[k] for k in AIRS], 'near': near, 'u': vroute.get(n, '')})
print('attractions', len(rows))
tool = ('<div class="box"><label for="na">Event venue or attraction</label><input id="na" list="nal" placeholder="Start typing, e.g. a stadium, museum or castle" autocomplete="off"><datalist id="nal">%s</datalist>'
        '<div id="nout" aria-live="polite"></div></div>') % ''.join('<option value="%s">' % e(r['n']) for r in rows)
js = '''<script>(function(){var R=%s,A=%s,i=document.getElementById('na'),o=document.getElementById('nout');
function f(n){n=n.trim().toLowerCase();for(var j=0;j<R.length;j++)if(R[j].n.toLowerCase()===n)return R[j];return null}
function show(){var r=f(i.value);if(!r){o.innerHTML='';return}var idx=A.map(function(_,k){return k}).sort(function(x,y){return r.a[x][0]-r.a[y][0]});
var h='<p><strong>'+r.n+'</strong> ('+r.w+'). Closest by road: <strong>'+r.near+'</strong>.</p><table><thead><tr><th>Airport</th><th class="r">Road miles</th><th class="r">Drive time without traffic</th></tr></thead><tbody>';
idx.forEach(function(k){h+='<tr'+(A[k]==='Heathrow'?' style="font-weight:700"':'')+'><td>'+A[k]+'</td><td class="r">'+r.a[k][0]+'</td><td class="r">about '+r.a[k][1]+' min</td></tr>'});
h+='</tbody></table><p class="small">Drive times are OpenStreetMap routing estimates with no traffic; allow more at busy times and on event days.</p><a class="btn" href="%s">Book a Heathrow transfer</a>'+(r.u?'<a class="btn alt" href="'+r.u+'">Heathrow to '+r.n+' route page</a>':'');o.innerHTML=h}
i.addEventListener('input',show);i.addEventListener('change',show)})();</script>''' % (SAFE(json.dumps(rows, ensure_ascii=False)), json.dumps(AIRS), e(BOOK))
grp = collections.defaultdict(list)
for r in rows: grp['London' if r['w'].startswith('London') else r['w']].append(r)
gorder = (['London'] if 'London' in grp else []) + sorted(k for k in grp if k != 'London')
table = ''.join('<details%s><summary><strong>%s</strong> <span class="small">(%d)</span></summary><table><thead><tr><th>Venue or attraction</th><th>Closest airport</th><th class="r">From Heathrow</th></tr></thead><tbody>%s</tbody></table></details>' % (
    ' open' if g == 'London' else '', e(g), len(grp[g]), ''.join('<tr><td>%s</td><td>%s</td><td class="r">%s mi, about %d min</td></tr>' % (
        ('<a href="%s">%s</a>' % (e(r['u']), e(r['n']))) if r['u'] else e(r['n']), e(r['near']), r['a'][0][0], r['a'][0][1]) for r in grp[g])) for g in gorder)
def nearof(name):
    for r in rows:
        if r['n'].lower() == name.lower(): return r
cl = collections.Counter(r['near'] for r in rows if r['w'].startswith('London'))
ex = [x for x in (nearof('Wembley Stadium'), nearof('British Museum'), nearof('Windsor Castle'), nearof('Ascot Racecourse'), nearof('The O2')) if x]
kw = [['Which airport is closest to London?', 'For the London venues in our table, the closest airport by road is most often %s (%d of %d venues). Every venue below shows all six airports, so check the one you are visiting.' % (cl.most_common(1)[0][0], cl.most_common(1)[0][1], sum(cl.values()))]] if cl else []
for x in ex: kw.append(['What is the closest airport to %s?' % x['n'], 'By road, %s is closest to %s. From Heathrow it is about %s miles, around %d minutes without traffic (OpenStreetMap estimate).' % (x['near'], x['n'], x['a'][0][0], x['a'][0][1])])
c['faqs'] = kw + c['faqs'][:5]
body = ('<h1>%s</h1><p class="lead">%s</p>%s%s<h2>How it works</h2>%s<h2>Every venue and attraction</h2><p>Closest London airport by road, and the distance from Heathrow.</p>%s'
        '<h2>Tips for flying in for an event</h2>%s%s<p class="small">Distances and drive times: OpenStreetMap routing, &copy; OpenStreetMap contributors.</p>%s') % (
    e(c['h1']), e(c['intro']), tool, js, ol(c['how_it_works']), table, ul(c['tips']), faq_html(c['faqs']), others('nearest-airport-to-london-attractions/'))
page('tools/nearest-airport-to-london-attractions/index.html', c['title'] + ' | Heathrow Licensed Taxis', c['meta'],
     CR + [('Nearest airport to attractions', '/tools/nearest-airport-to-london-attractions/')], body, c['faqs'])
# ---------------- write ----------------
import shutil
for rel, url, html in PAGES:
    p = os.path.join(ROOT, rel)
    if os.path.exists(p) and MARK not in open(p, encoding='utf-8', errors='replace').read(): print('EXISTS-NOT-OURS', rel); continue
    print(('WRITE ' if APPLY else 'DRY   ') + url, len(html))
    if APPLY: os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(html)
if APPLY:
    smi = os.path.join(ROOT, 'sitemap.xml'); s = open(smi, encoding='utf-8').read(); urls = [u for r, u, h in PAGES]
    if '<sitemapindex' in s:
        f = os.path.join(ROOT, 'sitemap-tools1228.xml'); old = open(f).read() if os.path.exists(f) else ''
        have = set(re.findall(r'<loc>([^<]+)</loc>', old)) | set(urls)
        open(f, 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % '\n'.join('<url><loc>%s</loc></url>' % u for u in sorted(have)))
    else:
        have = set(re.findall(r'<loc>([^<]+)</loc>', s)); s = s.replace('</urlset>', ''.join('<url><loc>%s</loc></url>\n' % u for u in urls if u not in have) + '</urlset>')
        open(smi, 'w', encoding='utf-8').write(s)
print('hlttools2', 'APPLIED' if APPLY else 'DRY', len(PAGES))
