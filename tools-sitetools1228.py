#!/usr/bin/env python3
"""Distinct tools per site, cloned into each site's own shell. [--apply]"""
import os,re,sys
APPLY='--apply' in sys.argv
SITES={
 'rushxo':dict(root='/var/www/rushxo.co.uk',donor='heathrow-to-mayfair-hotels-taxi.html',
   base='https://rushxo.co.uk/',flat=True,book='/book.html'),
 'wfc':dict(root='/var/www/woodfordchauffeurcars.co.uk',donor='cities/chingford/index.html',
   base='https://www.woodfordchauffeurcars.co.uk/',flat=False,book='/contact.html'),
 'lt247':dict(root='/docker/lutontaxi247/html',donor='index.html',
   base='https://lutontaxi247.co.uk/',flat=False,book='/'),
}
# --- per-site CSS, deliberately different look each time ---
CSS_RX=('<style>.cvt{max-width:900px;margin:0 auto;padding:0 16px}.cvt h2{margin:26px 0 10px}'
 '.cvt p,.cvt li{line-height:1.7}.cvt ul{margin:0 0 12px 20px}'
 '.cvf{border:2px solid #1b2a4a;border-radius:16px;padding:18px;margin:16px 0;background:#f7f9fc;color:#10203a}'
 '.cvg{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(190px,1fr))}'
 '.cvf label{display:block;font-size:.86rem;font-weight:600;margin-bottom:4px;color:#33425e}'
 '.cvf input,.cvf select{width:100%;padding:10px;border:1px solid #c3cde0;border-radius:8px;font-size:1rem;background:#fff;color:#10203a}'
 '.cvcols{display:grid;gap:14px;grid-template-columns:1fr 1fr;margin-top:16px}'
 '.cvcard{border:1px solid #c3cde0;border-radius:12px;padding:14px;background:#fff}'
 '.cvcard h4{margin:0 0 6px;font-size:1rem}.cvtot{font-size:1.45rem;font-weight:800;color:#10203a}'
 '.cvwin{border-color:#1b7f4b;box-shadow:0 0 0 2px rgba(27,127,75,.18)}'
 '.cvnote{margin-top:12px;padding:12px;border-radius:8px;background:#eef3fa;font-size:.95rem;color:#223css}'
 '@media(max-width:620px){.cvcols,.cvg{grid-template-columns:1fr}}</style>')
CSS_WFC=('<style>.cdp{max-width:880px;margin:0 auto;padding:0 16px}.cdp h2{margin:26px 0 10px}'
 '.cdp p,.cdp li{line-height:1.7}.cdp ul{margin:0 0 12px 20px}'
 '.cdf{border:1px solid #d8c9a6;border-left:5px solid #b9922f;border-radius:4px;padding:20px;margin:18px 0;background:#fcfaf5;color:#2a2318}'
 '.cdg{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(190px,1fr))}'
 '.cdf label{display:block;font-size:.8rem;letter-spacing:.07em;text-transform:uppercase;color:#7a6a45;margin-bottom:5px}'
 '.cdf input,.cdf select{width:100%;padding:11px;border:1px solid #d8c9a6;border-radius:3px;font-size:1rem;background:#fff;color:#2a2318}'
 '.cdout{margin-top:18px;border-top:1px solid #d8c9a6;padding-top:14px}'
 '.cdtime{font-size:1.9rem;font-weight:700;letter-spacing:-.01em;color:#8a6d1c}'
 '.cdrow{display:flex;justify-content:space-between;padding:7px 0;border-bottom:1px dotted #ddd2b5;font-size:.97rem}'
 '@media(max-width:620px){.cdg{grid-template-columns:1fr}}</style>')
