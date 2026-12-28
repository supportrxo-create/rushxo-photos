#!/usr/bin/env python3
"""hlttools4-1228: accessibility, pets and pre-booking tools on HLT (facts from Heathrow, TfL, GOV.UK, City of London, checked 28 Dec 2026)
  /tools/heathrow-step-free-access/             terminal + transport mode + arriving/leaving -> step-free rating and step-by-step route
  /tools/flying-with-pets-heathrow/             pet arrival/departure checklist + Animal Reception Centre collection and taxi pickup timing
  /tools/pre-book-heathrow-taxi-from-abroad/    risk checker: what can go wrong without a booking, and what pre-booking fixes
Usage: python3 hlttools4-1228.py [--apply]"""
import os, re, sys, json
G = {'LIBONLY': True, '__name__': 'lib'}
try: exec(compile(open('/root/px/hlttools1228.py', encoding='utf-8').read(), 'hlttools1228', 'exec'), G)
except SystemExit: pass
APPLY = '--apply' in sys.argv
e, page, PAGES, faq_html, others, CR, BOOK, SAFE, ROOT, MARK = (G[k] for k in ('e', 'page', 'PAGES', 'faq_html', 'others', 'CR', 'BOOK', 'SAFE', 'ROOT', 'MARK'))
G['NEWTOOLS'].update({'heathrow-step-free-access/', 'flying-with-pets-heathrow/', 'pre-book-heathrow-taxi-from-abroad/'})
del PAGES[:]
HR = json.load(open('/root/px/hlthours1228.json', encoding='utf-8'))
def has(rel): return os.path.exists(os.path.join(ROOT, rel.strip('/'), 'index.html'))
CSS4 = ('<style>.ht1228 ul.tl{list-style:none;padding:0;margin:12px 0;counter-reset:s}.ht1228 ul.tl li{padding:10px 0 10px 40px;border-bottom:1px solid rgba(127,127,127,.25);position:relative}'
        '.ht1228 ul.tl li:before{counter-increment:s;content:counter(s);position:absolute;left:0;top:9px;width:28px;height:28px;border-radius:50%;background:#0b1d3b;color:#fff;text-align:center;line-height:28px;font-weight:700;font-size:.85rem}'
        '.ht1228 .pill{display:inline-block;padding:6px 12px;border-radius:999px;font-weight:700;margin:4px 0 8px}.ht1228 .g{background:#e6f4ea;color:#137333}.ht1228 .a{background:#fff4e0;color:#a15c00}.ht1228 .r{background:#fce8e6;color:#b3261e}'
        '.ht1228 .chk label{display:flex;gap:10px;align-items:flex-start;font-weight:500;padding:8px 0;border-bottom:1px dashed rgba(127,127,127,.3)}.ht1228 .chk input{width:22px;height:22px;min-height:0;flex:0 0 22px;margin-top:2px}'
        '.ht1228 .risk{border-left:4px solid #b3261e;padding:8px 12px;margin:10px 0;background:#fff8f7}.ht1228 .fix{border-left:4px solid #137333;padding:8px 12px;margin:10px 0;background:#f4fbf6}</style>')
