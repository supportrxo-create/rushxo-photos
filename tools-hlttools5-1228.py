#!/usr/bin/env python3
"""hlttools5-1228: 'Flying to Heathrow from...' finder on HLT
  /tools/flights-to-heathrow-from/   type the airport you fly from -> airlines flying direct to Heathrow (Heathrow's terminal finder data), the terminal you land at,
                                     then your transfer: fixed fares by vehicle to where you are going, pickup time and arrivals tick sheet links
Data: /root/px/hltterminals1228.json (Heathrow terminal finder, checked 28 Dec 2026). Usage: python3 hlttools5-1228.py [--apply]"""
import os, re, sys, json, collections
G = {'LIBONLY': True, '__name__': 'lib'}
try: exec(compile(open('/root/px/hlttools1228.py', encoding='utf-8').read(), 'hlttools1228', 'exec'), G)
except SystemExit: pass
APPLY = '--apply' in sys.argv
e, page, PAGES, faq_html, others, CR, BOOK, SAFE, ROOT, MARK, DEST, LABEL, CAP = (G[k] for k in ('e', 'page', 'PAGES', 'faq_html', 'others', 'CR', 'BOOK', 'SAFE', 'ROOT', 'MARK', 'DEST', 'LABEL', 'CAP'))
G['NEWTOOLS'].add('flights-to-heathrow-from/')
del PAGES[:]
TD = json.load(open('/root/px/hltterminals1228.json', encoding='utf-8'))
O = collections.defaultdict(list)          # origin -> [(airline, terminal)]
for a, ts in TD['airlines'].items():
    for t, lst in ts.items():
        for x in lst:
            o, _, c = x.partition('|'); O[(o, c)].append((a, t))
ORIG = sorted([{'o': o, 'c': c, 'f': sorted(set(v))} for (o, c), v in O.items()], key=lambda z: z['o'])
print('origins', len(ORIG))
BAGS = {'British Airways', 'Virgin Atlantic', 'American Airlines', 'Delta Air Lines', 'Aer Lingus', 'Lufthansa', 'Emirates', 'Qatar Airways'}
VORD = [k for k in ('saloon', 'mpv', 'exec', 'vclass', 'mini') if k in LABEL]
VEH = [{'l': LABEL[k], 'pax': CAP[k][0], 'bags': CAP[k][1]} for k in VORD]
DD = [{'n': d['n'], 'u': d['u'], 'p': [d['p'].get(k) for k in VORD]} for d in DEST]
form = ('<div class="box"><label for="fo">Which airport are you flying from?</label>'
        '<input id="fo" list="fol" placeholder="Type a city, airport code or country, e.g. Dubai, JFK, India" autocomplete="off"><datalist id="fol">%s</datalist>'
        '<div id="fr" aria-live="polite"></div>'
        '<label for="fd">Where are you going after you land?</label><input id="fd" list="fdl" placeholder="Start typing a town or London area" autocomplete="off"><datalist id="fdl">%s</datalist>'
        '<div class="row"><div><label for="fp">Passengers</label><input id="fp" type="number" min="1" max="16" value="2"></div><div><label for="fb">Large suitcases</label><input id="fb" type="number" min="0" max="16" value="2"></div></div>'
        '<div id="ft" class="out" aria-live="polite"></div></div>') % (''.join('<option value="%s">' % e(x['o'] + ', ' + x['c']) for x in ORIG), ''.join('<option value="%s">' % e(d['n']) for d in DEST))
