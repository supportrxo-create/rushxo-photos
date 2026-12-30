#!/usr/bin/env python3
# aud1230: three demographically-targeted tools (user briefs 2026-12-30)
#  A) TOTG /europe/   - European departure persona planner (totgeu1230)
#  B) ATH late guide  - Late-arrival helper, hour strip + party chips (athlate1230)
#  C) GLT new page    - Black cab vs app vs pre-booked decision tool (gltmode1230)
# Facts only from each site's own published claims; no third-party prices;
# wait times = our published policies + hedged queue language.
import os, re, json, sys

APPLY = '--apply' in sys.argv
LOG = open('/root/px/aud1230.jsonl', 'a')

def logj(**kw):
    LOG.write(json.dumps(kw) + '\n'); LOG.flush()

def strip_marker(s, marker):
    return re.sub(r'<section id="' + marker + r'".*?</section>\s*', '', s, flags=re.S)

# ---------- A) TOTG Europe persona planner ----------
TOTG = '/var/www/taxionthego.co.uk/europe/index.html'
A = """<section id="totgeu1230" style="max-width:1060px;margin:40px auto;padding:0 18px;font-family:inherit">
<style>
#totgeu1230 .eub{background:#111;border:1px solid #2c2c2c;border-radius:16px;padding:26px 22px;color:#eee}
#totgeu1230 h2{margin:0 0 6px;font-size:1.5rem;color:#fff}
#totgeu1230 .sub{color:#bbb;margin:0 0 18px;font-size:.95rem}
#totgeu1230 .pills{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:18px}
#totgeu1230 .pill{border:1.5px solid #f7c948;background:transparent;color:#f7c948;border-radius:999px;padding:9px 16px;font-size:.92rem;cursor:pointer;font-weight:700}
#totgeu1230 .pill.on{background:#f7c948;color:#111}
#totgeu1230 .rail{display:grid;grid-template-columns:1fr 1fr;gap:14px}
#totgeu1230 .end{background:#1a1a1a;border:1px solid #333;border-radius:12px;padding:16px}
#totgeu1230 .end h3{margin:0 0 10px;font-size:1.02rem;color:#f7c948;display:flex;align-items:center;gap:8px}
#totgeu1230 .end ul{margin:0;padding-left:18px;color:#ddd;font-size:.93rem;line-height:1.55}
#totgeu1230 .watch{margin-top:14px;background:#201a07;border:1px solid #6e5a1a;border-radius:10px;padding:12px 14px;color:#f3e3ad;font-size:.9rem}
#totgeu1230 .cta{margin-top:16px;display:flex;gap:10px;flex-wrap:wrap}
#totgeu1230 .cta a{background:#f7c948;color:#111;font-weight:800;text-decoration:none;border-radius:10px;padding:12px 20px;font-size:.95rem}
#totgeu1230 .cta a.alt{background:transparent;color:#f7c948;border:1.5px solid #f7c948}
@media(max-width:700px){#totgeu1230 .rail{grid-template-columns:1fr}}
</style>
<div class="eub">
<h2>Who's travelling to Europe?</h2>
<p class="sub">Pick the trip that sounds like yours. The plan below covers both ends &mdash; the London leg and the arrival in Europe.</p>
<div class="pills" role="tablist">
<button class="pill on" data-p="fam">Family holiday</button>
<button class="pill" data-p="biz">Business trip</button>
<button class="pill" data-p="city">City break</button>
<button class="pill" data-p="grp">Group trip</button>
</div>
<div id="eu-panel"></div>
<div class="cta"><a href="/book/">Get a fixed quote</a><a class="alt" href="/routes/">See routes</a></div>
<div class="watch" style="margin-top:18px"><b>Who picks up where:</b> at Heathrow and Gatwick the ride-hailing apps (Uber, Bolt, FREENOW) collect from designated zones in the car parks &mdash; a signed walk from arrivals with your cases, with the car-park fee usually added to the fare. Black cabs queue at the rank outside. At St Pancras for the Eurostar there's a taxi rank, and apps pick up from nearby streets wherever the pin lands. A pre-booked driver is the one option that comes to you: arrivals hall or a named meeting point, name board in hand.</div>
</div>
<script>
(function(){
var D={
fam:{l:["One car sized for buggies, cases and the whole family &mdash; one fixed fare agreed before you travel.","Child seats differ country by country, so give each child's age and height when you book.","Early flight? The driver tracks it and the pickup is planned around it."],
e:["Book the arrival car at the same time with the same flight number &mdash; the pickup follows the real landing time.","Your driver meets you in the arrivals hall or at a named point, so no dragging children round a car park.","Dublin and Madrid are covered the same way as the London end."],
w:"Paris and Milan each have more than one airport (CDG &amp; Orly; Malpensa &amp; Linate). Copy the three-letter code from your ticket before booking."},
biz:{l:["Book with your flight number and the car is planned around it &mdash; if the flight moves, the pickup moves.","One fixed fare agreed up front &mdash; nothing to argue about on expenses.","Open round the clock, 7 days a week, booked by email or WhatsApp."],
e:["Frankfurt, Munich and the other covered cities work the same way: driver in arrivals or at a named point.","Use one flight number for both legs so the return pickup tracks the actual landing.","Quotes are free and take about a minute."],
w:"Meeting points differ by airport &mdash; check the named point in your confirmation before you land."},
city:{l:["Paris by train? The Eurostar runs from St Pancras to Gare du Nord, right in the centre &mdash; we cover the St Pancras leg door to door.","Flying may suit you better if you live near a London airport or are heading to the edge of Paris.","Compare the whole trip door to door &mdash; including check-in and the ride to your hotel."],
e:["Paris (CDG &amp; Orly) and Milan (Malpensa &amp; Linate) both covered &mdash; match the car to the airport on your ticket.","Driver meets you in the arrivals hall or at a named point.","Book both ends together with the same flight number."],
w:"Two-airport cities catch people out. The three-letter code on your ticket settles it: CDG, ORY, MXP or LIN."},
grp:{l:["One vehicle sized to the group and the luggage beats splitting into several cars.","The fare is per car, fixed and agreed before you travel.","Driver tracks the flight and waits if you are late."],
e:["Same group, same car logic at the far end &mdash; book it with the flight number.","Arrivals-hall or named-point meeting means nobody gets lost finding the car.","Madrid, Dublin, Frankfurt, Munich, Paris and Milan all covered."],
w:"Give the full headcount and the luggage when you book, so the vehicle actually fits everyone."}};
var P=document.getElementById('eu-panel');
function show(k){P.innerHTML='<div class="rail"><div class="end"><h3>London end</h3><ul><li>'+D[k].l.join('</li><li>')+'</li></ul></div><div class="end"><h3>Europe end</h3><ul><li>'+D[k].e.join('</li><li>')+'</li></ul></div></div><div class="watch"><b>Worth checking:</b> '+D[k].w+'</div>';}
document.querySelectorAll('#totgeu1230 .pill').forEach(function(b){b.addEventListener('click',function(){document.querySelectorAll('#totgeu1230 .pill').forEach(function(x){x.classList.remove('on')});b.classList.add('on');show(b.dataset.p);});});
show('fam');
})();
</script>
</section>
"""