CSS_LT=('<style>.ewu{max-width:820px;margin:0 auto;padding:0 16px}.ewu h2{margin:24px 0 10px}'
 '.ewu p,.ewu li{line-height:1.7}.ewu ul{margin:0 0 12px 20px}'
 '.ewf{border-radius:20px;padding:20px;margin:16px 0;background:#13224a;color:#eef2fb}'
 '.ewg{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(170px,1fr))}'
 '.ewf label{display:block;font-size:.85rem;color:#9fb0d8;margin-bottom:5px}'
 '.ewf input,.ewf select{width:100%;padding:11px;border-radius:12px;border:1px solid #2c3f73;background:#0d1836;color:#eef2fb;font-size:1rem}'
 '.ewstep{display:flex;align-items:baseline;gap:12px;padding:9px 0;border-bottom:1px solid #22325e}'
 '.ewt{font-variant-numeric:tabular-nums;font-weight:700;min-width:68px;color:#ffd36b}'
 '.ewbig{font-size:2rem;font-weight:800;color:#ffd36b;display:block;margin:10px 0 4px}'
 '@media(max-width:620px){.ewg{grid-template-columns:1fr}}</style>')
# --- tool bodies ---
def rx_carhire(book):
 return (CSS_RX+'<div class="cvt"><h1>Car Hire or Pre-Booked Transfer? Work Out Which Costs Less</h1>'
 '<p>Visitors often weigh hiring a car against booking a car with a driver. The headline hire price is rarely '
 'the whole cost once parking, fuel and London road charges are added. Put your own quoted figures in below and '
 'compare the totals. Every number here is one you enter, so nothing is estimated for you.</p>'
 '<div class="cvf"><h3>Your figures</h3><div class="cvg">'
 '<div><label for="cd">Nights in London</label><input id="cd" type="number" min="1" max="60" value="4"></div>'
 '<div><label for="ch">Car hire, per day (&pound;)</label><input id="ch" type="number" min="0" step="1" value="45"></div>'
 '<div><label for="cp">Hotel parking, per day (&pound;)</label><input id="cp" type="number" min="0" step="1" value="35"></div>'
 '<div><label for="cf">Fuel for the whole trip (&pound;)</label><input id="cf" type="number" min="0" step="1" value="40"></div>'
 '<div><label for="cc">Road charges per driving day (&pound;)</label><input id="cc" type="number" min="0" step="0.5" value="17.5"></div>'
 '<div><label for="cn">Days you would drive in the charge zone</label><input id="cn" type="number" min="0" max="60" value="3"></div>'
 '<div><label for="ct">Transfer fare, one way (&pound;)</label><input id="ct" type="number" min="0" step="1" value="112"></div>'
 '<div><label for="cx">Extra transfers during the stay</label><input id="cx" type="number" min="0" max="20" value="0"></div>'
 '</div><div class="cvcols"><div class="cvcard" id="cA"><h4>Hire a car</h4><div class="cvtot" id="cAt">&pound;0</div>'
 '<div id="cAb"></div></div><div class="cvcard" id="cB"><h4>Pre-booked transfers</h4>'
 '<div class="cvtot" id="cBt">&pound;0</div><div id="cBb"></div></div></div>'
 '<div class="cvnote" id="cNote" role="status" aria-live="polite"></div></div>'
 f'<p><a class="cvcta" href="{book}" style="display:inline-block;background:#1b2a4a;color:#fff;font-weight:700;padding:12px 22px;border-radius:9px;text-decoration:none;margin:12px 0">Get your transfer fare</a></p>'
 '<h2>What each option actually covers</h2>'
 '<table style="width:100%;border-collapse:collapse;margin:12px 0"><tr style="text-align:left">'
 '<th style="border:1px solid #c3cde0;padding:9px">&nbsp;</th><th style="border:1px solid #c3cde0;padding:9px">Hire car</th>'
 '<th style="border:1px solid #c3cde0;padding:9px">Pre-booked transfer</th></tr>'
 '<tr><td style="border:1px solid #c3cde0;padding:9px">Who drives</td><td style="border:1px solid #c3cde0;padding:9px">You</td><td style="border:1px solid #c3cde0;padding:9px">Your driver</td></tr>'
 '<tr><td style="border:1px solid #c3cde0;padding:9px">Parking</td><td style="border:1px solid #c3cde0;padding:9px">Your responsibility</td><td style="border:1px solid #c3cde0;padding:9px">Not needed</td></tr>'
 '<tr><td style="border:1px solid #c3cde0;padding:9px">Road charges</td><td style="border:1px solid #c3cde0;padding:9px">Your responsibility</td><td style="border:1px solid #c3cde0;padding:9px">Not your concern</td></tr>'
 '<tr><td style="border:1px solid #c3cde0;padding:9px">Price certainty</td><td style="border:1px solid #c3cde0;padding:9px">Varies with use</td><td style="border:1px solid #c3cde0;padding:9px">Fare agreed when you book</td></tr>'
 '<tr><td style="border:1px solid #c3cde0;padding:9px">Flight delays</td><td style="border:1px solid #c3cde0;padding:9px">Desk hours apply</td><td style="border:1px solid #c3cde0;padding:9px">Driver tracks your flight</td></tr></table>'
 '<h2>Things the calculator cannot know</h2><ul>'
 '<li>Insurance excess, young or additional driver fees and one-way drop charges vary by hire company.</li>'
 '<li>Road charges differ by vehicle and by the zones you enter, so check the day rate that applies to your hire car.</li>'
 '<li>If you plan day trips outside London, a hire car may suit part of your stay and transfers the rest.</li>'
 '<li>A transfer carries you door to door with luggage, which matters most on arrival and departure days.</li></ul>'
 '<script>(function(){var ids=["cd","ch","cp","cf","cc","cn","ct","cx"],e={};'
 'ids.forEach(function(i){e[i]=document.getElementById(i)});'
 'function n(x){var v=parseFloat(e[x].value);return isNaN(v)||v<0?0:v}'
 'function go(){var d=Math.max(1,Math.round(n("cd")));'
 'var hire=n("ch")*d,park=n("cp")*d,fuel=n("cf"),chg=n("cc")*Math.min(n("cn"),d);'
 'var A=hire+park+fuel+chg;var legs=2+Math.round(n("cx"));var B=n("ct")*legs;'
 'document.getElementById("cAt").innerHTML="\\u00a3"+A.toFixed(2);'
 'document.getElementById("cBt").innerHTML="\\u00a3"+B.toFixed(2);'
 'document.getElementById("cAb").innerHTML="<small>Hire \\u00a3"+hire.toFixed(2)+" &middot; parking \\u00a3"+park.toFixed(2)+'
 '" &middot; fuel \\u00a3"+fuel.toFixed(2)+" &middot; road charges \\u00a3"+chg.toFixed(2)+"</small>";'
 'document.getElementById("cBb").innerHTML="<small>"+legs+" journeys at \\u00a3"+n("ct").toFixed(2)+" each</small>";'
 'var a=document.getElementById("cA"),b=document.getElementById("cB");'
 'a.className="cvcard"+(A<B?" cvwin":"");b.className="cvcard"+(B<A?" cvwin":"");'
 'var diff=Math.abs(A-B).toFixed(2);'
 'document.getElementById("cNote").innerHTML=A===B?"Both come to the same total on your figures.":'
 '(A<B?"<b>Hiring a car is \\u00a3"+diff+" less on your figures.</b> Remember you also do the driving, parking and refuelling.":'
 '"<b>Pre-booked transfers are \\u00a3"+diff+" less on your figures.</b> You are also driven door to door.")}'
 'ids.forEach(function(i){e[i].addEventListener("input",go)});go()})();</script></div>')
