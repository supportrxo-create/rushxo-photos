#!/usr/bin/env python3
"""Build two international-transit tools on heathrowlicensedtaxis.co.uk.
All figures are sourced and cited; nothing invented. [--apply]"""
import os,re,sys
APPLY='--apply' in sys.argv
R='/docker/heathrowlicensedtaxis/html'
DONOR=os.path.join(R,'tools','heathrow-arrivals-checklist','index.html')
src=open(DONOR,encoding='utf-8',errors='replace').read()

CSS="""<style>
.tk{max-width:900px}
.tk h2{color:#0b3c66;margin-top:1.8rem}
.tk-form{background:#f4f7fa;border:1px solid #d7dfe7;border-radius:8px;padding:1.1rem 1.2rem;margin:1.2rem 0}
.tk-row{display:flex;flex-wrap:wrap;gap:1rem;margin-bottom:.8rem}
.tk-row label{flex:1 1 200px;font-size:.93rem;font-weight:650;color:#0b3c66}
.tk-row select,.tk-row input{width:100%;margin-top:.3rem;padding:.55rem .6rem;border:1px solid #c3ced8;border-radius:5px;font-size:1rem;background:#fff}
.tk-out{border:2px solid #0b3c66;border-radius:8px;padding:1.1rem 1.2rem;margin:1.2rem 0;background:#fff}
.tk-out h3{margin:.1rem 0 .7rem;color:#0b3c66;font-size:1.12rem}
.tk-steps{counter-reset:k;list-style:none;padding:0;margin:.6rem 0}
.tk-steps li{counter-increment:k;position:relative;padding:.55rem 0 .55rem 2.5rem;border-bottom:1px solid #e8edf2}
.tk-steps li:last-child{border-bottom:0}
.tk-steps li::before{content:counter(k);position:absolute;left:0;top:.5rem;width:1.75rem;height:1.75rem;border-radius:50%;background:#0b3c66;color:#fff;font-weight:700;font-size:.85rem;display:flex;align-items:center;justify-content:center}
.tk-steps li.skip{opacity:.45}
.tk-steps li.skip::before{background:#9aa7b3}
.tk-flag{background:#fff6e5;border-left:4px solid #e8a033;border-radius:5px;padding:.8rem 1rem;margin:.9rem 0}
.tk-warn{background:#fdeceb;border-left:4px solid #c0392b;border-radius:5px;padding:.8rem 1rem;margin:.9rem 0}
.tk-ok{background:#eaf6ee;border-left:4px solid #2e8b57;border-radius:5px;padding:.8rem 1rem;margin:.9rem 0}
.tk-src{font-size:.86rem;color:#5a6672;border-top:1px solid #e3e9ee;margin-top:1.6rem;padding-top:.8rem}
.tk-src a{color:#0b3c66}
.tk-cta{display:inline-block;background:#f0a500;color:#14222e;font-weight:700;padding:.8rem 1.5rem;border-radius:6px;text-decoration:none;margin:.5rem .4rem .5rem 0}
.tk-cta.b{background:#0b3c66;color:#fff}
@media(max-width:600px){.tk-row label{flex:1 1 100%}.tk-cta{display:block;text-align:center;margin:.5rem 0}}
</style>"""

SOURCES="""<div class="tk-src"><strong>Where these figures come from.</strong>
Gatwick's connection guidance: <a href="https://www.gatwickairport.com/flights/flight-connections.html" rel="nofollow noopener" target="_blank">gatwickairport.com</a>.
Heathrow's connections page: <a href="https://www.heathrow.com/connecting-flights" rel="nofollow noopener" target="_blank">heathrow.com</a>.
Separate-ticket guidance and the gate cut-off: <a href="https://www.britishairways.com/en-gb/information/airport-information/flight-connections" rel="nofollow noopener" target="_blank">British Airways</a>.
Transit visas: <a href="https://www.gov.uk/transit-visa" rel="nofollow noopener" target="_blank">gov.uk</a>.
Always confirm your own connection time with the airline you booked with &mdash; it is the airline, not the airport, that sets it.</div>"""

