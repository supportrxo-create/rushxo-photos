#!/usr/bin/env python3
"""Build an honest London airport transfer options comparison on HLT,
including how taxi ranks actually work. Cited; no invented fares. [--apply]"""
import os,re,sys
APPLY='--apply' in sys.argv
R='/docker/heathrowlicensedtaxis/html'
src=open(os.path.join(R,'tools','heathrow-arrivals-checklist','index.html'),encoding='utf-8',errors='replace').read()

CSS="""<style>
.op{max-width:920px}
.op h2{color:#0b3c66;margin-top:1.9rem}
.op-form{background:#f4f7fa;border:1px solid #d7dfe7;border-radius:8px;padding:1.1rem 1.2rem;margin:1.2rem 0}
.op-row{display:flex;flex-wrap:wrap;gap:1rem}
.op-row label{flex:1 1 180px;font-size:.93rem;font-weight:650;color:#0b3c66}
.op-row select{width:100%;margin-top:.3rem;padding:.55rem .6rem;border:1px solid #c3ced8;border-radius:5px;font-size:1rem;background:#fff}
.op-card{border:1px solid #d7dfe7;border-left:5px solid #9aa7b3;border-radius:7px;padding:.95rem 1.1rem;margin:.8rem 0;background:#fff}
.op-card.best{border-left-color:#2e8b57;background:#f4fbf6}
.op-card h3{margin:.1rem 0 .4rem;font-size:1.06rem;color:#0b3c66}
.op-tag{display:inline-block;font-size:.78rem;font-weight:700;letter-spacing:.3px;text-transform:uppercase;background:#2e8b57;color:#fff;border-radius:3px;padding:.15rem .5rem;margin-left:.5rem;vertical-align:middle}
.op-tag.warn{background:#c0392b}
.op-card p{margin:.4rem 0;font-size:.96rem}
.op-tbl{width:100%;border-collapse:collapse;margin:1rem 0;font-size:.95rem}
.op-tbl th,.op-tbl td{padding:.6rem .7rem;border-bottom:1px solid #e0e6ec;text-align:left;vertical-align:top}
.op-tbl thead th{background:#0b3c66;color:#fff}
.op-warn{background:#fdeceb;border-left:4px solid #c0392b;border-radius:5px;padding:.85rem 1.05rem;margin:1rem 0}
.op-note{background:#f4f7fa;border-left:4px solid #0b3c66;border-radius:5px;padding:.85rem 1.05rem;margin:1rem 0}
.op-src{font-size:.86rem;color:#5a6672;border-top:1px solid #e3e9ee;margin-top:1.7rem;padding-top:.8rem}
.op-cta{display:inline-block;background:#f0a500;color:#14222e;font-weight:700;padding:.8rem 1.5rem;border-radius:6px;text-decoration:none;margin:.5rem .4rem .5rem 0}
.op-cta.b{background:#0b3c66;color:#fff}
@media(max-width:600px){
 .op-row label{flex:1 1 100%}
 .op-tbl thead{display:none}
 .op-tbl,.op-tbl tbody,.op-tbl tr,.op-tbl td{display:block;width:100%}
 .op-tbl tr{border:1px solid #e0e6ec;border-radius:6px;margin-bottom:.7rem;padding:.3rem}
 .op-tbl td{border:0;display:flex;justify-content:space-between;gap:1rem}
 .op-tbl td::before{content:attr(data-l);font-weight:650;color:#0b3c66;flex:0 0 38%}
 .op-cta{display:block;text-align:center;margin:.5rem 0}}
</style>"""