# ================= A. step-free access =================
SF = {
 'taxi': {'n': 'Pre-booked taxi or car', 'r': 'g', 'rt': 'Step-free kerb to kerb',
   'arr': ['Collect any bags and go through Arrivals.', 'Meet your driver in the Arrivals hall (meet and greet), then go to the car at the terminal forecourt.', 'Tell us about wheelchairs, walking aids or a mobility scooter when you book, so we can confirm a suitable vehicle.'],
   'dep': ['Your driver drops you at the Departures forecourt of Terminal __T__.', 'Use a help point at the designated drop-off area if you need the assistance team to meet you there.', 'Blue Badge holders: check Heathrow\'s drop-off charge exemptions before you travel.'],
   'note': 'Licensed drivers must carry assistance dogs at no extra charge, and must give reasonable help to wheelchair users.'},
 'eliz': {'n': 'Elizabeth line', 'r': 'g', 'rt': 'Step-free from street to train at Heathrow',
   'arr': ['Follow signs to the Elizabeth line: __ST__.', 'Heathrow\'s Elizabeth line stations are step-free from street to train.', 'In central London, Paddington to Woolwich stations are also step-free from street to train; other stations need a boarding ramp, which staff provide.'],
   'dep': ['Board at a step-free station; ask staff for a ramp if your station needs one.', 'Get off at __ST__.', 'Use a help point in the station if you have booked assistance or need help to reach check-in.'],
   'note': 'All 41 Elizabeth line stations are step-free from street to platform (TfL).'},
 'hex': {'n': 'Heathrow Express', 'r': 'a', 'rt': 'Check with Heathrow Express',
   'arr': ['Heathrow Express calls at Terminals 2 & 3 and Terminal 5 only.', '__HX__', 'Ask Heathrow Express staff for help boarding; check access at Paddington before you travel.'],
   'dep': ['Board at London Paddington.', '__HX__', 'Use a help point at the station if you need the assistance team.'],
   'note': 'Paddington to Terminals 2 & 3 takes 15 minutes; Terminal 5 is about five minutes further.'},
 'picc': {'n': 'Piccadilly line (Tube)', 'r': 'a', 'rt': 'Step-free to the platform; there can be a step and gap to the train',
   'arr': ['Follow signs to the Underground: __ST__.', 'Heathrow\'s Underground stations are step-free to the platforms.', 'Many central London Tube stations are not step-free: check TfL\'s step-free Tube guide for your stop.'],
   'dep': ['Check that your starting station is step-free on TfL\'s step-free Tube guide.', 'Get off at __ST__ (half of Heathrow trains run to Terminal 5, the other half via Terminal 4).', 'Use a help point at the station if you need the assistance team.'],
   'note': 'TfL marks stations that are step-free from street to train with a blue wheelchair symbol, and street to platform with a white one.'},
 'bus': {'n': 'Bus or coach', 'r': 'a', 'rt': 'Check with your operator',
   'arr': ['Most coaches use the Central Bus Station at Terminals 2 & 3.', '__BUS__', 'Ask your coach operator in advance about wheelchair spaces or a lift.'],
   'dep': ['Some buses and coaches stop at every terminal; others only at the Central Bus Station (Terminals 2 & 3).', '__BUS__', 'Use a help point at the bus station if you need the assistance team.'],
   'note': 'Help points are in every official car park, designated drop-off point, and bus, train and Underground station.'}}
STN = {'2': 'Heathrow Terminals 2 & 3 station, a few minutes\' walk through the pedestrian subway', '3': 'Heathrow Terminals 2 & 3 station, a few minutes\' walk through the pedestrian subway',
       '4': 'Heathrow Terminal 4 station, below Terminal 4 Arrivals', '5': 'Heathrow Terminal 5 station, shared by Heathrow Express, Elizabeth line and Piccadilly line'}
sform = ('<div class="box"><div class="row"><div><label for="sft">Terminal</label><select id="sft"><option>2</option><option>3</option><option>4</option><option selected>5</option></select></div>'
         '<div><label for="sfm">How are you travelling?</label><select id="sfm">%s</select></div>'
         '<div><label for="sfd">Direction</label><select id="sfd"><option value="arr">Leaving Heathrow after landing</option><option value="dep">Getting to Heathrow for a flight</option></select></div>'
         '<div><label for="sfy">Day</label><select id="sfy"><option value="wk">Monday to Thursday</option><option value="fri">Friday</option><option value="sat">Saturday</option><option value="sun">Sunday</option></select></div></div>'
         '<div id="sfo" class="out" aria-live="polite"></div></div>') % ''.join('<option value="%s">%s</option>' % (k, e(v['n'])) for k, v in SF.items())