TOOL1 = """<main id="top">"""+CSS+"""<div class="tk">
<h1>Airport Connection Checker: How Long Do You Need?</h1>
<p>Most connection advice online quotes a single number. That number does not exist. <strong>Heathrow does not publish an airport-wide minimum connection time at all</strong> &mdash; it tells passengers the airline sets it. Gatwick does publish guidance, but it applies only in specific circumstances. And if you booked two separate tickets, none of it applies to you.</p>
<p>Answer three questions and this tells you what actually applies to your connection, and what you will physically have to do.</p>

<div class="tk-form">
 <div class="tk-row">
  <label>Which airport are you connecting at?
   <select id="ap"><option value="lhr">London Heathrow (LHR)</option><option value="lgw">London Gatwick (LGW)</option></select></label>
  <label>How did you book?
   <select id="tk"><option value="one">One ticket (a single booking)</option><option value="two">Two separate tickets</option></select></label>
 </div>
 <div class="tk-row">
  <label>Does your next flight leave from a different terminal?
   <select id="tm"><option value="same">Same terminal</option><option value="diff">Different terminal</option><option value="dk">I don't know yet</option></select></label>
  <label>Are you arriving from inside the UK or Ireland?
   <select id="uk"><option value="no">No &mdash; arriving from abroad</option><option value="yes">Yes &mdash; UK or Ireland</option></select></label>
 </div>
</div>
<div class="tk-out" id="out" aria-live="polite"></div>
"""+SOURCES+"""
<h2>The part people get wrong</h2>
<p>The single biggest factor is not the airport and not the terminal. It is whether your flights are on <strong>one ticket or two</strong>.</p>
<p>On one ticket, the airline has sold you a connection it considers viable, your bags are usually checked through, and if the first flight runs late the airline is the one rebooking you. On two separate tickets you are not a connecting passenger at all. You are a passenger arriving, and then a different passenger departing. You clear immigration, collect your bags, check in again, and clear security again &mdash; and if the first flight is late, nobody owes you the second one.</p>
<div class="tk-flag"><strong>Gatwick is stricter than most people expect.</strong> Gatwick tells connecting passengers they need to enter the UK to catch their onward flight, which means going through passport control even on a short connection. Depending on your nationality and route you may need a UK transit visa &mdash; that depends on who you are and where you are going, not on how long you are stopping.</div>

<h2>If your connection changes airport</h2>
<p>Connecting from Heathrow to Gatwick, Stansted or Luton is not an airline connection at all. It is a journey across London between two separate airports, on two separate tickets, with your luggage. The time it takes depends on traffic and the route, and no airline is protecting it.</p>
<p>This is the one case where a pre-booked car is doing something a train cannot: one vehicle, door to door, with the bags, booked around the flight rather than a timetable.</p>
<p><a class="tk-cta" href="/booking/">Get a fixed fare between airports</a><a class="tk-cta b" href="/tools/after-you-land/">See the step-by-step arrival timeline</a></p>
</div>
<script>
(function(){
 var ap=document.getElementById('ap'),tk=document.getElementById('tk'),tm=document.getElementById('tm'),uk=document.getElementById('uk'),out=document.getElementById('out');
 function esc(s){return String(s).replace(/[&<>]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c];});}
 function render(){
  var A=ap.value,T=tk.value,M=tm.value,U=uk.value,h='';
  var isLGW=A==='lgw';
  h+='<h3>What applies to your connection</h3>';
  if(T==='two'){
   h+='<div class="tk-warn"><strong>Published minimum connection times do not apply to you.</strong> With two separate tickets you are not treated as a connecting passenger. Heathrow says so directly, and British Airways recommends allowing <strong>a minimum of 4 hours</strong> for a separate-ticket connection through Heathrow, because you have to reclaim baggage and may have to change terminals.</div>';
  } else if(isLGW){
   h+='<div class="tk-ok"><strong>Gatwick advises at least '+(M==='diff'?'90 minutes':'60 minutes')+'.</strong> That is Gatwick\\'s guidance for passengers who already hold a boarding pass for the onward flight'+(M==='diff'?', where the next flight leaves from the other terminal':', with the next flight from the same terminal')+'. Your airline may require more, so check with them before booking.</div>';
   if(M==='dk') h+='<div class="tk-flag">You picked &ldquo;I don\\'t know yet&rdquo;. Gatwick\\'s guidance is 60 minutes within one terminal and 90 minutes between terminals, so plan on 90 until you know which it is.</div>';
  } else {
   h+='<div class="tk-flag"><strong>Heathrow does not publish a single minimum connection time.</strong> Heathrow states that your connection time depends on your route, airline and whether you change terminals, and that you should confirm it with your airline. Any &ldquo;Heathrow minimum is X minutes&rdquo; figure you find elsewhere is not from Heathrow.</div>';
  }
  if(isLGW && U==='no'){
   h+='<div class="tk-warn"><strong>You will go through passport control.</strong> Gatwick tells connecting passengers they need to enter the UK to catch the next flight, even for a short connection. Depending on your nationality and route you may need a UK transit visa &mdash; check the UK government guidance before you book, not at the airport.</div>';
  }
  h+='<h3>What you will actually have to do</h3><ol class="tk-steps">';
  var steps=[];
  steps.push(['Leave the aircraft and follow the signs for your onward flight.',true]);
  steps.push(['Go through passport control.', T==='two' || (isLGW&&U==='no')]);
  steps.push(['Collect your checked bags from the belt.', T==='two']);
  steps.push([M==='same'?'Move within the terminal to your departure area.':'Transfer to the other terminal.'+(isLGW?' At Gatwick that is the inter-terminal shuttle.':' At Heathrow there is a free shuttle bus between terminals, roughly every 10 minutes.'), M!=='same']);
  steps.push(['Check in again with the next airline and drop your bags.', T==='two']);
  steps.push(['Clear security for the onward flight.', T==='two' || true]);
  steps.push(['Be at the gate. British Airways asks connecting passengers to be there at least 20 minutes before departure.',true]);
  steps.forEach(function(s){ h+='<li class="'+(s[1]?'':'skip')+'">'+s[0]+(s[1]?'':' <em>&mdash; does not apply to you</em>')+'</li>'; });
  h+='</ol>';
  h+='<p style="font-size:.9rem;color:#5a6672;margin-top:.8rem">How long each step takes depends on the queues on the day, and no website can tell you that. What this does tell you is which steps you cannot skip.</p>';
  out.innerHTML=h;
 }
 [ap,tk,tm,uk].forEach(function(e){e.addEventListener('change',render);});
 render();
})();
</script></main>"""

