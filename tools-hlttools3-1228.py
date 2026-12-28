#!/usr/bin/env python3
"""hlttools3-1228: more HLT tools, built not to duplicate existing pages.
  /tools/heathrow-connection-planner/        connecting at Heathrow (one ticket / self-connect) or onwards from Gatwick, Stansted, Luton, City: is there time?
  /tools/heathrow-airline-baggage-allowance/ cabin bag size and weight checker for the main Heathrow airlines
  /tools/heathrow-taxi-fare-splitter/        share the fare: cost per person by vehicle (saloon, MPV, V-Class, minibus) for your group
  /tools/day-trips-from-heathrow/            sightseeing and day trips by taxi: one-way fares and road miles from our route pages
  blog/which-heathrow-terminal/              gets the interactive airline + destination terminal finder (official Heathrow data) inside the existing post
Usage: python3 hlttools3-1228.py [--apply]   (needs /root/px/hlttools1228.py, hltterminals1228.json, hltbags1228.json, attr1228.json)"""
import os, re, sys, json, shutil, urllib.request
G = {'LIBONLY': True, '__name__': 'lib'}
try: exec(compile(open('/root/px/hlttools1228.py', encoding='utf-8').read(), 'hlttools1228', 'exec'), G)
except SystemExit: pass
APPLY = '--apply' in sys.argv
e, page, PAGES, ul, faq_html, others, CR, BOOK, SAFE, ROOT, DOM, MARK, BAK, DEST, LABEL, CAP = (G[k] for k in
    ('e', 'page', 'PAGES', 'ul', 'faq_html', 'others', 'CR', 'BOOK', 'SAFE', 'ROOT', 'DOM', 'MARK', 'BAK', 'DEST', 'LABEL', 'CAP'))
G['NEWTOOLS'].update({'heathrow-connection-planner/', 'heathrow-airline-baggage-allowance/', 'heathrow-taxi-fare-splitter/', 'day-trips-from-heathrow/'})
del PAGES[:]
VORDER = [k for k in ('saloon', 'mpv', 'exec', 'vclass', 'mini') if k in LABEL]
BYU = {d['u'].strip('/'): d for d in DEST}; BYN = {d['n'].lower(): d for d in DEST}
def fare(d, k): return d['p'].get(k)
def has(rel): return os.path.exists(os.path.join(ROOT, rel.strip('/'), 'index.html'))
def lk(u, t): return '<a href="%s">%s</a>' % (u, e(t)) if has(u) else e(t)
UA = {'User-Agent': 'rxo-routes/1.0 (support.rxo@gmail.com)'}
# ================= 1. connection planner =================
LHR = (51.4700, -0.4543)
AIRS = [('gatwick', 'Gatwick', (51.1537, -0.1821), 'heathrow-to-gatwick'), ('stansted', 'Stansted', (51.8860, 0.2389), 'heathrow-to-stansted'),
        ('luton', 'Luton', (51.8747, -0.3683), 'heathrow-to-luton'), ('city', 'London City', (51.5048, 0.0495), 'heathrow-to-london-city-airport')]
drive = {}
try:
    pts = ';'.join('%f,%f' % (lo, la) for la, lo in [LHR] + [a[2] for a in AIRS])
    r = json.load(urllib.request.urlopen(urllib.request.Request('https://router.project-osrm.org/table/v1/driving/%s?sources=0&annotations=duration,distance' % pts, headers=UA), timeout=25))
    for i, a in enumerate(AIRS): drive[a[0]] = (round(r['durations'][0][i + 1] / 60), round(r['distances'][0][i + 1] / 1609.344, 1))
except Exception as x: print('osrm failed', x)
def pagefare(u):   # fallback for route pages whose fare table the main parser does not read
    f = os.path.join(ROOT, u, 'index.html')
    if not os.path.exists(f): return None, None
    t = re.sub(r'<[^>]+>', ' ', open(f, encoding='utf-8', errors='replace').read())
    a = re.search(r'Saloon[^&£]{0,40}(?:&pound;|£)\s?(\d{2,4})', t); b = re.search(r'MPV[^&£]{0,40}(?:&pound;|£)\s?(\d{2,4})', t)
    return (int(a.group(1)) if a else None), (int(b.group(1)) if b else None)
AD = []
for k, n, ll, u in AIRS:
    d = BYU.get(u)
    if k not in drive: continue
    f1, f2 = (fare(d, 'saloon'), fare(d, 'mpv')) if d else pagefare(u)
    AD.append({'k': k, 'n': n, 'min': drive[k][0], 'mi': drive[k][1], 'u': '/' + u + '/' if (d or has('/' + u + '/')) else '', 'f': f1, 'm': f2})