js = '''<script>(function(){var O=__O__,D=__D__,V=__V__,B=__B__,g=function(i){return document.getElementById(i)},r=g('fr'),t=g('ft'),term=null;
function tl(x){var n=x.slice(1);return '<a href="/heathrow-terminal-'+n+'-taxi/">Terminal '+n+'</a>'}
function orig(){var v=g('fo').value.trim().toLowerCase();term=null;if(v.length<2){r.innerHTML='';fares();return}
var m=O.filter(function(x){return (x.o+', '+x.c).toLowerCase().indexOf(v)>-1});if(!m.length){var w=v.split(/[ ,]+/);m=O.filter(function(x){return w.some(function(k){return k.length>2&&(x.o+' '+x.c).toLowerCase().indexOf(k)>-1})})}
if(!m.length){r.innerHTML='<p>No direct flights to Heathrow from there in Heathrow\\'s list. You may fly in via another hub: try the <a href="/tools/heathrow-connection-planner/">connection planner</a>.</p>';fares();return}
var h='';m.slice(0,4).forEach(function(x){var ts={};x.f.forEach(function(p){(ts[p[1]]=ts[p[1]]||[]).push(p[0])});var k=Object.keys(ts);if(m.length===1||k.length===1)term=k[0];
h+='<div class="card" style="margin:12px 0"><strong>'+x.o+' to Heathrow</strong><span class="small"> ('+x.c+')</span><ul style="margin:8px 0 0;padding-left:18px">'+k.map(function(tt){return '<li>'+ts[tt].map(function(a){return a+(B.indexOf(a)>-1?' <a class="small" href="/tools/heathrow-airline-baggage-allowance/">bags</a>':'')}).join(', ')+': you land at '+tl(tt)+'</li>'}).join('')+'</ul>'
+(k.length>1?'<p class="small">Different airlines use different terminals: check the one on your booking.</p>':'')+'</div>'});
if(m.length>4)h+='<p class="small">'+(m.length-4)+' more matches: type more of the name.</p>';r.innerHTML=h+'<p class="small">Direct flights in Heathrow\\'s own terminal finder. Compare air fares on the airlines\\' websites; arrivals normally use the same terminal as the airline\\'s departures, but check your booking.</p>';fares()}
function fares(){var n=g('fd').value.trim().toLowerCase(),d=null;for(var i=0;i<D.length;i++)if(D[i].n.toLowerCase()===n)d=D[i];if(!d){t.innerHTML=term?'<p class="small">Add where you are going to see your fixed fare from '+tl(term)+'.</p>':'';return}
var p=Math.max(1,+g('fp').value||1),b=Math.max(0,+g('fb').value||0),best=null,rows='';V.forEach(function(v,i){if(d.p[i]==null)return;var ok=v.pax>=p&&v.bags>=b;if(ok&&(!best||d.p[i]<best.f))best={l:v.l,f:d.p[i]};rows+='<tr'+(ok?'':' style="opacity:.45"')+'><td>'+v.l+'</td><td class="r">&pound;'+d.p[i]+'</td><td>'+(ok?'Fits':'Too small')+'</td></tr>'});
t.innerHTML=(best?'<p><strong>Easiest and best value for your group:</strong> '+best.l+' from &pound;'+best.f+' to '+d.n+(term?' from '+tl(term):'')+', fixed when you book, with meet and greet and flight tracking.</p>':'<p>Your group needs more than one vehicle: see the <a href="/tools/heathrow-taxi-fare-splitter/">fare splitter</a>.</p>')
+'<table><thead><tr><th>Vehicle</th><th class="r">From</th><th>Your group</th></tr></thead><tbody>'+rows+'</tbody></table>'
+'<a class="btn" href="__BOOK__">Book your transfer</a><a class="btn alt" href="/tools/heathrow-pickup-time-calculator/">Pickup time after landing</a><a class="btn alt" href="/blog/heathrow-to-london-taxi-or-train/#taxi-vs-train">Taxi vs train</a>'}
['fo'].forEach(function(x){g(x).addEventListener('input',orig);g(x).addEventListener('change',orig)});['fd','fp','fb'].forEach(function(x){g(x).addEventListener('input',fares);g(x).addEventListener('change',fares)});orig()})();</script>'''
js = (js.replace('__O__', SAFE(json.dumps(ORIG, ensure_ascii=False))).replace('__D__', SAFE(json.dumps(DD, ensure_ascii=False))).replace('__V__', SAFE(json.dumps(VEH)))
        .replace('__B__', json.dumps(sorted(BAGS))).replace('__BOOK__', e(BOOK)))
cc = collections.Counter(x['c'] for x in ORIG)
ctab = '<table><thead><tr><th>Country</th><th>Airports with direct flights to Heathrow</th></tr></thead><tbody>' + ''.join(
    '<tr><td>%s</td><td>%s</td></tr>' % (e(c), e(', '.join(x['o'] for x in ORIG if x['c'] == c))) for c, n in sorted(cc.items(), key=lambda z: (-z[1], z[0]))[:25]) + '</tbody></table>'