def rx_arrival(book):
 return (CSS_RX+'<div class="cvt"><h1>London Arrival Day Planner</h1>'
 '<p>Landing is not the same as reaching your hotel. This lays your arrival day out in order using '
 '<b>your own</b> estimates for each stage, so you can see whether you will reach the hotel before check-in opens. '
 'Change any figure to match your airport and airline.</p>'
 '<div class="cvf"><h3>Your arrival</h3><div class="cvg">'
 '<div><label for="al">Flight lands (24h)</label><input id="al" type="time" value="14:20"></div>'
 '<div><label for="ab">Taxiing and leaving the aircraft (mins)</label><input id="ab" type="number" min="0" max="120" value="15"></div>'
 '<div><label for="ai">Border control queue (mins)</label><input id="ai" type="number" min="0" max="240" value="40"></div>'
 '<div><label for="ag">Waiting for checked bags (mins)</label><input id="ag" type="number" min="0" max="180" value="25"></div>'
 '<div><label for="am">Meeting your driver (mins)</label><input id="am" type="number" min="0" max="60" value="10"></div>'
 '<div><label for="ar">Drive to the hotel (mins)</label><input id="ar" type="number" min="0" max="300" value="55"></div>'
 '<div><label for="ac">Hotel check-in opens (24h)</label><input id="ac" type="time" value="15:00"></div>'
 '</div><div id="aout" class="cvnote" role="status" aria-live="polite"></div></div>'
 f'<p><a href="{book}" style="display:inline-block;background:#1b2a4a;color:#fff;font-weight:700;padding:12px 22px;border-radius:9px;text-decoration:none;margin:12px 0">Pre-book your arrival transfer</a></p>'
 '<h2>Why pre-booking changes the arrival day</h2><ul>'
 '<li>Your driver tracks the flight, so a late landing moves the pickup rather than losing it.</li>'
 '<li>The fare is agreed when you book, so a long queue at the border does not change what you pay.</li>'
 '<li>Meet and greet puts someone with a name board in the arrivals hall, which helps on a first visit.</li>'
 '<li>Cars for groups and luggage mean one vehicle rather than splitting a tired family across two.</li></ul>'
 '<h2>If you arrive before check-in</h2><ul>'
 '<li>Most hotels will store luggage so you can go out while the room is prepared.</li>'
 '<li>Ask the hotel directly about early check-in rather than assuming it.</li>'
 '<li>Plan something near the hotel for the gap instead of a long trip across the city.</li></ul>'
 '<script>(function(){var ids=["al","ab","ai","ag","am","ar","ac"],e={};'
 'ids.forEach(function(i){e[i]=document.getElementById(i)});'
 'function mins(v){var p=(v||"").split(":");if(p.length<2)return null;var h=+p[0],m=+p[1];'
 'return isNaN(h)||isNaN(m)?null:h*60+m}'
 'function hhmm(t){t=((t%1440)+1440)%1440;var h=Math.floor(t/60),m=t%60;'
 'return (h<10?"0":"")+h+":"+(m<10?"0":"")+m}'
 'function n(x){var v=parseInt(e[x].value,10);return isNaN(v)||v<0?0:v}'
 'function go(){var L=mins(e.al.value);var C=mins(e.ac.value);if(L===null){e.aout&&0;return}'
 'var t=L,rows=[];rows.push(["Lands",L]);'
 't+=n("ab");rows.push(["Off the aircraft",t]);'
 't+=n("ai");rows.push(["Through border control",t]);'
 't+=n("ag");rows.push(["Bags collected",t]);'
 't+=n("am");rows.push(["With your driver",t]);'
 't+=n("ar");rows.push(["At the hotel",t]);'
 'var s=rows.map(function(r){return "<div style=\\"display:flex;justify-content:space-between;'
 'padding:5px 0;border-bottom:1px dotted #c3cde0\\"><span>"+r[0]+"</span><b>"+hhmm(r[1])+"</b></div>"}).join("");'
 'var total=t-L;s+="<p style=\\"margin-top:10px\\">Door to door from landing: <b>"+Math.floor(total/60)+"h "+(total%60)+"m</b>.</p>";'
 'if(C!==null){var d=t-C;s+=d<=0?"<p><b>You should reach the hotel around check-in time or after.</b></p>":'
 '"<p><b>You arrive about "+Math.floor(d/60)+"h "+(d%60)+"m after check-in opens.</b></p>";'
 'if(t<C){s+="<p><b>You would arrive "+Math.floor((C-t)/60)+"h "+((C-t)%60)+"m before check-in opens.</b> Ask the hotel about luggage storage.</p>"}}'
 'document.getElementById("aout").innerHTML=s}'
 'ids.forEach(function(i){e[i].addEventListener("input",go);e[i].addEventListener("change",go)});go()})();</script></div>')