print('airports with drive data', [(a['n'], a['min'], a['f']) for a in AD])
cform = ('<div class="box"><div class="row"><div><label for="pa">Your first flight lands at</label><input id="pa" type="time" value="09:00"></div>'
         '<div><label for="pt">Landing terminal</label><select id="pt"><option>2</option><option>3</option><option>4</option><option selected>5</option></select></div>'
         '<div><label for="pb">Bags to collect?</label><select id="pb"><option value="1">Yes, checked bags</option><option value="0">Hand luggage only</option></select></div></div>'
         '<div class="row"><div><label for="pk">Your next flight</label><select id="pk"><option value="one">Heathrow, same booking (through-checked)</option><option value="self" selected>Heathrow, separate tickets (self-connecting)</option>%s</select></div>'
         '<div><label for="pdt">Next flight departs</label><input id="pdt" type="time" value="14:00"></div>'
         '<div><label for="pdn">Next flight type</label><select id="pdn"><option value="120">UK or Europe</option><option value="180">Long-haul</option></select></div></div>'
         '<div class="row"><div><label for="pd">Departure terminal (Heathrow)</label><select id="pd"><option>2</option><option>3</option><option>4</option><option selected>5</option></select></div>'
         '<div><label for="pl">Landing to landside, minutes</label><input id="pl" type="number" min="20" max="240" value="85"></div>'
         '<div><label for="px">Traffic buffer for a taxi, minutes</label><input id="px" type="number" min="0" max="180" value="30"></div></div>'
         '<div id="pout" class="out" aria-live="polite"></div></div>') % ''.join('<option value="%s">Departs from %s Airport</option>' % (a['k'], e(a['n'])) for a in AD)
cjs = '''<script>(function(){var A=%s,B=%s,g=function(i){return document.getElementById(i)},o=g('pout');
function m(t){var p=t.split(':');return +p[0]*60+ +p[1]}function hm(x){x=((x%%1440)+1440)%%1440;return('0'+Math.floor(x/60)).slice(-2)+':'+('0'+x%%60).slice(-2)}
function tt(a,b){if(a===b)return 0;var s=[a,b].sort().join('');if(s==='23')return 10;if(s==='24'||s==='34')return 30;if(s==='25'||s==='35')return 20;return 50}
g('pb').addEventListener('change',function(){g('pl').value=g('pb').value==='1'?85:55;run()});
function run(){var ar=m(g('pa').value||'00:00'),dp=m(g('pdt').value||'00:00');if(dp<=ar)dp+=1440;var k=g('pk').value,adv=+g('pdn').value,land=+g('pl').value||0,h='',spare;
var a=g('pt').value,d=g('pd').value;['pd'].forEach(function(x){g(x).parentNode.style.display=(k==='one'||k==='self')?'':'none'});g('px').parentNode.style.display=(k==='one'||k==='self')?'none':'';
if(k==='one'){h='<p>You have <strong>'+Math.floor((dp-ar)/60)+'h '+(dp-ar)%%60+'m</strong> between landing and your next departure.</p><p>On one booking your bags are normally checked through and you stay airside. Follow the signs for flight connections'+(a===d?'':': between terminals, the free connections bus runs about every 10 minutes')+'. You go through security again. If you are connecting onto a UK domestic flight, you pass UK immigration first. Your airline sold this connection, so tell their staff straight away if your first flight is late.</p>';o.innerHTML=h;return}
if(k==='self'){var x=tt(a,d),at=ar+land+x,need=dp-adv;spare=need-at;
h='<ul class="tl"><li><b>Landside at T'+a+'</b><span>'+hm(ar+land)+'</span></li>'+(x?'<li><b>To T'+d+'</b><span>about '+x+' min'+(x>10?' by free train':' on foot')+'</span></li>':'')+'<li><b>At T'+d+' by</b><span><strong>'+hm(at)+'</strong></span></li><li><b>Heathrow advises arriving by</b><span>'+hm(need)+'</span></li></ul>'}
else{var p=null;for(var i=0;i<A.length;i++)if(A[i].k===k)p=A[i];var bf=+g('px').value||0,at2=ar+land+p.min+bf,need2=dp-adv;spare=need2-at2;
h='<ul class="tl"><li><b>Landside at Heathrow T'+a+'</b><span>'+hm(ar+land)+'</span></li><li><b>Taxi to '+p.n+'</b><span>'+p.mi+' miles, about '+p.min+' min without traffic, plus '+bf+' min buffer</span></li><li><b>At '+p.n+' by</b><span><strong>'+hm(at2)+'</strong></span></li><li><b>Airport advice: arrive by</b><span>'+hm(need2)+' (check your airline)</span></li></ul>';
if(p.f)h+='<p>Fixed fare Heathrow to '+p.n+' from <strong>&pound;'+p.f+'</strong> saloon'+(p.m?', &pound;'+p.m+' MPV':'')+'. '+(p.u?'<a href="'+p.u+'">See the route page</a>.':'')+'</p>'}
var v=spare>=0?'<p class="yes">Workable: about '+spare+' minutes to spare against the recommended arrival time.</p>':(spare>=60-adv?'<p class="check">Tight: you would arrive '+(-spare)+' minutes after the recommended time. Most bag drops close 45 to 60 minutes before departure, so check your airline\\'s deadline.</p>':'<p class="no">Not workable as planned: you would arrive after most bag drops close. Look for a later flight.</p>');
o.innerHTML=h+v+'<a class="btn" href="%s">Book your transfer</a><a class="btn alt" href="/tools/heathrow-check-in-times/">Check-in times by airline</a>'}
['pa','pt','pb','pk','pdt','pdn','pd','pl','px'].forEach(function(x){g(x).addEventListener('input',run);g(x).addEventListener('change',run)});run()})();</script>''' % (
    SAFE(json.dumps(AD)), '0', e(BOOK))
