#!/usr/bin/env python3
"""East London MPV airport-transfer pages for GLT. Usage: gltmpv1228.py [--apply]"""
import os,re,json,sys,html
ROOT='/docker/getlondontransfer/html'; APPLY='--apply' in sys.argv
OUT=os.path.join(ROOT,'east-london-mpv')
BOOK='/getlondontransfer-booking/'
AREAS=[('newham','Newham'),('tower-hamlets','Tower Hamlets'),('hackney','Hackney'),
 ('waltham-forest','Waltham Forest'),('redbridge','Redbridge'),
 ('barking-and-dagenham','Barking and Dagenham'),('havering','Havering'),
 ('ilford','Ilford'),('romford','Romford'),('stratford','Stratford'),
 ('walthamstow','Walthamstow'),('chingford','Chingford'),('woodford','Woodford')]
AIR=[('heathrow','Heathrow'),('gatwick','Gatwick'),('stansted','Stansted'),
 ('luton','Luton Airport'),('london-city','London City Airport'),('southend','Southend Airport')]
D=json.load(open('/root/px/gltmpv-scan.json'))
CSS=('<style>.mpvw{max-width:1100px;margin:0 auto;padding:0 16px}.mpvw h2{margin:28px 0 12px;font-size:1.45rem}'
 '.mpvw h3{margin:18px 0 8px;font-size:1.1rem}.mpvw p,.mpvw li{line-height:1.7}.mpvw ul{margin:0 0 12px 20px}'
 '.mpvt{width:100%;border-collapse:collapse;margin:14px 0;font-size:.97rem}'
 '.mpvt th,.mpvt td{border:1px solid var(--line,#22304D);padding:10px;text-align:left}'
 '.mpvt th{background:var(--panel-2,#0E1626)}.mpvt .q{color:var(--muted,#A2AFC7)}'
 '.mpvcta{display:inline-block;background:var(--amber,#F5B942);color:#111;font-weight:700;'
 'padding:12px 22px;border-radius:10px;text-decoration:none;margin:10px 0}'
 '.mpvbox{background:var(--panel,#111B30);border:1px solid var(--line,#22304D);border-radius:12px;padding:16px;margin:16px 0}'
 '.mpvgrid{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));margin:10px 0}'
 '.mpvgrid a{display:block;background:var(--panel-2,#0E1626);border:1px solid var(--line,#22304D);'
 'border-radius:10px;padding:12px;text-decoration:none;color:inherit}'
 '@media(max-width:600px){.mpvt,.mpvt tbody,.mpvt tr,.mpvt td,.mpvt th{display:block;width:100%}'
 '.mpvt thead{display:none}.mpvt tr{margin-bottom:12px;border:1px solid var(--line,#22304D);border-radius:10px;overflow:hidden}'
 '.mpvt td{border:0;border-bottom:1px solid var(--line,#22304D)}.mpvt td:before{content:attr(data-l);display:block;'
 'font-size:.78rem;color:var(--muted,#A2AFC7);text-transform:uppercase;letter-spacing:.04em}}</style>')
def fare(a,k,d):
    e=D.get(a,{}).get(k,{}); t=e.get(d,{}).get('tiers',{})
    for n in ('MPV','Mpv','mpv'):
        if n in t: return t[n]['p'],e[d]['file']
    return None,None
def esc(s): return html.escape(s,quote=False)
def build(slug,name):
    rows=[];links=[]
    for k,an in AIR:
        o,of=fare(slug,k,'out'); i,inf=fare(slug,k,'in')
        if not o and not i: continue
        oc=(f'<a href="/{of}">from &pound;{o}</a>' if of else f'&pound;{o}') if o else '<span class="q">Quote on booking</span>'
        ic=(f'<a href="/{inf}">from &pound;{i}</a>' if inf else f'&pound;{i}') if i else '<span class="q">Quote on booking</span>'
        rows.append(f'<tr><td data-l="Airport"><b>{esc(an)}</b></td><td data-l="From {esc(name)}">{oc}</td>'
                    f'<td data-l="To {esc(name)}">{ic}</td></tr>')
        if of: links.append((f'/{of}',f'{name} to {an} taxi'))
        if inf: links.append((f'/{inf}',f'{an} to {name} taxi'))
    if not rows: return None
    tbl=('<table class="mpvt"><thead><tr><th>Airport</th><th>MPV from '+esc(name)+'</th>'
         '<th>MPV to '+esc(name)+'</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table>')
    lk=''.join(f'<a href="{u}">{esc(t)}</a>' for u,t in links)
    m=['<main class="hub-wrap">',CSS,'<div class="mpvw">',
      f'<h1>{esc(name)} MPV Airport Transfers: To and From Every London Airport</h1>',
      f'<p>An MPV carries up to 6 passengers with 4 large cases, so a family or group from {esc(name)} '
      'travels together in one vehicle instead of splitting across two cars. Fares below are the MPV rate for '
      'each London airport, in both directions. The fare is agreed when you book, your driver tracks your flight, '
      'and meet and greet can be arranged on arrival.</p>',
      f'<a class="mpvcta" href="{BOOK}">Book an MPV from {esc(name)}</a>',
      f'<h2>MPV fares between {esc(name)} and the London airports</h2>',tbl,
      '<p class="q">Where a direction shows no fare, the MPV rate is quoted when you book. '
      'We do not estimate fares we have not published.</p>',
      '<h2>Which vehicle do you need?</h2>',
      '<table class="mpvt"><thead><tr><th>Vehicle</th><th>Passengers</th><th>Large cases</th></tr></thead><tbody>'
      '<tr><td data-l="Vehicle">Saloon</td><td data-l="Passengers">Up to 4</td><td data-l="Cases">2</td></tr>'
      '<tr><td data-l="Vehicle"><b>MPV</b></td><td data-l="Passengers">Up to 6</td><td data-l="Cases">4</td></tr>'
      '<tr><td data-l="Vehicle">V Class</td><td data-l="Passengers">Up to 7</td><td data-l="Cases">5</td></tr>'
      '</tbody></table>',
      '<div class="mpvbox"><h3>Travel tools</h3><div class="mpvgrid">'
      '<a href="/tools/group-fare-splitter/">Group fare splitter: MPV cost per person</a>'
      '<a href="/tools/mpv-luggage-fit/">MPV luggage fit: will your bags go in?</a>'
      '</div></div>',
      f'<h2>Booking an MPV from {esc(name)}</h2><ul>'
      '<li>Give your flight number so your driver can track the flight and adjust to the actual arrival time.</li>'
      '<li>Count pushchairs, musical instruments and sports kit as luggage when you choose the vehicle.</li>'
      '<li>For meet and greet, your driver waits in arrivals with a name board.</li>'
      '<li>Book the return leg at the same time if your dates are fixed.</li></ul>',
      f'<h2>Routes from {esc(name)}</h2><div class="mpvgrid">{lk}</div>',
      f'<p><a href="/cities/{slug}/">All {esc(name)} transfers</a> &middot; '
      '<a href="/east-london-mpv/">East London MPV transfers</a></p>',
      f'<h2>Questions about MPV transfers from {esc(name)}</h2>'
      '<h3>How many people fit in an MPV?</h3><p>Up to 6 passengers with 4 large cases. '
      'For 7 passengers, choose a V Class.</p>'
      '<h3>Is the MPV fare fixed?</h3><p>The fare is agreed when you book, so it does not change during the journey.</p>'
      f'<h3>Can you collect a group from {esc(name)} early in the morning?</h3>'
      '<p>Yes. Pre-booked private hire is arranged for the time you give when booking.</p>'
      '<h3>What happens if our flight is delayed?</h3>'
      '<p>Give your flight number and your driver tracks the flight, so the pickup follows the actual arrival.</p>',
      f'<a class="mpvcta" href="{BOOK}">Get your MPV fare</a>',
      '</div></main>']
    return ''.join(m)