sjs = '''<script>(function(){var S=__SF__,N=__STN__,HR=__HR__,MK={taxi:'taxi',eliz:'eliz',hex:'hex',picc:'picc',bus:'n9'},g=function(i){return document.getElementById(i)},o=g('sfo');
function hours(k,t,d,dy){var m=HR[MK[k]];if(!m)return '';if(!m.out)return '<p><strong>Hours:</strong> '+m.info+'</p>';var tab=m[d==='arr'?'out':'in'][t];if(!tab)return '<p><strong>Hours:</strong> no '+m.n+' station at Terminal '+t+'.</p>';var x=tab[dy]||(dy==='fri'?tab.wk:null)||tab.wk,f=x[0]||'see timetable',l=x[1]||'see timetable';var h='<p><strong>'+(d==='arr'?'From Terminal '+t+' to central London':'From '+m.from+' to Terminal '+t)+':</strong> first '+f+', last '+l+(m.freq?'. '+m.freq:'')+'</p>';if(k==='picc'&&(dy==='fri'||dy==='sat'))h+='<p>'+(t==='4'?'Night Tube does not serve Terminal 4. ':m.night+' ')+'The N9 night bus runs every 30 minutes from Terminal 5 and the Central Bus Station.</p>';return h}
function run(){var t=g('sft').value,m=S[g('sfm').value],d=g('sfd').value,st=N[t],steps=m[d].map(function(x){
return x.replace('__T__',t).replace('__ST__',st).replace('__HX__',(t==='4'?'Terminal 4 has no Heathrow Express station: change to the free Elizabeth line shuttle at Terminals 2 & 3, or take the Elizabeth or Piccadilly line direct.':'Use '+st+'.')).replace('__BUS__',(t==='2'||t==='3'?'The Central Bus Station is next to Terminals 2 and 3.':'For Terminal '+t+', transfer free from the Central Bus Station using the rail shuttle from the Heathrow Express station.'))});
if(g('sfm').value==='hex'&&t==='4')m=Object.assign({},m,{r:'r',rt:'No Heathrow Express station at Terminal 4'});
o.innerHTML='<span class="pill '+m.r+'">'+m.rt+'</span>'+hours(g('sfm').value,t,d,g('sfy').value)+'<ul class="tl">'+steps.map(function(x){return '<li>'+x+'</li>'}).join('')+'</ul><p class="small">'+m.note+' Book help with your airline at least 48 hours before you fly.</p>'+(g('sfm').value!=='taxi'?'<p><strong>Door to door instead?</strong> A pre-booked car meets you in Arrivals and takes you from kerb to kerb.</p>':'')+'<a class="btn" href="__BOOK__">Book a pre-booked car</a>'}
['sft','sfm','sfd','sfy'].forEach(function(x){g(x).addEventListener('change',run)});var dd=new Date().getDay();g('sfy').value=dd===0?'sun':dd===6?'sat':dd===5?'fri':'wk';run()})();</script>'''
sjs = sjs.replace('__SF__', SAFE(json.dumps({k: {kk: (e(vv) if isinstance(vv, str) else [e(x) for x in vv]) for kk, vv in v.items()} for k, v in SF.items()}, ensure_ascii=False))).replace('__STN__', SAFE(json.dumps(STN))).replace('__HR__', SAFE(json.dumps(HR['modes'], ensure_ascii=False))).replace('__BOOK__', e(BOOK))
mat = '<table><thead><tr><th>Mode</th><th>T2</th><th>T3</th><th>T4</th><th>T5</th></tr></thead><tbody>' + ''.join('<tr><td>%s</td>%s</tr>' % (e(v['n']), ''.join(
    '<td>%s</td>' % ('No station' if k == 'hex' and t == '4' else {'g': 'Step-free', 'a': 'Check'}[v['r']]) for t in '2345')) for k, v in SF.items()) + '</tbody></table>'
def _hr(k, d, t):
    tab = HR['modes'][k].get(d, {}).get(t)
    if not tab: return 'No station'
    w, su = tab['wk'], tab['sun']
    f = lambda x: '%s to %s' % (x[0] or 'see timetable', x[1] or 'see timetable')
    return f(w) + ('<br><span class="small">Sun %s</span>' % f(su) if su != w else '')
hrs = ('<h2>First and last trains by terminal</h2><p>Monday to Friday times, with Sunday where different. Leaving Heathrow means trains to central London; going to Heathrow means trains from Paddington (Elizabeth line, Heathrow Express) or Green Park (Piccadilly line).</p>'
       '<table><thead><tr><th>Service</th><th>Step-free</th><th>T2 and T3</th><th>T4</th><th>T5</th></tr></thead><tbody>' + ''.join(
       '<tr><td>%s<br><span class="small">%s</span></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (e(HR['modes'][k]['n']), lab, e(HR['modes'][k]['sf']), _hr(k, d, '2'), _hr(k, d, '4'), _hr(k, d, '5'))
       for k in ('eliz', 'picc', 'hex') for d, lab in (('out', 'leaving Heathrow'), ('in', 'going to Heathrow'))) +
       '<tr><td>%s</td><td>%s</td><td colspan="3">%s</td></tr><tr><td>%s</td><td>%s</td><td colspan="3">%s</td></tr></tbody></table><p class="small">%s %s</p>' % (
       e(HR['modes']['n9']['n']), e(HR['modes']['n9']['sf']), e(HR['modes']['n9']['info']), e(HR['modes']['taxi']['n']), e(HR['modes']['taxi']['sf']), e(HR['modes']['taxi']['info']), e(HR['modes']['picc']['night']), e(HR['note'])))
