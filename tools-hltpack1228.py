#!/usr/bin/env python3
"""hltpack1228: Heathrow hand luggage rules + banned items checker + packing tick sheet on HLT, and a Heathrow tools box on HLT route pages.
  /tools/heathrow-hand-luggage-rules/   item search (hand / hold / note), full tables by category, printable packing tick sheet, PDF
Facts: Heathrow hand baggage page, GOV.UK hand luggage restrictions, CAA Pack Right (checked 28 Dec 2026), in our own words, with links.
Usage: python3 hltpack1228.py [--apply]   (needs /root/px/hlttools1228.py and /root/px/hltpack1228.json)"""
import os, re, sys, json, shutil
G = {'LIBONLY': True, '__name__': 'lib'}
try: exec(compile(open('/root/px/hlttools1228.py', encoding='utf-8').read(), 'hlttools1228', 'exec'), G)
except SystemExit: pass
APPLY = '--apply' in sys.argv
e, page, PAGES, ul, faq_html, others, CR, BOOK, SAFE, ROOT, DOM, MARK, BAK, DEST = (G[k] for k in
    ('e', 'page', 'PAGES', 'ul', 'faq_html', 'others', 'CR', 'BOOK', 'SAFE', 'ROOT', 'DOM', 'MARK', 'BAK', 'DEST'))
G['NEWTOOLS'].add('heathrow-hand-luggage-rules/')
del PAGES[:]
D = json.load(open('/root/px/hltpack1228.json', encoding='utf-8'))
CATS, ITEMS = D['cats'], D['items']
LAB = {'yes': 'Yes', 'no': 'No', 'check': 'Check first'}
def has(rel): return os.path.exists(os.path.join(ROOT, rel, 'index.html'))
term = ' &middot; '.join('<a href="/heathrow-terminal-%d-taxi/">Terminal %d</a>' % (n, n) for n in (2, 3, 4, 5) if has('heathrow-terminal-%d-taxi' % n))
REL = 'heathrow-hand-luggage-rules/'
css = ('<style>.ht1228 .yes{color:#137333;font-weight:700}.ht1228 .no{color:#b3261e;font-weight:700}.ht1228 .check{color:#a15c00;font-weight:700}'
       '.ht1228 .verdict{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px;margin:12px 0}.ht1228 .verdict div{border:1px solid rgba(127,127,127,.3);border-radius:12px;padding:12px}'
       '.ht1228 .verdict b{display:block;font-size:1.3rem;margin-top:4px}.ht1228 .key{display:flex;flex-wrap:wrap;gap:14px;font-size:.92rem}</style>')
search = ('<div class="box"><label for="lq">Can I take it through Heathrow security?</label>'
          '<input id="lq" list="lql" placeholder="Type an item, for example power bank, lighter, scissors" autocomplete="off"><datalist id="lql">%s</datalist>'
          '<label for="lc">Or browse a category</label><select id="lc"><option value="">Choose a category</option>%s</select>'
          '<div id="lout" class="out" aria-live="polite"></div></div>') % (
    ''.join('<option value="%s">' % e(i[0]) for i in ITEMS), ''.join('<option value="%d">%s</option>' % (k, e(c)) for k, c in enumerate(CATS)))
