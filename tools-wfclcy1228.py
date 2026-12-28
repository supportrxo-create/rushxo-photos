#!/usr/bin/env python3
"""Enrich the WFC London City Airport meet-and-greet page and point internal
links at it from pages that already mention the phrase. [--apply]"""
import re,os,sys,glob
APPLY='--apply' in sys.argv
R='/var/www/woodfordchauffeurcars.co.uk'
TARGET=os.path.join(R,'london-city-airport-meet-and-greet.html')
URL='/london-city-airport-meet-and-greet.html'
MARK='<!--lcymg1228-->'

CSS = """<style>
.lcy-wrap{max-width:860px;margin:0 auto}
.lcy-lead{font-size:1.1rem;line-height:1.65;color:#1d2a35}
.lcy-card{background:#f6f8fb;border:1px solid #dce3ea;border-left:4px solid #0d2f4f;border-radius:6px;padding:1rem 1.15rem;margin:1.1rem 0}
.lcy-card h3{margin:.1rem 0 .5rem;font-size:1.05rem;color:#0d2f4f}
.lcy-steps{counter-reset:s;list-style:none;padding:0;margin:1rem 0}
.lcy-steps li{counter-increment:s;position:relative;padding:.6rem 0 .6rem 2.6rem;border-bottom:1px solid #e6ebf0}
.lcy-steps li:last-child{border-bottom:0}
.lcy-steps li::before{content:counter(s);position:absolute;left:0;top:.55rem;width:1.8rem;height:1.8rem;border-radius:50%;background:#0d2f4f;color:#fff;font-weight:700;font-size:.9rem;display:flex;align-items:center;justify-content:center}
.lcy-faq details{border:1px solid #dce3ea;border-radius:6px;padding:.6rem .9rem;margin:.5rem 0;background:#fff}
.lcy-faq summary{font-weight:650;cursor:pointer;color:#0d2f4f}
.lcy-faq p{margin:.6rem 0 .2rem}
.lcy-cta{display:inline-block;background:#c8a24a;color:#13202b;font-weight:700;padding:.85rem 1.6rem;border-radius:6px;text-decoration:none;margin:.6rem .5rem .6rem 0}
.lcy-cta.alt{background:#0d2f4f;color:#fff}
@media(max-width:600px){.lcy-cta{display:block;text-align:center;margin:.5rem 0}.lcy-steps li{padding-left:2.4rem}}
</style>"""