css3 = ('<style>.ht1228 .tl{list-style:none;padding:0;margin:12px 0}.ht1228 .tl li{display:flex;gap:14px;padding:8px 0;border-bottom:1px solid rgba(127,127,127,.25)}.ht1228 .tl b{min-width:190px}'
        '.ht1228 .yes{color:#137333;font-weight:700}.ht1228 .no{color:#b3261e;font-weight:700}.ht1228 .check{color:#a15c00;font-weight:700}</style>')
atab = ''.join('<tr><td>%s</td><td>%s</td><td>about %d min</td><td>%s</td></tr>' % (lk(a['u'], 'Heathrow to ' + a['n']), a['mi'], a['min'], ('from &pound;%d' % a['f']) if a['f'] else '-') for a in AD)
cfaq = [('How long do I need to connect at Heathrow on separate tickets?', 'Add up the time to leave your first aircraft, pass through passport control, collect any bags and reach the next terminal, then add your airline\'s arrival advice for the next flight: Heathrow suggests 2 hours before UK and European flights and 3 hours before long-haul. The planner does this sum for you.'),
        ('How do I get between Heathrow terminals?', 'With one booking you stay airside and use the free connections bus. Landside, free Heathrow Express and Elizabeth line trains run from Terminals 2 and 3 to Terminal 4 (about 30 minutes on average) and Terminal 5 (about 20 minutes): collect a free transfer ticket from the station machines.'),
        ('Can I connect from Heathrow to Gatwick, Stansted or Luton on the same day?', 'Often yes, if there is enough time. You need to clear passport control and collect your bags at Heathrow, travel by road, then meet your next airline\'s arrival advice. Enter your times above to see whether it works.'),
        ('How long is the taxi from Heathrow to Gatwick?', 'See the table: drive times come from OpenStreetMap routing without traffic, so add a buffer for the M25 at busy times.')]
cbody = ('<h1>Heathrow Connection Planner: Connecting Flights and Transfers to Gatwick, Stansted, Luton and City</h1>'
         '<p class="lead">Landing at Heathrow and flying on? Enter your times to see whether your connection works, at Heathrow or from another London airport.</p>'
         + css3 + cform + cjs +
         '<h2>Taxi times from Heathrow to the other London airports</h2><table><thead><tr><th>Route</th><th>Road miles</th><th>Drive time without traffic</th><th>Saloon fare</th></tr></thead><tbody>' + atab + '</tbody></table>'
         '<p class="small">Road distances and drive times &copy; OpenStreetMap contributors, routed with OSRM. Fares are our fixed fares from, as on our route pages.</p>'
         '<h2>More on terminals and transfers</h2><ul><li>' + lk('/blog/heathrow-terminals-explained/', 'Heathrow terminals explained: T2 to T5 and moving between them') + '</li><li>'
         + lk('/blog/heathrow-to-gatwick-luton-stansted-transfer-guide/', 'Heathrow to Gatwick, Luton and Stansted: airport transfers') + '</li><li>' + lk('/blog/which-heathrow-terminal/', 'Which Heathrow terminal is my flight? Airline terminal finder') + '</li>'
         '<li><a href="/tools/heathrow-check-in-times/">Check-in times by airline</a></li><li><a href="/blog/self-connecting-at-heathrow/">Guide: self-connecting at Heathrow</a></li></ul>'
         + faq_html(cfaq) + '<p class="small">Planning allowances only. Heathrow, your airline and border officials can take longer on the day. Source for terminal transfers and connections: <a href="https://www.heathrow.com/connecting-flights" rel="noopener" target="_blank">Heathrow connecting flights</a>.</p>'
         + others('heathrow-connection-planner/'))
