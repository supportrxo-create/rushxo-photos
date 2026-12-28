#!/usr/bin/env python3
"""TOTG town hubs + airport routes and reverse routes. TOWNS=<json> [--apply]"""
import os,re,sys,json,html,datetime
ROOT='/var/www/taxionthego.co.uk'; APPLY='--apply' in sys.argv
import os as _o
T=json.load(open(_o.environ.get('TOWNS','/root/px/totgtowns1228.json')))
A=json.load(open('/root/px/rxairports1228.json'))
BOOK='/book/'
AIR=[('heathrow','Heathrow Airport'),('gatwick','Gatwick Airport'),('stansted','Stansted Airport'),
     ('luton','Luton Airport'),('city','London City Airport')]
AKEY={'heathrow':'heathrow','gatwick':'gatwick','stansted':'stansted','luton':'luton','city':'london-city'}
NM={'slade-green':'Slade Green','abbey-wood':'Abbey Wood','wilmington-kent':'Wilmington',
    'stone-kent':'Stone','new-ash-green':'New Ash Green','st-mary-cray':"St Mary Cray"}
def nm(s): return NM.get(s) or s.replace('-kent','').replace('-',' ').title()
def esc(t): return html.escape(str(t).strip(),quote=False)
CSS=('<style>.tg{max-width:1040px;margin:0 auto;padding:0 14px}.tg h2{margin:24px 0 10px;font-size:1.35rem}'
 '.tg h3{margin:15px 0 6px;font-size:1.05rem}.tg p,.tg li{line-height:1.7}.tg ul{margin:0 0 12px 20px}'
 '.tgg{display:grid;gap:9px;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));margin:10px 0}'
 '.tgg a{display:block;padding:10px 12px;border:1px solid rgba(128,128,128,.35);border-radius:9px;'
 'text-decoration:none;color:inherit}'
 '.tgcta{display:inline-block;background:#f5b301;color:#1a1a1a;font-weight:700;padding:12px 22px;'
 'border-radius:9px;text-decoration:none;margin:12px 0}'
 '.tgbox{border:1px solid rgba(128,128,128,.35);border-radius:11px;padding:14px;margin:14px 0}'
 '@media(max-width:600px){.tgg{grid-template-columns:1fr}}</style>')
donor_route=open(os.path.join(ROOT,'routes','barking-and-dagenham-to-city','index.html'),encoding='utf-8',errors='replace').read()
donor_city=open(os.path.join(ROOT,'cities','dartford','index.html'),encoding='utf-8',errors='replace').read()
def shell(donor,main_html,title,desc,url):
    i=donor.find('<main'); j=donor.find('</main>')
    mt=re.match(r'<main[^>]*>',donor[i:]).group(0)
    s=donor[:i]+mt+main_html+'</main>'+donor[j+7:]
    s=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',s,count=1,flags=re.S)
    s=re.sub(r'(<meta name="description" content=")[^"]*(")',lambda m:m.group(1)+desc+m.group(2),s,count=1)
    s=re.sub(r'(<link rel="canonical" href=")[^"]*(")',lambda m:m.group(1)+url+m.group(2),s,count=1)
    s=re.sub(r'(<meta property="og:url" content=")[^"]*(")',lambda m:m.group(1)+url+m.group(2),s,count=1)
    s=re.sub(r'<script type="application/ld\+json">.*?</script>','',s,flags=re.S)
    return s
def hub(slug):
    v=T[slug]; n=nm(slug)
    b=[CSS,'<div class="tg">',f'<h1>{esc(n)} Taxis and Airport Transfers</h1>']
    if v.get('intro'): b.append(f'<p>{esc(v["intro"])}</p>')
    b.append(f'<a class="tgcta" href="{BOOK}">Get your fixed price</a>')
    b.append('<h2>Airport transfers from '+esc(n)+'</h2><div class="tgg">'+
      ''.join(f'<a href="/routes/{slug}-to-{k}/">{esc(n)} to {esc(an)}</a>' for k,an in AIR)+'</div>')
    b.append('<h2>Coming back to '+esc(n)+'</h2><div class="tgg">'+
      ''.join(f'<a href="/routes/{k}-to-{slug}/">{esc(an)} to {esc(n)}</a>' for k,an in AIR)+'</div>')
    if v.get('about'): b.append(f'<h2>About {esc(n)}</h2><p>{esc(v["about"])}</p>')
    if v['pickups']: b.append(f'<h2>Pickup points in {esc(n)}</h2><ul>'+''.join(f'<li>{esc(x)}</li>' for x in v['pickups'])+'</ul>')
    if v.get('roads'): b.append(f'<h2>Roads around {esc(n)}</h2><p>{esc(v["roads"])}</p>')
    if v['tips']: b.append(f'<h2>Local tips</h2><ul>'+''.join(f'<li>{esc(x)}</li>' for x in v['tips'])+'</ul>')
    if v['faqs']: b.append('<h2>Questions</h2>'+''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q,a in v['faqs']))
    b.append('<div class="tgbox"><p><a href="/cities/dartford/">Dartford taxis</a> &middot; '
             '<a href="/routes/">All routes</a> &middot; '
             f'<a href="{BOOK}">Book a car from {esc(n)}</a></p></div></div>')
    return ''.join(b)
