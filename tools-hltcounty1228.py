#!/usr/bin/env python3
"""Enrich HLT county pages and create the missing ones. [--apply]"""
import os,re,sys,json,html,glob,datetime
ROOT='/docker/heathrowlicensedtaxis/html'; APPLY='--apply' in sys.argv; M='<!--cty1228-->'
C=json.load(open('/root/px/hltcounties1228.json'))
CD=os.path.join(ROOT,'counties')
NAMES={'east-sussex':'East Sussex','west-sussex':'West Sussex','greater-manchester':'Greater Manchester',
 'tyne-and-wear':'Tyne and Wear','west-midlands':'West Midlands','isle-of-wight':'Isle of Wight',
 'county-durham':'County Durham','east-riding-of-yorkshire':'East Riding of Yorkshire','london':'London'}
def nm(s): return NAMES.get(s) or s.replace('-',' ').title()
def esc(t): return html.escape(str(t).strip(),quote=False)
# towns we have reverse pages for, to link counties to places
REV=set()
for p in glob.glob(os.path.join(ROOT,'*-to-heathrow')):
    REV.add(os.path.basename(p)[:-len('-to-heathrow')])
CTOWN={
 'kent':['ashford-kent','canterbury','chatham','dartford','deal','dover-cruise-port','faversham','folkestone',
  'gillingham-kent','gravesend','maidstone','margate','ramsgate','rochester','sevenoaks','sittingbourne',
  'swanley','tonbridge','tunbridge-wells','whitstable'],
 'essex':['brentwood','chelmsford','colchester','southend-on-sea','tilbury-cruise-terminal'],
 'hertfordshire':['hemel-hempstead','rickmansworth','st-albans','watford','borehamwood'],
 'buckinghamshire':['amersham','aylesbury','beaconsfield','gerrards-cross','high-wycombe','marlow','iver','milton-keynes'],
 'berkshire':['bracknell','newbury' ,'windsor','legoland-windsor'],
 'surrey':['camberley','egham','epsom','epsom-downs','guildford','redhill','staines','sutton','woking'],
 'hampshire':['basingstoke','farnborough','portsmouth','southampton','winchester'],
 'oxfordshire':['henley-on-thames','bicester-village'],
 'yorkshire':['beverley','bridlington','hull','leeds','sheffield','york'],
 'west-midlands':['birmingham','coventry','nec-birmingham','west-bromwich','wolverhampton'],
 'greater-manchester':['bolton','manchester','salford','stockport'],
 'merseyside':['birkenhead','liverpool','southport'],
 'tyne-and-wear':['gateshead','newcastle','sunderland'],
 'northumberland':['alnwick','hexham','morpeth'],
 'lancashire':['blackpool','preston'],
 'cambridgeshire':['cambridge','peterborough'],
 'suffolk':['bury-st-edmunds','ipswich','newmarket-racecourse'],
 'norfolk':['norwich'],'lincolnshire':['lincoln'],'nottinghamshire':['nottingham'],
 'leicestershire':['leicester','east-midlands-airport'],'northamptonshire':['northampton','silverstone'],
 'warwickshire':['leamington-spa','stratford-upon-avon','warwick'],'staffordshire':['stafford','stoke-on-trent'],
 'shropshire':['shrewsbury','telford'],'cheshire':['chester','crewe'],'derbyshire':['chesterfield','alton-towers'],
 'gloucestershire':['cheltenham','gloucester','moreton-in-marsh'],'wiltshire':['salisbury','swindon'],
 'somerset':['bath','taunton'],'bristol':['bristol'],'devon':['exeter','plymouth'],'cornwall':['truro'],
 'dorset':['bournemouth','poole'],'east-sussex':['brighton'],'west-sussex':['goodwood'],
 'bedfordshire':['bedford','whipsnade-zoo','woburn-abbey'],'wales':['cardiff','cardiff-airport','swansea'],
 'county-durham':['durham'],'cumbria':['carlisle'],'herefordshire':['hereford'],'worcestershire':['worcester'],
 'rutland':['oakham'],'east-riding-of-yorkshire':['beverley','bridlington','hull'],
 'isle-of-wight':['newport-iow','ryde'],
 'london':['westminster','camden','islington','greenwich','croydon','canary-wharf','paddington','victoria'],
}
CSS=('<style>.cty{max-width:1050px;margin:0 auto;padding:0 14px}.cty h2{margin:24px 0 10px;font-size:1.4rem}'
 '.cty h3{margin:16px 0 7px;font-size:1.08rem}.cty p,.cty li{line-height:1.7}.cty ul{margin:0 0 12px 20px}'
 '.ctyg{display:grid;gap:9px;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));margin:10px 0}'
 '.ctyg a{display:block;padding:10px 12px;border:1px solid rgba(128,128,128,.35);border-radius:9px;'
 'text-decoration:none;color:inherit}'
 '.ctybox{border:1px solid rgba(128,128,128,.35);border-radius:11px;padding:14px;margin:14px 0}'
 '@media(max-width:600px){.ctyg{grid-template-columns:1fr}}</style>')
