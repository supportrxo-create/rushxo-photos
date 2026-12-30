#!/usr/bin/env python3
"""GLT /london-events-transfers/: insert the audience-targeted event transfer
planner (Tool 7). Three branches by where the visitor travels FROM: USA,
Gulf & Middle East, UK long-distance. All data comes from the page itself:
corridor matrix times, vehicle capacity classes, venue drop-off notes, the
15-20 min return-pickup rule, and the published TfL licence 11588. No fares
are invented; CTAs go to the booking engine. Idempotent (marker evp1230).
Undo: /root/px/glevents1230.jsonl"""
import os, json, sys

APPLY = '--apply' in sys.argv
F = '/docker/getlondontransfer/html/london-events-transfers/index.html'
ANCHOR = '<h2 class="section-title">Venue Transfer Guides'

WIDGET = r'''<section id="evp1230" aria-label="Event transfer planner" style="max-width:1050px;margin:34px auto;padding:0 20px">
<style>
#evp1230 .evp-box{background:#121a26;border:1px solid #2a3648;border-radius:16px;padding:26px 22px;color:#e8eef7}
#evp1230 h2{margin:0 0 6px;font-size:1.5rem;color:#fff}
#evp1230 .evp-sub{margin:0 0 18px;color:#aab8cc;font-size:.98rem}
#evp1230 .evp-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px}
#evp1230 .evp-card{background:#18202b;border:1px solid #2a3648;border-radius:12px;padding:18px 16px;text-align:left;cursor:pointer;color:#e8eef7;font-size:1rem;transition:border-color .15s}
#evp1230 .evp-card:hover,#evp1230 .evp-card:focus{border-color:#e8b830;outline:none}
#evp1230 .evp-card b{display:block;font-size:1.08rem;margin-bottom:6px;color:#fff}
#evp1230 .evp-card span{color:#aab8cc;font-size:.9rem;line-height:1.45;display:block}
#evp1230 label{display:block;margin:12px 0 4px;font-size:.92rem;color:#cdd8e6}
#evp1230 select,#evp1230 input[type=number]{width:100%;max-width:340px;padding:10px 12px;border-radius:8px;border:1px solid #2a3648;background:#0d1420;color:#fff;font-size:1rem}
#evp1230 .evp-row{display:flex;flex-wrap:wrap;gap:16px}
#evp1230 .evp-row>div{flex:1 1 220px}
#evp1230 .evp-btn{display:inline-block;margin-top:16px;background:#e8b830;color:#111;font-weight:700;border:none;border-radius:8px;padding:12px 22px;font-size:1rem;cursor:pointer}
#evp1230 .evp-back{background:none;border:none;color:#aab8cc;cursor:pointer;padding:0;margin-bottom:12px;font-size:.9rem;text-decoration:underline}
#evp1230 .evp-out{margin-top:18px;background:#0d1420;border:1px solid #2a3648;border-radius:12px;padding:18px}
#evp1230 .evp-out h3{margin:0 0 10px;color:#e8b830;font-size:1.12rem}
#evp1230 .evp-out ul{margin:0 0 12px;padding-left:20px;line-height:1.75}
#evp1230 .evp-ctas a{display:inline-block;margin:6px 10px 0 0;padding:11px 18px;border-radius:8px;font-weight:700;text-decoration:none}
#evp1230 .evp-ctas a.book{background:#e8b830;color:#111}
#evp1230 .evp-ctas a.call{border:1px solid #e8b830;color:#e8b830}
#evp1230 .evp-trust{margin-top:16px;font-size:.85rem;color:#8fa0b5;border-top:1px solid #2a3648;padding-top:12px;line-height:1.6}
#evp1230 .evp-check{display:inline-flex;align-items:center;gap:8px;margin-top:10px;font-size:.95rem;color:#cdd8e6}
@media(max-width:560px){#evp1230 .evp-box{padding:20px 14px}}
</style>
<div class="evp-box">
<h2>Plan your event transfer</h2>
<p class="evp-sub">Where are you travelling from? Pick your route and we&rsquo;ll match the journey time, the right car and the venue drop-off point.</p>
<div id="evpStep1" class="evp-cards">
<button type="button" class="evp-card" data-path="us"><b>&#127482;&#127480; Flying in from the USA</b><span>Land at Heathrow or Gatwick, driver waiting in arrivals with a name board, straight to your event.</span></button>
<button type="button" class="evp-card" data-path="gulf"><b>&#127760; Flying in from the Gulf &amp; Middle East</b><span>Executive cars, discreet pre-booked service, one fixed price per car agreed before you fly.</span></button>
<button type="button" class="evp-card" data-path="uk"><b>&#127468;&#127463; Travelling within the UK</b><span>Door-to-door from your postcode, group travels together, return pickup after the event.</span></button>
</div>
<div id="evpStep2" hidden>
<button type="button" class="evp-back" id="evpBack">&larr; choose a different starting point</button>
<div class="evp-row">
<div id="evpOriginWrap"><label for="evpOrigin">Arriving at</label><select id="evpOrigin"></select></div>
<div><label for="evpVenue">Event venue</label><select id="evpVenue">
<option value="excel">ExCeL London (E16)</option><option value="o2">The O2 (SE10)</option>
<option value="cw">Canary Wharf (E14)</option><option value="rah">Royal Albert Hall (SW7)</option>
<option value="ally">Alexandra Palace (N22)</option><option value="sbc">Southbank Centre (SE1)</option>
</select></div>
<div><label for="evpParty">Passengers</label><input type="number" id="evpParty" min="1" max="16" value="2"></div>
</div>
<div class="evp-check" id="evpReturnWrap" hidden><input type="checkbox" id="evpReturn"> <label for="evpReturn" style="display:inline;margin:0">I need a return pickup after the event</label></div>
<button type="button" class="evp-btn" id="evpGo">Show my plan</button>
<div class="evp-out" id="evpOut" hidden></div>
</div>
<div class="evp-trust">You are on <strong>getlondontransfer.co.uk</strong> &mdash; our only official website. TfL-licensed private hire operator, licence no. 11588. <a href="/scam-warning.html" style="color:#e8b830">How to spot copycat sites &rarr;</a><br>Rules and journey times last verified 30 December 2026. Your ticket, e-ticket and the venue&rsquo;s own instructions always override this planner.</div>
</div>
<script>
(function(){
var M={lhr:{excel:"50\u201380 min",o2:"50\u201375 min",cw:"45\u201370 min",rah:"30\u201350 min",ally:"50\u201375 min",sbc:"35\u201355 min"},
lgw:{excel:"60\u201390 min",o2:"55\u201380 min",cw:"55\u201380 min",rah:"50\u201370 min",ally:"70\u2013100 min",sbc:"45\u201365 min"},
stn:{excel:"60\u201375 min",o2:"60\u201380 min",cw:"55\u201370 min",rah:"65\u201385 min",ally:"45\u201365 min",sbc:"60\u201380 min"},
ltn:{excel:"60\u201380 min",o2:"60\u201385 min",cw:"55\u201375 min",rah:"50\u201370 min",ally:"40\u201355 min",sbc:"50\u201370 min"},
lcy:{excel:"10\u201315 min",o2:"15\u201320 min",cw:"8\u201312 min",rah:"35\u201350 min",ally:"40\u201355 min",sbc:"25\u201335 min"},
stp:{excel:"25\u201340 min",o2:"25\u201335 min",cw:"20\u201330 min",rah:"15\u201325 min",ally:"20\u201330 min",sbc:"10\u201315 min"}};
var VN={excel:"ExCeL London",o2:"The O2",cw:"Canary Wharf",rah:"Royal Albert Hall",ally:"Alexandra Palace",sbc:"Southbank Centre"};
var DROP={excel:"West or East entrance \u2014 tell us which hall your event uses",o2:"private-hire pickup and set-down at Car Park 1",cw:"your tower or venue entrance \u2014 give us the building name",rah:"Kensington Gore, SW7, by the main steps",ally:"the main West Hall entrance on Alexandra Palace Way",sbc:"Royal Festival Hall / Queen Elizabeth Hall side \u2014 exact point confirmed at booking"};
var ORG={us:[["lhr","Heathrow (LHR)"],["lgw","Gatwick (LGW)"],["lcy","London City (LCY)"],["stn","Stansted (STN)"],["ltn","Luton (LTN)"]],
gulf:[["lhr","Heathrow (LHR)"],["lgw","Gatwick (LGW)"],["stn","Stansted (STN)"],["lcy","London City (LCY)"],["ltn","Luton (LTN)"]],
uk:[["pc","My home address / postcode"],["stp","St Pancras (train)"],["lhr","Heathrow connection"],["lgw","Gatwick connection"]]};
function veh(n){if(n<=3)return"Saloon or Executive saloon (1\u20133 passengers)";if(n<=4)return"Estate (up to 4, extra boot space)";if(n<=6)return"6-Seater MPV";if(n<=8)return"8-Seater (a 9-seat vehicle carries 8 guests plus your driver)";return"two or more vehicles \u2014 larger groups travel in convoy, one fixed price per car";}
var path="us",s1=document.getElementById("evpStep1"),s2=document.getElementById("evpStep2"),org=document.getElementById("evpOrigin"),out=document.getElementById("evpOut");
s1.addEventListener("click",function(e){var c=e.target.closest(".evp-card");if(!c)return;path=c.getAttribute("data-path");
org.innerHTML=ORG[path].map(function(o){return '<option value="'+o[0]+'">'+o[1]+"</option>";}).join("");
document.getElementById("evpReturnWrap").hidden=(path!=="uk");
s1.hidden=true;s2.hidden=false;out.hidden=true;});
document.getElementById("evpBack").addEventListener("click",function(){s2.hidden=true;s1.hidden=false;});
document.getElementById("evpGo").addEventListener("click",function(){
var o=org.value,v=document.getElementById("evpVenue").value,n=parseInt(document.getElementById("evpParty").value||"2",10);
var li=[];
if(M[o])li.push("<li><strong>Typical journey:</strong> "+M[o][v]+" to "+VN[v]+" \u2014 we track live traffic and tell you if you should leave earlier.</li>");
else li.push("<li><strong>Door-to-door:</strong> one car from your address to "+VN[v]+", fixed price for the whole car agreed when you book.</li>");
li.push("<li><strong>Recommended car:</strong> "+veh(n)+".</li>");
li.push("<li><strong>Drop-off:</strong> "+DROP[v]+".</li>");
if(path==="us")li.push("<li><strong>Landing from the US:</strong> we track your flight, your driver waits inside arrivals with a name board, and the first 60 minutes after landing are free. The fare is fixed in GBP when you book \u2014 your card statement converts it at your bank&rsquo;s own rate.</li>");
if(path==="gulf")li.push("<li><strong>Pre-booked and discreet:</strong> licensed private hire with a meet-and-greet name board, one fixed price per car and no meter. Tell us any requirements when you book and we confirm them before pickup.</li>");
if(path==="uk"&&document.getElementById("evpReturn").checked)li.push("<li><strong>Return pickup:</strong> we schedule your driver for 15\u201320 minutes after the event&rsquo;s scheduled end and monitor for overruns, so the car is there when you walk out.</li>");
li.push("<li><strong>Flexible:</strong> free cancellation or changes up to 24 hours before pickup; card payment and VAT receipts available.</li>");
out.innerHTML="<h3>Your "+VN[v]+" transfer plan</h3><ul>"+li.join("")+"</ul><div class=\"evp-ctas\"><a class=\"book\" href=\"/getlondontransfer-booking/\">Get my fixed price</a><a class=\"call\" href=\"tel:+442088889988\">Call 020 8888 9988</a></div>";
out.hidden=false;});
})();
</script>
</section>
'''

s = open(F, encoding='utf-8').read()
if 'evp1230' in s:
    print('already installed')
elif ANCHOR not in s:
    print('ANCHOR NOT FOUND')
else:
    s = s.replace(ANCHOR, WIDGET + ANCHOR, 1)
    print('insert ready | page becomes', len(s), 'bytes')
    if APPLY:
        with open('/root/px/glevents1230.jsonl', 'a') as u:
            u.write(json.dumps({'path': F, 'widget': 'evp1230'}) + '\n')
        open(F, 'w', encoding='utf-8').write(s)
        print('APPLIED')
    else:
        print('DRY RUN')