js = '''<script>(function(){var I=%s,C=%s,L={yes:'Yes',no:'No',check:'Check first'},q=document.getElementById('lq'),c=document.getElementById('lc'),o=document.getElementById('lout');
function card(x){return '<h3>'+x[0]+'</h3><div class="verdict"><div>Hand luggage<b class="'+x[2]+'">'+L[x[2]]+'</b></div><div>Hold luggage<b class="'+x[3]+'">'+L[x[3]]+'</b></div></div><p>'+x[4]+'</p>'}
function run(){var v=q.value.trim().toLowerCase(),h='';if(v.length>1){var m=I.filter(function(x){return x[0].toLowerCase().indexOf(v)>-1});
if(!m.length){var w=v.split(/\\s+/);m=I.filter(function(x){return w.some(function(t){return t.length>2&&x[0].toLowerCase().indexOf(t)>-1})})}
h=m.length?m.slice(0,6).map(card).join(''):'<p class="small">Not in our list. Ask your airline, or check the official guidance linked at the end of this page. Security staff can refuse anything they consider unsafe.</p>'}
else if(c.value!==''){h='<h3>'+C[+c.value]+'</h3>'+I.filter(function(x){return x[1]==+c.value}).map(card).join('')}o.innerHTML=h}
q.addEventListener('input',function(){if(q.value)c.value='';run()});c.addEventListener('change',function(){if(c.value!=='')q.value='';run()});run()})();</script>''' % (
    SAFE(json.dumps([[i[0], i[1], i[2], i[3], e(i[4])] for i in ITEMS], ensure_ascii=False)), SAFE(json.dumps([e(c) for c in CATS], ensure_ascii=False)))
tables = ''.join('<h3>%s</h3><table><thead><tr><th>Item</th><th>Hand luggage</th><th>Hold luggage</th><th>Good to know</th></tr></thead><tbody>%s</tbody></table>' % (
    e(c), ''.join('<tr><td>%s</td><td class="%s">%s</td><td class="%s">%s</td><td>%s</td></tr>' % (e(i[0]), i[2], LAB[i[2]], i[3], LAB[i[3]], e(i[4])) for i in ITEMS if i[1] == k)) for k, c in enumerate(CATS))
pk = ''.join('<h3>%s</h3><ul class="tick">%s</ul>' % (e(t), ''.join('<li><label><input type="checkbox" data-k="p%d_%d">%s</label></li>' % (a, b, e(x)) for b, x in enumerate(xs))) for a, (t, xs) in enumerate(D['pack']))
pkjs = '''<script>(function(){var s=null;try{s=window.localStorage}catch(x){}var b=[].slice.call(document.querySelectorAll('#pack input[data-k]'));
b.forEach(function(x){try{x.checked=s&&s.getItem('pack1228_'+x.getAttribute('data-k'))==='1'}catch(y){}x.addEventListener('change',function(){try{s&&s.setItem('pack1228_'+x.getAttribute('data-k'),x.checked?'1':'0')}catch(y){}})});
document.getElementById('preset').addEventListener('click',function(){b.forEach(function(x){x.checked=false;try{s&&s.removeItem('pack1228_'+x.getAttribute('data-k'))}catch(y){}})})})();</script>'''
faqs = [
 ('What is the liquids limit at Heathrow?', 'At Heathrow Terminals 2, 3, 4 and 5 you can carry liquids, gels, pastes and aerosols in containers of up to 2 litres each in your hand luggage. They can stay inside your bag at security.'),
 ('Do I still need a clear plastic bag for liquids at Heathrow?', 'No. Heathrow\'s scanners let liquids stay in your cabin bag, so you do not need to bag them separately or take them out. Your return flight may be different.'),
 ('Do I need to take my laptop out at Heathrow security?', 'No. Laptops, tablets and other large electronics stay in your bag. Make sure they are charged, because a device that will not switch on may not be allowed on board.'),
 ('Can I take a power bank on a plane from Heathrow?', 'Yes, in your hand luggage only. Never pack a power bank or spare lithium batteries in checked luggage. Power banks over 100Wh need airline approval, and airlines may limit how many you take and when you can use them.'),
 ('Can I take a lighter through Heathrow security?', 'You can take one cigarette lighter per person and keep it on you, in a small plastic bag, for the whole flight. Lighters cannot go in hold luggage, and lighter fluid is banned.'),
 ('Can I take a water bottle through Heathrow security?', 'Drinks in containers up to 2 litres are allowed. A reusable metal or insulated bottle must be empty when you go through security; you can refill it afterwards.'),
 ('Can I take razors or scissors in hand luggage?', 'Disposable razors and scissors with blades up to 6cm are fine. Loose razor blades, box cutters and scissors or knives with blades over 6cm are not allowed in hand luggage.'),
 ('What is banned from both hand and hold luggage?', 'Explosives, fireworks and party poppers, ammunition, flammable gases and liquids, toxic or corrosive substances, industrial glue, lighter fluid, firelighters, and stun guns or incapacitating sprays.'),
 ('Are the liquid rules the same on my flight back to Heathrow?', 'Not always. The rules of the airport you fly from apply, and many airports still limit liquids to 100ml containers. Check before you pack for the return journey.'),
 ('How big can my hand luggage be at Heathrow?', 'Heathrow lets you take up to two pieces of hand baggage through security, each no larger than 56 x 45 x 25cm. Handbags, laptop bags and small backpacks count as one piece. Your airline\'s allowance may be smaller, so check it too.')]