page('tools/heathrow-connection-planner/index.html', 'Heathrow Connection Time Calculator: Self-Transfer & Gatwick, Stansted, Luton',
     'Is your connection at Heathrow long enough? Plan self-connecting flights between terminals, or transfers from Heathrow to Gatwick, Stansted, Luton and London City by taxi.',
     CR + [('Connection planner', '/tools/heathrow-connection-planner/')], cbody, cfaq)
# ================= 2. airline baggage allowance =================
BG = json.load(open('/root/px/hltbags1228.json', encoding='utf-8'))
bform = ('<div class="box"><div class="row"><div><label for="ba">Airline</label><select id="ba">%s</select></div><div><label for="bc">Cabin or fare</label><select id="bc"></select></div></div>'
         '<div class="row"><div><label for="b1">Bag length (cm)</label><input id="b1" type="number" min="0" value="55"></div><div><label for="b2">Width (cm)</label><input id="b2" type="number" min="0" value="40"></div>'
         '<div><label for="b3">Depth (cm)</label><input id="b3" type="number" min="0" value="20"></div><div><label for="b4">Weight (kg)</label><input id="b4" type="number" min="0" step="0.5" value="8"></div></div>'
         '<div id="bout" class="out" aria-live="polite"></div></div>') % ''.join('<option value="%d">%s</option>' % (i, e(a['n'])) for i, a in enumerate(BG['airlines']))
bjs = '''<script>(function(){var B=%s,g=function(i){return document.getElementById(i)},o=g('bout');
function cabins(){var a=B[+g('ba').value];g('bc').innerHTML=a.cabins.map(function(c,i){return '<option value="'+i+'">'+c[0]+'</option>'}).join('')}
function fit(d,l){var x=d.slice().sort(function(p,q){return q-p}),y=l.slice().sort(function(p,q){return q-p});return x[0]<=y[0]&&x[1]<=y[1]&&x[2]<=y[2]}
function run(){var a=B[+g('ba').value],c=a.cabins[+g('bc').value]||a.cabins[0],d=[+g('b1').value||0,+g('b2').value||0,+g('b3').value||0],w=+g('b4').value||0,h='<table><thead><tr><th>Allowance</th><th>Limit</th><th>Your bag</th></tr></thead><tbody>';
c[1].forEach(function(b){var ok=fit(d,b[1]),okw=b[2]==null||w<=b[2];h+='<tr><td>'+b[0]+'</td><td>'+b[1].join(' x ')+'cm'+(b[2]?', '+b[2]+'kg':', no published weight limit')+'</td><td class="'+(ok&&okw?'yes':'no')+'">'+(ok&&okw?'Fits':(!ok?'Too big':'Too heavy'))+'</td></tr>'});
var hs=fit(d,[56,45,25]);h+='<tr><td>Heathrow security limit</td><td>56 x 45 x 25cm</td><td class="'+(hs?'yes':'no')+'">'+(hs?'Fits':'Too big')+'</td></tr></tbody></table><p class="small">'+c[2]+' <a href="'+a.src+'" rel="noopener" target="_blank">'+a.n+' baggage rules</a>.</p>';o.innerHTML=h}
g('ba').addEventListener('change',function(){cabins();run()});['bc','b1','b2','b3','b4'].forEach(function(x){g(x).addEventListener('input',run);g(x).addEventListener('change',run)});cabins();run()})();</script>''' % SAFE(json.dumps(BG['airlines'], ensure_ascii=False))
btab = ''.join('<tr><td><a href="%s" rel="noopener" target="_blank">%s</a></td><td>%s</td><td>%s</td></tr>' % (e(a['src']), e(a['n']), e(c[0]),
    '; '.join('%s %s cm%s' % (e(b[0]), ' x '.join(map(str, b[1])), (', %skg' % b[2]) if b[2] else '') for b in c[1])) for a in BG['airlines'] for c in a['cabins'])
bfaq = [('What size cabin bag can I take on British Airways?', 'A cabin bag up to 56 x 45 x 25cm plus a handbag or laptop bag up to 40 x 30 x 15cm, each up to 23kg, in every cabin.'),
        ('What is the Virgin Atlantic hand luggage allowance?', 'Economy and Premium: one cabin bag up to 56 x 36 x 23cm and 10kg. Upper Class: two bags, 16kg in total, no single bag over 12kg.'),
        ('What is the Emirates cabin bag weight limit in Economy?', 'One carry-on bag up to 55 x 38 x 22cm and 7kg. Premium Economy allows 10kg.'),
        ('Does Heathrow have its own hand luggage size limit?', BG['heathrow'] + ' Your airline\'s allowance may be smaller.'),
        ('Do wheels and handles count?', 'Yes. Airlines measure the whole bag, including wheels, handles and outside pockets.')]