def wfc_cruise(book):
 return (CSS_WFC+'<div class="cdp"><h1>Cruise Departure Planner: When To Leave For The Port</h1>'
 '<p>Cruise lines set a boarding window and the ship does not wait. Enter your boarding time and your own '
 'estimate of the drive, and this counts backwards to the time you should leave. Every figure is yours to set.</p>'
 '<div class="cdf"><h3>Your sailing</h3><div class="cdg">'
 '<div><label for="wb">Boarding closes (24h)</label><input id="wb" type="time" value="15:30"></div>'
 '<div><label for="wj">Drive to the port (mins)</label><input id="wj" type="number" min="0" max="600" value="120"></div>'
 '<div><label for="wt">Traffic buffer (mins)</label><input id="wt" type="number" min="0" max="240" value="45"></div>'
 '<div><label for="wc">At the terminal before boarding (mins)</label><input id="wc" type="number" min="0" max="240" value="45"></div>'
 '<div><label for="wl">Loading luggage at home (mins)</label><input id="wl" type="number" min="0" max="120" value="15"></div>'
 '<div><label for="wp">Passengers</label><input id="wp" type="number" min="1" max="12" value="4"></div>'
 '<div><label for="ws">Large suitcases</label><input id="ws" type="number" min="0" max="20" value="6"></div>'
 '</div><div class="cdout" id="wout" role="status" aria-live="polite"></div></div>'
 f'<p><a href="{book}" style="display:inline-block;background:#b9922f;color:#1b1608;font-weight:700;padding:12px 24px;border-radius:3px;text-decoration:none;margin:12px 0">Arrange your cruise transfer</a></p>'
 '<h2>Why cruise transfers are planned backwards</h2><ul>'
 '<li>A flight can be rebooked. A ship that has sailed cannot, so the buffer matters more.</li>'
 '<li>Cruise luggage runs larger than airport luggage, which often decides the vehicle.</li>'
 '<li>Motorway delays on the way to a port are the usual cause of a late arrival, so build in time.</li>'
 '<li>The fare is agreed when you book, so an early start does not change the price.</li></ul>'
 '<h2>Coming home</h2><ul>'
 '<li>Disembarkation is staggered, so give your driver the time on your luggage tag group.</li>'
 '<li>Book the return leg when you book the outbound if your dates are fixed.</li></ul>'
 '<script>(function(){var ids=["wb","wj","wt","wc","wl","wp","ws"],e={};'
 'ids.forEach(function(i){e[i]=document.getElementById(i)});'
 'function mins(v){var p=(v||"").split(":");if(p.length<2)return null;var h=+p[0],m=+p[1];'
 'return isNaN(h)||isNaN(m)?null:h*60+m}'
 'function hhmm(t){var d=0;while(t<0){t+=1440;d--}t=t%1440;var h=Math.floor(t/60),m=t%60;'
 'return (h<10?"0":"")+h+":"+(m<10?"0":"")+m+(d<0?" the day before":"")}'
 'function n(x){var v=parseInt(e[x].value,10);return isNaN(v)||v<0?0:v}'
 'function go(){var B=mins(e.wb.value);if(B===null)return;'
 'var arrive=B-n("wc");var depart=arrive-n("wj")-n("wt");var ready=depart-n("wl");'
 'var P=Math.max(1,n("wp")),S=n("ws");var veh=(P<=4&&S<=2)?"Saloon":(P<=6&&S<=4)?"MPV":(P<=7&&S<=5)?"V Class":"Two vehicles";'
 'var s=\'<span class="cdtime">Leave at \'+hhmm(depart)+"</span>";'
 's+=\'<div class="cdrow"><span>Start loading luggage</span><b>\'+hhmm(ready)+"</b></div>";'
 's+=\'<div class="cdrow"><span>Leave home</span><b>\'+hhmm(depart)+"</b></div>";'
 's+=\'<div class="cdrow"><span>Arrive at the terminal</span><b>\'+hhmm(arrive)+"</b></div>";'
 's+=\'<div class="cdrow"><span>Boarding closes</span><b>\'+hhmm(B)+"</b></div>";'
 's+=\'<div class="cdrow"><span>Suggested vehicle</span><b>\'+veh+"</b></div>";'
 'if(veh==="Two vehicles"){s+="<p>Your party or luggage goes beyond one vehicle, so book two.</p>"}'
 'document.getElementById("wout").innerHTML=s}'
 'ids.forEach(function(i){e[i].addEventListener("input",go);e[i].addEventListener("change",go)});go()})();</script></div>')