sfaq = [('What is the first train from Heathrow to central London?', 'On weekdays the first Elizabeth line trains leave Terminal 5 at 05:15, Terminals 2 and 3 at 05:21 and Terminal 4 at 05:30, and the first Piccadilly line trains leave Terminal 4 at 05:02, Terminals 2 and 3 at 05:12 and Terminal 5 at 05:22. Sunday services start later.'),
        ('What time is the last train from Heathrow to central London?', 'The last Elizabeth line trains leave Terminals 2 and 3 at 00:12, Terminal 4 at 23:47 and Terminal 5 at 00:07. The last Heathrow Express leaves Terminal 5 at 23:57. On Friday and Saturday nights the Piccadilly line Night Tube runs all night, except at Terminal 4, and the N9 night bus runs every 30 minutes.'),
        ('Is Heathrow step-free?', 'Heathrow\'s Underground stations are step-free to the platforms, and its Elizabeth line stations are step-free from street to train. Help points are in every official car park, designated drop-off point, and bus, train and Underground station.'),
        ('How do I book assistance at Heathrow?', 'Tell your airline, tour operator or travel agent at least 48 hours before you travel. You can often do it when you book your ticket. If you have not booked, use a help point when you arrive.'),
        ('Which terminals does the Heathrow Express serve?', 'Terminals 2 & 3 and Terminal 5. For Terminal 4, take the Elizabeth line or Piccadilly line, or change at Terminals 2 & 3.'),
        ('What is the easiest step-free way from Heathrow to central London?', 'A pre-booked car is kerb to kerb. By rail, the Elizabeth line is step-free from street to train at Heathrow and between Paddington and Woolwich.'),
        ('Can I get help between terminals?', 'Yes. Accessible transport between terminals is available for passengers with reduced mobility; after Arrivals, an Assistance bus runs from the terminal forecourts.')]
sbody = ('<h1>Heathrow Step-Free Access Planner: Every Terminal by Taxi, Train, Tube and Coach</h1>'
         '<p class="lead">Pick your terminal and how you are travelling to see whether the route is step-free, with each step from the plane to your transport, or from home to check-in.</p>'
         + CSS4 + sform + sjs + '<h2>Step-free at a glance</h2>' + mat + hrs +
         '<h2>Before you travel</h2><ul><li>Book assistance with your airline at least 48 hours ahead.</li><li>A sunflower lanyard tells Heathrow colleagues you may need extra help or time.</li>'
         '<li>Allow extra time: Heathrow suggests about three hours through the airport if you use assistance.</li></ul><p>Read our <a href="/blog/heathrow-special-assistance-guide/">step-by-step guide to special assistance at Heathrow</a>.</p>'
         '<p>' + ' &middot; '.join(x for x in ['<a href="/tools/heathrow-connection-planner/">Connection planner</a>', '<a href="/blog/which-heathrow-terminal/">Which terminal?</a>',
                                             ('<a href="/blog/heathrow-taxi-with-children-child-seats/">Travelling with children</a>' if has('/blog/heathrow-taxi-with-children-child-seats/') else '')] if x) + '</p>'
         + faq_html(sfaq) + '<p class="small">Sources, checked 28 December 2026: Heathrow assistance and transport pages, TfL step-free access. Facilities can change; check before you travel.</p>' + others('heathrow-step-free-access/'))
page('tools/heathrow-step-free-access/index.html', 'Heathrow Step-Free Access: Wheelchair Routes by Terminal & Transport',
     'Step-free routes at Heathrow Terminals 2, 3, 4 and 5 by taxi, Elizabeth line, Heathrow Express, Piccadilly line and coach, with each step and where to get assistance.',
     CR + [('Step-free access', '/tools/heathrow-step-free-access/')], sbody, sfaq)
# ================= B. pets =================
pform = ('<div class="box"><div class="row"><div><label for="pd">Are you</label><select id="pd"><option value="in">Flying into Heathrow with a pet</option><option value="out">Flying out of Heathrow with a pet</option></select></div>'
         '<div><label for="pp">Pet</label><select id="pp"><option value="dog">Dog</option><option value="cat">Cat</option><option value="ferret">Ferret</option><option value="other">Another animal</option></select></div>'
         '<div><label for="pa">Recognised assistance dog?</label><select id="pa"><option value="0">No</option><option value="1">Yes</option></select></div></div>'
         '<div class="row"><div><label for="pl">Your flight lands at (arrivals)</label><input id="pl" type="time" value="10:00"></div></div>'
         '<div id="po" class="out" aria-live="polite"></div></div>')