TOOL2 = """<main id="top">"""+CSS+"""<div class="tk">
<h1>After You Land: What Happens at Each Step</h1>
<p>Put in when you land and when your next flight leaves, and this lays out the steps you have to get through in between &mdash; and flags the ones people forget until they are standing in them.</p>
<p>It will not invent timings. Queue lengths at passport control and security vary by hour, day and season, and anyone quoting you an exact number is guessing. What it will do is show you the sequence, and tell you plainly when your gap is tighter than the published guidance.</p>

<div class="tk-form">
 <div class="tk-row">
  <label>Landing time<input type="time" id="t1" value="08:00"></label>
  <label>Next departure<input type="time" id="t2" value="11:30"></label>
 </div>
 <div class="tk-row">
  <label>Airport<select id="ap2"><option value="lhr">Heathrow (LHR)</option><option value="lgw">Gatwick (LGW)</option></select></label>
  <label>Booking<select id="tk2"><option value="one">One ticket</option><option value="two">Two separate tickets</option></select></label>
  <label>Terminal<select id="tm2"><option value="same">Same terminal</option><option value="diff">Different terminal</option></select></label>
 </div>
</div>
<div class="tk-out" id="out2" aria-live="polite"></div>
"""+SOURCES+"""
<h2>Why there is no single answer</h2>
<p>Three passengers landing on the same aircraft can need wildly different amounts of time. One is on a single ticket staying in the same terminal with hand luggage. One is on two tickets, changing terminals, with hold bags. One needs a transit visa they did not know about. The aircraft is the only thing they share.</p>
<h2>When the connection is a car, not a flight</h2>
<p>If your onward flight leaves from a different London airport, you are not connecting &mdash; you are travelling across London between two airports with your luggage, on a journey no airline is protecting. Booking the car in advance fixes the price and puts the pickup against your actual landing time.</p>
<p><a class="tk-cta" href="/booking/">Get a fixed fare</a><a class="tk-cta b" href="/tools/airport-connection-checker/">Check what applies to your connection</a></p>
</div>
<script>
(function(){
 var t1=document.getElementById('t1'),t2=document.getElementById('t2'),ap=document.getElementById('ap2'),
     tk=document.getElementById('tk2'),tm=document.getElementById('tm2'),out=document.getElementById('out2');
 function mins(v){var p=(v||'').split(':');return p.length===2?(+p[0])*60+(+p[1]):null;}
 function fmt(m){m=((m%1440)+1440)%1440;var h=Math.floor(m/60),x=m%60;return (h<10?'0':'')+h+':'+(x<10?'0':'')+x;}
 function render(){
  var a=mins(t1.value),b=mins(t2.value);
  if(a===null||b===null){out.innerHTML='<p>Enter both times.</p>';return;}
  var gap=b-a; if(gap<0) gap+=1440;
  var hh=Math.floor(gap/60),mm=gap%60;
  var isLGW=ap.value==='lgw',two=tk.value==='two',diff=tm.value==='diff';
  var h='<h3>You have '+hh+'h '+(mm<10?'0':'')+mm+'m between landing and departure</h3>';
  if(two){
   h+= gap<240
     ? '<div class="tk-warn"><strong>That is under the 4 hours British Airways recommends for separate tickets.</strong> With two tickets you must clear immigration, collect your bags, check in again and clear security &mdash; and if the first flight is late, no airline is obliged to rebook you. It can be done, but you are carrying all of the risk.</div>'
     : '<div class="tk-ok">That is at or above the 4 hours British Airways recommends for a separate-ticket connection through Heathrow.</div>';
  } else if(isLGW){
   var need=diff?90:60;
   h+= gap<need
     ? '<div class="tk-warn"><strong>That is under Gatwick\\'s guidance of '+need+' minutes</strong> for '+(diff?'a connection between terminals':'a connection within one terminal')+'. Check directly with your airline before you rely on it.</div>'
     : '<div class="tk-ok">That is above Gatwick\\'s guidance of '+need+' minutes for '+(diff?'a connection between terminals':'a connection within one terminal')+'. Your airline may still require more.</div>';
  } else {
   h+='<div class="tk-flag">Heathrow publishes no airport-wide minimum, so there is no official figure to measure this against. The number that matters is the one your airline set when it sold you the connection.</div>';
  }
  h+='<h3>The steps between those two times</h3><ol class="tk-steps">';
  var s=[];
  s.push(['Disembark and follow the onward-flight signs.',true]);
  s.push(['Passport control.', two || isLGW]);
  s.push(['Baggage reclaim.', two]);
  s.push([diff?('Change terminals'+(isLGW?' on the inter-terminal shuttle.':' on the free shuttle bus, roughly every 10 minutes.')):'Move through the terminal to departures.', true]);
  s.push(['Check in again and drop bags.', two]);
  s.push(['Security screening.', true]);
  s.push(['At the gate &mdash; British Airways asks for at least 20 minutes before departure, so treat '+fmt(b-20)+' as your real deadline, not '+fmt(b)+'.',true]);
  s.forEach(function(x){h+='<li class="'+(x[1]?'':'skip')+'">'+x[0]+(x[1]?'':' <em>&mdash; not applicable</em>')+'</li>';});
  h+='</ol>';
  if(isLGW && !two) h+='<div class="tk-flag">At Gatwick you go through passport control even on a single ticket &mdash; Gatwick tells connecting passengers they enter the UK to catch the onward flight.</div>';
  out.innerHTML=h;
 }
 [t1,t2,ap,tk,tm].forEach(function(e){e.addEventListener('input',render);e.addEventListener('change',render);});
 render();
})();
</script></main>"""

