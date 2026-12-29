"""Woodford /chauffeur-service-areas/ hub page + footer link sitewide.
Dry run by default; --apply backs up then writes."""
import sys,os,re,json,html,tarfile,time
import gen,run2
e=html.escape
ROOT='/var/www/woodfordchauffeurcars.co.uk/'
URL='https://www.woodfordchauffeurcars.co.uk'
PATH='/chauffeur-service-areas/'
TITLE='Service Areas and Transfers: Every Hub | Woodford Chauffeur Cars'
DESC='Every Woodford Chauffeur Cars hub in one place: county chauffeur services, long-distance corridors, London station and Eurostar transfers, and family travel guides.'
H1='Service Areas and Transfers'
G=[
('Home Counties chauffeur hubs',[
 ('/kent-luxury-chauffeur-cruise-transfers/','Kent','Sevenoaks, Tunbridge Wells, Chislehurst and Dartford: cruise, airport and event work.'),
 ('/essex-chauffeur-airport-cruise-transfers/','Essex','Chigwell, Buckhurst Hill, Loughton and Brentwood: Tilbury, Stansted and West End evenings.'),
 ('/surrey-executive-chauffeur-transfers/','Surrey','Cobham, Weybridge, Esher and Virginia Water: Heathrow, private aviation and the A3 to the ships.'),
 ('/hertfordshire-chauffeur-airport-transfers/','Hertfordshire','Radlett, Harpenden, St Albans and Hadley Wood: dawn Heathrow runs and Luton in minutes.'),
 ('/berkshire-bucks-chauffeur-transfers/','Berkshire and Bucks','Ascot, Windsor, Beaconsfield and Gerrards Cross: Heathrow close by, Ascot week at home.'),
]),
('Longer runs and corridors',[
 ('/east-anglia-to-heathrow-southampton-chauffeur/','East Anglia','Cambridge, Norwich, Ipswich and Bury St Edmunds, without the night-before hotel.'),
 ('/oxfordshire-cotswolds-to-heathrow-southampton-chauffeur/','Oxfordshire and the Cotswolds','Oxford to the airports, and the A34 straight down to the ships.'),
 ('/dorset-hampshire-to-heathrow-gatwick-chauffeur/','Dorset and Hampshire','Bournemouth, Poole, Winchester and Chichester to Heathrow and Gatwick.'),
 ('/uk-intercity-chauffeur-transfers-to-london-heathrow-southampton/','UK intercity','Birmingham, Manchester, Leeds, Bristol and Cardiff, door to door.'),
]),
('Stations, Eurostar and cruise connections',[
 ('/london-station-transfers-kings-cross-euston-to-southampton-heathrow/','London station meet and greet','Off the train at King\u2019s Cross, Euston or Paddington, met on the concourse.'),
 ('/st-pancras-eurostar-chauffeur-transfers-london/','St Pancras Eurostar','From the Paris or Amsterdam train to hotel, airport or ship.'),
]),
('Families and visitors',[
 ('/family-airport-transfers-child-seats.html','Family transfers, UK departures','Child seats fitted before pickup, room for the buggy and every case.'),
 ('/heathrow-family-airport-transfers-car-seats/','Heathrow arrivals with children','Met in arrivals with the seats already fitted.'),
 ('/stansted-gatwick-family-transfers-child-seats/','Stansted, Gatwick and Luton families','One vehicle to the hotel instead of the train chain.'),
 ('/private-chauffeur-day-trips-from-london/','Private day trips','Windsor, Stonehenge, Bath, the Cotswolds and the studios, at your pace.'),
 ('/bicester-village-london-shopping-chauffeur-hire/','Shopping days','Bicester Village and the West End with the bags in a locked boot.'),
 ('/evening-restaurant-theatre-chauffeur-london/','Evenings out','Dinner and theatre with the car waiting when the curtain falls.'),
]),
('Planning guides',[
 ('/airport-parking-vs-chauffeur.html','Parking or a chauffeur?','The honest cost and safety comparison.'),
 ('/bank-holiday-airport-transfers.html','2027 bank holidays','The dates, and the leave combinations worth booking.'),
 ('/blog/flying-with-baby-toddler-london-airport-rules/','Flying with a baby or toddler','Milk, buggies and passports, checked for 2027.'),
 ('/blog/wedding-venue-viewings-and-guest-shuttles/','Weddings','Venue-viewing days and guest shuttles.'),
 ('/blog/dorset-hampshire-to-heathrow-without-changing-trains/','South coast to Heathrow','Why there is no direct train, and what to do about it.'),
]),
]
# footer insertion
OLDLI=b'<ul><li><a href="/kent-luxury-chauffeur-cruise-transfers/">'
NEWLI=b'<ul><li><a href="/chauffeur-service-areas/">All service areas and transfers</a></li><li><a href="/kent-luxury-chauffeur-cruise-transfers/">'

