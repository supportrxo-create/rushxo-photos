#!/usr/bin/env python3
"""hltshow1228: make the Heathrow tools a highlight of heathrowlicensedtaxis.co.uk (mobile first)
  1. homepage: 'Heathrow Travel Toolkit' feature after the pickup calculator (hook strip, searchable tool cards, PDF downloads); the old plain link box is removed
  2. main menu on every page: a 'Travel Tools' dropdown after Routes (backup tar first; marker id="nav-tools1228")
  3. blog/heathrow-to-london-taxi-or-train: interactive taxi vs Heathrow Express / Elizabeth line / Tube calculator (id="taxi-vs-train")
Usage: python3 hltshow1228.py [--apply]   (needs /root/px/hlttools1228.py)"""
import os, re, sys, json, glob, shutil, tarfile, time
G = {'LIBONLY': True, '__name__': 'lib'}
try: exec(compile(open('/root/px/hlttools1228.py', encoding='utf-8').read(), 'hlttools1228', 'exec'), G)
except SystemExit: pass
APPLY = '--apply' in sys.argv
e, ROOT, MARK, BAK, DEST, LABEL, CAP, BOOK, SAFE, TOOLKIT, hookstrip = (G[k] for k in ('e', 'ROOT', 'MARK', 'BAK', 'DEST', 'LABEL', 'CAP', 'BOOK', 'SAFE', 'TOOLKIT', 'hookstrip'))
G['NEWTOOLS'].update({'flights-to-heathrow-from/', 'heathrow-step-free-access/', 'flying-with-pets-heathrow/', 'pre-book-heathrow-taxi-from-abroad/', 'heathrow-connection-planner/', 'heathrow-airline-baggage-allowance/', 'heathrow-taxi-fare-splitter/', 'day-trips-from-heathrow/', 'heathrow-check-in-times/', 'heathrow-hand-luggage-rules/'})
def write(p, s, tag):
    if not APPLY: print('DRY', tag); return
    b = os.path.join(BAK, 'show1228__' + p.replace(ROOT, '').strip('/').replace('/', '__'))
    if not os.path.exists(b): shutil.copy2(p, b)
    open(p, 'w', encoding='utf-8').write(s); print('WROTE', tag)
def block_end(s, start, tag):   # end index of the element opened at start (counts nested tags of the same name)
    rx = re.compile(r'<(/?)%s\b' % tag, re.I); depth = 0
    for m in rx.finditer(s, start):
        depth += -1 if m.group(1) else 1
        if depth == 0: return s.index('>', m.end()) + 1
    return -1
# ================= 3. taxi vs train calculator (inside the existing post) =================
M5 = '<!--hlttaxivstrain1228-->'
ZONE1 = ['Paddington', 'Central London', 'Westminster', 'Mayfair', 'Marylebone', 'Kensington', 'South Kensington', 'Knightsbridge', "King's Cross", 'St Pancras International', 'Euston',
         'Victoria', 'Waterloo', 'London Bridge', 'City of London', 'Liverpool Street', 'Soho', 'Covent Garden', 'Bloomsbury']