def block(s):
    v=C.get(s)
    if not v: return None
    n=nm(s); b=[M,CSS,'<section class="cty" id="cty1228">']
    if v.get('intro'): b.append(f'<h2>Travelling from {esc(n)} to Heathrow</h2><p>{esc(v["intro"])}</p>')
    if v.get('about'): b.append(f'<h2>About {esc(n)}</h2><p>{esc(v["about"])}</p>')
    if v['pickups']: b.append(f'<h2>Where we pick up across {esc(n)}</h2><ul>'+''.join(f'<li>{esc(x)}</li>' for x in v['pickups'])+'</ul>')
    if v.get('route'): b.append(f'<h2>The road to Heathrow</h2><p>{esc(v["route"])}</p>')
    if v['tips']: b.append(f'<h2>Departure tips</h2><ul>'+''.join(f'<li>{esc(x)}</li>' for x in v['tips'])+'</ul>')
    towns=[t for t in CTOWN.get(s,[]) if t in REV]
    if towns:
        b.append(f'<h2>Heathrow transfers from towns in {esc(n)}</h2><div class="ctyg">'+
          ''.join(f'<a href="/{t}-to-heathrow/">{esc(nm(t))} to Heathrow</a>' for t in towns)+'</div>')
    if v['faqs']:
        b.append(f'<h2>Questions about {esc(n)} to Heathrow</h2>'+
          ''.join(f'<h3>{esc(q)}</h3><p>{esc(a)}</p>' for q,a in v['faqs']))
    b.append('<div class="ctybox"><p><a href="/booking/">Get a fixed fare for your Heathrow transfer</a> '
             '&middot; <a href="/counties/">All counties</a> &middot; <a href="/tools/">Heathrow travel toolkit</a></p></div>')
    b.append('</section>')
    return ''.join(b)
donor=None
for cand in ('kent','surrey','essex'):
    p=os.path.join(CD,cand,'index.html')
    if os.path.exists(p): donor=open(p,encoding='utf-8',errors='replace').read(); break
made=enr=0; miss=[]
for s in C:
    d=os.path.join(CD,s); p=os.path.join(d,'index.html')
    blk=block(s)
    if not blk: miss.append(s); continue
    if os.path.exists(p):
        t=open(p,encoding='utf-8',errors='replace').read()
        if M in t:
            t2=re.sub(re.escape(M)+r'.*?</section>',lambda _:blk,t,count=1,flags=re.S)
        else:
            i=t.find('</main>')
            if i<0: i=t.find('</body>')
            if i<0: miss.append(s); continue
            t2=t[:i]+blk+t[i:]
        if t2!=t:
            enr+=1
            if APPLY: open(p,'w',encoding='utf-8').write(t2)
    else:
        if not donor: miss.append(s); continue
        n=nm(s); t=donor
        i=t.find('<main'); j=t.find('</main>')
        mt=re.match(r'<main[^>]*>',t[i:]).group(0)
        body=mt+f'<h1>{esc(n)} to Heathrow Airport Transfers</h1>'+blk+'</main>'
        t=t[:i]+body+t[j+7:]
        url=f'https://heathrowlicensedtaxis.co.uk/counties/{s}/'
        t=re.sub(r'<title>.*?</title>',f'<title>{esc(n)} to Heathrow Airport Transfers | Heathrow Licensed Taxis</title>',t,count=1,flags=re.S)
        t=re.sub(r'(<meta name="description" content=")[^"]*(")',
          lambda m:m.group(1)+f'Pre-booked Heathrow transfers from across {n}: fixed fare agreed when you book, flight tracking and meet and greet.'+m.group(2),t,count=1)
        t=re.sub(r'(<link rel="canonical" href=")[^"]*(")',lambda m:m.group(1)+url+m.group(2),t,count=1)
        t=re.sub(r'<script type="application/ld\+json">.*?</script>','',t,flags=re.S)
        made+=1
        if APPLY:
            os.makedirs(d,exist_ok=True); open(p,'w',encoding='utf-8').write(t)
print('counties enriched',enr,'created',made,'skipped',miss)
if APPLY:
    sm=os.path.join(ROOT,'sitemap.xml')
    if os.path.exists(sm):
        x=open(sm,encoding='utf-8').read(); dt=datetime.date.today().isoformat()
        new=''.join(f'<url><loc>https://heathrowlicensedtaxis.co.uk/counties/{s}/</loc><lastmod>{dt}</lastmod><changefreq>monthly</changefreq></url>'
                    for s in C if f'/counties/{s}/' not in x)
        if new and '</urlset>' in x:
            open(sm,'w',encoding='utf-8').write(x.replace('</urlset>',new+'</urlset>'))
        print('sitemap added',new.count('<url>'))
print('APPLIED' if APPLY else 'DRY')