donor_cache={}
def page(slug,name,main):
    dp=os.path.join(ROOT,'cities',slug,'index.html')
    if not os.path.exists(dp): return None
    s=donor_cache.get(slug) or open(dp,encoding='utf-8',errors='replace').read()
    donor_cache[slug]=s
    i=s.find('<main');j=s.find('</main>')
    if i<0 or j<0: return None
    s=s[:i]+main+s[j+7:]
    url=f'https://getlondontransfer.co.uk/east-london-mpv/{slug}/'
    t=f'{name} MPV Airport Transfers | To &amp; From All London Airports'
    d=(f'MPV airport transfers to and from {name}: up to 6 passengers and 4 large cases, '
       'fare agreed when you book, flight tracking and meet and greet.')
    s=re.sub(r'<title>.*?</title>',f'<title>{t}</title>',s,count=1,flags=re.S)
    s=re.sub(r'(<meta name="description" content=")[^"]*(")',lambda m:m.group(1)+d+m.group(2),s,count=1)
    s=re.sub(r'(<link rel="canonical" href=")[^"]*(")',lambda m:m.group(1)+url+m.group(2),s,count=1)
    s=re.sub(r'(<meta property="og:url" content=")[^"]*(")',lambda m:m.group(1)+url+m.group(2),s,count=1)
    s=re.sub(r'<script type="application/ld\+json">.*?</script>','',s,flags=re.S)
    return s
made=[]
for slug,name in AREAS:
    m=build(slug,name)
    if not m: print('no fares, skipped',slug); continue
    p=page(slug,name,m)
    if not p: print('no donor, skipped',slug); continue
    d=os.path.join(OUT,slug)
    if APPLY:
        os.makedirs(d,exist_ok=True); open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(p)
    made.append((slug,name,len(p)))
if made:
    cards=''.join(f'<a href="/east-london-mpv/{s}/">{esc(n)} MPV airport transfers</a>' for s,n,_ in made)
    hm=('<main class="hub-wrap">'+CSS+'<div class="mpvw"><h1>East London MPV Airport Transfers</h1>'
      '<p>MPV transfers to and from Heathrow, Gatwick, Stansted, Luton, London City and Southend for East London. '
      'An MPV takes up to 6 passengers and 4 large cases, so a family or group travels together. '
      'The fare is agreed when you book, with flight tracking and meet and greet.</p>'
      f'<a class="mpvcta" href="{BOOK}">Book an MPV</a><h2>Choose your area</h2>'
      f'<div class="mpvgrid">{cards}</div>'
      '<div class="mpvbox"><h3>Travel tools</h3><div class="mpvgrid">'
      '<a href="/tools/group-fare-splitter/">Group fare splitter: MPV cost per person</a>'
      '<a href="/tools/mpv-luggage-fit/">MPV luggage fit: will your bags go in?</a>'
      '</div></div></div></main>')
    hp=page(made[0][0],'East London',hm)
    if hp:
        hp=re.sub(r'<title>.*?</title>','<title>East London MPV Airport Transfers | All London Airports</title>',hp,count=1,flags=re.S)
        hp=re.sub(r'(<link rel="canonical" href=")[^"]*(")',lambda m:m.group(1)+'https://getlondontransfer.co.uk/east-london-mpv/'+m.group(2),hp,count=1)
        if APPLY:
            os.makedirs(OUT,exist_ok=True); open(os.path.join(OUT,'index.html'),'w',encoding='utf-8').write(hp)
print('pages',len(made)+1,'APPLIED' if APPLY else 'DRY')
for s,n,l in made: print(' ',s,l)