pjs = '''<script>(function(){var g=function(i){return document.getElementById(i)},o=g('po');function hm(x){x=((x%1440)+1440)%1440;return('0'+Math.floor(x/60)).slice(-2)+':'+('0'+x%60).slice(-2)}
function run(){var d=g('pd').value,p=g('pp').value,a=g('pa').value==='1'&&p==='dog',h='',L=[];
if(p==='other'){o.innerHTML='<p>Animals other than dogs, cats and ferrets follow different rules, and you may need an import licence. Start with <a href="https://www.gov.uk/bring-pet-to-great-britain" rel="noopener" target="_blank">GOV.UK: bringing your pet to Great Britain</a>.</p><a class="btn" href="__BOOK__">Book your transfer</a>';return}
if(d==='in'){L.push(a?'A recognised assistance dog can travel in the aircraft cabin and on more routes than pets.':'Your pet must fly into Heathrow as manifest cargo in the hold, with an approved airline.');
L.push('Microchip first: it must go in before, or at the same time as, the rabies vaccination.');L.push('Rabies vaccination: wait at least 21 days after the first vaccination before travelling. Some countries also need a blood test.');
if(p==='dog')L.push('Tapeworm treatment from a vet, no less than 24 hours and no more than 5 days before you arrive (not needed from a few countries; check GOV.UK).');
L.push('Carry the right pet travel document for the country you are travelling from.');if(p==='dog')L.push('Banned dog breeds cannot enter Great Britain without a valid Certificate of Exemption.');
if(!a){var t=g('pl').value.split(':'),m=+t[0]*60+ +t[1];L.push('Collect your pet from the Heathrow Animal Reception Centre (Beacon Road, Hounslow TW6 3JF), not the terminal. Pets are usually ready within 2 to 4 hours of landing: from about '+hm(m+120)+' to '+hm(m+240)+'.');
L.push('Book your taxi pickup from the Animal Reception Centre for around '+hm(m+180)+', we carry pets, so just tell us the size of the travel crate when you book and we will send a vehicle with room for it.')}
else L.push('Your assistance dog stays with you through Arrivals. Licensed taxi and private hire drivers must carry assistance dogs at no extra charge.')}
else{L.push(a?'Ask your airline how to book your assistance dog in the cabin.':'Ask your airline or a pet shipper how your pet will fly and where to drop it off: it may not be the passenger terminal.');
L.push('Check the destination country\\'s rules and the GOV.UK guide to taking your pet abroad: you may need an animal health certificate.');L.push('We carry pets: book your taxi to the right drop-off point and tell us about your pet and crate when you book.')}
o.innerHTML='<ul class="tl">'+L.map(function(x){return '<li>'+x+'</li>'}).join('')+'</ul><a class="btn" href="__BOOK__">Book your transfer</a><a class="btn alt" href="https://www.gov.uk/bring-pet-to-great-britain" rel="noopener" target="_blank">GOV.UK pet travel rules</a>'}
['pd','pp','pa','pl'].forEach(function(x){g(x).addEventListener('change',run);g(x).addEventListener('input',run)});run()})();</script>'''.replace('__BOOK__', e(BOOK))
pfaq = [('Can my dog fly in the cabin into Heathrow?', 'Only a recognised assistance dog. Pets travelling to Heathrow must be booked as manifest cargo in the hold of the plane, with an approved airline.'),
        ('Where do I collect my pet at Heathrow?', 'At the Heathrow Animal Reception Centre, the live animal border control post run by the City of London Corporation, on Beacon Road, Hounslow TW6 3JF. Pets are on average ready to collect within 2 to 4 hours of arrival.'),
        ('What does my dog need to enter Great Britain?', 'A microchip, a rabies vaccination at least 21 days before travel (and a blood test from some countries), tapeworm treatment 24 hours to 5 days before arrival, and the right pet travel document. Check GOV.UK for your country.'),
        ('Will a taxi take my assistance dog?', 'Yes. Licensed taxi and private hire drivers must carry assistance dogs and cannot charge extra, unless they hold a medical exemption.'),
        ('Can I take my pet in a Heathrow taxi?', 'Yes, we carry pets. Tell us about your pet and its travel crate when you book, so we send a vehicle with enough room. Larger crates usually need an MPV or larger vehicle.')]