# ---------- B) ATH late-arrival helper ----------
ATH = '/docker/airporttaxihire/site/guides/after-the-last-train-london-airports/index.html'
B = """<section id="athlate1230" style="max-width:860px;margin:36px auto;padding:0 16px">
<style>
#athlate1230 .lw{background:#141a26;border:1px solid #2a3348;border-radius:14px;padding:24px 20px;color:#e8ecf4}
#athlate1230 h2{margin:0 0 6px;font-size:1.35rem;color:#fff}
#athlate1230 .ls{color:#aab4c8;font-size:.92rem;margin:0 0 16px}
#athlate1230 .lbl{font-size:.8rem;letter-spacing:.08em;text-transform:uppercase;color:#8fa0bd;margin:14px 0 8px}
#athlate1230 .hrs{display:flex;gap:6px;flex-wrap:wrap}
#athlate1230 .hrs button{flex:1 1 70px;background:#1d2636;border:1px solid #33405c;color:#dfe6f3;border-radius:9px;padding:10px 4px;font-size:.95rem;cursor:pointer}
#athlate1230 .hrs button.on{background:#ff8c42;border-color:#ff8c42;color:#16100a;font-weight:800}
#athlate1230 .who{display:flex;gap:8px;flex-wrap:wrap}
#athlate1230 .who button{background:#1d2636;border:1px solid #33405c;color:#dfe6f3;border-radius:999px;padding:8px 14px;font-size:.9rem;cursor:pointer}
#athlate1230 .who button.on{background:#ff8c42;border-color:#ff8c42;color:#16100a;font-weight:700}
#athlate1230 .out{margin-top:16px;background:#0f1420;border-left:4px solid #ff8c42;border-radius:0 10px 10px 0;padding:14px 16px}
#athlate1230 .out p{margin:0 0 8px;font-size:.95rem;line-height:1.55}
#athlate1230 .out ul{margin:6px 0 0;padding-left:18px;font-size:.92rem;line-height:1.55;color:#cfd8e8}
#athlate1230 .cta{margin-top:14px;display:flex;gap:10px;flex-wrap:wrap}
#athlate1230 .cta a{background:#ff8c42;color:#16100a;font-weight:800;text-decoration:none;border-radius:9px;padding:11px 18px;font-size:.93rem}
#athlate1230 .cta a.alt{background:transparent;color:#ff8c42;border:1.5px solid #ff8c42}
</style>
<div class="lw">
<h2>What does your landing time mean?</h2>
<p class="ls">Pick when you land and who's travelling &mdash; this shows what you're likely walking into, and how a pre-booked car changes it.</p>
<div class="lbl">Scheduled landing</div>
<div class="hrs">
<button data-h="21" class="on">9pm</button><button data-h="22">10pm</button><button data-h="23">11pm</button><button data-h="0">Midnight</button><button data-h="1">1am</button><button data-h="2">2am+</button>
</div>
<div class="lbl">Who's travelling</div>
<div class="who">
<button data-w="solo" class="on">Solo</button><button data-w="pair">Couple</button><button data-w="fam">Family</button><button data-w="grp">Group of 5+</button>
</div>
<div class="out" id="lateout"></div>
<div class="cta"><a href="/booking/">Get a fixed price</a><a class="alt" href="tel:+442088889988">Call 020 8888 9988</a></div>
<div class="out" style="border-left-color:#33405c;margin-top:10px"><p style="margin:0;font-size:.9rem;color:#cfd8e8"><b style="color:#fff">Where each option actually picks up, late at night:</b> the ride-hailing apps (Uber, Bolt, FREENOW) collect at Heathrow and Gatwick from designated zones in the car parks &mdash; a signed walk from arrivals with your luggage, car-park fee usually added to the fare, never the forecourt. Black cabs work the rank outside arrivals at every London airport, and the queue moves at its own pace at 1am. A pre-booked driver is already inside the arrivals hall with a name board &mdash; the one option where the waiting is done by someone else.</p></div>
</div>
<script>
(function(){
var h=21,w='solo';
var HT={21:"<p><b>9pm scheduled is the classic trap.</b> On time, trains are usually still running. But a delay of an hour or two lands you right as the last services go &mdash; and a 9pm flight that slips is exactly how people end up stranded. A pre-booked pickup is tracked to the actual landing, so a delay changes nothing for you.</p>",
22:"<p><b>10pm is tight.</b> Make it through arrivals quickly and the railway may still get you home; lose time at the belt or the border and the last trains start going without you. Check the day's times before you fly &mdash; or take the gamble out of it with a car that's timed to your flight.</p>",
23:"<p><b>By 11pm the window is closing.</b> Last trains and many coaches go around now at most airports &mdash; check on the day, because late arrivals can also be switched between terminals. A pre-booked driver tracks the flight and waits in arrivals with a name board.</p>",
0:"<p><b>Midnight: assume the trains have gone.</b> What's left is usually a limited night service, an app queue with luggage, or the car you booked before you flew &mdash; price fixed, one price for the whole car, no night-time surge to worry about.</p>",
1:"<p><b>1am is driver-waiting-in-arrivals territory.</b> Night buses run on limited routes where they exist at all, and at that hour an app queue can be slow with prices that move. A pre-booked pickup was confirmed before you left &mdash; 60 minutes of free waiting is included on airport pickups, counted from when you actually land.</p>",
2:"<p><b>2am or later: book before you fly.</b> This is the hour when sorting transport on the spot is at its worst &mdash; and when a fixed price agreed in advance, a tracked flight and a driver holding a name board earn their keep. The 60 minutes' free airport waiting means even a slow bag or a border queue doesn't cost you.</p>"};
var WT={solo:["Keep your phone charged for the driver's meet-and-greet contact.","You're matched to a licensed operator with the car confirmed in writing before you fly."],
pair:["One fixed price for the whole car &mdash; not per person.","Give the flight number when booking so the pickup follows the real landing time."],
fam:["One car for the family, the buggy and the cases &mdash; the driver helps load.","Child seats are available on request; ask when you book.","Kids asleep on landing? The driver is in arrivals with a name board, not circling a car park."],
grp:["One car for the party and the luggage is usually simpler &mdash; and calmer &mdash; than splitting up late at night.","Give the full headcount and bags when booking so the vehicle fits everyone.","One fixed price for the whole car, agreed before you fly."]};
function r(){document.getElementById('lateout').innerHTML=HT[h]+'<ul><li>'+WT[w].join('</li><li>')+'</li></ul>';}
document.querySelectorAll('#athlate1230 .hrs button').forEach(function(b){b.addEventListener('click',function(){document.querySelectorAll('#athlate1230 .hrs button').forEach(function(x){x.classList.remove('on')});b.classList.add('on');h=parseInt(b.dataset.h,10);r();});});
document.querySelectorAll('#athlate1230 .who button').forEach(function(b){b.addEventListener('click',function(){document.querySelectorAll('#athlate1230 .who button').forEach(function(x){x.classList.remove('on')});b.classList.add('on');w=b.dataset.w;r();});});
r();
})();
</script>
</section>
"""