def lt_wake(book):
 return (CSS_LT+'<div class="ewu"><h1>Early Flight Wake-Up Planner</h1>'
 '<p>Luton takes a lot of early departures, and the hard part is working backwards from the gate to the alarm. '
 'Put in your departure time and your own estimates, and this gives you the alarm, the shower, and the moment '
 'the car should be outside.</p>'
 '<div class="ewf"><h3>Your flight</h3><div class="ewg">'
 '<div><label for="ed">Flight departs (24h)</label><input id="ed" type="time" value="06:35"></div>'
 '<div><label for="eg">At the gate before departure (mins)</label><input id="eg" type="number" min="0" max="120" value="30"></div>'
 '<div><label for="es">Security and walking to the gate (mins)</label><input id="es" type="number" min="0" max="180" value="45"></div>'
 '<div><label for="eb">Bag drop and check-in (mins)</label><input id="eb" type="number" min="0" max="180" value="30"></div>'
 '<div><label for="ej">Drive to the airport (mins)</label><input id="ej" type="number" min="0" max="300" value="35"></div>'
 '<div><label for="ep">Getting ready at home (mins)</label><input id="ep" type="number" min="0" max="240" value="45"></div>'
 '</div><div id="eout" role="status" aria-live="polite" style="margin-top:14px"></div></div>'
 f'<p><a href="{book}" style="display:inline-block;background:#ffd36b;color:#13224a;font-weight:800;padding:13px 26px;border-radius:999px;text-decoration:none;margin:12px 0">Book your early morning car</a></p>'
 '<h2>Early departures, in practice</h2><ul>'
 '<li>Pre-book the night before rather than hoping to find a car at four in the morning.</li>'
 '<li>The fare is agreed when you book, so an unsocial hour does not change what you pay.</li>'
 '<li>Put your luggage by the door before you sleep, so loading is quick.</li>'
 '<li>Cars for groups and luggage are available if several of you are travelling.</li></ul>'
 '<script>(function(){var ids=["ed","eg","es","eb","ej","ep"],e={};'
 'ids.forEach(function(i){e[i]=document.getElementById(i)});'
 'function mins(v){var p=(v||"").split(":");if(p.length<2)return null;var h=+p[0],m=+p[1];'
 'return isNaN(h)||isNaN(m)?null:h*60+m}'
 'function lbl(t){var pre="";while(t<0){t+=1440;pre=" the night before"}t=t%1440;'
 'var h=Math.floor(t/60),m=t%60;return (h<10?"0":"")+h+":"+(m<10?"0":"")+m+pre}'
 'function n(x){var v=parseInt(e[x].value,10);return isNaN(v)||v<0?0:v}'
 'function go(){var D=mins(e.ed.value);if(D===null)return;'
 'var gate=D-n("eg");var sec=gate-n("es");var drop=sec-n("eb");var leave=drop-n("ej");var wake=leave-n("ep");'
 'var s=\'<span class="ewbig">Alarm at \'+lbl(wake)+"</span>";'
 '[["Alarm",wake],["Car outside",leave],["Bag drop",drop],["Security",sec],["At the gate",gate],["Departure",D]]'
 '.forEach(function(r){s+=\'<div class="ewstep"><span class="ewt">\'+lbl(r[1])+"</span><span>"+r[0]+"</span></div>"});'
 'var tot=D-wake;s+="<p style=\\"margin-top:10px\\">From alarm to wheels up: <b>"+Math.floor(tot/60)+"h "+(tot%60)+"m</b>.</p>";'
 'if(wake<0){s+="<p><b>Your alarm falls the night before.</b> Pre-book the car and pack before you sleep.</p>"}'
 'document.getElementById("eout").innerHTML=s}'
 'ids.forEach(function(i){e[i].addEventListener("input",go);e[i].addEventListener("change",go)});go()})();</script></div>')
