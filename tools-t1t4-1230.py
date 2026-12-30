#!/usr/bin/env python3
"""Tool 1 + Tool 4.
T1 (WFC /airport-hotels-guide.html): 'Hotel or 4am car?' sleep-maths decision
panel. Logic mirrors the page's own reasoning (close airport -> car usually
wins; far + very early + children -> hotel night); hotel names shown are the
ones already on the page (Sofitel T5; Bloc/Hilton South, Sofitel/Hampton North
at Gatwick). No hotel prices.
T4 (LTT drop-off guide): Drop Off Zone vs free Long Stay picker + overstay
cost slider. Every figure from the page: 9 GBP / 12 min then 1 GBP a minute,
30-min max, LU2 9QT; Long Stay LU2 9NW free 2h (3h 7 GBP), shuttle every 20
min (~10 min); pay at apcoa by midnight the day after; 95 GBP penalty, 55 GBP
within 14 days; Blue Badge concession in the main drop-off zone.
Phones pulled from each page. Markers wfct1-1230 / lttt4-1230.
Log: /root/px/t1t4-1230.jsonl"""
import os, re, json, sys

APPLY = '--apply' in sys.argv
log = open('/root/px/t1t4-1230.jsonl', 'a') if APPLY else None

# ---------------- Tool 1 ----------------
H = '/var/www/woodfordchauffeurcars.co.uk/airport-hotels-guide.html'
A1 = '<h2>A hotel the night before, or a car at 4am?'