# ---------- C) GLT decision tool page ----------
GLT_SRC = '/docker/getlondontransfer/html/blog/solo-late-night-travel-safety-checklist.html'
GLT_DST = '/docker/getlondontransfer/html/blog/black-cab-app-or-prebooked.html'
GLT_SITEMAP = '/docker/getlondontransfer/html/sitemap.xml'
OLD_SLUG = 'solo-late-night-travel-safety-checklist'
NEW_SLUG = 'black-cab-app-or-prebooked'
OLD_TITLE = 'Travelling Alone or Late at Night: Pre-Booking Safety Checklist'
NEW_TITLE = 'Black Cab, App or Pre-Booked Car? Pick the Right Ride in London'
NEW_DESC = 'Black cabs, ride-hailing apps and pre-booked private hire are legally different services. Use this quick decision tool to match the right one to your London journey, with wait times explained.'
NEW_H1 = 'Black cab, app or pre-booked car? Pick the right ride for the journey'

GLT_BODY = """<p style="max-width:760px;margin:14px auto;padding:0 16px;color:#444;line-height:1.6">London effectively runs three kinds of taxi, and they are legally different things. A <b>black cab</b> is the only one you can hail in the street or pick up at a rank, with a TfL-regulated meter. <b>Ride-hailing apps</b> and <b>traditional minicabs</b> are both licensed private hire: they must be booked, never hailed. An app shows a price up front but that price moves with demand; a pre-booked car from a licensed operator is agreed as one fixed price for the whole car before you travel. None of the three is &ldquo;best&rdquo; &mdash; each wins on different journeys. Answer four questions and see which fits yours.</p>
<section id="gltmode1230" style="max-width:860px;margin:30px auto;padding:0 16px">
<style>
#gltmode1230 .mw{background:#fff;border:1px solid #e3e3ee;border-radius:14px;padding:24px 20px;box-shadow:0 2px 14px rgba(20,20,60,.07)}
#gltmode1230 h2{margin:0 0 4px;font-size:1.3rem;color:#13133a}
#gltmode1230 .ms{color:#667;font-size:.92rem;margin:0 0 16px}
#gltmode1230 .grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
#gltmode1230 label{display:block;font-size:.8rem;letter-spacing:.06em;text-transform:uppercase;color:#778;margin-bottom:5px}
#gltmode1230 select{width:100%;padding:10px;border:1.5px solid #ccd;border-radius:9px;font-size:.95rem;background:#fafaff;color:#222}
#gltmode1230 .vd{margin-top:18px;border-radius:12px;padding:18px;background:#13133a;color:#fff;display:none}
#gltmode1230 .vd.show{display:block}
#gltmode1230 .vd .m{font-size:1.2rem;font-weight:800;color:#e8b64c;margin:0 0 8px}
#gltmode1230 .vd ul{margin:0 0 10px;padding-left:18px;font-size:.93rem;line-height:1.55;color:#dde}
#gltmode1230 .vd .wt{background:rgba(232,182,76,.12);border:1px solid rgba(232,182,76,.4);border-radius:8px;padding:10px 12px;font-size:.9rem;color:#f3e2b5;margin-bottom:10px}
#gltmode1230 .vd a{display:inline-block;background:#e8b64c;color:#13133a;font-weight:800;text-decoration:none;border-radius:9px;padding:11px 18px;font-size:.93rem;margin-right:8px}
#gltmode1230 .vd a.alt{background:transparent;color:#e8b64c;border:1.5px solid #e8b64c}
@media(max-width:620px){#gltmode1230 .grid{grid-template-columns:1fr}}
</style>
<div class="mw">
<h2>Which ride fits this journey?</h2>
<p class="ms">Four questions. The answer explains itself &mdash; including who waits for whom.</p>
<div class="grid">
<div><label>When are you booking?</label><select id="gm-when"><option value="street">I need a car right now, in the street</option><option value="today">Later today</option><option value="adv" selected>In advance</option></select></div>
<div><label>How far?</label><select id="gm-dist"><option value="short">Short hop (under ~3 miles)</option><option value="mid">Across town</option><option value="long" selected>Long run or airport</option></select></div>
<div><label>What time of day?</label><select id="gm-time"><option value="peak">Peak hours or late night</option><option value="off" selected>Off-peak</option></select></div>
<div><label>Anything else?</label><select id="gm-need"><option value="none" selected>No special needs</option><option value="wheel">Wheelchair access</option><option value="lug">Group and luggage</option></select></div>
</div>
<div class="vd" id="gm-out"></div>
</div>
</section>
<div style="max-width:760px;margin:26px auto;padding:0 16px;color:#444;line-height:1.6">
<h2 style="color:#13133a;font-size:1.25rem">The honest comparison, including the waiting</h2>
<p><b>Black cab:</b> the only one you can flag down. TfL sets the meter, so there's no surge, and every licensed London black cab is wheelchair-accessible. At a rank you may queue, and how long varies with the hour.</p>
<p><b>App car:</b> you see a quote before you confirm, but the quote moves with demand and can climb sharply at busy times. After booking you wait for the car to reach you, and at airports you typically walk to a pickup zone where queues vary.</p>
<p><b>Pre-booked private hire (that's us):</b> the waiting flips around &mdash; the driver waits for you. Your fare is fixed and agreed when you book, one price for the whole car, airport pickups are flight-tracked, and the driver meets you in arrivals with a name board. Sixty minutes of free airport waiting is included, counted from the actual landing, with free cancellation or changes up to 24 hours before.</p>
<p>Short version: hailing now or needing a wheelchair, take the black cab. A quick off-peak hop, the meter often serves you well. Knowing your plans in advance &mdash; above all for airports &mdash; a pre-booked fixed fare means no surge, no queue and no doubt about the price.</p>
<h2 style="color:#13133a;font-size:1.25rem">Who picks up where &mdash; airports, stations, ports and the Eurostar</h2>
<p><b>Heathrow &amp; Gatwick:</b> the apps (Uber, Bolt, FREENOW) are not allowed to collect from the forecourt &mdash; they pick up from designated zones in the car parks, a signed walk from arrivals, and the car-park fee is usually added to your fare. Black cabs queue at the rank directly outside arrivals. A pre-booked driver meets you inside the arrivals hall with a name board.</p>
<p><b>Stansted, Luton, City and Southend:</b> the same pattern &mdash; apps collect from a designated pick-up area away from the terminal front (follow the app's walking directions), licensed taxi ranks sit by arrivals, and pre-booked drivers meet you inside.</p>
<p><b>Rail stations &amp; the Eurostar at St Pancras:</b> the big termini keep black-cab ranks; apps pick up from nearby streets wherever the pin lands, which on a one-way system can mean a walk. Pre-booked drivers wait at an agreed meeting point.</p>
<p><b>Cruise ports (Southampton, Dover, Tilbury, Portsmouth):</b> app coverage varies by port and by hour &mdash; check before you rely on it, especially on sailing days. Ports keep taxi ranks, and a pre-booked car is confirmed before you travel and meets you at the terminal.</p>
</div>
<script>
(function(){
function v(){
var w=document.getElementById('gm-when').value,d=document.getElementById('gm-dist').value,t=document.getElementById('gm-time').value,n=document.getElementById('gm-need').value;
var m,why=[],wt,cta='';
if(n==='wheel'){m='Black cab';why=['Every licensed London black cab is wheelchair-accessible \\u2014 it is a licensing requirement.','Regulated meter set by TfL, so the price does not surge.','Can be hailed, picked up at a rank, or booked through black-cab apps.'];wt='Waiting: at a rank or on-street it depends on the hour; ranks at stations and airports are usually the quickest find.';}
else if(w==='street'){m='Black cab';why=['Only black cabs may legally be hailed in the street or picked up at a rank \\u2014 every other car must be pre-booked.','TfL-regulated meter: no surge pricing, whatever the hour.','Drivers pass the Knowledge, so no waiting while a satnav thinks.'];wt='Waiting: whatever the queue at the rank is \\u2014 it varies by time and place.';}
else if(w==='adv'||d==='long'||n==='lug'){m='Pre-booked fixed fare';why=['One fixed price for the whole car, agreed in writing before you travel \\u2014 no surge, no meter anxiety.','Airport pickups are flight-tracked and the driver meets you in arrivals with a name board.','Cars sized for groups and luggage; child seats on request.','Licensed London private hire \\u2014 TfL operator licence 11588.'];wt='Waiting: the driver waits for you, not the other way round \\u2014 60 minutes free at airports from the actual landing, and free changes up to 24h before.';cta='<a href="/getlondontransfer-booking/">Get a fixed price</a><a class="alt" href="tel:+442088889988">Call 020 8888 9988</a>';}
else if(d==='short'&&t==='off'){m='Black cab (with the meter on your side)';why=['On short central hops off-peak, the regulated meter is often good value.','Hail it, rank it or app it \\u2014 no booking needed.','Bus-lane access helps on congested short runs.'];wt='Waiting: usually short at central ranks off-peak, but it varies.';}
else if(t==='peak'){m='Black cab now \\u2014 or pre-book next time';why=['At peak and late-night hours, app prices can climb steeply with demand; the black-cab meter does not surge.','If this journey repeats, a pre-booked fixed fare locks the price regardless of hour.'];wt='Waiting: ranks move at their own pace at night; a pre-booked driver would already be waiting for you.';cta='<a href="/getlondontransfer-booking/">Fix the price next time</a>';}
else{m='App car \\u2014 with eyes open';why=['Off-peak and mid-length, an app quote can be fair \\u2014 and you see it before confirming.','The quote moves with demand, so the same trip can cost more an hour later.','If you can plan even a few hours ahead, a pre-booked fixed fare removes that variable.'];wt='Waiting: you wait for the car to reach you, and airport pickup zones can queue \\u2014 times vary.';cta='<a class="alt" href="/getlondontransfer-booking/">Compare a fixed fare</a>';}
document.getElementById('gm-out').innerHTML='<p class="m">'+m+'</p><div class="wt">'+wt+'</div><ul><li>'+why.join('</li><li>')+'</li></ul>'+cta;
document.getElementById('gm-out').classList.add('show');
}
['gm-when','gm-dist','gm-time','gm-need'].forEach(function(i){document.getElementById(i).addEventListener('change',v);});
v();
})();
</script>
"""

