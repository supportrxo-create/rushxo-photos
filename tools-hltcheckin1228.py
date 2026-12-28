#!/usr/bin/env python3
"""hltcheckin1228: Heathrow check-in times calculator on HLT.
  /tools/heathrow-check-in-times/   flight time + flight type (UK, Europe, transatlantic, other long-haul) + airline -> online check-in opens/closes,
                                    desks open, bag drop closes, Heathrow's arrive-by advice, link to the taxi pickup planner
Facts: Heathrow arrival advice + each airline's own check-in page (checked 28 Dec 2026), in our own words, with links.
Usage: python3 hltcheckin1228.py [--apply]   (needs /root/px/hlttools1228.py and /root/px/hltcheckin1228.json)"""
import os, re, sys, json
G = {'LIBONLY': True, '__name__': 'lib'}
try: exec(compile(open('/root/px/hlttools1228.py', encoding='utf-8').read(), 'hlttools1228', 'exec'), G)
except SystemExit: pass
APPLY = '--apply' in sys.argv
e, page, PAGES, ul, faq_html, others, CR, BOOK, SAFE, ROOT, DOM, MARK = (G[k] for k in ('e', 'page', 'PAGES', 'ul', 'faq_html', 'others', 'CR', 'BOOK', 'SAFE', 'ROOT', 'DOM', 'MARK'))
G['NEWTOOLS'].add('heathrow-check-in-times/')
del PAGES[:]
D = json.load(open('/root/px/hltcheckin1228.json', encoding='utf-8'))
TY, AL = D['types'], D['airlines']
REL = 'heathrow-check-in-times/'
css = '<style>.ht1228 .tl{list-style:none;padding:0;margin:12px 0}.ht1228 .tl li{display:flex;gap:14px;padding:9px 0;border-bottom:1px solid rgba(127,127,127,.25)}.ht1228 .tl b{min-width:120px}.ht1228 .tl .u{opacity:.7}</style>'
form = ('<div class="box"><div class="row"><div><label for="cft">Flight departure time</label><input id="cft" type="time" value="10:00"></div>'
        '<div><label for="cfd">Flight date (optional)</label><input id="cfd" type="date"></div></div>'
        '<div class="row"><div><label for="cty">Where are you flying?</label><select id="cty">%s</select></div>'
        '<div><label for="cal">Airline</label><select id="cal"><option value="">Another airline</option>%s</select></div></div>'
        '<div id="cout" class="out" aria-live="polite"></div></div>') % (
    ''.join('<option value="%s"%s>%s</option>' % (t[0], ' selected' if t[0] == 'eu' else '', e(t[1])) for t in TY),
    ''.join('<option value="%s">%s</option>' % (a['k'], e(a['n'])) for a in AL))
js = '''<script>(function(){var T=%s,A=%s,g=function(i){return document.getElementById(i)},o=g('cout');
function p2(n){return(n<10?'0':'')+n}
function at(dep,mins){var d=new Date(dep.getTime()-mins*60000);var s=p2(d.getHours())+':'+p2(d.getMinutes());
if(d.toDateString()!==dep.toDateString()){s+=' on '+d.toLocaleDateString('en-GB',{weekday:'short',day:'numeric',month:'short'})}return s}
function run(){var tv=g('cft').value;if(!tv){o.innerHTML='';return}var hm=tv.split(':'),dv=g('cfd').value,dep=dv?new Date(dv+'T00:00:00'):new Date(2027,0,13);
dep.setHours(+hm[0],+hm[1],0,0);var ty=null;for(var i=0;i<T.length;i++)if(T[i][0]===g('cty').value)ty=T[i];var al=null;for(var j=0;j<A.length;j++)if(A[j].k===g('cal').value)al=A[j];
var r=[],u='<span class="u">check your booking</span>';
if(al){r.push(['Online check-in opens',al.on?at(dep,al.on*60)+' ('+al.on+' hours before)':u]);
r.push(['Online check-in closes',al.onc?at(dep,al.onc)+' ('+al.onc+' minutes before)':u]);
if(al.desk)r.push(['Check-in desks open',at(dep,al.desk*60)+' ('+al.desk+' hours before)']);
var c=al.close[ty[0]];r.push(['Check-in and bag drop close',c?at(dep,c)+' ('+c+' minutes before)':u])}
r.push(['Be at Heathrow by','<strong>'+at(dep,ty[2])+'</strong> ('+(ty[2]/60)+' hours before, Heathrow\\'s advice)']);
var h='<ul class="tl">'+r.map(function(x){return '<li><b>'+x[0]+'</b><span>'+x[1]+'</span></li>'}).join('')+'</ul>';
h+='<p class="small">'+ty[3]+(al?' '+al.note:' Your airline sets its own check-in and bag drop deadlines: they are on your booking.')+'</p>';
h+='<a class="btn" href="/tools/when-to-leave-for-heathrow/#lft='+encodeURIComponent(tv)+'&lat='+ty[2]+'">Work out my taxi pickup time</a><a class="btn alt" href="%s">Book your Heathrow taxi</a>';
o.innerHTML=h}
['cft','cfd','cty','cal'].forEach(function(x){g(x).addEventListener('input',run);g(x).addEventListener('change',run)});run()})();</script>''' % (
    SAFE(json.dumps(TY, ensure_ascii=False)), SAFE(json.dumps([dict(a, note=e(a['note'])) for a in AL], ensure_ascii=False)), e(BOOK))