bbody = ('<h1>Airline Baggage Allowance Checker for Heathrow: Will My Cabin Bag Fit?</h1>'
         '<p class="lead">Pick your airline, enter your bag size and weight, and see whether it fits the cabin allowance and Heathrow\'s security limit.</p>'
         + css3 + bform + bjs + '<h2>Cabin bag allowances by airline</h2><table><thead><tr><th>Airline</th><th>Cabin or fare</th><th>Cabin bags</th></tr></thead><tbody>' + btab + '</tbody></table>'
         '<p class="small">Checked on %s from each airline\'s own baggage page (linked). Allowances change and can depend on route and fare: your booking shows the one that applies to you.</p>' % e(BG['checked']) +
         '<h2>Next steps</h2><ul><li><a href="/tools/heathrow-hand-luggage-rules/">What you can take through Heathrow security, and what is banned</a></li><li><a href="/tools/heathrow-vehicle-size-checker/">Will your suitcases fit in the taxi?</a></li><li><a href="/tools/heathrow-check-in-times/">Check-in times by airline</a></li></ul>'
         + faq_html(bfaq) + others('heathrow-airline-baggage-allowance/'))
page('tools/heathrow-airline-baggage-allowance/index.html', 'Airline Hand Luggage Size Checker: BA, Virgin, Emirates & More',
     'Will your cabin bag fit? Hand luggage size and weight limits for British Airways, Virgin Atlantic, American, Delta, Aer Lingus, Lufthansa, Emirates and Qatar Airways at Heathrow.',
     CR + [('Airline baggage allowance', '/tools/heathrow-airline-baggage-allowance/')], bbody, bfaq)
# ================= 3. fare splitter (ride sharing for your group, MPV) =================
VEH = [{'k': k, 'l': LABEL[k], 'pax': CAP[k][0], 'bags': CAP[k][1]} for k in VORDER]
data = [{'n': d['n'], 'u': d['u'], 'p': [fare(d, k) for k in VORDER]} for d in DEST]
sform = ('<div class="box"><label for="sd">Journey between Heathrow and</label><input id="sd" list="sdl" placeholder="Start typing a town or London area" autocomplete="off"><datalist id="sdl">%s</datalist>'
         '<div class="row"><div><label for="sp">Passengers sharing</label><input id="sp" type="number" min="1" max="16" value="4"></div><div><label for="sb">Large suitcases</label><input id="sb" type="number" min="0" max="16" value="4"></div></div>'
         '<div id="sout" class="out" aria-live="polite"></div></div>') % ''.join('<option value="%s">' % e(d['n']) for d in DEST)
sjs = '''<script>(function(){var D=%s,V=%s,g=function(i){return document.getElementById(i)},o=g('sout');
function find(n){n=n.trim().toLowerCase();for(var i=0;i<D.length;i++)if(D[i].n.toLowerCase()===n)return D[i];return null}
function run(){var d=find(g('sd').value),p=Math.max(1,+g('sp').value||1),b=Math.max(0,+g('sb').value||0);if(!d){o.innerHTML=g('sd').value.length>2?'<p class="small">Pick a place from the list.</p>':'';return}
var opts=[];V.forEach(function(v,i){if(d.p[i]==null)return;if(v.pax>=p&&v.bags>=b)opts.push({l:v.l,f:d.p[i],n:1})});
if(!opts.length){V.forEach(function(v,i){V.forEach(function(w,j){if(j<i||d.p[i]==null||d.p[j]==null)return;if(v.pax+w.pax>=p&&v.bags+w.bags>=b)opts.push({l:v.l+' + '+w.l,f:d.p[i]+d.p[j],n:2})})})}
opts.sort(function(x,y){return x.f-y.f});if(!opts.length){o.innerHTML='<p>That group needs more than two vehicles: get a quote in the <a href="%s">booking form</a>.</p>';return}
var h='<table><thead><tr><th>Vehicle</th><th class="r">Fixed fare from</th><th class="r">Each of '+p+' pays</th></tr></thead><tbody>'+opts.slice(0,5).map(function(x,i){return '<tr'+(i===0?' style="font-weight:700"':'')+'><td>'+x.l+(i===0?' (best value)':'')+'</td><td class="r">&pound;'+x.f+'</td><td class="r">&pound;'+(x.f/p).toFixed(2)+'</td></tr>'}).join('')+'</tbody></table>';
o.innerHTML=h+'<p class="small">One-way fares from our <a href="'+d.u+'">'+d.n+' route page</a>. The fare is for the vehicle, so sharing it lowers the cost per person.</p><a class="btn" href="%s">Book for your group</a>'}
['sd','sp','sb'].forEach(function(x){g(x).addEventListener('input',run);g(x).addEventListener('change',run)});run()})();</script>''' % (
    SAFE(json.dumps(data, ensure_ascii=False)), SAFE(json.dumps(VEH)), e(BOOK), e(BOOK))