# ---------- D) LT247 Luton night-transport decision wizard ----------
LT247 = '/docker/lutontaxi247/html/guides/luton-dart-or-taxi/index.html'
DW = """<section id="lt247night1230" style="max-width:820px;margin:34px auto;padding:0 14px">
<style>
#lt247night1230 .nw{background:#0e1f16;border:1px solid #1f3b2c;border-radius:14px;padding:24px 20px;color:#e7f2ea}
#lt247night1230 h2{margin:0 0 6px;font-size:1.3rem;color:#fff}
#lt247night1230 .ns{color:#a9c4b2;font-size:.92rem;margin:0 0 14px}
#lt247night1230 .dots{display:flex;gap:8px;margin-bottom:14px}
#lt247night1230 .dot{width:10px;height:10px;border-radius:50%;background:#2a4a38}
#lt247night1230 .dot.on{background:#7ed957}
#lt247night1230 .q{font-weight:700;margin:0 0 10px;font-size:1.02rem}
#lt247night1230 .opts{display:flex;flex-wrap:wrap;gap:8px}
#lt247night1230 .opts button{background:#15301f;border:1px solid #2f5a40;color:#dff0e4;border-radius:10px;padding:11px 14px;font-size:.93rem;cursor:pointer;flex:1 1 150px}
#lt247night1230 .opts button:hover{border-color:#7ed957}
#lt247night1230 .back{margin-top:12px;background:none;border:none;color:#8fb89d;font-size:.85rem;cursor:pointer;text-decoration:underline;padding:0}
#lt247night1230 .vd{background:#0a1710;border:1px solid #7ed957;border-radius:12px;padding:16px}
#lt247night1230 .vd .m{color:#7ed957;font-weight:800;font-size:1.1rem;margin:0 0 8px}
#lt247night1230 .vd p{margin:0 0 8px;font-size:.93rem;line-height:1.55}
#lt247night1230 .vd ul{margin:0 0 10px;padding-left:18px;font-size:.9rem;line-height:1.5;color:#cfe6d6}
#lt247night1230 .vd a{display:inline-block;background:#7ed957;color:#0a1710;font-weight:800;text-decoration:none;border-radius:9px;padding:11px 18px;font-size:.92rem}
</style>
<div class="nw">
<h2>Luton at night: train, coach or pre-booked car?</h2>
<p class="ns">Three questions. Remember the train stops at Luton Airport Parkway, not the airport &mdash; the DART shuttle covers the last stretch to the terminal.</p>
<div class="dots"><span class="dot on"></span><span class="dot"></span><span class="dot"></span></div>
<div id="nstep"></div>
</div>
<script>
(function(){
var a={};
var QS=[
{k:'when',q:'When do you need to be at the airport (or when do you land)?',o:[['dawn','Before 6am'],['early','6am\\u20139am'],['day','Daytime'],['night','Late-night arrival']]},
{k:'from',q:'Where are you starting?',o:[['tl','Near a Thameslink station'],['lon','Central London, not near one'],['bed','Luton, Bedfordshire or nearby'],['other','Somewhere else']]},
{k:'load',q:'Who and what is travelling?',o:[['light','Just me, travelling light'],['heavy','Heavy luggage'],['fam','Family with children'],['grp','Group']]}];
var el=document.getElementById('nstep'),step=0;
function dots(){var d=document.querySelectorAll('#lt247night1230 .dot');d.forEach(function(x,i){x.className='dot'+(i<=step?' on':'');});}
function ask(){var Q=QS[step];el.innerHTML='<p class="q">'+Q.q+'</p><div class="opts">'+Q.o.map(function(o){return '<button data-v="'+o[0]+'">'+o[1]+'</button>';}).join('')+'</div>'+(step>0?'<button class="back">&larr; back</button>':'');
el.querySelectorAll('.opts button').forEach(function(b){b.addEventListener('click',function(){a[QS[step].k]=b.dataset.v;step++;if(step<QS.length){dots();ask();}else{verdict();}});});
var bk=el.querySelector('.back');if(bk)bk.addEventListener('click',function(){step--;dots();ask();});}
function verdict(){
var m,why=[],note;
var night=(a.when==='dawn'||a.when==='night');
var heavy=(a.load!=='light');
if(a.from==='bed'){m='Pre-booked car, door to terminal';why=['From Luton and the villages the train does not solve the first mile anyway \\u2014 a pre-booked car is door to terminal in one move.','Fixed price agreed up front, 24 hours a day, flight tracked on pickups.'];note='Apps and ranks exist, but at 4am the car you booked yesterday beats the car you hope to find.';}
else if(night&&heavy){m='Pre-booked car \\u2014 with the coach as back-up';why=['In the small hours the railway runs a much thinner service, engineering works can swap trains for buses, and the DART transfer at Parkway is no fun with cases or sleeping children.','Coaches run through the night to the terminal door and take the luggage in the hold \\u2014 check the live timetable for your date.','A pre-booked car is the only one of the three that leaves when you choose, door to door, one fixed price for the car.'];note='Whatever you pick, decide before the night \\u2014 night options are not the moment to improvise.';}
else if(night){m='Coach or pre-booked car \\u2014 not the train';why=['Overnight the train drops to roughly one an hour at best and stops at Parkway, leaving the DART shuttle for the last stretch \\u2014 and engineering works can replace trains with buses exactly when you cannot afford it.','Coaches run through the night direct to the terminal \\u2014 check times for your date.','A pre-booked car leaves when you choose and is tracked to your flight.'];note='Travelling light you have options; the difference is whether you fit the timetable or it fits you.';}
else if(a.from==='tl'&&!heavy){m='Train + DART is a fair shout in daytime';why=['Near a Thameslink station, daytime, travelling light: the train is frequent and quick to Luton Airport Parkway, then the DART shuttle runs to the terminal.','Check for engineering works on your date \\u2014 weekend works swap trains for buses.','If the sums change (luggage, kids, dawn start), the fixed-price car wins back the advantage.'];note='The DART is a separate short hop with its own fare \\u2014 the train alone does not reach the terminal.';}
else{m='Coach for the budget, pre-booked car for the certainty';why=['Not near a Thameslink station, the train means a trek before the train before the DART \\u2014 three legs with luggage.','The coach is one vehicle to the terminal door \\u2014 check the timetable for your date.','A pre-booked car is door to door at the time you choose, one fixed price for the whole car, 24 hours a day.'];note='With children, a group or real luggage, fewer changes beats a cheaper headline almost every time.';}
el.innerHTML='<div class="vd"><p class="m">'+m+'</p><ul><li>'+why.join('</li><li>')+'</li></ul><p>'+note+'</p><p style="font-size:.88rem;color:#a9c4b2">At Luton the apps collect from a designated pick-up area away from the terminal front \\u2014 follow the app\\u2019s walking directions \\u2014 and the taxi rank sits by arrivals. A pre-booked driver meets you at the terminal.</p><a href="tel:+441234639882">Call 01234 639882 \\u2014 24 hours</a>&nbsp;&nbsp;<button class="back">start again</button></div>';
el.querySelector('.back').addEventListener('click',function(){a={};step=0;dots();ask();});}
ask();
})();
</script>
</section>
"""