def mins(v): return ('%d min' % v) if v else 'see booking'
types_tab = '<table><thead><tr><th>Flight type</th><th>Be at Heathrow</th><th>Why</th></tr></thead><tbody>%s</tbody></table>' % ''.join(
    '<tr><td>%s</td><td>%d hours before</td><td>%s</td></tr>' % (e(t[1]), t[2] // 60, e(t[3])) for t in TY)
al_tab = ('<table><thead><tr><th>Airline</th><th>Online check-in opens</th><th>Online closes</th><th>Desks and bag drop close: Europe</th><th>Desks and bag drop close: long-haul</th></tr></thead><tbody>%s</tbody></table>') % ''.join(
    '<tr><td><a href="%s" rel="noopener" target="_blank">%s</a></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
        e(a['src']), e(a['n']), ('%d hours before' % a['on']) if a['on'] else 'see airline', mins(a['onc']), mins(a['close']['eu']), mins(a['close']['ta'] or a['close']['lh'])) for a in AL)
al_notes = ''.join('<h3>%s check-in at Heathrow</h3><p>%s</p>' % (e(a['n']), e(a['note'])) for a in AL)
faqs = [
 ('When does check-in close at Heathrow?', 'Each airline sets its own deadline. British Airways closes check-in and bag drop 45 minutes before short-haul flights and 60 minutes before long-haul flights at Heathrow. Virgin Atlantic closes desks and bag drop 60 minutes before departure. Your exact deadline is on your booking.'),
 ('How early should I get to Heathrow for a European flight?', 'Heathrow advises arriving 2 hours before flights within the UK or Europe. Your airline\'s bag drop usually closes 45 to 60 minutes before departure.'),
 ('How early should I get to Heathrow for a flight to the USA or Canada?', 'Heathrow advises arriving 3 hours before long-haul flights, and Delta suggests 3 hours for flights from outside the USA. Most transatlantic airlines close check-in at least 60 minutes before departure.'),
 ('How early should I get to Heathrow for a domestic flight?', 'Heathrow advises 2 hours before flights within the UK. British Airways closes check-in and bag drop 45 minutes before short-haul flights at Heathrow.'),
 ('How early should I get to Heathrow for a long-haul flight to Asia, the Middle East or Africa?', 'Heathrow advises 3 hours before long-haul flights. Emirates and Qatar Airways close online check-in 90 minutes before departure.'),
 ('When does online check-in open?', 'British Airways, Virgin Atlantic and American Airlines open online check-in 24 hours before departure, Lufthansa 30 hours before, and Emirates and Qatar Airways 48 hours before (Qatar Airways: 24 hours for US flights).'),
 ('I checked in online. Do I still need to beat the bag drop deadline?', 'Yes. Checking in online gives you a boarding pass, but bags still have to be dropped before the airline\'s check-in deadline. With hand luggage only and a boarding pass, BA passengers can go straight to security.'),
 ('Can I drop my bags the night before at Heathrow?', 'British Airways runs an overnight bag drop at Terminals 3 and 5 for early flights the next morning. Check BA\'s website for the times.')]
src = ''.join('<li><a href="%s" rel="noopener" target="_blank">%s</a></li>' % (u, e(n)) for n, u in D['sources']) + ''.join(
    '<li><a href="%s" rel="noopener" target="_blank">%s: check-in</a></li>' % (e(a['src']), e(a['n'])) for a in AL)
body = ('<h1>Heathrow Check-in Times: When to Check In for UK, European and Long-haul Flights</h1>'
        '<p class="lead">Enter your flight time, where you are flying and your airline to see when online check-in opens and closes, when bag drop closes and when to be at Heathrow. Then plan your taxi pickup from there.</p>'
        + css + form + js +
        '<h2>How early to get to Heathrow, by flight type</h2>' + types_tab +
        '<p>Not sure which terminal? Check with your airline, then see our <a href="/tools/heathrow-terminal-tick-sheets/">terminal tick sheets</a>.</p>'
        '<h2>Check-in times by airline at Heathrow</h2><p>Times are before scheduled departure. Where an airline does not publish one time for every airport, we say &ldquo;see booking&rdquo;: your booking or boarding pass shows the deadline for your flight.</p>'
        + al_tab + al_notes +
        '<h2>Plan the rest of your trip</h2><ul>'
        '<li><a href="/tools/when-to-leave-for-heathrow/">When to leave for Heathrow: taxi pickup time</a></li>'
        '<li><a href="/tools/heathrow-hand-luggage-rules/">Hand luggage rules and banned items</a></li>'
        '<li><a href="/tools/heathrow-departure-checklist/">Heathrow departure tick sheet</a></li>'
        '<li><a href="/tools/heathrow-taxi-cost-calculator.html">Heathrow taxi fare calculator</a></li></ul>'
        + faq_html(faqs) +
        '<h2>Sources</h2><p class="small">Checked on %s. Airlines change their deadlines, and the time on your booking always comes first.</p><ul>%s</ul>' % (e(D['checked']), src)
        + others(REL))
page('tools/' + REL + 'index.html', 'Heathrow Check-in Times: When Does Check-in Close? By Airline & Flight',
     'When to check in at Heathrow for UK, European, transatlantic and long-haul flights: online check-in, bag drop deadlines for BA, Virgin Atlantic, American, Emirates and more.',
     CR + [('Check-in times', '/tools/' + REL)], body, faqs)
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
print('hltcheckin1228', 'APPLIED' if APPLY else 'DRY', len(PAGES))