byn = {d['n'].lower(): d for d in DEST}
VORD = [k for k in ('saloon', 'mpv', 'exec', 'vclass', 'mini') if k in LABEL]
places = [{'n': d['n'], 'u': d['u'], 'p': [d['p'].get(k) for k in VORD]} for d in (byn.get(z.lower()) for z in ZONE1) if d]
print('taxi vs train places', [x['n'] for x in places])
VEH = [{'l': LABEL[k], 'pax': CAP[k][0], 'bags': CAP[k][1]} for k in VORD]
tvt = M5 + '''<section id="taxi-vs-train" class="tvt"><style>.tvt{border:1px solid rgba(11,29,59,.12);border-top:4px solid #ecc94b;border-radius:16px;padding:18px;margin:20px 0;background:#fff;color:#14213d;box-shadow:0 10px 30px rgba(11,29,59,.08)}
.tvt h2{margin:0 0 6px}.tvt label{display:block;font-weight:600;margin:10px 0 4px}.tvt select,.tvt input{width:100%;box-sizing:border-box;min-height:46px;padding:10px 12px;border:1px solid rgba(11,29,59,.3);border-radius:10px;font-size:16px;background:#fff;color:#14213d}
.tvt .r{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px}.tvt .o{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-top:14px}
.tvt .c{border:1px solid rgba(11,29,59,.14);border-radius:14px;padding:14px}.tvt .c.best{outline:3px solid #ecc94b;background:#fffaf0}.tvt .c b{display:block;font-size:1.4rem;margin:4px 0}.tvt .c ul{margin:6px 0 0;padding-left:18px;font-size:.92rem}
.tvt .v{margin:14px 0 6px;font-weight:700;font-size:1.05rem}.tvt .bk{display:inline-block;margin-top:8px;padding:12px 18px;border-radius:10px;background:#0b1d3b;color:#fff;text-decoration:none;font-weight:700}
.tvt small{opacity:.75}@media (max-width:640px){.tvt{padding:14px}.tvt .bk{display:block;text-align:center}}</style>
<h2>Taxi vs train: what will your group pay?</h2><p>Compare a fixed-fare taxi with the Heathrow Express, Elizabeth line and Piccadilly line for your journey into central London.</p>
<label for="tv1">Going to</label><select id="tv1">__OPTS__</select>
<div class="r"><div><label for="tv2">Adults</label><input id="tv2" type="number" min="1" max="16" value="2"></div><div><label for="tv3">Children 11 to 15</label><input id="tv3" type="number" min="0" max="10" value="0"></div>
<div><label for="tv4">Children under 11</label><input id="tv4" type="number" min="0" max="10" value="0"></div><div><label for="tv5">Large suitcases</label><input id="tv5" type="number" min="0" max="16" value="2"></div></div>
<div class="r"><div><label for="tv6">Landing terminal</label><select id="tv6"><option>2</option><option>3</option><option>4</option><option selected>5</option></select></div>
<div><label for="tv7">Day</label><select id="tv7"><option value="wk">Mon to Thu</option><option value="fri">Friday</option><option value="sat">Saturday</option><option value="sun">Sunday</option></select></div>
<div><label for="tv8">Leaving the airport at</label><input id="tv8" type="time" value="14:00"></div></div>
<div id="tvo" aria-live="polite"></div>
<small>Rail fares checked 28 December 2026: Heathrow Express Standard single &pound;26 on the day (from &pound;10 booked 30 or more days ahead; 15 and under travel free), Elizabeth line &pound;15.50 to Zone 1 (&pound;14.60 to Paddington), Piccadilly line &pound;5.90 to Zone 1, adult pay as you go. Under-11s travel free on TfL with an adult; 11 to 15s pay a child fare, shown here as half the adult fare. Check <a href="https://www.heathrowexpress.com/" rel="noopener" target="_blank">Heathrow Express</a> and <a href="https://tfl.gov.uk/fares/find-fares/tube-and-rail-fares" rel="noopener" target="_blank">TfL</a> for today's fares. Train times and fares do not include your journey to and from the station. First and last trains from Heathrow's own pages; different times apply at Christmas, New Year and during engineering works.</small>
<script>(function(){var P=__PLACES__,V=__VEH__,HR=__HR__,g=function(i){return document.getElementById(i)},o=g('tvo');
function mn(x){if(!x)return null;var p=x.split(':'),m=+p[0]*60+ +p[1];return m<180?m+1440:m}
function runs(k,t,dy,at){var m=HR[k],tab=m&&m.out&&m.out[t];if(!tab)return {ok:false,why:'No '+(m?m.n:'')+' station at Terminal '+t};var x=tab[dy]||tab.wk,f=mn(x[0]),l=mn(x[1]),a=at<180?at+1440:at;
if(k==='picc'&&(dy==='fri'||dy==='sat')&&t!=='4')return {ok:true,why:'Night Tube runs all night on Friday and Saturday'};if(l==null)return {ok:true,why:'Check the timetable'};
if((f!=null&&a<f)||a>l)return {ok:false,why:'Not running at this time ('+(x[0]?'first '+x[0]+', ':'')+'last '+x[1]+')'};return {ok:true,why:'Last train '+x[1]}}
function taxi(p,n,b){var best=null;V.forEach(function(v,i){if(p.p[i]!=null&&v.pax>=n&&v.bags>=b&&(!best||p.p[i]<best.f))best={l:v.l,f:p.p[i]}});
if(!best){V.forEach(function(v,i){V.forEach(function(w,j){if(j<i||p.p[i]==null||p.p[j]==null)return;if(v.pax+w.pax>=n&&v.bags+w.bags>=b&&(!best||p.p[i]+p.p[j]<best.f))best={l:v.l+' + '+w.l,f:p.p[i]+p.p[j]}})})}return best}
function gbp(x){return '&pound;'+(Math.round(x*100)/100).toFixed(x%1?2:0)}
function run(){var p=P[+g('tv1').value],a=Math.max(1,+g('tv2').value||1),k=Math.max(0,+g('tv3').value||0),s=Math.max(0,+g('tv4').value||0),b=Math.max(0,+g('tv5').value||0),n=a+k+s,t=taxi(p,n,b);
var el=p.n==='Paddington'?14.6:15.5,opts=[],tm=g('tv6').value,dy=g('tv7').value,tt=(g('tv8').value||'12:00').split(':'),at=+tt[0]*60+ +tt[1],rx=runs('hex',tm,dy,at),re=runs('eliz',tm,dy,at),rp=runs('picc',tm,dy,at);
if(t)opts.push({n:'Fixed-fare taxi',f:t.f,d:t.l,pts:['Door to door, no changes','Room for your luggage','Fixed fare agreed when you book'],taxi:1});
opts.push({n:'Heathrow Express',f:26*a,d:'To Paddington, then onward',off:!rx.ok,pts:[rx.why,'15 minutes from Terminals 2 and 3','Children 15 and under free','From &pound;10 each if booked 30+ days ahead']});
opts.push({n:'Elizabeth line',f:el*a+el/2*k,d:'Paddington and central stations',off:!re.ok,pts:[re.why,'Step-free from street to train at Heathrow','Carry your own bags on and off']});
opts.push({n:'Piccadilly line',f:5.9*a+2.95*k,d:'Tube to Zone 1',off:!rp.ok,pts:[rp.why,'About 50 minutes to central London','Step-free to the platform at Heathrow']});
if(!rp.ok)opts.push({n:'N9 night bus',f:0,d:'Every 30 minutes from Terminal 5 and the Central Bus Station',nf:1,pts:['Pay as you go bus fare','Slowest option at night']});
var h='<div class="o">'+opts.map(function(x){return '<div class="c'+(x.taxi?' best':'')+'"'+(x.off?' style="opacity:.5"':'')+'><strong>'+x.n+'</strong><b>'+(x.nf?'Bus fare':gbp(x.f))+'</b><small>'+x.d+(x.taxi||x.nf?'':' &middot; '+gbp(x.f/a)+' per adult')+'</small><ul>'+x.pts.map(function(y){return '<li>'+y+'</li>'}).join('')+'</ul></div>'}).join('')+'</div>';
var hx=26*a,v='';if(t&&!rx.ok&&!re.ok){v='At this time the Heathrow Express and Elizabeth line are not running from Terminal '+tm+': a pre-booked taxi takes you straight to '+p.n+'.'}else if(t){if(t.f<=hx)v='For your group, a taxi to '+p.n+' costs '+gbp(hx-t.f)+' less than the Heathrow Express, and it takes you to the door.';
else v='The taxi costs '+gbp(t.f-hx)+' more than the Heathrow Express for '+a+(a>1?' adults':' adult')+', and takes you door to door with no changes.'}
o.innerHTML=h+'<p class="v">'+v+'</p><a class="bk" href="__BOOK__">Book your fixed-fare taxi</a> <a href="'+p.u+'">Heathrow to '+p.n+' fares</a>'}
['tv1','tv2','tv3','tv4','tv5','tv6','tv7','tv8'].forEach(function(x){g(x).addEventListener('input',run);g(x).addEventListener('change',run)});var dd=new Date().getDay();g('tv7').value=dd===0?'sun':dd===6?'sat':dd===5?'fri':'wk';run()})();</script></section>'''
tvt = (tvt.replace('__OPTS__', ''.join('<option value="%d">%s</option>' % (i, e(x['n'])) for i, x in enumerate(places)))
          .replace('__PLACES__', SAFE(json.dumps(places, ensure_ascii=False))).replace('__VEH__', SAFE(json.dumps(VEH))).replace('__HR__', SAFE(json.dumps(json.load(open('/root/px/hlthours1228.json', encoding='utf-8'))['modes'], ensure_ascii=False))).replace('__BOOK__', e(BOOK)))
