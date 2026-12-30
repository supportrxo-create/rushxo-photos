#!/usr/bin/env python3
"""Two additions, 30 Dec:
A. GLT: new page blog/solo-late-night-travel-safety-checklist.html — an
   interactive pre-booking safety checklist for people travelling alone or
   late at night. Only universal safety steps and GLT's own published facts
   (TfL licence 11588, pre-booked record, fixed fare, name-board meet). No
   third-party platform comparisons or unverified statistics.
B. WFC: 'Where are you in planning?' gate-flow widget on /airport-transfers/,
   routing ONLY to WFC's own pages and tools (no cross-domain links).
Idempotent markers: gltsafe1230 / wfcgate1230. Log: /root/px/widgets1230b.jsonl"""
import os, re, json, sys

APPLY = '--apply' in sys.argv
log = open('/root/px/widgets1230b.jsonl', 'a') if APPLY else None

# ---------------- A. GLT safety checklist page ----------------
G = '/docker/getlondontransfer/html'
TPL = G + '/blog/heathrow-airport-pickup-meeting-points.html'
OUT = G + '/blog/solo-late-night-travel-safety-checklist.html'
URL = 'https://getlondontransfer.co.uk/blog/solo-late-night-travel-safety-checklist.html'
TITLE = 'Travelling Alone or Late at Night: Pre-Booking Safety Checklist'
DESC = ('A practical safety checklist for solo and late-night journeys: what to check before the car arrives, '
        'what to share, and why a pre-booked licensed car leaves a record.')

ARTICLE = r'''<h1>Travelling alone or late at night: a pre-booking safety checklist</h1>
<p>Most journeys are uneventful, but travelling alone &mdash; especially late at night &mdash; deserves a few deliberate habits. This page is a practical checklist you can run through before any car journey, whoever you book with, plus a plain explanation of what a pre-booked, licensed service does differently.</p>

<section id="gltsafe1230">
<style>
#gltsafe1230 .sc-box{background:#121a26;border:1px solid #2a3648;border-radius:14px;padding:20px 18px;color:#e8eef7;margin:18px 0}
#gltsafe1230 h2{color:#fff;font-size:1.2rem;margin:0 0 4px}
#gltsafe1230 .sc-sub{color:#aab8cc;font-size:.92rem;margin:0 0 14px}
#gltsafe1230 .sc-bar{height:10px;background:#0d1420;border-radius:6px;overflow:hidden;margin-bottom:14px}
#gltsafe1230 .sc-fill{height:100%;width:0;background:#43c59e;transition:width .25s}
#gltsafe1230 ul{list-style:none;margin:0;padding:0}
#gltsafe1230 li{display:flex;gap:10px;align-items:flex-start;padding:10px 8px;border-bottom:1px solid #1d2838;cursor:pointer}
#gltsafe1230 li:last-child{border-bottom:none}
#gltsafe1230 .tick{flex:0 0 22px;height:22px;border:2px solid #43c59e;border-radius:6px;margin-top:2px;display:flex;align-items:center;justify-content:center;font-weight:800;color:#0d1420;background:transparent}
#gltsafe1230 li.done .tick{background:#43c59e}
#gltsafe1230 li.done span.tx{color:#8fa0b5;text-decoration:line-through}
#gltsafe1230 .tx{line-height:1.5;font-size:.96rem}
#gltsafe1230 .sc-done{display:none;margin-top:12px;padding:10px 14px;border-left:4px solid #43c59e;background:rgba(67,197,158,.08);border-radius:6px}
</style>
<div class="sc-box">
<h2>Your before-you-get-in checklist</h2>
<p class="sc-sub">Tap each item as you do it. Nothing is stored &mdash; it resets when you leave the page.</p>
<div class="sc-bar"><div class="sc-fill" id="scFill"></div></div>
<ul id="scList">
<li><span class="tick"></span><span class="tx"><strong>Pre-book rather than hail or flag.</strong> A pre-booked licensed car means the vehicle, the driver and the journey are on the operator&rsquo;s records before you travel.</span></li>
<li><span class="tick"></span><span class="tx"><strong>Share your booking details</strong> &mdash; pickup time, destination and the operator&rsquo;s name &mdash; with someone you trust.</span></li>
<li><span class="tick"></span><span class="tx"><strong>Share your live location</strong> from your phone for the length of the trip.</span></li>
<li><span class="tick"></span><span class="tx"><strong>Check the number plate and the driver&rsquo;s name</strong> against your confirmation before you get in. If they don&rsquo;t match, don&rsquo;t get in.</span></li>
<li><span class="tick"></span><span class="tx"><strong>Agree a lit, specific pickup point</strong> &mdash; a door, a sign, a named entrance &mdash; rather than a dark side street.</span></li>
<li><span class="tick"></span><span class="tx"><strong>Keep your phone charged and in reach</strong>, not buried in a bag in the boot.</span></li>
<li><span class="tick"></span><span class="tx"><strong>Sit wherever you feel most comfortable</strong> &mdash; many solo travellers prefer the seat behind the driver.</span></li>
<li><span class="tick"></span><span class="tx"><strong>Trust your instincts.</strong> If anything feels wrong at the kerb, step back and call the operator. A genuine driver will not pressure you to get in.</span></li>
</ul>
<div class="sc-done" id="scDone"><strong>All checked.</strong> Safe travels &mdash; and book the return before you head out, so the journey home is already arranged.</div>
</div>
<script>
(function(){var list=document.getElementById("scList"),fill=document.getElementById("scFill"),done=document.getElementById("scDone");
list.addEventListener("click",function(e){var li=e.target.closest("li");if(!li)return;li.classList.toggle("done");
var items=list.querySelectorAll("li"),n=list.querySelectorAll("li.done").length;
fill.style.width=(100*n/items.length)+"%";done.style.display=(n===items.length)?"block":"none";});})();
</script>
</section>

<h2>What a pre-booked licensed car changes</h2>
<p>When you book with a licensed private hire operator, the journey exists on paper before it exists on the road. Get London Transfer is a TfL-licensed private hire operator (licence 11588): your booking records the car, the driver and the route, the fare is fixed when you book so there is no dispute mid-journey, and at airports the driver meets you with a name board rather than you searching a rank. None of that replaces the checklist above &mdash; run it every time &mdash; but it stacks the basics in your favour.</p>
<h2>Late nights out</h2>
<p>The easiest safety decision of a night out is made in the afternoon: book the return before you go. You leave when you planned to, from a pickup point you chose while sober and unhurried, with a car that is expected and recorded. If plans move, changes are free up to 24 hours before pickup.</p>
<h2>One more check: the website itself</h2>
<p>Book on the official site &mdash; <strong>getlondontransfer.co.uk</strong> &mdash; and nowhere else. If you have seen a copycat, our <a href="/scam-warning.html">scam warning page</a> explains how to tell the difference.</p>
<p>Questions before you book? Call <a href="tel:+442088889988">020 8888 9988</a> &mdash; any hour.</p>'''