BLOCK = MARK + CSS + """
<div class="lcy-wrap">
<p class="lcy-lead">London City Airport (LCY) is a single-terminal airport, which changes what meet and greet means here. There is one arrivals hall, so there is no question of which building your driver is waiting in &mdash; the thing that matters is <em>when</em> they start waiting, and that is driven by your flight rather than your booking time.</p>

<div class="lcy-card">
<h3>Why LCY meet and greet differs from Heathrow or Gatwick</h3>
<p>At a multi-terminal airport most of the uncertainty is about location. At London City it is about pace. LCY is small and walk-out times are short, so a driver who sets off when you land is already late. We track the flight and send the driver to be in position before the aircraft is on stand.</p>
</div>

<h2>How the meet and greet works at London City Airport</h2>
<ol class="lcy-steps">
<li><strong>You give us the flight number when you book.</strong> That is the part that makes the rest work. Without it we are guessing at your arrival.</li>
<li><strong>We track the inbound flight.</strong> If it lands early, the pickup moves earlier. If it is delayed, the pickup moves with it rather than being lost.</li>
<li><strong>The driver waits in arrivals with a name board.</strong> You do not need to call or find a rank, and you do not need to hunt for a car park level.</li>
<li><strong>The driver helps with the luggage to the car.</strong> If you are carrying more than a saloon takes, say so when you book and we send the right vehicle.</li>
<li><strong>You leave on a fare agreed before you travelled.</strong> It is fixed at the time of booking and does not change afterwards.</li>
</ol>

<h2>Who this suits</h2>
<div class="lcy-card">
<p>LCY carries a high proportion of business travellers into the City and Canary Wharf, often on tight same-day schedules and often hand-luggage only. Meet and greet earns its place when any of these apply:</p>
<ul>
<li>You are arriving for a meeting and the time between landing and sitting down matters.</li>
<li>You are travelling with colleagues or clients and want one car rather than a scramble.</li>
<li>You are arriving late in the evening when you would rather not negotiate anything.</li>
<li>You are travelling with children, heavy cases, or someone who needs a hand.</li>
</ul>
</div>

<h2>Meet and greet, kerbside, or the rank &mdash; the honest difference</h2>
<p>Meet and greet means the driver comes inside and finds you. Kerbside means the driver waits outside and you come to them, which is cheaper in effort but assumes you both agree on where &ldquo;outside&rdquo; is. A rank means joining a queue with whoever else has landed. At a single-terminal airport like London City the gap between these is smaller than at Heathrow &mdash; but it is widest exactly when you are least able to absorb it: late arrivals, heavy bags, and travelling with people who are tired.</p>

<h2>Booking a London City Airport meet and greet</h2>
<p>Give us the flight number, the number of passengers and the number of cases, and the address you are going to. We confirm the fare before you travel. If your plans change after booking, tell us and we will move the pickup.</p>
<p><a class="lcy-cta" href="/booking/">Book a meet and greet transfer</a><a class="lcy-cta alt" href="/contact/">Ask us a question</a></p>

<h2>Questions about LCY meet and greet</h2>
<div class="lcy-faq">
<details><summary>What happens if my flight is delayed?</summary><p>The pickup moves with the flight. We track the inbound flight rather than working from the time you booked, so a delay reschedules the driver instead of losing the booking.</p></details>
<details><summary>Where exactly will the driver be?</summary><p>In the arrivals area with a name board. London City has a single terminal, so there is one arrivals hall and no terminal to confuse.</p></details>
<details><summary>Do I need to do anything when I land?</summary><p>Walk through to arrivals as normal. If you want to message us once you are through, you can, but you do not need to.</p></details>
<details><summary>Can you take a group?</summary><p>Yes. Tell us the number of passengers and cases when you book so the right vehicle is allocated rather than splitting the party across two cars.</p></details>
<details><summary>Is the fare fixed?</summary><p>Yes. The fare is agreed when you book and does not change afterwards.</p></details>
<details><summary>Can you collect from LCY and go on to another airport?</summary><p>Yes. If you are connecting on a separate ticket from another London airport, that is a ground transfer rather than an airline connection, and it is worth booking the car in advance.</p></details>
</div>
</div>
"""

def enrich():
    s=open(TARGET,encoding='utf-8',errors='replace').read()
    if MARK in s: return s,False,'already enriched'
    m=re.search(r'(<h1[^>]*>.*?</h1>)',s,re.S)
    if not m: return s,False,'no h1'
    s2=s[:m.end()]+BLOCK+s[m.end():]
    s2=s2.replace('<title>London City Airport Meet and Greet Transfer Service</title>',
      '<title>London City Airport Meet and Greet | LCY Arrivals Transfers</title>',1)
    s2=re.sub(r'(<meta name="description" content=")[^"]*(")',
      r'\1Meet and greet at London City Airport (LCY): driver waits in arrivals with a name board, flight tracked so delays move the pickup, fare fixed at booking. Transfers to the City, Canary Wharf and beyond.\2',s2,count=1)
    return s2,True,'enriched'

def link_in(limit=140):
    """Add one contextual link to the LCY page from sibling pages that already
    mention the phrase but don't link to it."""
    done=0
    anchor=('<p class="lcy-inline"><a href="%s">London City Airport meet and greet'
            ' &mdash; how LCY arrivals pickups work</a></p>'%URL)
    for g in sorted(glob.glob(R+'/**/*.html',recursive=True)):
        if done>=limit: break
        if '/bak' in g or '.bak' in g or g==TARGET: continue
        s=open(g,encoding='utf-8',errors='replace').read()
        low=s.lower()
        if 'london city airport' not in low: continue
        if URL in s: continue
        if 'lcylink1228' in s: continue
        m=re.search(r'</h2>',s)
        if not m: continue
        s2=s[:m.end()]+'<!--lcylink1228-->'+anchor+s[m.end():]
        if APPLY: open(g,'w',encoding='utf-8').write(s2)
        done+=1
    return done

s2,ok,msg=enrich()
print('target page:',msg,'| words before/after:',
      len(re.sub(r'<[^>]+>',' ',open(TARGET,encoding='utf-8',errors='replace').read()).split()),
      '->',len(re.sub(r'<[^>]+>',' ',s2).split()))
if ok and APPLY: open(TARGET,'w',encoding='utf-8').write(s2)
n=link_in()
print('internal links added from sibling pages:',n,'APPLIED' if APPLY else 'DRY')