pbody = ('<h1>Flying with a Pet at Heathrow: Checklist, Animal Reception Centre and Taxi Pickup</h1>'
         '<p class="lead">Bringing a dog, cat or ferret into Heathrow, or flying out with one? Get a checklist for your trip and the right time to book your taxi from the Animal Reception Centre.</p>'
         + CSS4 + pform + pjs + faq_html(pfaq) +
         '<p class="small">Sources, checked 28 December 2026: GOV.UK bringing your pet to Great Britain and guide and assistance dogs; City of London Corporation, Heathrow Animal Reception Centre; TfL and the Equality Act 2010 on assistance dogs. Rules change: check GOV.UK before you travel.</p>'
         + '<p><a href="/tools/heathrow-taxi-fare-splitter/">Vehicle sizes and fares</a> &middot; <a href="/tools/heathrow-vehicle-size-checker/">Vehicle size checker</a></p>' + others('flying-with-pets-heathrow/'))
page('tools/flying-with-pets-heathrow/index.html', 'Flying into Heathrow with a Dog or Cat: Pet Checklist & Pickup',
     'Bringing a pet into Heathrow: microchip, rabies, tapeworm and documents, collecting from the Heathrow Animal Reception Centre, assistance dogs and booking a pet-friendly taxi pickup.',
     CR + [('Flying with pets', '/tools/flying-with-pets-heathrow/')], pbody, pfaq)
# ================= C. pre-book risk checker =================
RISKS = [
 ('night', 'I land late at night or very early in the morning', 'Fewer options when you land: the last Elizabeth line and Heathrow Express trains leave around midnight, and outside Friday and Saturday Night Tube hours the only public option is the N9 night bus every 30 minutes.', 'Your driver tracks your flight and waits for you, whatever time you land.'),
 ('first', 'It is my first time in London', 'Drivers who approach you in the terminal are touts. TfL says any minicab that is not booked through a licensed operator is illegal, unsafe and uninsured.', 'A booking with a licensed operator gives you a confirmation with the driver and vehicle details, and a meet and greet in Arrivals.'),
 ('data', 'I may have no mobile data when I land', 'Ride-hailing apps need data or Wi-Fi to work, and roaming can be expensive.', 'Everything is arranged before you fly: your driver is waiting with your name in Arrivals.'),
 ('group', 'We are 3 or more people, or have lots of luggage', 'The next car on the rank or in an app is whatever size turns up, so a large group may need two cars.', 'Choose the right vehicle in advance: saloon, MPV, V-Class or minibus.'),
 ('kids', 'I am travelling with children', 'Juggling children, bags and a queue after a long flight is hard work.', 'Ask about child seats when you book, and walk straight to your driver.'),
 ('budget', 'I need to know the price in advance', 'Black cab fares from the Heathrow rank are metered, so the final cost depends on traffic and time of day.', 'A fixed fare agreed when you book, whatever the traffic.'),
 ('far', 'I am going outside central London', 'Black cab drivers at Heathrow only have to accept journeys of up to 20 miles (or up to one hour within Greater London), so longer trips can be refused.', 'We cover towns and cities across the region at fixed fares.'),
 ('mob', 'Someone in my group has mobility needs', 'Walking to stations and changing trains with luggage and mobility aids takes time and effort.', 'Kerb-to-kerb travel: tell us about wheelchairs or walking aids when you book.')]
rform = '<div class="box chk"><p><strong>Tick everything that applies to your trip:</strong></p>' + ''.join(
    '<label><input type="checkbox" id="rk_%s"> %s</label>' % (k, e(t)) for k, t, r, f in RISKS) + '<div id="ro" class="out" aria-live="polite"></div></div>'