vt = ''.join('<tr><td>%s</td><td>%d</td><td>%d</td></tr>' % (e(v['l']), v['pax'], v['bags']) for v in VEH)
_w = BYN.get('westminster') or BYN.get('central london')
sfaq = [('How much is a taxi for 6 people from Heathrow?', ('An MPV takes up to %d passengers with %d large cases. For example, Heathrow to %s is from £%s in an MPV, which is about £%.2f each for six people. Enter your journey above for your exact fare.' % (CAP['mpv'][0], CAP['mpv'][1], _w['n'], fare(_w, 'mpv'), fare(_w, 'mpv') / 6.0)) if (_w and 'mpv' in CAP and fare(_w, 'mpv')) else 'An MPV or V-Class usually fits six people with luggage: enter your journey above to see the fare and the cost per person.'),
        ('Is it cheaper to share a taxi from Heathrow?', 'Yes for most groups: our fixed fare is per vehicle, so four people sharing a saloon each pay a quarter of the fare. Use the splitter above to compare vehicles for your group.'),
        ('When is an MPV better value than a saloon?', 'When your group or luggage is too big for a saloon. An MPV takes up to %d passengers and %d large cases, so a group of five or six with suitcases often pays less each in an MPV than in two saloons.' % (CAP['mpv'][0], CAP['mpv'][1]) if 'mpv' in CAP else 'When your group is too big for a saloon.'),
        ('Do you match me with other passengers?', 'No. Every booking is a private vehicle for you and the people you choose to travel with.'),
        ('What if our group is too big for one vehicle?', 'The splitter suggests two vehicles when one will not do. For larger groups, see our ' + ('group minibus guide' if has('/blog/group-travel-heathrow-minibus-guide/') else 'booking form') + '.')]
sbody = ('<h1>Heathrow Taxi Fare Splitter: Share the Cost of a Saloon, MPV or Minibus</h1>'
         '<p class="lead">Travelling with friends, family or colleagues? Enter your journey, how many of you are sharing and your suitcases to see the best-value vehicle and what each person pays.</p>'
         + sform + sjs + '<h2>Which vehicle fits your group?</h2><table><thead><tr><th>Vehicle</th><th>Passengers</th><th>Large cases</th></tr></thead><tbody>' + vt + '</tbody></table>'
         '<p>' + lk('/vehicles/', 'See our vehicles') + ' &middot; <a href="/tools/heathrow-vehicle-size-checker/">Vehicle size checker</a> &middot; ' + lk('/blog/group-travel-heathrow-minibus-guide/', 'Group travel: minibus vs taxi') + '</p>'
         + faq_html(sfaq) + others('heathrow-taxi-fare-splitter/'))
page('tools/heathrow-taxi-fare-splitter/index.html', 'Share a Heathrow Taxi: Fare Splitter for Saloon, MPV & Minibus',
     'Share a taxi to or from Heathrow: see the cost per person for a saloon, MPV, V-Class or minibus for your group, with fixed fares from our route pages.',
     CR + [('Fare splitter', '/tools/heathrow-taxi-fare-splitter/')], sbody, sfaq)
# ================= 4. day trips from Heathrow =================
TRIPS = [('Windsor', 'Windsor Castle, the Long Walk and Eton just across the river.'), ('Oxford', 'College quads, the Bodleian Library and the Radcliffe Camera.'),
         ('Hampton Court', 'Henry VIII\'s palace, its maze and riverside gardens.'), ('Richmond', 'Richmond Park\'s deer, the riverside and nearby Kew Gardens.'),
         ('Greenwich', 'The Royal Observatory, the meridian line and the Cutty Sark.'), ('Henley-on-Thames', 'Riverside walks in the home of the Henley Royal Regatta.'),
         ('Marlow', 'A Thames-side market town with river walks.'), ('Bicester', 'Bicester Village outlet shopping.'), ('Woodstock', 'Blenheim Palace and its parkland.'),
         ('Cambridge', 'King\'s College Chapel and punting on the Cam.'), ('Brighton', 'The seafront, Palace Pier and the Royal Pavilion.'), ('Bath', 'The Roman Baths, Bath Abbey and Georgian crescents.'),
         ('Salisbury', 'Salisbury Cathedral, with Stonehenge a short drive north.'), ('Amesbury', 'The nearest town to Stonehenge.'), ('Winchester', 'Winchester Cathedral and the Great Hall.'),
         ('Stratford-upon-Avon', 'Shakespeare\'s birthplace and the Royal Shakespeare Company theatres.'), ('Canterbury', 'Canterbury Cathedral and the medieval city.'),
         ('Warner Bros Studio Tour', 'The studio tour at Leavesden.'), ('Ascot', 'Ascot Racecourse.'), ('Bourton-on-the-Water', 'A Cotswold village on the River Windrush.'), ('Burford', 'A Cotswold market town.')]