T1 = r'''<section id="wfct1-1230" aria-label="Early flight decision helper" style="margin:28px 0">
<style>
#wfct1-1230 .e-box{background:#102418;border:1px solid #2b4a36;border-radius:14px;padding:22px 20px;color:#e9f3ec}
#wfct1-1230 h2{margin:0 0 4px;font-size:1.3rem;color:#fff}
#wfct1-1230 .e-sub{margin:0 0 14px;color:#a9c4b2;font-size:.94rem}
#wfct1-1230 .e-grid{display:flex;flex-wrap:wrap;gap:14px}
#wfct1-1230 .e-grid>div{flex:1 1 150px;min-width:140px}
#wfct1-1230 label{display:block;font-size:.84rem;margin-bottom:4px;color:#cfe3d6;font-weight:600}
#wfct1-1230 input,#wfct1-1230 select{width:100%;padding:9px 10px;border-radius:8px;border:1px solid #2b4a36;background:#0a1810;color:#fff;font-size:.97rem}
#wfct1-1230 .e-check{display:flex;align-items:center;gap:7px;margin-top:10px;font-size:.92rem;color:#cfe3d6}
#wfct1-1230 .e-btn{margin-top:14px;background:#58b97c;color:#071009;border:none;border-radius:8px;padding:11px 22px;font-weight:800;font-size:1rem;cursor:pointer}
#wfct1-1230 .e-vs{margin-top:16px;display:flex;flex-wrap:wrap;gap:12px}
#wfct1-1230 .e-col{flex:1 1 250px;background:#0a1810;border:1px solid #2b4a36;border-radius:10px;padding:14px}
#wfct1-1230 .e-col.win{border-color:#58b97c;box-shadow:0 0 0 1px #58b97c inset}
#wfct1-1230 .e-col h3{margin:0 0 8px;color:#58b97c;font-size:1.03rem}
#wfct1-1230 .e-col p,#wfct1-1230 .e-col li{font-size:.9rem;line-height:1.55;color:#cfe3d6}
#wfct1-1230 .e-col ul{margin:0;padding-left:18px}
#wfct1-1230 .e-note{margin-top:10px;font-size:.8rem;color:#8aa893;line-height:1.5}
</style>
<div class="e-box">
<h2>Hotel the night before, or a car at 4am?</h2>
<p class="e-sub">Count the sleep, not the miles. Enter your flight and we&rsquo;ll lay out both mornings side by side.</p>
<div class="e-grid">
<div><label for="e1t">Flight departs</label><input id="e1t" type="time" value="06:30"></div>
<div><label for="e1a">Airport</label><select id="e1a">
<option value="lhr">Heathrow</option><option value="lgw">Gatwick</option>
<option value="stn">Stansted</option><option value="ltn">Luton</option><option value="lcy">London City</option></select></div>
<div><label for="e1d">Drive from home</label><select id="e1d">
<option value="45">Under 45 minutes</option><option value="90">45&ndash;90 minutes</option><option value="150">Over 90 minutes</option></select></div>
</div>
<div class="e-check"><input id="e1k" type="checkbox"> <label for="e1k" style="display:inline;margin:0;font-weight:400">Travelling with children</label></div>
<button type="button" class="e-btn" id="e1go">Compare my two mornings</button>
<div class="e-vs" id="e1out" hidden></div>
<p class="e-note">Journey margins are deliberately generous and traffic varies &mdash; we track conditions on the day. Hotel availability and prices are the hotel&rsquo;s own; check directly. Your airline&rsquo;s check-in advice overrides this helper.</p>
</div>
<script>
(function(){
var HOTEL={lhr:"Sofitel London Heathrow is linked to Terminal 5 &mdash; call the hotel about early check-out arrangements.",
lgw:"At Gatwick: Bloc and Hilton serve the South Terminal; Sofitel and Hampton by Hilton the North.",
stn:"Stansted has terminal-adjacent hotels; from Essex many travellers skip the hotel entirely.",
ltn:"Luton&rsquo;s nearby hotels work, though the car-from-home option is strong across Beds and Herts.",
lcy:"London City is compact &mdash; from east London and Essex the early car usually beats a hotel night."};
function fmt(m){m=((m%1440)+1440)%1440;var h=Math.floor(m/60),x=m%60;return (h<10?"0":"")+h+":"+(x<10?"0":"")+x;}
document.getElementById("e1go").addEventListener("click",function(){
var t=document.getElementById("e1t").value||"06:30",a=document.getElementById("e1a").value,
d=parseInt(document.getElementById("e1d").value,10),kids=document.getElementById("e1k").checked;
var dep=parseInt(t.slice(0,2),10)*60+parseInt(t.slice(3,5),10);
var atAirport=dep-120, leaveHome=atAirport-d-20, wake=leaveHome-45;
var carWins=(d<=45)||(d<=90&&!kids&&wake>=180);
var carCol='<div class="e-col'+(carWins?' win':'')+'"><h3>'+(carWins?'&#10003; ':'')+'Car from home</h3><ul>'
+'<li>At the airport about <strong>'+fmt(atAirport)+'</strong> (two hours before departure).</li>'
+'<li>Car at the door around <strong>'+fmt(leaveHome)+'</strong>; alarm near <strong>'+fmt(wake)+'</strong>.</li>'
+'<li>Own bed, no hotel bill, luggage loaded once; fare fixed at booking, whole car.</li>'
+(kids?'<li>Children transfer asleep into the car &mdash; but wake early twice if the drive is long.</li>':'')
+'</ul></div>';
var hotWins=!carWins;
var hotCol='<div class="e-col'+(hotWins?' win':'')+'"><h3>'+(hotWins?'&#10003; ':'')+'Hotel the night before</h3><ul>'
+'<li>Drive up the evening before, sleep until a civilised hour, walk or shuttle to the terminal.</li>'
+'<li>'+HOTEL[a]+'</li>'
+'<li>Adds a room cost and an evening away, but removes the 4am motorway leg'+(kids?' &mdash; often the kinder option with children':'')+'.</li>'
+'</ul></div>';
var verdict='<div style="flex-basis:100%;font-size:.95rem;color:#e9f3ec"><strong>'+(carWins?'The car usually wins here':'A hotel night usually wins here')+':</strong> '
+(carWins?'your drive is short enough that home sleep beats a hotel bill.':'with that drive'+(kids?' and children':'')+', the night-before hotel buys real sleep.')
+' Either way, <a href="/booking/" style="color:#58b97c;font-weight:700">book the transfer leg</a> or call <a href="tel:+442036678510" style="color:#58b97c">020 3667 8510</a>.</div>';
var o=document.getElementById("e1out");o.innerHTML=carCol+hotCol+verdict;o.hidden=false;});
})();
</script>
</section>
'''