rjs = '''<script>(function(){var R=__R__,o=document.getElementById('ro');function run(){var on=R.filter(function(r){return document.getElementById('rk_'+r[0]).checked}),n=on.length;
var lv=n>=4?['r','High risk without a booking']:n>=2?['a','Medium risk without a booking']:['g','Lower risk, but still worth booking'];
var h='<span class="pill '+lv[0]+'">'+lv[1]+'</span>';if(!n)h+='<p>Even on an easy trip, TfL\\'s rule stands: only use a minicab booked through a licensed operator.</p>';
h+=on.map(function(r){return '<div class="risk"><strong>Without a booking:</strong> '+r[2]+'</div><div class="fix"><strong>Pre-booked:</strong> '+r[3]+'</div>'}).join('');
o.innerHTML=h+'<a class="btn" href="__BOOK__">Book your fixed-fare transfer now</a><a class="btn alt" href="/tools/heathrow-taxi-cost-calculator.html">See fares</a>'}
R.forEach(function(r){document.getElementById('rk_'+r[0]).addEventListener('change',run)});run()})();</script>'''.replace('__R__', SAFE(json.dumps([[k, t, e(r), e(f)] for k, t, r, f in RISKS], ensure_ascii=False))).replace('__BOOK__', e(BOOK))
rfaq = [('Is it safe to book a Heathrow taxi from abroad?', 'Yes, if you book with a licensed private hire operator. You get a booking confirmation with the details of your journey, and your driver meets you in Arrivals. Never get into a car that is not the one in your confirmation.'),
        ('Is it safe to take a minicab from Heathrow without booking?', 'No. TfL says any minicab that is not booked through a licensed minicab operator is illegal, unsafe and not insured, even if it has a TfL licence sticker or the driver approaches you.'),
        ('Can I just take a black cab from the Heathrow rank?', 'Yes, black cabs can be taken from the rank without booking. The fare is metered, so it depends on traffic, and drivers only have to accept journeys up to 20 miles from Heathrow, or up to one hour within Greater London.'),
        ('Why pre-book a Heathrow taxi from abroad?', 'You fly knowing how you will get to your hotel: a fixed fare agreed when you book, flight tracking, meet and greet in Arrivals and a vehicle sized for your group and luggage.'),
        ('How do I know my booked car is genuine?', 'A booking confirmation from a licensed operator includes the vehicle details. If the car or driver is not the one in your confirmation, do not get in.')]
rbody = ('<h1>Flying to Heathrow from Abroad? Why Pre-Book Your Taxi: Risk Checker</h1>'
         '<p class="lead">Tick what applies to your trip and see what can go wrong if you arrive without a booking, and how a pre-booked transfer solves it.</p>'
         + CSS4 + rform + rjs + '<h2>What to confirm when you book from abroad</h2><ul><li>Your flight number, so your driver can track your landing</li><li>Your terminal and where you will meet your driver</li>'
         '<li>Number of passengers, suitcases, child seats and any mobility aids</li><li>The full address you are going to</li><li>A phone number or email you can use in the UK, and the fixed fare</li></ul><h2>Pre-booked vs turning up</h2><table><thead><tr><th></th><th>Pre-booked transfer</th><th>Unbooked</th></tr></thead><tbody>'
         '<tr><td>Price</td><td>Fixed fare agreed when you book</td><td>Metered at the rank, or surge pricing in apps</td></tr><tr><td>Waiting</td><td>Driver tracks your flight and meets you</td><td>Queue at the rank or wait for an app car</td></tr>'
         '<tr><td>Vehicle size</td><td>Chosen for your group and luggage</td><td>Whatever arrives</td></tr><tr><td>Safety</td><td>Licensed operator, booking confirmation</td><td>Touts are illegal and uninsured</td></tr></tbody></table>'
         '<p><a href="/blog/heathrow-to-london-taxi-or-train/#taxi-vs-train">Taxi vs train calculator</a> &middot; <a href="/tools/heathrow-pickup-time-calculator/">Arrivals pickup time</a> &middot; <a href="/tools/heathrow-arrivals-checklist/">Arrivals tick sheet</a></p>'
         + faq_html(rfaq) + '<p class="small">Sources, checked 28 December 2026: TfL Safer Travel at Night and taxi and private hire guidance.</p>' + others('pre-book-heathrow-taxi-from-abroad/'))
page('tools/pre-book-heathrow-taxi-from-abroad/index.html', 'Arriving at Heathrow from Abroad: Why Pre-Book Your Taxi?',
     'Flying into Heathrow from overseas? Check the risks of arriving without a booking: touts, metered fares, no data, late arrivals and big groups, and how a fixed-fare pre-booked transfer helps.',
     CR + [('Why pre-book', '/tools/pre-book-heathrow-taxi-from-abroad/')], rbody, rfaq)
# ================= write =================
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
print('hlttools4', 'APPLIED' if APPLY else 'DRY', len(PAGES))