trips = []
for n, blurb in TRIPS:
    d = BYN.get(n.lower()) or next((x for x in DEST if x['n'].lower().startswith(n.lower())), None)
    if d and fare(d, 'saloon'): trips.append((d, blurb))
print('day trips', len(trips), [d['n'] for d, b in trips])
trips.sort(key=lambda t: t[0]['mi'])
tcards = ''.join('<li><a href="%s"><strong>%s</strong></a><br>%s<br><span class="small">About %s road miles from Heathrow. One way from &pound;%d saloon%s.</span></li>' % (
    e(d['u']), e(d['n']), e(b), d['mi'], fare(d, 'saloon'), (', &pound;%d MPV' % fare(d, 'mpv')) if fare(d, 'mpv') else '') for d, b in trips)
tfaq = [('Can I leave Heathrow on a long layover?', 'Only if you are allowed to enter the UK: you pass through UK border control, and many visitors need a visa or an electronic travel authorisation (ETA). Check GOV.UK before you travel, and allow time to collect any bags and clear security again for your next flight.'),
        ('What is the closest day trip to Heathrow?', (trips[0][0]['n'] + ' is the closest in our list, about %s road miles away.' % trips[0][0]['mi']) if trips else 'Windsor is a popular short trip.'),
        ('How do I book a day trip by taxi?', 'Book one journey each way at the times you want, from Heathrow or your hotel. Fares are fixed when you book.'),
        ('Can a group share the cost?', 'Yes: the fare is per vehicle. Use the fare splitter to see what each person pays in a saloon, MPV or minibus.')]
tbody = ('<h1>Day Trips from Heathrow by Taxi: Sightseeing Near the Airport</h1>'
         '<p class="lead">Castles, colleges, palaces and the coast, all within a drive of Heathrow. Each trip shows road miles and our one-way fixed fare, so you can plan a layover, a stopover or a day out from an airport hotel.</p>'
         '<ul class="grid">' + tcards + '</ul>'
         '<p>' + lk('/blog/heathrow-to-windsor-day-trip/', 'Heathrow to Windsor: taxi vs train') + ' &middot; <a href="/tools/heathrow-taxi-fare-splitter/">Share the fare with your group</a> &middot; <a href="/tools/nearest-airport-to-london-attractions/">Closest airport to London attractions</a> &middot; <a href="/tools/heathrow-check-in-times/">Check-in times for your flight home</a></p>'
         + faq_html(tfaq) + others('day-trips-from-heathrow/'))
page('tools/day-trips-from-heathrow/index.html', 'Day Trips from Heathrow: Windsor, Oxford, Bath & Stonehenge by Taxi',
     'Day trips and sightseeing from Heathrow by taxi: Windsor, Oxford, Hampton Court, Bath, Stonehenge and more, with road miles and fixed one-way fares.',
     CR + [('Day trips from Heathrow', '/tools/day-trips-from-heathrow/')], tbody, tfaq)
# ================= write pages =================
for rel, url, html in PAGES:
    p = os.path.join(ROOT, rel)
    if os.path.exists(p) and MARK not in open(p, encoding='utf-8', errors='replace').read(): print('EXISTS-NOT-OURS', rel); continue
    print(('WRITE ' if APPLY else 'DRY   ') + url, len(html))
    if APPLY: os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(html)