bp = os.path.join(ROOT, 'blog/heathrow-to-london-taxi-or-train/index.html')
if os.path.exists(bp) and places:
    s = open(bp, encoding='utf-8', errors='replace').read()
    if M5 in s: s2 = re.sub(re.escape(M5) + r'<section id="taxi-vs-train".*?</section>', lambda m: tvt, s, count=1, flags=re.S)
    else:
        m = re.search(r'</h1>\s*(?:<p[^>]*>.*?</p>)?', s, re.S); s2 = s[:m.end()] + tvt + s[m.end():] if m else s
    if s2 != s: write(bp, s2, 'taxi vs train -> blog/heathrow-to-london-taxi-or-train')
# ================= 1. homepage feature =================
M6 = '<!--hlttoolkit1228-->'
feat = (M6 + '<section id="travel-toolkit" style="padding:48px 16px;background:linear-gradient(135deg,#0b1d3b 0%,#16305e 100%);color:#fff">'
        '<style>#travel-toolkit .tkpdf a{background:#ecc94b;color:#0b1d3b}#travel-toolkit .tkc{background:rgba(255,255,255,.95)}#travel-toolkit .tkc.on{background:#ecc94b;color:#0b1d3b;border-color:#ecc94b}'
        '#travel-toolkit h2{color:#fff;margin:4px 0 8px;font-size:clamp(1.5rem,4.5vw,2.2rem)}#travel-toolkit .kick{color:#ecc94b;font-weight:700;letter-spacing:.08em;text-transform:uppercase;font-size:.8rem}'
        '#travel-toolkit .all{display:inline-block;margin-top:16px;padding:12px 18px;border-radius:10px;border:1px solid #ecc94b;color:#ecc94b;text-decoration:none;font-weight:700}@media (max-width:640px){#travel-toolkit .all{display:block;text-align:center}}</style>'
        '<div style="max-width:1120px;margin:0 auto"><span class="kick">Free Heathrow travel toolkit</span><h2>Pre-book your Heathrow transfer: fixed fare, flight tracking, meet and greet</h2>'
        '<p style="max-width:760px;opacity:.9;margin:0 0 18px">Check fares, terminals, check-in times and luggage rules, then print your tick sheet. Every tool is free, works on your phone and can be shared in one tap.</p>'
        + hookstrip() + TOOLKIT('tkhome', featured=8) + '<a class="all" href="/tools/">Open the full toolkit &rarr;</a>'
        '<p style="margin:18px 0 0;opacity:.9">Popular guides: <a style="color:#ecc94b" href="/blog/which-heathrow-terminal/">Which Heathrow terminal?</a> &middot; <a style="color:#ecc94b" href="/blog/heathrow-2-litre-liquids-rule/">2 litre liquids rule</a> &middot; '
        '<a style="color:#ecc94b" href="/blog/self-connecting-at-heathrow/">Self-connecting at Heathrow</a> &middot; <a style="color:#ecc94b" href="/blog/heathrow-special-assistance-guide/">Special assistance</a> &middot; <a style="color:#ecc94b" href="/blog/heathrow-to-london-taxi-or-train/">Taxi or train?</a></p></div></section>')
