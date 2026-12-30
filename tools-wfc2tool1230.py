#!/usr/bin/env python3
"""WFC blog/what-time-to-arrive-southampton-cruise-terminal.html: insert the
Southampton pickup-time calculator (Tool 2). Inputs: sailing date & time,
optional boarding slot, origin, transatlantic/tight-tide flag. Output: a
worked-backwards timeline (check-in closes / be at terminal / leave by) using
the page's own rules: check-in closes 60 min before sailing (90 for
transatlantic or tight tide); arrive at the start of your slot, or plan 90 min
before sailing with no slot; +30 min on Friday/Saturday; winter margin for
December; too-early detection suggests the page's West Quay advice. Drive
bands are the typical times from our own route guides. Design distinct from
other tools (vertical timeline chips). Idempotent marker wfc2t1230.
Undo: /root/px/wfc2tool1230.jsonl"""
import json, sys

APPLY = '--apply' in sys.argv
F = '/var/www/woodfordchauffeurcars.co.uk/blog/what-time-to-arrive-southampton-cruise-terminal.html'
ANCHOR = '<h2 id="work-backwards">'

W = r'''<section id="wfc2t1230" aria-label="Cruise pickup time calculator" style="margin:28px 0">
<style>
#wfc2t1230 .t2-box{background:#f4f8fb;border:1px solid #cfdde8;border-radius:14px;padding:22px 20px}
#wfc2t1230 h2{margin:0 0 4px;font-size:1.3rem}
#wfc2t1230 .t2-sub{margin:0 0 14px;color:#51616e;font-size:.95rem}
#wfc2t1230 .t2-grid{display:flex;flex-wrap:wrap;gap:14px}
#wfc2t1230 .t2-grid>div{flex:1 1 160px;min-width:150px}
#wfc2t1230 label{display:block;font-size:.84rem;color:#3c4a55;margin-bottom:4px;font-weight:600}
#wfc2t1230 input,#wfc2t1230 select{width:100%;padding:9px 10px;border:1px solid #b9cbd9;border-radius:8px;font-size:.98rem;background:#fff}
#wfc2t1230 .t2-check{display:flex;align-items:center;gap:7px;font-size:.9rem;color:#3c4a55;margin-top:10px}
#wfc2t1230 .t2-btn{margin-top:14px;background:#0f4c75;color:#fff;border:none;border-radius:8px;padding:11px 22px;font-weight:700;font-size:1rem;cursor:pointer}
#wfc2t1230 .t2-tl{margin-top:18px;border-left:3px solid #0f4c75;padding-left:18px}
#wfc2t1230 .t2-step{position:relative;margin-bottom:14px}
#wfc2t1230 .t2-step:before{content:"";position:absolute;left:-25px;top:4px;width:11px;height:11px;border-radius:50%;background:#0f4c75}
#wfc2t1230 .t2-step b{font-size:1.05rem}
#wfc2t1230 .t2-step p{margin:2px 0 0;font-size:.9rem;color:#51616e;line-height:1.5}
#wfc2t1230 .t2-warn{margin-top:14px;padding:12px 14px;border-radius:8px;font-size:.93rem;line-height:1.55}
#wfc2t1230 .t2-warn.red{background:#fdecea;border:1px solid #e8aFA5;color:#8a2518}
#wfc2t1230 .t2-warn.amber{background:#fff7e0;border:1px solid #e6d28f;color:#6b5712}
#wfc2t1230 .t2-ctas{margin-top:14px}
#wfc2t1230 .t2-ctas a{display:inline-block;margin:4px 10px 0 0;padding:10px 18px;border-radius:8px;font-weight:700;text-decoration:none}
#wfc2t1230 .t2-ctas a.bk{background:#0f4c75;color:#fff}
#wfc2t1230 .t2-ctas a.pc{border:1px solid #0f4c75;color:#0f4c75}
#wfc2t1230 .t2-note{margin-top:10px;font-size:.8rem;color:#7b8893;line-height:1.55}
</style>
<div class="t2-box">
<h2>What time should your car collect you?</h2>
<p class="t2-sub">Enter your sailing and we&rsquo;ll work the whole morning backwards &mdash; check-in close, terminal arrival and the time to leave your door.</p>
<div class="t2-grid">
<div><label for="t2d">Sailing date</label><input id="t2d" type="date"></div>
<div><label for="t2s">Published sailing time</label><input id="t2s" type="time" value="16:30"></div>
<div><label for="t2slot">Boarding slot start (if on e-ticket)</label><input id="t2slot" type="time"></div>
<div><label for="t2o">Setting off from</label><select id="t2o">
<option value="lhr">Heathrow Airport</option><option value="lgw">Gatwick Airport</option>
<option value="cl">Central London</option><option value="wf">Woodford &amp; west Essex</option>
<option value="so">Southampton hotel</option></select></div>
</div>
<div class="t2-check"><input id="t2t" type="checkbox"> <label for="t2t" style="display:inline;margin:0;font-weight:400">Transatlantic sailing or tight tide (90-minute check-in close)</label></div>
<button type="button" class="t2-btn" id="t2go">Work my morning backwards</button>
<div id="t2out" hidden></div>
<p class="t2-note">Rules last verified 30 December 2026. Drive bands are the typical times from our route guides &mdash; we track live traffic on the day and bring the pickup forward if conditions demand. Your e-ticket and the cruise line&rsquo;s own instructions always override this calculator. Re-run it when your boarding slot lands.</p>
</div>
<script>
(function(){
var DRIVE={lhr:[75,95,"Heathrow"],lgw:[105,135,"Gatwick"],cl:[120,150,"Central London"],wf:[150,180,"Woodford &amp; west Essex"],so:[10,20,"your Southampton hotel"]};
function fmt(m){m=((m%1440)+1440)%1440;var h=Math.floor(m/60),x=m%60;return (h<10?"0":"")+h+":"+(x<10?"0":"")+x;}
document.getElementById("t2go").addEventListener("click",function(){
var d=document.getElementById("t2d").value,st=document.getElementById("t2s").value,slot=document.getElementById("t2slot").value,
o=document.getElementById("t2o").value,ta=document.getElementById("t2t").checked;
if(!st){return;}
var sm=parseInt(st.slice(0,2),10)*60+parseInt(st.slice(3,5),10);
var closeAt=sm-(ta?90:60);
var arrive=slot?(parseInt(slot.slice(0,2),10)*60+parseInt(slot.slice(3,5),10)):(sm-90);
var extras=[],pad=0,day=d?new Date(d+"T12:00:00").getDay():-1,mon=d?new Date(d+"T12:00:00").getMonth():-1;
if(day===5||day===6){pad+=30;extras.push("+30 min Friday/Saturday traffic allowance");}
if(mon===11){pad+=30;extras.push("+30 min winter margin for a December sailing");}
var dr=DRIVE[o],leave=arrive-dr[1]-pad;
var steps='<div class="t2-tl">'
+'<div class="t2-step"><b>'+fmt(leave)+' &mdash; leave '+dr[2]+'</b><p>Drive band '+dr[0]+'&ndash;'+dr[1]+' min'+(extras.length?' '+extras.join(', '):'')+'. Luggage loaded once; your driver drops you at the terminal door.</p></div>'
+'<div class="t2-step"><b>'+fmt(arrive)+' &mdash; at the terminal</b><p>'+(slot?'The start of your boarding slot &mdash; arriving at the start, not hours early, is exactly what the port asks.':'No slot on your ticket yet, so we plan for 90 minutes before the published sailing. Re-run this when the e-ticket arrives.')+'</p></div>'
+'<div class="t2-step"><b>'+fmt(closeAt)+' &mdash; check-in closes</b><p>'+(ta?'90 minutes before sailing for transatlantic or tight-tide departures.':'60 minutes before the published sailing time.')+'</p></div>'
+'<div class="t2-step"><b>'+fmt(sm)+' &mdash; ship sails</b><p>Enjoy the voyage.</p></div></div>';
var warn="";
if(arrive>closeAt)warn='<div class="t2-warn red"><strong>Too tight:</strong> that arrival is after check-in closes at '+fmt(closeAt)+'. Move your arrival earlier &mdash; at least 30 minutes before close &mdash; or you risk being refused boarding.</div>';
else if(closeAt-arrive<15)warn='<div class="t2-warn amber"><strong>Cutting it fine:</strong> only '+(closeAt-arrive)+' minutes before check-in closes. Build in more margin.</div>';
else if(slot&&(sm-90-arrive>45))warn='<div class="t2-warn amber"><strong>Very early:</strong> terminals have few facilities before check-in opens &mdash; a coffee stop at West Quay beats waiting at the kerb.</div>';
if(d&&mon===11&&new Date(d+"T12:00:00").getDate()===25)warn+='<div class="t2-warn amber"><strong>Christmas Day sailing:</strong> no rail fallback runs &mdash; a pre-booked car is the only timed option, so book early.</div>';
document.getElementById("t2out").innerHTML=steps+warn
+'<div class="t2-ctas"><a class="bk" href="/booking/">Book this pickup</a><a class="pc" href="/southampton-cruise-terminal-postcodes.html">Terminal postcodes &amp; dock gates</a><a class="pc" href="tel:+442036678510">020 3667 8510</a></div>';
document.getElementById("t2out").hidden=false;});
})();
</script>
</section>
'''

s = open(F, encoding='utf-8').read()
if 'wfc2t1230' in s:
    print('already installed')
elif ANCHOR not in s:
    print('ANCHOR NOT FOUND')
else:
    s = s.replace(ANCHOR, W + ANCHOR, 1)
    print('insert ready | page becomes', len(s), 'bytes')
    if APPLY:
        with open('/root/px/wfc2tool1230.jsonl', 'a') as u:
            u.write(json.dumps({'path': F, 'widget': 'wfc2t1230'}) + '\n')
        open(F, 'w', encoding='utf-8').write(s)
        print('APPLIED')
    else:
        print('DRY RUN')