# ================= 5. terminal finder inside the existing blog post =================
TD = json.load(open('/root/px/hltterminals1228.json', encoding='utf-8'))
M3 = '<!--hltterminalfinder1228-->'
fin = (M3 + '<section style="border:1px solid rgba(127,127,127,.3);border-radius:14px;padding:16px 18px;margin:18px 0">'
       '<h2 style="margin-top:0">Heathrow terminal finder</h2><label for="tfq" style="display:block;font-weight:600;margin-bottom:4px">Type your airline or where you are flying to</label>'
       '<input id="tfq" list="tfl" placeholder="For example Emirates, or New York" autocomplete="off" style="width:100%%;max-width:420px;padding:10px 12px;border:1px solid rgba(127,127,127,.45);border-radius:8px;font-size:1rem">'
       '<datalist id="tfl">%s</datalist><div id="tfo" aria-live="polite" style="margin-top:10px"></div>'
       '<p style="font-size:.88rem;opacity:.8">From Heathrow\'s own terminal finder, checked %s. Terminals can change: check with your airline before you travel. '
       '<a href="/tools/heathrow-connection-planner/">Connecting between terminals?</a></p></section>') % (''.join('<option value="%s">' % e(a) for a in sorted(TD['airlines'])), e(TD['checked']))
fjs = '''<script>(function(){var A=%s,q=document.getElementById('tfq'),o=document.getElementById('tfo');
function tl(t){var n=t.slice(1);return '<a href="/heathrow-terminal-'+n+'-taxi/">Terminal '+n+'</a>'}
function run(){var v=q.value.trim().toLowerCase();if(v.length<2){o.innerHTML='';return}var h=[];
Object.keys(A).forEach(function(a){if(a.toLowerCase().indexOf(v)>-1){var ts=Object.keys(A[a]);h.push('<p><strong>'+a+'</strong>: '+ts.map(tl).join(' and ')+(ts.length>1?'. It depends on the route: '+ts.map(function(t){return 'Terminal '+t.slice(1)+' for '+A[a][t].map(function(x){return x.split('|')[0]}).slice(0,12).join(', ')+(A[a][t].length>12?' and more':'')}).join('; '):'')+'</p>')}});
if(!h.length){Object.keys(A).forEach(function(a){Object.keys(A[a]).forEach(function(t){A[a][t].forEach(function(x){if(x.toLowerCase().indexOf(v)>-1&&h.length<12)h.push('<p>'+x.split('|')[0]+' with <strong>'+a+'</strong>: '+tl(t)+'</p>')})})})}
o.innerHTML=h.length?h.slice(0,12).join(''):'<p>No match. Check the spelling, or ask your airline.</p>'}
q.addEventListener('input',run);q.addEventListener('change',run)})();</script>''' % SAFE(json.dumps(TD['airlines'], ensure_ascii=False))
bp = os.path.join(ROOT, 'blog/which-heathrow-terminal/index.html')
if os.path.exists(bp):
    s = open(bp, encoding='utf-8', errors='replace').read()
    block = fin + fjs
    if M3 in s: s2 = re.sub(re.escape(M3) + r'<section.*?</script>', lambda m: block, s, count=1, flags=re.S)
    else:
        m = re.search(r'</h1>\s*(?:<p[^>]*>.*?</p>)?', s, re.S)
        s2 = s[:m.end()] + block + s[m.end():] if m else s
    if s2 != s:
        print('terminal finder -> blog/which-heathrow-terminal')
        if APPLY:
            b = os.path.join(BAK, 'blog__which-heathrow-terminal__index.html')
            if not os.path.exists(b): shutil.copy2(bp, b)
            open(bp, 'w', encoding='utf-8').write(s2)
    # report airline-terminal claims in the post text so they can be checked against the official data
    txt = re.sub(r'<script.*?</script>|<[^>]+>', ' ', s2.replace(block, ''), flags=re.S)
    for a, ts in TD['airlines'].items():
        for m in re.finditer(re.escape(a.split(' - ')[0]) + r'[^.]{0,80}?(?:Terminal|T)\s?([2-5])', txt):
            if 'T' + m.group(1) not in ts: print('CHECK blog claim:', a, '-> T' + m.group(1), 'official', '/'.join(ts))
if APPLY:
    f = os.path.join(ROOT, 'sitemap-tools1228.xml'); smi = os.path.join(ROOT, 'sitemap.xml'); s = open(smi, encoding='utf-8').read(); urls = [u for r, u, h in PAGES]
    if '<sitemapindex' in s:
        old = open(f).read() if os.path.exists(f) else ''; have = set(re.findall(r'<loc>([^<]+)</loc>', old)) | set(urls)
        open(f, 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % '\n'.join('<url><loc>%s</loc></url>' % u for u in sorted(have)))
    else:
        have = set(re.findall(r'<loc>([^<]+)</loc>', s)); s = s.replace('</urlset>', ''.join('<url><loc>%s</loc></url>\n' % u for u in urls if u not in have) + '</urlset>'); open(smi, 'w', encoding='utf-8').write(s)
print('hlttools3', 'APPLIED' if APPLY else 'DRY', len(PAGES))