if __name__=='__main__':
    GO='--apply' in sys.argv;W={};bad=0
    for _,items in G:
        for a,t,d in items:
            r=ROOT+a.strip('/')
            if not (os.path.isfile(r) or os.path.isfile(r+'/index.html')):print('MISSING',a);bad+=1
    inner=('<p class="cr"><a href="/">Home</a> / Service areas</p><h1>%s</h1>'
        '<p class="mt">Updated 29 December 2026 by Woodford Chauffeur Cars.</p>'
        '<p>One page for everywhere we work and everything we drive: pick your county, your corridor or your kind of journey. Every hub below carries its own detail and a fixed-fare quote link.</p>')%e(H1)
    for h,items in G:
        inner+='<h2>%s</h2><ul class="nbc">'%e(h)
        inner+=''.join('<li><a href="%s"><strong>%s</strong></a><br>%s</li>'%(a,e(t),e(d)) for a,t,d in items)
        inner+='</ul>'
    inner+='<div class="bx"><p><strong>Send your timings and we will confirm the right car.</strong></p><a class="go" href="/booking/">Get a quote</a></div>'
    ld={'@context':'https://schema.org','@graph':[
        {'@type':'CollectionPage','name':H1,'description':DESC,'url':URL+PATH},
        gen.crumb({'url':URL},[('Home','/'),(H1,PATH)])]}
    pg=run2.shell('wfc',open(ROOT+run2.S['wfc']['donor'],encoding='utf-8').read(),PATH,TITLE,DESC,inner,ld)
    W[ROOT+PATH[1:]+'index.html']=pg
    print('hub page built,',len(re.sub('<[^>]+>',' ',inner).split()),'words')
    x=open(ROOT+'sitemap.xml',encoding='utf-8').read()
    if URL+PATH+'</loc>' not in x and '</urlset>' in x:
        i=x.rindex('</urlset>')
        W[ROOT+'sitemap.xml']=x[:i]+'<url><loc>%s%s</loc><lastmod>2026-12-29</lastmod></url>\n'%(URL,PATH)+x[i:]
        print('sitemap +')
    n=0
    for dp,dn,fn in os.walk(ROOT):
        dn[:]=[d for d in dn if 'bak' not in d.lower()]
        for f in fn:
            if not f.endswith('.html'):continue
            p=os.path.join(dp,f);d=open(p,'rb').read()
            if OLDLI in d and b'/chauffeur-service-areas/' not in d:
                W[p]=d.replace(OLDLI,NEWLI,1) if not isinstance(W.get(p),str) else W[p];n+=1
    print('footer link added on',n,'pages | total files',len(W),'problems',bad)
    if GO and not bad:
        with tarfile.open('/root/backups/b1229/wfc-hub-%d.tgz'%time.time(),'w:gz') as z:
            for f in W:
                if os.path.exists(f):z.add(f)
        for f,d in W.items():
            os.makedirs(os.path.dirname(f),exist_ok=True)
            open(f,'wb').write(d if isinstance(d,bytes) else d.encode('utf-8'))
        print('BACKED UP AND WRITTEN')
