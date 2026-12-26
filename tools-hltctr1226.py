#!/usr/bin/env python3
"""HLT CTR pass from GSC 24h export: titles/metas (no invented prices or times), terminal CTA box on
which-heathrow-terminal blog, CTA links on ealing/gatwick blogs, FAQPage only where page has none.
Usage: python3 hltctr.py [--apply]   Backups: /root/px/hltctr1226/"""
import os, re, sys, shutil, json, html as H
R='/docker/heathrowlicensedtaxis/html'; BAK='/root/px/hltctr1226'; APPLY='--apply' in sys.argv
T={
 'blog/how-early-to-leave-for-heathrow':('How Early to Arrive at Heathrow (2026) + 24/7 Pre-Booked Taxi','Check-in and security timings for Heathrow T2 to T5, plus fixed-fare 24/7 licensed airport taxis with flight tracking and meet and greet.'),
 'blog/late-night-early-morning-heathrow-flights':('4am Heathrow Flights: How to Get There (24/7 Fixed-Fare Taxis)','Catching an early flight at Heathrow before the Tube opens? Pre-book a 24/7 licensed Heathrow taxi with a fixed fare and help with luggage.'),
 'uber-vs-pre-booked-taxi-heathrow':('Uber vs Pre-Booked Taxi at Heathrow (2026 Pickup Guide)','Compare Uber with a licensed pre-booked taxi at Heathrow T2 to T5: surge pricing, pickup queues and cancellations versus a fixed fare.'),
 'heathrow-terminal-2-taxi':('Heathrow Terminal 2 Taxi & Transfers | Fixed Fares, 24/7','Licensed taxi transfers to and from Heathrow Terminal 2. Fixed fares, flight monitoring and 24/7 meet and greet pickup.'),
 'heathrow-terminal-3-taxi':('Heathrow Terminal 3 Taxi & Transfers | Fixed Fares, 24/7','Pre-booked Heathrow Terminal 3 taxis with fixed all-inclusive prices, arrivals meet and greet and MPVs for extra luggage.'),
 'heathrow-terminal-4-taxi':('Heathrow Terminal 4 Taxi & Transfers | Fixed Fares, 24/7','Reliable 24/7 private transfers to and from Heathrow Terminal 4. Fixed fares, flight tracking and no surge pricing.'),
 'heathrow-terminal-5-taxi':('Heathrow Terminal 5 Taxi & Transfers | Fixed Fares, 24/7','Pre-book a licensed Heathrow Terminal 5 taxi. Meet and greet in T5 arrivals, live flight tracking and a fixed fare agreed in advance.'),
 'heathrow-to-gatwick':('Heathrow to Gatwick Taxi Transfer via M25 | Fixed Fare, 24/7','Direct door-to-door licensed taxi from Heathrow T2 to T5 to Gatwick North and South Terminals via the M25. Fixed fare and luggage help.'),
 'heathrow-to-ealing':('Heathrow to Ealing Broadway Taxi | Fixed Fare, Meet & Greet','Private taxi from Heathrow Terminals 2 to 5 to Ealing Broadway and W5. Skip station stairs with heavy bags, with a fixed fare and meet and greet.'),
 'intl/de/taxi-flughafen-heathrow-london':('Taxi Flughafen Heathrow nach London | Festpreis, 24/7','Privater Flughafentransfer von London Heathrow (T2 bis T5) ins Zentrum von London und London City. Festpreise, Flugüberwachung und Meet & Greet.'),
}
BOX={
 'blog/which-heathrow-terminal':('seo-lhr-terminal-cta','<div id="seo-lhr-terminal-cta" style="background:#f8fafc;border:1px solid #cbd5e1;border-left:5px solid #0f172a;padding:18px;margin:20px 0;border-radius:6px"><h2 style="margin-top:0;font-size:1.15rem">Need a licensed taxi to or from your Heathrow terminal?</h2><p style="margin:8px 0;line-height:1.6">Pre-book a fixed-fare transfer with arrivals meet and greet and live flight tracking: <a href="/heathrow-terminal-2-taxi/"><b>Terminal 2 taxi</b></a> &bull; <a href="/heathrow-terminal-3-taxi/"><b>Terminal 3 taxi</b></a> &bull; <a href="/heathrow-terminal-4-taxi/"><b>Terminal 4 taxi</b></a> &bull; <a href="/heathrow-terminal-5-taxi/"><b>Terminal 5 taxi</b></a>.</p></div>'),
 'blog/heathrow-to-ealing-broadway-taxi-vs-train':('seo-lhr-ealing-cta','<div id="seo-lhr-ealing-cta" style="background:#f8fafc;border:1px solid #cbd5e1;border-left:5px solid #0f172a;padding:18px;margin:20px 0;border-radius:6px"><h2 style="margin-top:0;font-size:1.15rem">Travelling with luggage between Heathrow and Ealing Broadway?</h2><p style="margin:8px 0;line-height:1.6">Skip station stairs and crowded platforms. Book a direct <a href="/heathrow-to-ealing/"><b>Heathrow to Ealing Broadway licensed taxi</b></a> door to door at a fixed fare.</p></div>'),
 'blog/heathrow-to-gatwick-fastest-way':('seo-lhr-lgw-cta','<div id="seo-lhr-lgw-cta" style="background:#f8fafc;border:1px solid #cbd5e1;border-left:5px solid #0f172a;padding:18px;margin:20px 0;border-radius:6px"><h2 style="margin-top:0;font-size:1.15rem">Fastest inter-airport transfer: Heathrow to Gatwick</h2><p style="margin:8px 0;line-height:1.6">Avoid changing trains in central London. Book a direct <a href="/heathrow-to-gatwick/"><b>Heathrow to Gatwick licensed taxi transfer</b></a> via the M25 at a fixed fare, with flight tracking.</p></div>'),
}
def path(s): 
    p=os.path.join(R,s,'index.html')
    return p if os.path.exists(p) else (os.path.join(R,s+'.html') if os.path.exists(os.path.join(R,s+'.html')) else None)
n=0
for s in sorted(set(T)|set(BOX)):
    p=path(s)
    if not p: print('MISSING',s); continue
    t=open(p,encoding='utf-8').read(); o=t
    if s in T:
        ti,de=T[s]
        t=re.sub(r'<title>.*?</title>','<title>%s</title>'%H.escape(ti,quote=False),t,count=1,flags=re.S)
        t=re.sub(r'(<meta\s+name="description"\s+content=")[^"]*(")',lambda m:m.group(1)+H.escape(de)+m.group(2),t,count=1)
        t=re.sub(r'(<meta\s+property="og:title"\s+content=")[^"]*(")',lambda m:m.group(1)+H.escape(ti)+m.group(2),t,count=1)
    if s in BOX and BOX[s][0] not in t:
        m=re.search(r'</h1>',t)
        if m: 
            pm=re.search(r'</p>',t[m.end():])
            i=m.end()+(pm.end() if pm and pm.start()<1500 else 0)
            t=t[:i]+BOX[s][1]+t[i:]
    if t!=o:
        n+=1; print('CHANGE',s)
        if APPLY:
            b=os.path.join(BAK,os.path.relpath(p,R)); os.makedirs(os.path.dirname(b),exist_ok=True)
            if not os.path.exists(b): shutil.copy2(p,b)
            open(p,'w',encoding='utf-8').write(t)
print('hltctr changed',n,'APPLIED' if APPLY else 'DRY')