PAGES=[('tools/airport-connection-checker',
        'Airport Connection Checker: How Long You Need at Heathrow &amp; Gatwick',
        'Work out what connection time actually applies to you at Heathrow or Gatwick: one ticket or two, same terminal or not, passport control and transit visas. Official guidance, cited.',
        TOOL1),
       ('tools/after-you-land',
        'After You Land: Step-by-Step Airport Connection Timeline',
        'Enter your landing time and next departure and see every step you must clear in between at Heathrow or Gatwick, with the published guidance your gap is measured against.',
        TOOL2)]
made=0
for path,title,desc,body in PAGES:
    h=src
    h=re.sub(r'<title>[\s\S]*?</title>',f'<title>{title} | Heathrow Licensed Taxis</title>',h,count=1)
    h=re.sub(r'<meta name="description" content="[\s\S]*?">',f'<meta name="description" content="{desc}">',h,count=1)
    h=re.sub(r'<link rel="canonical" href="[^"]*">',f'<link rel="canonical" href="https://heathrowlicensedtaxis.co.uk/{path}/">',h,count=1)
    i=h.find('<main')
    if i<0: print('  !! no <main> in donor, skipped',path); continue
    h=h[:i]+body
    d=os.path.join(R,path)
    if APPLY:
        os.makedirs(d,exist_ok=True)
        open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(h)
    made+=1
    print(f'  {path}  ({len(re.sub(r"<[^>]+>"," ",body).split())} words)')
print('pages',made,'APPLIED' if APPLY else 'DRY')