src = ''.join('<li><a href="%s" rel="noopener" target="_blank">%s</a></li>' % (u, e(n)) for n, u in D['sources'])
body = ('<h1>What Can I Take Through Heathrow Security? Hand Luggage Rules and Banned Items</h1>'
        '<p class="lead">Search any item to see whether it can go in your hand luggage or your hold bag at Heathrow, then tick off our packing list before your taxi arrives.</p>'
        + css + search + js +
        '<div class="box"><strong>Heathrow security at a glance</strong><ul>'
        '<li>Liquids in containers up to <strong>2 litres</strong> each, at all four terminals. They stay in your bag.</li>'
        '<li>Laptops and tablets stay in your bag too. Charge them before you travel.</li>'
        '<li>Up to <strong>two pieces</strong> of hand baggage through security, each up to 56 x 45 x 25cm.</li>'
        '<li>Power banks, spare batteries and vapes go in the cabin, never in the hold.</li>'
        '<li>One lighter per person, kept on you.</li>'
        '<li>Your return flight follows the rules of the airport you fly back from.</li></ul></div>'
        '<div class="key small"><span><span class="yes">Yes</span>: allowed</span><span><span class="no">No</span>: not allowed</span><span><span class="check">Check first</span>: conditions apply, ask your airline or the airport</span></div>'
        '<h2>Heathrow hand luggage and hold luggage rules, item by item</h2>' + tables +
        '<h2 id="pack-list">What to take: Heathrow packing tick sheet</h2><p>Tick items as you pack. Your ticks stay on this device.</p>'
        '<div id="pack">' + pk + '</div><p class="noprint"><button class="btn" type="button" onclick="window.print()">Print this tick sheet</button>'
        '<button class="btn alt" type="button" id="preset">Clear ticks</button></p>' + pkjs +
        '<h2>Plan the rest of your trip</h2><ul>'
        '<li><a href="/tools/heathrow-check-in-times/">Check-in times by airline</a></li><li><a href="/blog/heathrow-2-litre-liquids-rule/">Guide: the 2 litre liquids rule explained</a></li>'
        '<li><a href="/tools/when-to-leave-for-heathrow/">How early to get to Heathrow</a> and <a href="/tools/heathrow-departure-checklist/">the departure tick sheet</a></li>'
        '<li><a href="/tools/heathrow-vehicle-size-checker/">Will your suitcases fit? Taxi size checker</a></li>'
        '<li><a href="/tools/heathrow-terminal-tick-sheets/">Terminal tick sheets</a>' + (' and taxi guides for ' + term if term else '') + '</li>'
        '<li><a href="/tools/heathrow-taxi-cost-calculator.html">Heathrow taxi fare calculator</a></li></ul>'
        '<p class="noprint"><a class="btn" href="%s">Book your Heathrow taxi</a></p>' % e(BOOK) +
        faq_html(faqs) +
        '<h2>Sources</h2><p class="small">Checked on %s against the official guidance below. Rules can change, and security staff can refuse any item they consider unsafe, so check with your airline and these pages before you fly.</p><ul>%s</ul>' % (e(D['checked']), src)
        + others(REL))