results = []

# A) TOTG
s = open(TOTG, encoding='utf-8', errors='surrogateescape').read()
s2 = strip_marker(s, 'totgeu1230')
anchor = '<footer'
i = s2.find('</main>')
if i == -1:
    i = s2.find(anchor)
if i == -1:
    results.append('TOTG: NO ANCHOR')
else:
    out = s2[:i] + A + s2[i:]
    if APPLY:
        open(TOTG, 'w', encoding='utf-8', errors='surrogateescape').write(out)
    results.append('TOTG europe: tool inserted, page %d bytes' % len(out))
    logj(site='totg', path=TOTG, marker='totgeu1230')

# B) ATH
s = open(ATH, encoding='utf-8', errors='surrogateescape').read()
s2 = strip_marker(s, 'athlate1230')
i = s2.find('</main>')
if i == -1:
    i = s2.find('<footer')
if i == -1:
    results.append('ATH: NO ANCHOR')
else:
    out = s2[:i] + B + s2[i:]
    if APPLY:
        open(ATH, 'w', encoding='utf-8', errors='surrogateescape').write(out)
    results.append('ATH late guide: tool inserted, page %d bytes' % len(out))
    logj(site='ath', path=ATH, marker='athlate1230')

# D) LT247 night wizard
s = open(LT247, encoding='utf-8', errors='surrogateescape').read()
s2 = strip_marker(s, 'lt247night1230')
i = s2.find('</main>')
if i == -1:
    i = s2.find('<footer')