def route(slug,ak,an,outbound):
    v=T[slug]; n=nm(slug); a=A.get(AKEY[ak],{})
    b=[CSS,'<div class="tg">']
    if outbound:
        b.append(f'<h1>{esc(n)} to {esc(an)} Taxi</h1>')
        b.append(f'<p>Pre-booked private hire from {esc(n)} to {esc(an)}. Your fare is agreed when you book, '
                 'so the price is settled before you travel. Cars for groups and luggage are available, '
                 'and your driver can collect from your door.</p>')
    else:
        b.append(f'<h1>{esc(an)} to {esc(n)} Taxi</h1>')
        b.append(f'<p>Pre-booked private hire from {esc(an)} back to {esc(n)}. Give your flight number and '
                 'your driver tracks the flight, so the pickup follows your actual arrival. Meet and greet '
                 'can be arranged in the arrivals hall with a name board.</p>')
    b.append(f'<a class="tgcta" href="{BOOK}">Get your fixed price</a>')
    if not outbound and a.get('arrivals'):
        b.append(f'<h2>Arriving at {esc(an)}</h2><p>{esc(a["arrivals"])}</p>')
    if a.get('terminals'):
        b.append('<h2>'+('Checking your terminal' if outbound else 'Which terminal')+f'</h2><p>{esc(a["terminals"])}</p>')
    if outbound and v.get('roads'): b.append(f'<h2>Roads from {esc(n)}</h2><p>{esc(v["roads"])}</p>')
    if v.get('about'): b.append(f'<h2>About {esc(n)}</h2><p>{esc(v["about"])}</p>')
    if v['pickups']:
        lab='Where we collect you in' if outbound else 'Where we drop you in'
        b.append(f'<h2>{lab} {esc(n)}</h2><ul>'+''.join(f'<li>{esc(x)}</li>' for x in v['pickups'])+'</ul>')
    tp=list(v['tips'])
    if tp:
        k=list(AKEY).index(ak)%len(tp); tp=tp[k:]+tp[:k]
        if a.get('tip'): tp=tp+[a['tip']]
        b.append('<h2>Before you travel</h2><ul>'+''.join(f'<li>{esc(x)}</li>' for x in tp)+'</ul>')
    fq=list(v['faqs'])
    if fq:
        fq=fq[:2] if outbound else fq[1:]
        if fq: b.append('<h2>Questions</h2>'+''.join(f'<h3>{esc(q)}</h3><p>{esc(x)}</p>' for q,x in fq))
    other=f'/routes/{ak}-to-{slug}/' if outbound else f'/routes/{slug}-to-{ak}/'
    olab=f'{esc(an)} to {esc(n)}' if outbound else f'{esc(n)} to {esc(an)}'
    b.append(f'<div class="tgbox"><p>Travelling the other way? <a href="{other}">{olab}</a><br>'
             f'<a href="/cities/{slug}/">All {esc(n)} transfers</a> &middot; '
             f'<a href="{BOOK}">Book this journey</a></p></div>')
    b.append('<h2>Other airports from '+esc(n)+'</h2><div class="tgg">'+
      ''.join(f'<a href="/routes/{slug}-to-{k2}/">{esc(n)} to {esc(a2)}</a>' for k2,a2 in AIR if k2!=ak)+'</div></div>')
    return ''.join(b)
urls=[];hubs=rts=0
for slug in T:
    n=nm(slug)
    d=os.path.join(ROOT,'cities',slug)
    if not os.path.exists(os.path.join(d,'index.html')):
        u=f'https://taxionthego.co.uk/cities/{slug}/'
        s=shell(donor_city,hub(slug),f'{esc(n)} Taxis &amp; Airport Transfers | Taxi On The Go',
          f'Pre-booked taxis and airport transfers from {n}: fixed fare agreed when you book, flight tracking and meet and greet.',u)
        if APPLY: os.makedirs(d,exist_ok=True); open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(s)
        hubs+=1; urls.append(u)
    for ak,an in AIR:
        for out in (True,False):
            name=f'{slug}-to-{ak}' if out else f'{ak}-to-{slug}'
            rd=os.path.join(ROOT,'routes',name)
            if os.path.exists(os.path.join(rd,'index.html')): continue
            u=f'https://taxionthego.co.uk/routes/{name}/'
            t=(f'{esc(n)} to {esc(an)} Taxi | Taxi On The Go' if out
               else f'{esc(an)} to {esc(n)} Taxi | Taxi On The Go')
            ds=(f'Pre-booked taxi from {n} to {an}. Fixed fare agreed when you book, cars for groups and luggage.' if out
                else f'Pre-booked taxi from {an} to {n}. Flight tracking, meet and greet and a fixed fare agreed when you book.')
            s=shell(donor_route,route(slug,ak,an,out),t,ds,u)
            if APPLY: os.makedirs(rd,exist_ok=True); open(os.path.join(rd,'index.html'),'w',encoding='utf-8').write(s)
            rts+=1; urls.append(u)
print('town hubs',hubs,'route pages',rts)
if APPLY and urls:
    sm=os.path.join(ROOT,'sitemap.xml')
    if os.path.exists(sm):
        x=open(sm,encoding='utf-8').read(); dt=datetime.date.today().isoformat()
        new=''.join(f'<url><loc>{u}</loc><lastmod>{dt}</lastmod><changefreq>monthly</changefreq></url>'
                    for u in urls if u not in x)
        if new and '</urlset>' in x:
            open(sm,'w',encoding='utf-8').write(x.replace('</urlset>',new+'</urlset>'))
        print('sitemap added',new.count('<url>'))
    else: print('no sitemap.xml')
print('APPLIED' if APPLY else 'DRY')