hp = os.path.join(ROOT, 'index.html')
s = open(hp, encoding='utf-8', errors='replace').read(); s0 = s
s = re.sub(re.escape(MARK) + r'<section class="ht1228" style="padding-top:10px">.*?</section>', '', s, count=1, flags=re.S)   # old plain link box
if M6 in s:
    a = s.index(M6); z = block_end(s, a + len(M6), 'section'); s = s[:a] + feat + s[z:]
else:
    m = re.search(r'<section id="pickup-calc"', s)
    at = block_end(s, m.start(), 'section') if m else -1
    if at < 0: m = re.search(r'<main[^>]*>', s); at = m.end() if m else -1
    if at > 0: s = s[:at] + feat + s[at:]
if s != s0: write(hp, s, 'homepage toolkit feature')
# ================= 2. Travel Tools dropdown in the main menu, every page =================
NAVM = 'id="nav-tools1228"'
LINKS = [('/tools/', 'All travel tools'), ('/tools/heathrow-taxi-cost-calculator.html', 'Fare calculator'), ('/tools/heathrow-check-in-times/', 'Check-in times'),
         ('/blog/which-heathrow-terminal/', 'Which terminal?'), ('/tools/heathrow-hand-luggage-rules/', 'Hand luggage and banned items'), ('/tools/heathrow-airline-baggage-allowance/', 'Airline baggage allowance'),
         ('/tools/when-to-leave-for-heathrow/', 'When to leave'), ('/tools/heathrow-pickup-time-calculator/', 'Arrivals pickup time'), ('/tools/heathrow-connection-planner/', 'Connection planner'),
         ('/tools/heathrow-taxi-fare-splitter/', 'Share the fare (MPV, minibus)'), ('/tools/heathrow-step-free-access/', 'Step-free access'),
         ('/tools/flying-with-pets-heathrow/', 'Flying with pets'), ('/tools/flights-to-heathrow-from/', 'Flying in from abroad'), ('/tools/pre-book-heathrow-taxi-from-abroad/', 'Why pre-book from abroad'), ('/blog/heathrow-to-london-taxi-or-train/#taxi-vs-train', 'Taxi vs train'), ('/tools/day-trips-from-heathrow/', 'Day trips'),
         ('/tools/nearest-airport-to-london-attractions/', 'Closest airport to attractions'), ('/tools/how-far-in-advance-to-book-heathrow-taxi/', 'How far ahead to book'),
         ('/tools/heathrow-departure-checklist/', 'Departure tick sheet'), ('/tools/heathrow-arrivals-checklist/', 'Arrivals tick sheet'),
         ('/blog/heathrow-special-assistance-guide/', 'Guide: special assistance'), ('/blog/self-connecting-at-heathrow/', 'Guide: self-connecting'), ('/blog/heathrow-2-litre-liquids-rule/', 'Guide: 2 litre liquids rule'),
         ('/tools/#downloads', 'Printable tick sheets (PDF)')]