if i == -1:
    results.append('LT247: NO ANCHOR')
else:
    out = s2[:i] + DW + s2[i:]
    if APPLY:
        open(LT247, 'w', encoding='utf-8', errors='surrogateescape').write(out)
    results.append('LT247 dart guide: night wizard inserted, page %d bytes' % len(out))
    logj(site='lt247', path=LT247, marker='lt247night1230')

# C) GLT new page
s = open(GLT_SRC, encoding='utf-8', errors='surrogateescape').read()
mi = s.find('<main class="gb">')
si = s.find('<section id="gltsafe1230">')
se = s.find('</section>', si)
if mi == -1 or si == -1 or se == -1:
    results.append('GLT: shell anchors missing')
else:
    head_end = mi + len('<main class="gb">')
    page = s[:head_end] + '\n<h1 style="max-width:860px;margin:28px auto 0;padding:0 16px;color:#13133a">' + NEW_H1 + '</h1>\n' + GLT_BODY + s[se + len('</section>'):]
    page = page.replace(OLD_TITLE, NEW_TITLE)
    page = page.replace(OLD_SLUG, NEW_SLUG)
    # meta description swap: replace content of meta description if old one present
    page = re.sub(r'(<meta name="description" content=")[^"]*(")', r'\g<1>' + NEW_DESC + r'\g<2>', page, count=1)
    page = re.sub(r'(<meta property="og:description" content=")[^"]*(")', r'\g<1>' + NEW_DESC + r'\g<2>', page, count=1)
    if APPLY:
        open(GLT_DST, 'w', encoding='utf-8', errors='surrogateescape').write(page)
    results.append('GLT new page: %d bytes -> %s' % (len(page), GLT_DST))
    logj(site='glt', path=GLT_DST, marker='gltmode1230', created=True)
    # sitemap
    sm = open(GLT_SITEMAP, encoding='utf-8', errors='surrogateescape').read()
    url = 'https://getlondontransfer.co.uk/blog/' + NEW_SLUG + '.html'
    if url not in sm:
        entry = '<url><loc>' + url + '</loc><lastmod>2026-12-30</lastmod></url></urlset>'
        sm = sm.replace('</urlset>', entry, 1)
        if APPLY:
            open(GLT_SITEMAP, 'w', encoding='utf-8', errors='surrogateescape').write(sm)
        results.append('GLT sitemap: added')
    else:
        results.append('GLT sitemap: already present')

for r in results:
    print(r, flush=True)
print('MODE:', 'APPLIED' if APPLY else 'DRY-RUN', flush=True)
