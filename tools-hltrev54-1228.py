#!/usr/bin/env python3
"""Create the missing X-to-heathrow pages on HLT from their existing
heathrow-to-X counterparts. Departure-angle content; fare reused from the
outbound page (fares are symmetric on the shared engine). [--apply]"""
import os,re,sys,html
APPLY='--apply' in sys.argv
R='/docker/heathrowlicensedtaxis/html'
MARK='<!--rev54-1228-->'
slugs=set(d for d in os.listdir(R) if os.path.isdir(os.path.join(R,d))
          and os.path.isfile(os.path.join(R,d,'index.html')))
out={}; inb=set()
for s in slugs:
    m=re.match(r'^heathrow-to-(.+)$',s)
    if m: out[m.group(1)]=s
    m=re.match(r'^(.+)-to-heathrow$',s)
    if m: inb.add(m.group(1))
missing=sorted(set(out)-inb)
COUNTY={'bedfordshire','berkshire','buckinghamshire','cambridgeshire','cheshire','cornwall',
 'county-durham','cumbria','derbyshire','devon','dorset','essex','gloucestershire','hampshire',
 'herefordshire','hertfordshire','kent','lancashire','leicestershire','lincolnshire','merseyside',
 'norfolk','northamptonshire','northumberland','nottinghamshire','oxfordshire','rutland',
 'shropshire','somerset','staffordshire','suffolk','surrey','sussex','east-sussex','west-sussex',
 'warwickshire','wiltshire','worcestershire','yorkshire','north-yorkshire','west-yorkshire','south-yorkshire'}
CSS="""<style>
.rv{max-width:880px}
.rv-note{background:#eef3f8;border-left:4px solid #0b3c66;border-radius:5px;padding:.9rem 1.1rem;margin:1rem 0}
.rv-tbl{width:100%;border-collapse:collapse;margin:1rem 0}
.rv-tbl th,.rv-tbl td{padding:.6rem .7rem;border-bottom:1px solid #d9e0e7;text-align:left}
.rv-tbl thead th{background:#0b3c66;color:#fff}
.rv-steps{counter-reset:r;list-style:none;padding:0}
.rv-steps li{counter-increment:r;position:relative;padding:.55rem 0 .55rem 2.5rem;border-bottom:1px solid #e7ecf1}
.rv-steps li::before{content:counter(r);position:absolute;left:0;top:.5rem;width:1.7rem;height:1.7rem;border-radius:50%;background:#0b3c66;color:#fff;font-weight:700;font-size:.85rem;display:flex;align-items:center;justify-content:center}
.rv-cta{display:inline-block;background:#f0a500;color:#14222e;font-weight:700;padding:.8rem 1.5rem;border-radius:6px;text-decoration:none;margin:.5rem .4rem .5rem 0}
.rv-cta.b{background:#0b3c66;color:#fff}
@media(max-width:600px){
 .rv-tbl thead{display:none}.rv-tbl,.rv-tbl tbody,.rv-tbl tr,.rv-tbl td{display:block;width:100%}
 .rv-tbl tr{border:1px solid #d9e0e7;border-radius:6px;margin-bottom:.6rem}
 .rv-tbl td{border:0;display:flex;justify-content:space-between;gap:1rem}
 .rv-tbl td::before{content:attr(data-l);font-weight:600;color:#0b3c66}
 .rv-cta{display:block;text-align:center;margin:.5rem 0}}
</style>"""
def disp(src,slug):
    m=re.search(r'<h1[^>]*>\s*Heathrow to (.+?) Taxi',src,re.S)
    if m: return re.sub(r'<[^>]+>','',m.group(1)).strip()
    return slug.replace('-',' ').title()
def fare(src):
    m=re.search(r'(?:&pound;|\u00a3)\s*(\d{2,4})',src)
    return int(m.group(1)) if m else None