BODY="""<main>"""+CSS+"""<div class="op">
<h1>London Airport Transfer Options: What Actually Suits You</h1>
<p>We are a private hire company, so you would expect this page to tell you to book a car. It does not always. For one person with a backpack landing at midday, the train is usually the better answer and we would rather say so than waste your time.</p>
<p>What follows is how the options really differ, where the cheap one stops being cheap, and how airport taxi ranks actually work &mdash; including the bit that catches people out.</p>

<div class="op-form">
 <div class="op-row">
  <label>How many of you?<select id="pax">
    <option value="1">1 person</option><option value="2">2 people</option>
    <option value="3">3 people</option><option value="4">4 or more</option></select></label>
  <label>Luggage<select id="bag">
    <option value="light">Hand luggage only</option><option value="hold">A case each</option>
    <option value="heavy">Heavy or bulky (cruise cases, sports kit, pushchair)</option></select></label>
  <label>When do you land?<select id="when">
    <option value="day">Daytime</option><option value="peak">Rush hour</option>
    <option value="late">Late night or very early</option></select></label>
 </div>
</div>
<div id="rec" aria-live="polite"></div>

<h2>How the options really compare</h2>
<table class="op-tbl">
<thead><tr><th>Option</th><th>How the price works</th><th>Where it wins</th><th>Where it hurts</th></tr></thead>
<tbody>
<tr><td data-l="Option"><strong>Train or Express</strong></td><td data-l="Price">Per person, published</td><td data-l="Wins">One or two people, light bags, no rush hour</td><td data-l="Hurts">Cost multiplies per head; changes with luggage; you still need to get from the station to the door</td></tr>
<tr><td data-l="Option"><strong>Coach</strong></td><td data-l="Price">Per person, published</td><td data-l="Wins">Cheapest per head over longer distances</td><td data-l="Hurts">Slowest; fixed timetable; no help with bags</td></tr>
<tr><td data-l="Option"><strong>Black cab from the rank</strong></td><td data-l="Price">Metered &mdash; final price not known until you arrive</td><td data-l="Wins">No booking needed; wheelchair accessible; drivers have passed the Knowledge</td><td data-l="Hurts">Traffic costs you money, not just time; a queue at the rank at peak</td></tr>
<tr><td data-l="Option"><strong>Pre-booked private hire</strong></td><td data-l="Price">Per car, fixed when you book</td><td data-l="Wins">Groups, luggage, late arrivals, fixed cost in traffic</td><td data-l="Hurts">Must be booked ahead &mdash; you cannot legally hail one</td></tr>
<tr><td data-l="Option"><strong>Ride-hailing app</strong></td><td data-l="Price">Per car, variable &mdash; can surge</td><td data-l="Wins">Convenient if you already use it and have data</td><td data-l="Hurts">Price can move between quote and pickup; designated pickup zones, not the rank</td></tr>
</tbody></table>

<h2>How airport taxi ranks actually work</h2>
<p>This is where the terms matter. In the UK a <strong>taxi</strong> means a licensed Hackney carriage &mdash; in London, a black cab. A <strong>minicab or private hire vehicle</strong> is a different licence and must be pre-booked. They are not interchangeable words for the same thing.</p>
<div class="op-note">
<p><strong>Heathrow:</strong> black taxis stop at ranks outside each terminal. Heathrow states its drivers are fully licensed, have passed the Knowledge of London examination, and that all the taxis have wheelchair access. Heathrow publishes interactive maps to find the ranks.</p>
<p><strong>Only black cabs may use the rank.</strong> A private hire car legally cannot sit on it waiting for you &mdash; pre-booked cars use designated pickup areas instead. So if someone offers you a car <em>at</em> the rank who is not a black cab, something is wrong.</p>
<p><strong>Gatwick:</strong> Gatwick has an official private hire operator whose drivers can meet you in the arrivals hall with a welcome sign. Gatwick also states that other operators service the airport and that all of them are subject to the drop-off charge, which is added to your fare.</p>
</div>
<div class="op-warn"><strong>The one rule worth remembering:</strong> nobody legitimate will approach you inside the terminal offering a car. Licensed operators do not tout for business in arrivals. If you are approached, walk to the official rank, to your pre-booked driver holding a name board, or to the rail and coach desks.</div>

<h2>Where "cheapest" stops being cheapest</h2>
<p>The headline train fare is per person. The car fare is per car. Those two numbers cross over faster than most people expect, and the crossover is not the only thing that matters.</p>
<ul>
<li><strong>Per head versus per car.</strong> A fare that looks high next to one train ticket looks different next to four.</li>
<li><strong>The last mile.</strong> A station is not your door. Add the cost, the time and the bags at the far end before comparing.</li>
<li><strong>Traffic risk sits somewhere.</strong> On a meter, delay costs you money. On a fixed fare, it does not &mdash; that risk has moved to us. That is the actual thing you are buying.</li>
<li><strong>The cost of it going wrong.</strong> A cheap option that leaves you stranded at midnight with cases, or misses a cruise boarding window, was not cheap.</li>
</ul>
<p>And the reverse is just as true: if you are one person with a backpack landing at two in the afternoon, paying for a car is paying for capacity you are not using.</p>

<h2>What we would actually tell a friend</h2>
<p>Take the train if you are travelling light, there are one or two of you, and nothing bad happens if it takes a bit longer. Take the rank if you want a car now, do not mind a meter, and there is no queue. Book ahead if there is a group, real luggage, an awkward hour, or something at the other end you cannot miss.</p>
<p><a class="op-cta" href="/booking/">Get a fixed fare</a><a class="op-cta b" href="/tools/airport-connection-checker/">Check your connection time</a></p>

<div class="op-src"><strong>Sources.</strong>
Heathrow taxi ranks, licensing and accessibility: <a href="https://www.heathrow.com/transport-and-directions/by-taxi-or-mini-cab" rel="nofollow noopener" target="_blank">heathrow.com</a>.
Gatwick's official private hire operator and the drop-off charge: <a href="https://www.gatwickairport.com/transport-options/taxi.html" rel="nofollow noopener" target="_blank">gatwickairport.com</a>.
Taxi and private hire licensing in London: <a href="https://tfl.gov.uk/info-for/taxis-and-private-hire/" rel="nofollow noopener" target="_blank">Transport for London</a>.
Fares, charges and rank arrangements change &mdash; check the airport's own page before you travel.</div>
</div>
<script>
(function(){
 var pax=document.getElementById('pax'),bag=document.getElementById('bag'),when=document.getElementById('when'),rec=document.getElementById('rec');
 function render(){
  var p=+pax.value,b=bag.value,w=when.value,h='',car=0;
  if(p>=3)car+=2; else if(p===2)car+=1;
  if(b==='heavy')car+=2; else if(b==='hold')car+=1;
  if(w==='late')car+=2; else if(w==='peak')car+=1;
  var trainBest = car<=1;
  h+='<h2 style="margin-top:1.2rem">For your trip</h2>';
  if(trainBest){
   h+='<div class="op-card best"><h3>Train or Express<span class="op-tag">Probably your best option</span></h3>'
    +'<p>One or two of you, travelling light, at a sensible hour. A per-person fare is hard to beat here, and a car would be capacity you are not using. Check what it costs to get from the arrival station to your actual door before you commit &mdash; that is the part people forget.</p></div>';
   h+='<div class="op-card"><h3>Black cab from the rank</h3><p>Worth it if you want a car immediately and the rank is clear. The meter means traffic costs you money as well as time.</p></div>';
   h+='<div class="op-card"><h3>Pre-booked car</h3><p>Honestly, probably more than you need today. Worth it if something at the other end cannot be missed, or if you would rather not think about it at all.</p></div>';
  } else {
   h+='<div class="op-card best"><h3>Pre-booked private hire<span class="op-tag">Probably your best option</span></h3><p>';
   var why=[];
   if(p>=3)why.push('there are '+(p>=4?'four or more':'three')+' of you, so a per-car fare is spread across the group rather than multiplied by it');
   if(b==='heavy')why.push('heavy or bulky luggage does not work well on trains or in a saloon, and the vehicle can be matched to it');
   else if(b==='hold')why.push('a case each means changes and stairs become real work');
   if(w==='late')why.push('at that hour the alternatives thin out and the rank can be unpredictable');
   else if(w==='peak')why.push('in rush hour a meter keeps running while you sit still, and a fixed fare does not');
   h+=why.join('; ')+'.</p><p>The fare is agreed when you book and does not change afterwards.</p></div>';
   h+='<div class="op-card"><h3>Black cab from the rank</h3><p>A reasonable fallback with no booking needed'+(w==='peak'?', though in rush hour the meter is working against you':'')+(w==='late'?', though late at night you are relying on cabs being on the rank when you land':'')+'. All London black cabs have wheelchair access.</p></div>';
   h+='<div class="op-card"><h3>Train or coach</h3><p>'+(p>=3?'Cheaper per ticket, but you are buying '+(p>=4?'four or more':'three')+' of them, and then still need to get from the station to the door.':'Cheaper on paper, but awkward with this much luggage.')+'</p></div>';
  }
  h+='<div class="op-card"><h3>Anyone approaching you in arrivals<span class="op-tag warn">Avoid</span></h3><p>Licensed operators do not tout inside the terminal. Use the official rank, a driver holding your name, or the rail and coach desks.</p></div>';
  rec.innerHTML=h;
 }
 [pax,bag,when].forEach(function(e){e.addEventListener('change',render);});
 render();
})();
</script>"""

path='tools/london-airport-transfer-options'
title='London Airport Transfer Options Compared: Train, Black Cab or Pre-Booked Car'
desc='An honest comparison of getting from a London airport: train, coach, black cab from the rank, pre-booked private hire or ride-hailing. How taxi ranks really work, and when cheapest is not best.'
h=src
h=re.sub(r'<title>[\s\S]*?</title>',f'<title>{title} | Heathrow Licensed Taxis</title>',h,count=1)
h=re.sub(r'<meta name="description" content="[\s\S]*?">',f'<meta name="description" content="{desc}">',h,count=1)
h=re.sub(r'<link rel="canonical" href="[^"]*">',f'<link rel="canonical" href="https://heathrowlicensedtaxis.co.uk/{path}/">',h,count=1)
i=h.find('<main')
h=h[:i]+BODY
d=os.path.join(R,path)
if APPLY:
    os.makedirs(d,exist_ok=True)
    open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(h)
print(path,'(',len(re.sub(r'<[^>]+>',' ',BODY).split()),'words )','APPLIED' if APPLY else 'DRY')