TOOLS=[
 ('rushxo','car-hire-vs-airport-transfer.html',rx_carhire,
  'Car Hire or Pre-Booked Transfer? Compare The Real Cost | Rushxo',
  'Compare hiring a car in London with pre-booked airport transfers using your own figures for hire, parking, fuel and road charges.'),
 ('rushxo','london-arrival-day-planner.html',rx_arrival,
  'London Arrival Day Planner: Landing To Hotel Check-In | Rushxo',
  'Plan your London arrival day from landing to hotel check-in, using your own estimates for border control, bags and the drive.'),
 ('wfc','cruise-departure-planner.html',wfc_cruise,
  'Cruise Departure Planner: When To Leave For The Port | Woodford Chauffeur Cars',
  'Work backwards from your cruise boarding time to the moment you should leave home, and see which vehicle fits your party and cases.'),
 ('lt247','early-flight-wake-up-planner/',lt_wake,
  'Early Flight Wake-Up Planner | Luton Taxi 247',
  'Work backwards from an early Luton departure to your alarm, with your own estimates for bag drop, security and the drive.'),
]
n=0
for site,path,fn,title,desc in TOOLS:
    c=SITES[site]; dp=os.path.join(c['root'],c['donor'])
    if not os.path.exists(dp): print('NO DONOR',site,dp); continue
    s=open(dp,encoding='utf-8',errors='replace').read()
    i=s.find('<main'); j=s.find('</main>')
    if i<0 or j<0: print('NO MAIN',site); continue
    mtag=re.match(r'<main[^>]*>',s[i:]).group(0)
    body=mtag+fn(c['book'])+'</main>'
    out=s[:i]+body+s[j+7:]
    url=c['base']+path
    out=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',out,count=1,flags=re.S)
    if re.search(r'<meta name="description" content="',out):
        out=re.sub(r'(<meta name="description" content=")[^"]*(")',lambda m:m.group(1)+desc+m.group(2),out,count=1)
    if re.search(r'<link rel="canonical" href="',out):
        out=re.sub(r'(<link rel="canonical" href=")[^"]*(")',lambda m:m.group(1)+url+m.group(2),out,count=1)
    out=re.sub(r'(<meta property="og:url" content=")[^"]*(")',lambda m:m.group(1)+url+m.group(2),out,count=1)
    out=re.sub(r'<script type="application/ld\+json">.*?</script>','',out,flags=re.S)
    dest=os.path.join(c['root'],path if path.endswith('.html') else os.path.join(path,'index.html'))
    if APPLY:
        os.makedirs(os.path.dirname(dest),exist_ok=True)
        open(dest,'w',encoding='utf-8').write(out)
    n+=1; print(' ',site,path,len(out))
print('tools',n,'APPLIED' if APPLY else 'DRY')