DD = '<div class="dd" %s><a href="/tools/">Tools</a><div class="mega c2">%s</div></div>' % (NAVM, ''.join('<a href="%s">%s</a>' % (u, e(t)) for u, t in LINKS))
files = [f for f in glob.glob(ROOT + '/**/*.html', recursive=True) if '/tools/data/' not in f]
todo = []
for f in files:
    t = open(f, encoding='utf-8', errors='replace').read()
    m = re.search(r'<nav class="m" aria-label="Main">', t)
    if not m: continue
    nend = block_end(t, m.start(), 'nav')
    if NAVM in t[m.start():nend]:
        t2 = re.sub(r'<div class="dd" ' + re.escape(NAVM) + r'>.*?</div></div>', lambda x: DD, t, count=1, flags=re.S)
    else:
        r = re.search(r'<div class="dd"><a[^>]*>\s*Routes\s*</a>', t[m.start():nend])
        at = block_end(t, m.start() + r.start(), 'div') if r else nend - len('</nav>')
        t2 = t[:at] + DD + t[at:]
    if t2 != t: todo.append((f, t2))
print('menu: pages to update', len(todo), 'of', len(files))
if APPLY and todo:
    tb = os.path.join(BAK, 'nav1228-%d.tar.gz' % int(time.time()))
    with tarfile.open(tb, 'w:gz') as z:
        for f, t2 in todo: z.add(f, arcname=f.replace(ROOT, '').lstrip('/'))
    print('backup', tb, os.path.getsize(tb))
    for f, t2 in todo: open(f, 'w', encoding='utf-8').write(t2)
    print('menu updated', len(todo))
print('hltshow1228', 'APPLIED' if APPLY else 'DRY')
