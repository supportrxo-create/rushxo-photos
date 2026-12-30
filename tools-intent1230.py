#!/usr/bin/env python3
# intent1230: GLT Travel Intent Router (user brief 2026-12-30).
# Front-door widget on the GLT homepage: one-sentence input + quick chips,
# keyword rules route to GLT's own pages only (no cross-domain), fallback asks
# clarifying chips, complex cases -> phone/booking. Marker gltintent1230.
import re, json, sys

APPLY = '--apply' in sys.argv
HOME = '/docker/getlondontransfer/html/index.html'

s = open(HOME, encoding='utf-8', errors='surrogateescape').read()

def find_href(pattern, fallback):
    m = re.search(r'href="(/[^"]*' + pattern + r'[^"]*)"', s)
    return m.group(1) if m else fallback

URL_STEPFREE = find_href('step-free', '/all-routes.html')
URL_CONTACT = find_href('contact', '/booking.html')

W = """<section id="gltintent1230" style="max-width:900px;margin:46px auto;padding:0 18px">
<style>
#gltintent1230 .ir{background:#f7f3e8;border-radius:18px;padding:28px 24px;box-shadow:0 6px 28px rgba(0,0,0,.25)}
#gltintent1230 h2{margin:0 0 4px;color:#101938;font-size:1.45rem}
#gltintent1230 .is{color:#5a5f70;margin:0 0 16px;font-size:.95rem}
#gltintent1230 .bar{display:flex;gap:8px}
#gltintent1230 .bar input{flex:1;border:2px solid #101938;border-radius:12px;padding:13px 14px;font-size:1rem;background:#fff;color:#101938}
#gltintent1230 .bar button{background:#101938;color:#f5b942;border:none;border-radius:12px;padding:13px 20px;font-weight:800;font-size:.98rem;cursor:pointer}
#gltintent1230 .chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
#gltintent1230 .chips button{background:#fff;border:1.5px solid #c9b98a;color:#101938;border-radius:999px;padding:8px 14px;font-size:.88rem;cursor:pointer}
#gltintent1230 .chips button:hover{border-color:#101938}
#gltintent1230 .res{display:none;margin-top:16px;background:#101938;border-radius:12px;padding:18px;color:#eef}
#gltintent1230 .res.show{display:block}
#gltintent1230 .res .rt{color:#f5b942;font-weight:800;font-size:1.05rem;margin:0 0 6px}
#gltintent1230 .res p{margin:0 0 10px;font-size:.93rem;line-height:1.55;color:#cfd4ea}
#gltintent1230 .res a{display:inline-block;background:#f5b942;color:#101938;font-weight:800;text-decoration:none;border-radius:9px;padding:11px 18px;font-size:.92rem;margin:0 8px 6px 0}
#gltintent1230 .res a.alt{background:transparent;color:#f5b942;border:1.5px solid #f5b942}
@media(max-width:560px){#gltintent1230 .bar{flex-direction:column}}
</style>
<div class="ir">
<h2>Tell us the trip &mdash; we'll point you at the right page</h2>
<p class="is">One sentence is enough: &ldquo;early flight from Gatwick with two kids&rdquo;, &ldquo;concert at the O2&rdquo;, &ldquo;is a black cab or an app cheaper&rdquo;&hellip;</p>
<div class="bar"><input id="ir-in" type="text" maxlength="140" placeholder="Describe your trip in one sentence&hellip;" aria-label="Describe your trip"><button id="ir-go">Point me</button></div>
<div class="chips">
<button data-k="airport">Going to an airport</button>
<button data-k="event">Going to an event</button>
<button data-k="late night">Travelling late at night</button>
<button data-k="compare cab app">Cab, app or pre-booked?</button>
<button data-k="family kids">Travelling with kids</button>
<button data-k="unsure">Not sure yet</button>
</div>
<div class="res" id="ir-res"></div>
</div>
<script>
(function(){
var R=[
{k:['event','concert','o2','wembley','stadium','excel','arena','gig','match','show','gala','conference'],t:'That sounds like an event run',p:'Our events planner covers corridors, drop-off points at the big venues, timings and the return pickup.',a:[['/london-events-transfers/','Open the events planner']]},
{k:['alone','solo','safe','safety','midnight','late','night','3am','2am','1am'],t:'Late or travelling alone?',p:'Run the pre-booking safety checklist first \\u2014 it takes a minute and covers how to verify the car, the driver and the booking.',a:[['/blog/solo-late-night-travel-safety-checklist.html','Open the safety checklist']]},
{k:['uber','bolt','freenow','app','black cab','blackcab','cab','minicab','cheaper','cheapest','compare','versus',' vs '],t:'Black cab, app or pre-booked?',p:'They are legally different services and each wins on different journeys. The decision tool sorts it in four questions \\u2014 wait times included.',a:[['/blog/black-cab-app-or-prebooked.html','Open the decision tool']]},
{k:['kids','child','children','baby','family','car seat','child seat','buggy','pram'],t:'Travelling as a family',p:'Child seats, buggies and luggage change the right answer. Start with the family transfers page \\u2014 child seats are available on request.',a:[['/airport-transfers-families-child-seats.html','Family transfers &amp; child seats']]},
{k:['wheelchair','step-free','step free','accessible','mobility','assistance'],t:'Step-free and assisted travel',p:'We cover step-free and limited-mobility transfers \\u2014 what to tell us when booking is on this page.',a:[['__STEPFREE__','Step-free transfers']]},
{k:['meet','greet','name board','arrivals','pickup point','pick-up point','meeting point'],t:'Airport meet &amp; greet',p:'The driver waits in arrivals with a name board, flight tracked, 60 minutes free airport waiting from the actual landing.',a:[['/airport-meet-and-greet.html','How meet &amp; greet works']]},
{k:['eurotunnel','folkestone','calais','channel tunnel'],t:'Eurotunnel run',p:'The Folkestone terminal guide covers timings, check-in and how the pickup works.',a:[['/blog/eurotunnel-folkestone-terminal-transfers/','Eurotunnel terminal guide']]},
{k:['amsterdam','schiphol'],t:'Amsterdam airport transfer',p:'We cover Schiphol transfers \\u2014 details here.',a:[['/amsterdam-airport-transfer.html','Amsterdam transfers']]},
{k:['paris','cdg','disneyland'],t:'Paris / CDG',p:'The Paris CDG to Disneyland guide covers that corridor door to door.',a:[['/blog/paris-cdg-to-disneyland-transfer-guide.html','Paris CDG guide']]},
{k:['cruise','ship','sailing','port','southampton','dover','tilbury','portsmouth'],t:'Cruise connection',p:'Tell us the ship and the sailing time and we plan the car around it \\u2014 fixed fare agreed before you travel.',a:[['/getlondontransfer-booking/','Get a fixed quote'],['tel:+442088889988','Call 020 8888 9988']]},
{k:['heathrow','gatwick','stansted','luton','city airport','southend','airport','flight','terminal','t5','t4','t3','t2'],t:'Airport transfer',p:'Fixed fares to and from all five London airports, flight tracked, driver in arrivals with a name board. Pick your airport here.',a:[['/london-airport-transfers.html','London airport transfers']]},
{k:['book','quote','price','fare','cost','how much'],t:'Straight to a price',p:'Quotes are free and take about a minute \\u2014 one fixed price for the whole car, confirmed in writing.',a:[['/getlondontransfer-booking/','Get a fixed price']]}
];
var inp=document.getElementById('ir-in'),res=document.getElementById('ir-res');
function route(q){
q=' '+q.toLowerCase()+' ';
var hits=[];
R.forEach(function(r){r.k.some(function(k){if(q.indexOf(k)>-1){hits.push(r);return true;}return false;});});
var out;
var complex=(q.match(/then|connect|and after|two airports|via /g)||[]).length>0&&hits.length>1;
if(complex){out={t:'That one deserves a human',p:'Multi-leg trips with luggage or kids are quicker to plan on the phone or WhatsApp \\u2014 tell us the whole journey and we will price it as one plan.',a:[['tel:+442088889988','Call 020 8888 9988'],['/getlondontransfer-booking/','Describe it in a booking']]};}
else if(hits.length)out=hits[0];
else if(q.indexOf('unsure')>-1||q.trim()==='')out=null;
else out={t:'Tell us a little more',p:'Where are you heading \\u2014 an airport, an event, a port? Or jump straight to a free quote; it takes about a minute.',a:[['/getlondontransfer-booking/','Get a free quote'],['__CONTACT__','Contact us']]};
if(!out){res.innerHTML='<p class="rt">No rush \\u2014 start with one of these</p><p>Most journeys start as one of: an airport run, an event, or a late-night trip. Tap a chip above, or get a free quote and describe it in your own words.</p><a href="/getlondontransfer-booking/">Get a free quote</a><a class="alt" href="__CONTACT__">Contact us</a>';}
else{res.innerHTML='<p class="rt">'+out.t+'</p><p>'+out.p+'</p>'+out.a.map(function(x,i){return '<a'+(i?' class="alt"':'')+' href="'+x[0]+'">'+x[1]+'</a>';}).join('');}
res.classList.add('show');
}
document.getElementById('ir-go').addEventListener('click',function(){route(inp.value);});
inp.addEventListener('keydown',function(e){if(e.key==='Enter')route(inp.value);});
document.querySelectorAll('#gltintent1230 .chips button').forEach(function(b){b.addEventListener('click',function(){inp.value='';route(b.dataset.k);});});
})();
</script>
</section>
"""

W = W.replace('__STEPFREE__', URL_STEPFREE).replace('__CONTACT__', URL_CONTACT)

s2 = re.sub(r'<section id="gltintent1230".*?</section>\s*', '', s, flags=re.S)
i = s2.find('</main>')
if i == -1:
    i = s2.find('<footer')
if i == -1:
    print('NO ANCHOR'); sys.exit(1)
out = s2[:i] + W + s2[i:]
if APPLY:
    open(HOME, 'w', encoding='utf-8', errors='surrogateescape').write(out)
    with open('/root/px/aud1230.jsonl', 'a') as L:
        L.write(json.dumps({'site': 'glt', 'path': HOME, 'marker': 'gltintent1230'}) + '\n')
print('stepfree=%s contact=%s page=%d bytes MODE=%s' % (URL_STEPFREE, URL_CONTACT, len(out), 'APPLIED' if APPLY else 'DRY-RUN'))
