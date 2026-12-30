#!/usr/bin/env python3
"""WFC best-london-airport-transfer-service.html: insert the True-Cost
Comparison tool (Tool 3). One form (party, cases, Fri/weekend, flying in,
child seats) -> ranked verdict of the four options. Every claim and figure
comes from the page itself: the comparison table rows, the published guide
fares (Saloon 149 / MPV 184 / 8-Seater 234 / Executive 251 / Luxury MPV 295,
Heathrow-Southampton guide), the 15% Fri/weekend/peak supplement and the
60-min free wait. No third-party prices are invented - differences are shown
as the page's own structural warnings. Distinct design from other site tools
(light card, gold accents, ranked rows). Idempotent marker wfc3t1230.
Undo: /root/px/wfc3tool1230.jsonl"""
import json, sys

APPLY = '--apply' in sys.argv
F = '/var/www/woodfordchauffeurcars.co.uk/best-london-airport-transfer-service.html'
ANCHOR = '<h2>Chauffeur vs Apps vs Black Cabs vs Trains'

W = r'''<section id="wfc3t1230" aria-label="Transfer option finder" style="margin:30px 0">
<style>
#wfc3t1230 .t3-box{background:#fffdf7;border:1px solid #e7ddc6;border-radius:14px;padding:22px 20px}
#wfc3t1230 h2{margin:0 0 4px;font-size:1.35rem}
#wfc3t1230 .t3-sub{margin:0 0 14px;color:#6b6252;font-size:.95rem}
#wfc3t1230 .t3-grid{display:flex;flex-wrap:wrap;gap:14px;align-items:flex-end}
#wfc3t1230 .t3-grid>div{flex:1 1 150px;min-width:140px}
#wfc3t1230 label{display:block;font-size:.85rem;color:#4e463a;margin-bottom:4px;font-weight:600}
#wfc3t1230 input[type=number]{width:100%;padding:9px 10px;border:1px solid #d8cdb2;border-radius:8px;font-size:1rem}
#wfc3t1230 .t3-check{flex:1 1 170px;display:flex;align-items:center;gap:7px;font-size:.92rem;color:#4e463a;padding-bottom:9px}
#wfc3t1230 .t3-btn{background:#c9a227;color:#1c1811;border:none;border-radius:8px;padding:11px 20px;font-weight:700;font-size:1rem;cursor:pointer}
#wfc3t1230 .t3-res{margin-top:16px}
#wfc3t1230 .t3-row{display:flex;gap:12px;align-items:flex-start;border:1px solid #e7ddc6;border-radius:10px;padding:12px 14px;margin-bottom:9px;background:#fff}
#wfc3t1230 .t3-row.win{border-color:#c9a227;background:rgba(201,162,39,.07)}
#wfc3t1230 .t3-rank{font-weight:800;font-size:1.05rem;color:#c9a227;min-width:26px}
#wfc3t1230 .t3-row b{display:block;margin-bottom:2px}
#wfc3t1230 .t3-row p{margin:0;font-size:.9rem;color:#5b5343;line-height:1.5}
#wfc3t1230 .t3-fare{margin-top:12px;padding:13px 15px;border-left:4px solid #c9a227;background:rgba(201,162,39,.08);border-radius:6px;font-size:.95rem;line-height:1.6}
#wfc3t1230 .t3-fare a{font-weight:700}
#wfc3t1230 .t3-note{margin-top:10px;font-size:.8rem;color:#8a8070;line-height:1.55}
@media(max-width:560px){#wfc3t1230 .t3-box{padding:16px 12px}}
</style>
<div class="t3-box">
<h2>Which option is actually cheapest for you?</h2>
<p class="t3-sub">Headline prices hide waiting fees, surge, tolls and per-person tickets. Tell us about your trip and we&rsquo;ll rank the four options for your situation.</p>
<div class="t3-grid">
<div><label for="t3p">Passengers</label><input id="t3p" type="number" min="1" max="16" value="2"></div>
<div><label for="t3c">Large cases</label><input id="t3c" type="number" min="0" max="16" value="2"></div>
<div class="t3-check"><input id="t3f" type="checkbox"> <label for="t3f" style="display:inline;margin:0;font-weight:400">Friday / weekend / peak</label></div>
<div class="t3-check"><input id="t3a" type="checkbox" checked> <label for="t3a" style="display:inline;margin:0;font-weight:400">Arriving on a flight</label></div>
<div class="t3-check"><input id="t3k" type="checkbox"> <label for="t3k" style="display:inline;margin:0;font-weight:400">Child seats needed</label></div>
<div><button type="button" class="t3-btn" id="t3go">Rank my options</button></div>
</div>
<div class="t3-res" id="t3res" hidden></div>
<p class="t3-note">Rules last verified 30 December 2026. Guide fares are our published Heathrow &rarr; Southampton whole-car fares; your exact fixed quote depends on route and is shown before you book. Comparisons reflect the structural differences in the table below, not live third-party prices.</p>
</div>
<script>
(function(){
function fareFor(n){if(n<=3)return["Saloon","&pound;149","Executive saloon upgrade &pound;251"];if(n<=6)return["MPV","&pound;184","Luxury MPV upgrade &pound;295"];if(n<=8)return["8-Seater","&pound;234",""];return["Two vehicles","from &pound;149 + &pound;149","one fixed price per car"];}
document.getElementById("t3go").addEventListener("click",function(){
var n=parseInt(document.getElementById("t3p").value||"2",10),c=parseInt(document.getElementById("t3c").value||"0",10),
fri=document.getElementById("t3f").checked,fly=document.getElementById("t3a").checked,kid=document.getElementById("t3k").checked;
var opts=[
{k:"ch",name:"Pre-booked chauffeur (fixed fare)",s:80,notes:[]},
{k:"app",name:"Ride-hailing apps (Uber / Bolt)",s:70,notes:[]},
{k:"cab",name:"Black cab / metered taxi",s:60,notes:[]},
{k:"tr",name:"Airport train + onward leg",s:65,notes:[]}];
var o={};opts.forEach(function(x){o[x.k]=x});
o.ch.notes.push("One fixed fare for the whole car, agreed before you travel; tolls and airport fees included in the quote.");
if(fly){o.ch.s+=10;o.ch.notes.push("Flight tracked, meet &amp; greet inside arrivals, first 60 minutes after landing free.");
o.app.s-=10;o.app.notes.push("2&ndash;5 minutes free waiting, then per-minute fees &mdash; risky against baggage-hall delays.");
o.tr.s-=10;o.tr.notes.push("Fixed timetable: a delayed flight can mean a missed or last train.");
o.cab.notes.push("Queue at the outdoor rank after a long flight.");}
if(fri){o.app.s-=12;o.app.notes.push("Surge pricing on peak evenings, weekends and arrival waves.");
o.ch.notes.push("Our 15% Friday/weekend/peak supplement is shown clearly before you pay &mdash; never a hidden extra.");}
if(n>4){o.tr.s-=12;o.tr.notes.push("Train tickets are priced per person &mdash; expensive once a group travels together.");
o.cab.s-=10;o.cab.notes.push("A single cab tops out quickly on seats and cases for a group this size.");}
if(c>2){o.app.s-=8;o.app.notes.push("Boot space is never guaranteed on app rides.");
o.tr.s-=8;o.tr.notes.push("Self-carry through stations, stairs and escalators with "+c+" cases.");
o.cab.s-=4;o.cab.notes.push("Limited boot space.");
o.ch.notes.push("Vehicle sized for your "+c+" cases at booking.");}
if(kid){o.ch.s+=6;o.ch.notes.push("Child seats guaranteed at booking.");
o.app.s-=8;o.app.notes.push("Child seats rarely available on apps.");
o.cab.s-=6;o.cab.notes.push("No pre-booked child seats.");}
if(!fri){o.app.notes.push("Can be competitive off-peak for 1&ndash;2 travellers with light luggage.");}
if(n<=2&&c<=1&&!fly){o.tr.s+=6;o.tr.notes.push("Cheap for one or two travelling light with no flight to meet.");}
opts.sort(function(a,b){return b.s-a.s});
var f=fareFor(n);
var html=opts.map(function(x,i){return '<div class="t3-row'+(i===0?' win':'')+'"><span class="t3-rank">'+(i+1)+'</span><div><b>'+x.name+(i===0?' &mdash; best fit':'')+'</b><p>'+x.notes.join(' ')+'</p></div></div>';}).join("");
html+='<div class="t3-fare"><strong>Your car:</strong> '+f[0]+' &mdash; guide fare '+f[1]+' whole-car (Heathrow &rarr; Southampton guide route)'+(f[2]?'; '+f[2]:'')+'. Split between '+n+' passenger'+(n>1?'s':'')+', and remember the fare covers the car, not each seat. <a href="/booking/">Get your exact fixed quote &rarr;</a> or call <a href="tel:+442036678510">020 3667 8510</a>.</div>';
var r=document.getElementById("t3res");r.innerHTML=html;r.hidden=false;});
})();
</script>
</section>
'''

s = open(F, encoding='utf-8').read()
if 'wfc3t1230' in s:
    print('already installed')
elif ANCHOR not in s:
    print('ANCHOR NOT FOUND')
else:
    s = s.replace(ANCHOR, W + ANCHOR, 1)
    print('insert ready | page becomes', len(s), 'bytes')
    if APPLY:
        with open('/root/px/wfc3tool1230.jsonl', 'a') as u:
            u.write(json.dumps({'path': F, 'widget': 'wfc3t1230'}) + '\n')
        open(F, 'w', encoding='utf-8').write(s)
        print('APPLIED')
    else:
        print('DRY RUN')