made=0; log=[]
for slug in missing:
    osl=out[slug]; src=open(os.path.join(R,osl,'index.html'),encoding='utf-8',errors='replace').read()
    nm=disp(src,slug); f=fare(src)
    area = slug in COUNTY
    e=html.escape
    body=f"""<main id="top">{CSS}<div class="rv">
<h1>{e(nm)} to Heathrow Taxi</h1>
<p>Pre-booked private hire from {e(nm)} to Heathrow Airport, with the fare agreed when you book.
{'Fixed fares from &pound;'+str(f)+'.' if f else ''} This is the departure direction: the job is getting you to the right terminal with time in hand, not meeting you off a flight.</p>
<p><a class="rv-cta" href="/booking/">Get your fixed fare</a><a class="rv-cta b" href="/heathrow-to-{e(slug)}/">Arriving at Heathrow instead?</a></p>
{('<h2>'+e(nm)+' to Heathrow fixed fares</h2><table class="rv-tbl"><thead><tr><th>Route</th><th>Fixed fare from</th></tr></thead><tbody><tr><td data-l="Route">'+e(nm)+' to Heathrow</td><td data-l="Fixed fare from">&pound;'+str(f)+'</td></tr></tbody></table><p>The fare is agreed at the time of booking and does not change afterwards. The price is the same in either direction.</p>') if f else ''}
<h2>Leaving from {e(nm)}: what to tell us</h2>
<ol class="rv-steps">
<li><strong>Your flight time and terminal.</strong> Heathrow has four terminals and they are not close together. Knowing which one you need decides where the driver sets you down.</li>
<li><strong>Your pickup address and postcode.</strong> {'A county covers a lot of ground, so the exact address matters more than usual here.' if area else 'The full address, so there is no doubt on the morning.'}</li>
<li><strong>Passengers and cases.</strong> If a saloon will not take the party or the luggage, choose a larger vehicle when you book rather than splitting across two cars.</li>
<li><strong>Anything that changes the timing.</strong> An early flight, a bag drop cut-off, or someone who needs longer getting to the car.</li>
</ol>
<div class="rv-note"><strong>Departures run backwards from the flight.</strong> Work from when you need to be at the desk, not from when you would like to leave. Tell us the flight time and we will set the pickup from it.</div>
<h2>Early and overnight departures</h2>
<p>A booked car matters most for the flights nobody wants to drive to. The car is allocated in advance and comes to the address, so an early departure from {e(nm)} does not depend on finding something on the day.</p>
<h2>Luggage and larger groups</h2>
<p>Tell us the number of passengers and cases and the right vehicle is sent. Cases for a long trip take more room than people expect, so it is worth counting them honestly when you book.</p>
<h2>Travelling with pets</h2>
<p>Pets are accepted. Let us know when you book so the right car and a suitable space are allocated.</p>
<h2>Coming back the other way</h2>
<p>For the arrival direction, with meet and greet in the terminal and flight tracking, see <a href="/heathrow-to-{e(slug)}/">Heathrow to {e(nm)}</a>.</p>
<p><a class="rv-cta" href="/booking/">Book this transfer</a></p>
</div></main>"""
    h=src
    h=re.sub(r'<title>[\s\S]*?</title>',f'<title>{e(nm)} to Heathrow Taxi | Fixed Fare{" from &pound;"+str(f) if f else ""} | Heathrow Licensed Taxis</title>',h,count=1)
    h=re.sub(r'<meta name="description" content="[\s\S]*?">',
      f'<meta name="description" content="Pre-booked taxi from {e(nm)} to Heathrow Airport.{" Fixed fares from &pound;"+str(f)+"." if f else ""} Tell us your flight and terminal and the pickup is set from it. Cars for groups and luggage.">',h,count=1)
    h=re.sub(r'<link rel="canonical" href="[^"]*">',
      f'<link rel="canonical" href="https://heathrowlicensedtaxis.co.uk/{slug}-to-heathrow/">',h,count=1)
    h=re.sub(r'<main[\s\S]*?</main>',MARK+body,h,count=1)
    d=os.path.join(R,f'{slug}-to-heathrow')
    if APPLY:
        os.makedirs(d,exist_ok=True)
        open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(h)
    made+=1
    if len(log)<8: log.append(f'{slug}-to-heathrow  £{f}  ({nm})')
print('missing found',len(missing),'built',made,'APPLIED' if APPLY else 'DRY')
for l in log: print('  ',l)