# ---------------- B. WFC gate-flow widget ----------------
W = '/var/www/woodfordchauffeurcars.co.uk'
HOST = W + '/airport-transfers/index.html'

WIDGET = r'''<section id="wfcgate1230" aria-label="Journey planning helper" style="margin:30px 0">
<style>
#wfcgate1230 .g-box{background:#f7f5fb;border:1px solid #d9d2e9;border-radius:14px;padding:22px 20px}
#wfcgate1230 h2{margin:0 0 4px;font-size:1.3rem;color:#3a2d59}
#wfcgate1230 .g-sub{margin:0 0 14px;color:#6b6180;font-size:.95rem}
#wfcgate1230 .g-opts{display:flex;flex-wrap:wrap;gap:10px}
#wfcgate1230 .g-opt{background:#fff;border:1.5px solid #c9bfe0;border-radius:10px;padding:12px 16px;cursor:pointer;font-size:.97rem;color:#3a2d59}
#wfcgate1230 .g-opt:hover,#wfcgate1230 .g-opt:focus{border-color:#6b4fbb;outline:none}
#wfcgate1230 .g-back{background:none;border:none;color:#6b6180;cursor:pointer;margin-bottom:10px;text-decoration:underline;padding:0;font-size:.88rem}
#wfcgate1230 .g-out{margin-top:14px;background:#fff;border-left:4px solid #6b4fbb;border-radius:8px;padding:14px 16px}
#wfcgate1230 .g-out b{color:#3a2d59}
#wfcgate1230 .g-out p{margin:6px 0;line-height:1.55;font-size:.95rem;color:#50486b}
#wfcgate1230 .g-out a{font-weight:700;color:#6b4fbb}
</style>
<div class="g-box">
<h2>Not booked anything yet? Start here.</h2>
<p class="g-sub">Most travel questions come before the booking. Tell us where you are in the planning and we&rsquo;ll point you at the one question to answer next.</p>
<div id="gStep"></div>
</div>
<script>
(function(){
var host=document.getElementById("gStep");
var TREE={
 start:{q:"What are you planning?",opts:[["A flight out of London","fly"],["Someone is flying in","land"],["A cruise from Southampton","cruise"],["Still comparing ways to travel","compare"]]},
 fly:{q:"Is it an early departure (before about 8am)?",opts:[["Yes, painfully early","flyearly"],["No, a civilised hour","flynorm"]]},
 cruise:{q:"Do you have your boarding slot yet?",opts:[["Yes, it is on my e-ticket","cslot"],["Not yet","cnoslot"]]}
};
var OUT={
 flyearly:'<b>You are at the night-before gate.</b><p>The real question is hotel near the airport versus a car from home in the small hours. Our <a href="/airport-hotels-guide.html">airport hotels guide</a> walks the trade-off; when you have picked, the transfer takes two minutes to book.</p>',
 flynorm:'<b>You are at the mode gate.</b><p>Taxi, app, cab or train &mdash; the honest ranking depends on your party, luggage and timing. Use the option finder on our <a href="/best-london-airport-transfer-service.html">best airport transfer page</a>, then see <a href="/hubs/london-airports/">the airports we cover</a>.</p>',
 land:'<b>You are at the arrival gate.</b><p>One decision matters: pre-book so the driver is tracked to the flight and waiting with a name board, or gamble on queues after landing. See <a href="/hubs/london-airports/">London airport transfers</a> &mdash; and for rail arrivals, <a href="/stations/">station transfers</a>.</p>',
 cslot:'<b>You are at the timing gate.</b><p>Work the morning backwards from your slot with the <a href="/blog/what-time-to-arrive-southampton-cruise-terminal.html">Southampton pickup-time calculator</a>, and confirm your terminal with the <a href="/southampton-cruise-terminal-postcodes.html">postcodes guide</a>.</p>',
 cnoslot:'<b>You are at the planning gate.</b><p>No slot yet is normal &mdash; plan provisionally for 90 minutes before sailing and re-time when the e-ticket lands. Start with <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> and the <a href="/blog/what-time-to-arrive-southampton-cruise-terminal.html">arrival-times guide</a>.</p>',
 compare:'<b>You are at the comparison gate.</b><p>Compare like with like: all-in costs and what happens when things run late. The ranked <a href="/best-london-airport-transfer-service.html">option finder</a> does this for your party size and luggage &mdash; no booking needed to use it.</p>'
};
function render(key,prev){
 var n=TREE[key];
 if(!n){host.innerHTML=(prev?'<button type="button" class="g-back" data-b="'+prev+'">&larr; back</button>':'')+'<div class="g-out">'+OUT[key]+'</div>';return;}
 var h=(prev?'<button type="button" class="g-back" data-b="'+prev+'">&larr; back</button>':'')+'<p style="font-weight:700;color:#3a2d59;margin:4px 0 10px">'+n.q+'</p><div class="g-opts">';
 n.opts.forEach(function(o){h+='<button type="button" class="g-opt" data-k="'+o[1]+'" data-p="'+key+'">'+o[0]+'</button>';});
 host.innerHTML=h+'</div>';
}
host.addEventListener("click",function(e){
 var b=e.target.closest(".g-opt");if(b){render(b.getAttribute("data-k"),b.getAttribute("data-p"));return;}
 var k=e.target.closest(".g-back");if(k){var t=k.getAttribute("data-b");render(t,t==="start"?null:"start");}});
render("start",null);
})();
</script>
</section>
'''