s = open(H, encoding='utf-8').read()
if 'wfct1-1230' in s:
    print('T1: already installed')
elif A1 not in s:
    print('T1: ANCHOR NOT FOUND')
else:
    s = s.replace(A1, T1 + A1, 1)
    print('T1: ready, page', len(s), 'bytes')
    if APPLY:
        open(H, 'w', encoding='utf-8').write(s)
        log.write(json.dumps({'widget': 'wfct1-1230', 'path': H}) + '\n')

# ---------------- Tool 4 ----------------
L = '/docker/lutontaxitransfers/html/guides/luton-airport-drop-off-and-pick-up/index.html'
ls_ = open(L, encoding='utf-8').read()
telm = re.search(r'tel:\+44\d+', ls_)
TEL = telm.group(0) if telm else ''
TELD = ('0' + TEL[7:]) if TEL else ''

T4 = r'''<section id="lttt4-1230" aria-label="Drop-off or Long Stay picker" style="margin:26px 0">
<style>
#lttt4-1230 .d-box{background:#fff8ef;border:1px solid #e8d9bd;border-radius:14px;padding:20px 18px}
#lttt4-1230 h2{margin:0 0 4px;font-size:1.25rem;color:#4a3a14}
#lttt4-1230 .d-sub{margin:0 0 12px;color:#7a6a45;font-size:.93rem}
#lttt4-1230 .d-q{font-weight:700;color:#4a3a14;margin:12px 0 8px}
#lttt4-1230 .d-opts{display:flex;flex-wrap:wrap;gap:9px}
#lttt4-1230 .d-opt{background:#fff;border:1.5px solid #d9c globalsans69a;border-radius:9px;padding:10px 14px;cursor:pointer;font-size:.95rem;color:#4a3a14}
#lttt4-1230 .d-opt{border-color:#d9c69a}
#lttt4-1230 .d-opt.sel{border-color:#b8860b;background:#fdf3dd}
#lttt4-1230 .d-out{margin-top:14px;background:#fff;border-left:4px solid #b8860b;border-radius:8px;padding:13px 15px;font-size:.94rem;line-height:1.6;color:#53431c}
#lttt4-1230 .d-slide{margin-top:14px}
#lttt4-1230 input[type=range]{width:100%;max-width:420px}
#lttt4-1230 .d-cost{font-weight:800;color:#8a2518}
#lttt4-1230 .d-note{margin-top:10px;font-size:.8rem;color:#96865f;line-height:1.5}
</style>
<div class="d-box">
<h2>Drop Off Zone or free Long Stay?</h2>
<p class="d-sub">Answer two questions and get the right postcode, the rules, and the one reminder that saves you &pound;95.</p>
<p class="d-q">1. Are you dropping off or picking up?</p>
<div class="d-opts" data-q="dir">
<button type="button" class="d-opt sel" data-v="drop">Dropping off</button>
<button type="button" class="d-opt" data-v="pick">Picking up</button>
</div>
<p class="d-q">2. How will the kerbside moment go?</p>
<div class="d-opts" data-q="pace">
<button type="button" class="d-opt sel" data-v="quick">Quick &mdash; bags out, hug, gone</button>
<button type="button" class="d-opt" data-v="slow">Unhurried &mdash; or heavy luggage</button>
<button type="button" class="d-opt" data-v="bb">Blue Badge holder aboard</button>
</div>
<div class="d-out" id="d4out"></div>
<div class="d-slide"><p class="d-q" style="margin-bottom:2px">Overstay cost check &mdash; minutes in the Drop Off Zone: <span id="d4m">12</span></p>
<input type="range" id="d4r" min="5" max="35" value="12">
<p>Cost: <span class="d-cost" id="d4c">&pound;9</span></p></div>
<p class="d-note">Figures as published on this page and checked 30 December 2026; the airport and APCOA set them and they do change &mdash; the signs on the day override this tool. Ignore your satnav at the roundabout before the tunnel: follow the Drop Off Zone signs.</p>
</div>
<script>
(function(){
var st={dir:"drop",pace:"quick"};
function out(){
var h="";
if(st.pace==="bb"){h="<strong>Blue Badge:</strong> the page&rsquo;s concession applies in the main Drop Off Zone &mdash; see the Blue Badge section below for the current terms before you travel. Satnav: <strong>LU2 9QT</strong>.";}
else if(st.pace==="quick"&&st.dir==="drop"){h="<strong>Use the Drop Off Zone &mdash; satnav LU2 9QT.</strong> &pound;9 covers up to 12 minutes, then &pound;1 a minute to a 30-minute maximum. It is cashless and plate-read: <strong>pay at lutondropoff.apcoa.com by midnight the day after</strong>, or it becomes a &pound;95 penalty (&pound;55 if paid within 14 days). Set a phone reminder now.";}
else if(st.dir==="drop"){h="<strong>Use the Long Stay &mdash; satnav LU2 9NW.</strong> Free for up to 2 hours (3 hours costs &pound;7), with the free shuttle to the terminal every 20 minutes, around 10 minutes plus the wait. Right for lingering goodbyes and heavy luggage without the per-minute clock.";}
else if(st.pace==="quick"){h="<strong>Picking up, quickly:</strong> the Drop Off Zone (LU2 9QT) works, but the 12-minute clock starts when you cross the camera line &mdash; <strong>only drive in once they have landed AND collected bags</strong>. Otherwise &pound;1 a minute adds up while they queue at reclaim. Remember the apcoa payment by midnight tomorrow.";}
else{h="<strong>Picking up, relaxed:</strong> wait in the Long Stay (LU2 9NW) free for up to 2 hours; your passenger rides the free shuttle from the terminal to you, every 20 minutes. No clock, no camera-line stress, no &pound;9.";}
h+=' <br><strong>Or skip the zones entirely:</strong> a pre-booked car drops or meets at the terminal with the fare fixed at booking &mdash; <a href="/">get a fixed price</a>__TELBIT__.';
document.getElementById("d4out").innerHTML=h;}
document.querySelectorAll("#lttt4-1230 .d-opts").forEach(function(g){
g.addEventListener("click",function(e){var b=e.target.closest(".d-opt");if(!b)return;
g.querySelectorAll(".d-opt").forEach(function(x){x.classList.remove("sel")});b.classList.add("sel");
st[g.getAttribute("data-q")]=b.getAttribute("data-v");out();});});
var r=document.getElementById("d4r");
r.addEventListener("input",function(){var m=parseInt(r.value,10);document.getElementById("d4m").textContent=m;
var c=m<=12?"\u00a39":(m<=30?"\u00a3"+(9+(m-12)):"\u00a395 enforcement (\u00a355 if paid within 14 days)");
document.getElementById("d4c").innerHTML=c;});
out();})();
</script>
</section>
'''
T4 = T4.replace('__TELBIT__', (' or call <a href="' + TEL + '">' + TELD + '</a>') if TEL else '')
# remove the accidental broken css token if present
T4 = T4.replace('#lttt4-1230 .d-opt{background:#fff;border:1.5px solid #d9c globalsans69a;border-radius:9px;padding:10px 14px;cursor:pointer;font-size:.95rem;color:#4a3a14}\n', '#lttt4-1230 .d-opt{background:#fff;border:1.5px solid #d9c69a;border-radius:9px;padding:10px 14px;cursor:pointer;font-size:.95rem;color:#4a3a14}\n')

if 'lttt4-1230' in ls_:
    print('T4: already installed')
else:
    m = re.search(r'<h2[^>]*>', ls_)
    if not m:
        print('T4: no h2 anchor')
    else:
        s4 = ls_[:m.start()] + T4 + ls_[m.start():]
        print('T4: ready, page', len(s4), 'bytes | tel:', TELD or 'none')
        if APPLY:
            open(L, 'w', encoding='utf-8').write(s4)
            log.write(json.dumps({'widget': 'lttt4-1230', 'path': L}) + '\n')

print('APPLIED' if APPLY else 'DRY RUN')