faqs = [('Which airlines fly to Heathrow from my airport?', 'Type your airport above: the finder lists every airline in Heathrow\'s own terminal finder that flies direct between your airport and Heathrow, and the terminal each one uses.'),
        ('Which Heathrow terminal will I land at?', 'It depends on the airline, and occasionally the route. The finder shows the terminal for each airline; your booking has the final word.'),
        ('What is the easiest way from Heathrow to my hotel?', 'A pre-booked transfer: your driver tracks your flight, meets you in Arrivals and takes you door to door at a fixed fare. Add where you are going above to see the fare for your group.'),
        ('Can you find me the cheapest flight?', 'We do not sell flights. The finder shows who flies direct, so you can compare fares on the airlines\' own websites.')]
body = ('<h1>Flying to Heathrow from Abroad? Find Your Airline, Terminal and Transfer</h1>'
        '<p class="lead">Type the airport you are flying from to see which airlines fly direct to Heathrow and which terminal you will land at, then get the easiest, best-value transfer to where you are staying.</p>'
        + form + js + '<h2>Countries with the most direct routes to Heathrow</h2>' + ctab +
        '<p class="small">Route and terminal data from <a href="%s" rel="noopener" target="_blank">Heathrow\'s terminal finder</a>, checked %s. Transfer fares are our fixed fares from, as on our route pages.</p>' % (e(TD['src']), e(TD['checked'])) +
        '<p><a href="/tools/pre-book-heathrow-taxi-from-abroad/">Why pre-book from abroad</a> &middot; <a href="/tools/nearest-airport-to-london-attractions/">Closest airport to London attractions</a> &middot; <a href="/tools/heathrow-arrivals-checklist/">Arrivals tick sheet</a></p>'
        + faq_html(faqs) + others('flights-to-heathrow-from/'))
page('tools/flights-to-heathrow-from/index.html', 'Flights to Heathrow From Your Airport: Airlines, Terminal & Transfer',
     'Flying to London Heathrow from abroad? Type your departure airport to see which airlines fly direct, which terminal you land at, and the fixed fare for your transfer.',
     CR + [('Flights to Heathrow from', '/tools/flights-to-heathrow-from/')], body, faqs)
# link from the closest-airport tool (no duplication: that page answers venue -> airport)
np = os.path.join(ROOT, 'tools/nearest-airport-to-london-attractions/index.html'); M7 = '<!--fromabroad1228-->'
if os.path.exists(np):
    s = open(np, encoding='utf-8', errors='replace').read()
    if M7 not in s and '<h2' in s:
        i = s.index('<h2'); s2 = s[:i] + M7 + '<div class="box" style="margin:18px 0"><strong>Flying in from abroad?</strong> Type the airport you are flying from to see which airlines fly direct to Heathrow, your terminal and your transfer fare: <a href="/tools/flights-to-heathrow-from/">flights to Heathrow finder</a>.</div>' + s[i:]
        print('link -> nearest-airport tool')
        if APPLY: open(np, 'w', encoding='utf-8').write(s2)
for rel, url, html in PAGES:
    p = os.path.join(ROOT, rel)
    if os.path.exists(p) and MARK not in open(p, encoding='utf-8', errors='replace').read(): print('EXISTS-NOT-OURS', rel); continue
    print(('WRITE ' if APPLY else 'DRY   ') + url, len(html))
    if APPLY: os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(html)
if APPLY:
    f = os.path.join(ROOT, 'sitemap-tools1228.xml'); smi = os.path.join(ROOT, 'sitemap.xml'); s = open(smi, encoding='utf-8').read(); urls = [u for r, u, h in PAGES]
    if '<sitemapindex' in s:
        old = open(f).read() if os.path.exists(f) else ''; have = set(re.findall(r'<loc>([^<]+)</loc>', old)) | set(urls)
        open(f, 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % '\n'.join('<url><loc>%s</loc></url>' % u for u in sorted(have)))
    else:
        have = set(re.findall(r'<loc>([^<]+)</loc>', s)); s = s.replace('</urlset>', ''.join('<url><loc>%s</loc></url>\n' % u for u in urls if u not in have) + '</urlset>'); open(smi, 'w', encoding='utf-8').write(s)
print('hlttools5', 'APPLIED' if APPLY else 'DRY', len(PAGES))