# ---- apply A ----
if os.path.exists(OUT):
    print('A: page exists, skip')
else:
    tpl = open(TPL, encoding='utf-8').read()
    i, j = tpl.find('<main'), tpl.find('</main>')
    head, tail = tpl[:i], tpl[j + len('</main>'):]
    head = re.sub(r'<title>.*?</title>', '<title>' + TITLE + ' | Get London Transfer</title>', head, 1, re.S)
    head = re.sub(r'(<meta name="description" content=")[^"]*(")', r'\g<1>' + DESC + r'\g<2>', head, 1)
    head = re.sub(r'(rel="canonical" href=")[^"]*(")', r'\g<1>' + URL + r'\g<2>', head, 1)
    head = re.sub(r'(href=")[^"]*(" rel="canonical")', r'\g<1>' + URL + r'\g<2>', head, 1)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*(")', r'\g<1>' + TITLE + r'\g<2>', head, 1)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*(")', r'\g<1>' + DESC + r'\g<2>', head, 1)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*(")', r'\g<1>' + URL + r'\g<2>', head, 1)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
    mo = re.search(r'<main[^>]*>', tpl)
    page = head + mo.group(0) + '<div style="max-width:860px;margin:0 auto;padding:26px 20px">' + ARTICLE + '</div></main>' + tail
    print('A: page ready', len(page), 'bytes')
    if APPLY:
        open(OUT, 'w', encoding='utf-8').write(page)
        log.write(json.dumps({'created': OUT}) + '\n')
        smp = G + '/sitemap.xml'
        if os.path.isfile(smp):
            sm = open(smp, encoding='utf-8').read()
            if URL not in sm and '</urlset>' in sm:
                open(smp, 'w', encoding='utf-8').write(sm.replace('</urlset>',
                    '<url><loc>' + URL + '</loc><lastmod>2026-12-30</lastmod></url></urlset>'))
                print('A: sitemap added')

# ---- apply B ----
s = open(HOST, encoding='utf-8').read()
if 'wfcgate1230' in s:
    print('B: already installed')
elif '</main>' not in s:
    print('B: no </main> anchor')
else:
    s2 = s.replace('</main>', WIDGET + '</main>', 1)
    print('B: insert ready, page becomes', len(s2), 'bytes')
    if APPLY:
        open(HOST, 'w', encoding='utf-8').write(s2)
        log.write(json.dumps({'widget': 'wfcgate1230', 'path': HOST}) + '\n')

print('APPLIED' if APPLY else 'DRY RUN')