page('tools/' + REL + 'index.html', 'Heathrow Hand Luggage Rules: 2 Litre Liquids & Banned Items Checker',
     'What can you take through Heathrow security? Search any item for hand and hold luggage rules: 2 litre liquids, power banks, lighters, razors and banned items. Free packing tick sheet.',
     CR + [('Hand luggage rules', '/tools/' + REL)], body, faqs)
for rel, url, html in PAGES:
    p = os.path.join(ROOT, rel)
    if os.path.exists(p) and MARK not in open(p, encoding='utf-8', errors='replace').read(): print('EXISTS-NOT-OURS', rel); continue
    print(('WRITE ' if APPLY else 'DRY   ') + url, len(html))
    if APPLY: os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(html)
# ---- Heathrow tools box on HLT route pages (own site only; one box per page; backup first)
M2 = '<!--hlttoolsbox1228-->'
BOX = (M2 + '<section style="max-width:1060px;margin:24px auto;padding:16px 20px;border:1px solid rgba(127,127,127,.3);border-radius:14px;line-height:1.7">'
       '<strong>Plan your Heathrow journey:</strong> <a href="/tools/heathrow-taxi-cost-calculator.html">fare calculator</a> &middot; <a href="/tools/when-to-leave-for-heathrow/">when to leave</a> &middot; '
       '<a href="/tools/heathrow-pickup-time-calculator/">arrivals pickup time</a> &middot; <a href="/tools/heathrow-hand-luggage-rules/">hand luggage rules</a> &middot; <a href="/tools/heathrow-check-in-times/">check-in times</a> &middot; <a href="/blog/which-heathrow-terminal/">which terminal</a> &middot; <a href="/tools/heathrow-connection-planner/">connections</a> &middot; <a href="/tools/heathrow-taxi-fare-splitter/">share the fare</a> &middot; '
       '<a href="/tools/heathrow-terminal-tick-sheets/">terminal tick sheets</a> &middot; <a href="/tools/heathrow-vehicle-size-checker/">vehicle size checker</a> &middot; <a href="/tools/">all tools</a></section>')
n = 0; bdir = os.path.join(BAK, 'routebox'); os.makedirs(bdir, exist_ok=True)
for d in DEST:
    p = os.path.join(ROOT, d['u'].strip('/'), 'index.html')
    if not os.path.exists(p): continue
    s = open(p, encoding='utf-8', errors='replace').read()
    if '</main>' not in s: continue
    if M2 in s: s2 = re.sub(re.escape(M2) + r'<section.*?</section>', lambda m: BOX, s, count=1, flags=re.S)
    else: i = s.rfind('</main>'); s2 = s[:i] + BOX + s[i:]
    if s2 == s: continue
    n += 1
    if APPLY:
        b = os.path.join(bdir, d['u'].strip('/').replace('/', '__') + '.html')
        if not os.path.exists(b): shutil.copy2(p, b)
        open(p, 'w', encoding='utf-8').write(s2)
print('route pages with tools box', n)
if APPLY:
    f = os.path.join(ROOT, 'sitemap-tools1228.xml'); smi = os.path.join(ROOT, 'sitemap.xml'); s = open(smi, encoding='utf-8').read(); urls = [u for r, u, h in PAGES]
    if '<sitemapindex' in s:
        old = open(f).read() if os.path.exists(f) else ''; have = set(re.findall(r'<loc>([^<]+)</loc>', old)) | set(urls)
        open(f, 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % '\n'.join('<url><loc>%s</loc></url>' % u for u in sorted(have)))
    else:
        have = set(re.findall(r'<loc>([^<]+)</loc>', s)); s = s.replace('</urlset>', ''.join('<url><loc>%s</loc></url>\n' % u for u in urls if u not in have) + '</urlset>'); open(smi, 'w', encoding='utf-8').write(s)
print('hltpack1228', 'APPLIED' if APPLY else 'DRY', len(PAGES))
