"""Wave J: event-site targeting. RX new page (run5), TOTG new O2 page (gen shell),
plus ev29-marked enhancement sections on WFC wedding page, Banbury Silverstone and
Bicester Village pages, and Doncaster racecourse page. Dry run; --apply writes."""
import sys,os,tarfile,time,html
import run5,content19,gen
e=html.escape
run5.C=content19
run5.NEW={(s,p) for _,s,p,*_ in content19.PAGES}
PROB=[0]
W={}

# ---------- TOTG new page ----------
TR='/var/www/taxionthego.co.uk'
TP='/guides/o2-arena-taxi-greenwich-woolwich-bexley/'
def totg():
    d=open(TR+'/guides/christmas-days-out-from-south-east-london/index.html',encoding='utf-8').read()
    h1='Getting to the O2 (and Home Again) from South-East London'
    ti='O2 Arena Taxis from Greenwich, Woolwich and Bexley | Taxi On The Go'
    de='Pre-booked O2 runs from south-east London with an agreed pickup point for after the show. Groups of up to 8 in one minibus; quotes by WhatsApp.'
    body='''
The O2 is the most local big venue in the country for anyone in south-east London — and locals still do not drive to it. Event-night parking costs serious money, the car parks empty through a handful of exits, and the post-show crush at North Greenwich station is a show of its own. The local answer is a pre-booked car with the return agreed before the support act starts.
## The pickup point is the whole trick
After a show, the roads nearest the arena crawl and the rank queue is long. We agree a pickup point and time with you in advance — a short, signposted walk from the exits, clear of the worst of the event traffic. You walk, you get in, you are on the A102 while the station queue is still forming.
## Where we come from
Our patch is exactly the O2's local catchment: Greenwich, Charlton, Woolwich, Plumstead and Abbey Wood closest in; Blackheath, Eltham and Kidbrooke to the south; Bexleyheath, Welling, Sidcup and Erith further out. Short hops for us, which keeps the quote sensible for you.
## Which vehicle for your night
- **Saloon** — a couple or three friends.
- **MPV** — four to six, the usual birthday-group size.
- **9-seat minibus** — up to 8 passengers in one vehicle, one fare to split; the right answer for "taxi to the O2 for six of us" searches.
- **More than 8** — we send two vehicles together on one booking.
## Both legs, one message
Send the pickup postcode, the event date, how many of you there are and roughly when the show ends, and the quote covers the round trip. On the night, the driver has your number and you have the driver's. If the encore runs long, that is a message, not a crisis.
## Quick answers
**Is it cheaper than parking?** Event-day parking at the O2 plus fuel often lands close to a shared fixed fare before anyone counts the queue to leave; for groups it usually is not close.
**Do you do just the way home?** Yes, although the round trip on one booking is the better value and locks the pickup point properly.
**How late do you run?** Arena finishes are our normal working hours — late is the point.
'''
    inner='<p class="cr"><a href="/">Home</a> / <a href="/guides/">Guides</a></p><h1>%s</h1><p class="mt">Published 29 December 2026 by Taxi On The Go</p>%s%s<h2>More guides</h2><ul><li><a href="/guides/christmas-days-out-from-south-east-london/">Christmas days out from south-east London</a></li><li><a href="/guides/how-to-plan-a-multi-stop-car-journey/">Planning a multi-stop car journey</a></li></ul>'%(
        e(h1),gen.md(body),
        '<div class="bx"><p><strong>Send your pickup area, date and passenger numbers for a fixed quote.</strong></p>'
        '<a class="go" href="#" onclick="location.href=[\'https://wa.me/\',\'4474\',\'2724\',\'9103\'].join(\'\');return false">Message us on WhatsApp</a></div>')
    ld={'@context':'https://schema.org','@graph':[
        {'@type':'Article','headline':h1,'description':de,'datePublished':gen.DATE,'dateModified':gen.DATE,
         'mainEntityOfPage':'https://taxionthego.co.uk'+TP,
         'author':{'@type':'Organization','name':'Taxi On The Go','url':'https://taxionthego.co.uk/'},
         'publisher':{'@type':'Organization','name':'Taxi On The Go','url':'https://taxionthego.co.uk/'}},
        gen.crumb(gen.S['totg'],[('Home','/'),('Guides','/guides/'),(h1,TP)])]}
    for lk in ['/guides/christmas-days-out-from-south-east-london/','/guides/how-to-plan-a-multi-stop-car-journey/']:
        if not os.path.exists(TR+lk+'index.html'):print('TOTG BAD LINK',lk);PROB[0]+=1
    W[TR+TP+'index.html']=gen.shell('totg',d,TP,ti,de,inner,ld)
    s=open(TR+'/sitemap.xml',encoding='utf-8').read()
    u='https://taxionthego.co.uk'+TP
    if u not in s:
        W[TR+'/sitemap.xml']=s.replace('</urlset>','<url><loc>%s</loc><lastmod>%s</lastmod></url></urlset>'%(u,gen.DATE))

# ---------- enhancement inserts ----------
def ins(f,anchor,block):
    s=open(f,encoding='utf-8').read()
    if 'ev29' in s:print('ALREADY',f);return
    if s.count(anchor)!=1:print('ANCHOR x%d'%s.count(anchor),f);PROB[0]+=1;return
    W[f]=s.replace(anchor,block+anchor)

WFC=('/var/www/woodfordchauffeurcars.co.uk/wedding-chauffeur-cars.html','<h2>Service areas and transfers',
'''<!--ev29--><h2>Weddings across Redbridge, Waltham Forest and the Essex border</h2><p>Most of our wedding work happens within a few miles of the garage: Woodford, South Woodford, Wanstead, Chingford and Highams Park; Ilford, Barkingside and Gants Hill; and the Essex venue belt through Chigwell, Loughton, Buckhurst Hill, Theydon Bois and Epping. Local matters on a wedding morning &mdash; a driver who knows the venue approach, the photo stop and the back route when the A406 misbehaves.</p><h2>Multi-car convoys for large weddings</h2><p>Many of the weddings we serve run across several days and several addresses, with a bridal car plus family vehicles moving together &mdash; including baraat processions timed to the minute. We run these as a convoy on one booking: an executive saloon for the couple, a V-Class for the bridal party, and as many supporting vehicles as the guest list needs, all briefed on the same schedule. One phone call moves the whole fleet.</p><h2>Proms and milestone evenings</h2><p>For school proms across Redbridge and Waltham Forest, parents usually book one 9-seat minibus for a group of up to 8 &mdash; the photo moment of a chauffeured arrival, at a per-person price that beats anything with a stretch in its name. Anniversaries and milestone dinners travel the same way couples do on wedding day: executive saloon, suited chauffeur, no clock-watching.</p><h2>Which car for the day</h2><ul><li><strong>Executive saloon</strong> &mdash; the couple's car and the one in the photographs.</li><li><strong>V-Class</strong> &mdash; bridal party of up to 6, with room for dresses.</li><li><strong>9-seat minibus</strong> &mdash; up to 8 guests moving together.</li><li><strong>Convoy</strong> &mdash; anything larger, as several vehicles on one booking.</li></ul>''')

BAN1=('/docker/banburytaxis/site/banbury-to-silverstone-taxi/index.html','<h2 style="color:#e5a040;font-size:1.15rem">More routes',
'''<!--ev29--><h2>Race days: the early drop and the late return</h2><p>British Grand Prix and MotoGP weekends turn the lanes around Silverstone into a managed crawl. We run race days around two fixed points: an early drop at the gate you name, before the circuit traffic plans bite, and a return pickup at a point and time agreed in advance &mdash; so when the podium finishes you are walking to a known car, not bidding against a full grandstand for a ride.</p><h2>Groups and the 8-seater question</h2><p>Most race-day bookings are groups of four to eight, and the answer to "8 seater minibus to Silverstone" is our 9-seat minibus: 8 passengers, one fixed fare to split, everyone's kit in the back. Larger parties travel as two cars together on one booking. It also means nobody draws the short straw as designated driver on a race day.</p>''')

BAN2=('/docker/banburytaxis/site/banbury-to-bicester-village-taxi/index.html','<h2 style="color:#e5a040;font-size:1.15rem">More routes',
'''<!--ev29--><h2>For international visitors</h2><p>Bicester Village draws shoppers from around the world, many staying in Oxford or London and making the Village a day trip. We do door-to-door runs with a boot sized for a serious shopping day, drivers used to meeting visitors, and fixed fares agreed before travel &mdash; send your hotel, date and group size and the quote comes back in writing.</p><p lang="zh">比斯特购物村出租车 &mdash; 固定价格，上门接送，后备箱宽敞。</p><p lang="ar" dir="rtl">سيارة أجرة إلى قرية بيسستر &mdash; سعر ثابت، من الباب إلى الباب، مع متسع للحقائب.</p><h2>Which vehicle for a shopping day</h2><ul><li><strong>Saloon</strong> &mdash; a couple travelling light, outbound.</li><li><strong>Estate or MPV</strong> &mdash; the honest answer for the way back, once the bags exist.</li><li><strong>9-seat minibus</strong> &mdash; family groups of up to 8 with a full day's haul.</li></ul>''')

DON=('/docker/taxidoncaster/site/doncaster-racecourse-taxi/index.html','<h2>Frequently asked questions',
'''<!--ev29--><h2>St Leger week and big race days</h2><p>The oldest Classic in the calendar fills the town, and the hard part of a race day was never getting there &mdash; it is leaving, dressed up, at the same moment as everyone else. Race-day parties book us as a round trip: drop at the course, then a return pickup at a point and time agreed before the first race, so there is no rank queue at the end of the day and nobody has to stay sober to drive.</p><h2>Race-day groups and vehicles</h2><ul><li><strong>Saloon</strong> &mdash; couples and Ladies' Day pairs.</li><li><strong>Executive saloon</strong> &mdash; hospitality and County Enclosure guests.</li><li><strong>9-seat minibus</strong> &mdash; hen parties, stag groups and work outings of up to 8, one fare split between everyone.</li><li><strong>Bigger parties</strong> &mdash; two vehicles travelling together on one booking.</li></ul><p>Book St Leger dates one to two weeks ahead; vehicles are confirmed at booking and the quote you receive in writing is the price on the day.</p>''')

if __name__=='__main__':
    GO='--apply' in sys.argv
    run5.build()
    totg()
    for t in (WFC,BAN1,BAN2,DON):ins(*t)
    # RX homepage link
    f='/var/www/rushxo.co.uk/index.html'
    s=open(f,encoding='utf-8').read()
    if '<!--rxhome29-->' in s:
        j=s.index('</ul></section>',s.index('<!--rxhome29-->'))
        a='/blog/stadium-concert-group-taxi-london/'
        if 'href="%s"'%a not in s:
            W[f]=s[:j]+'<li><a href="%s">Stadium and concert group taxis</a></li>'%a+s[j:]
    else:print('NO RX MARKER');PROB[0]+=1
    allf={**run5.W,**W}
    print('files',len(allf),'problems',PROB[0]+run5.bad)
    if GO and not (PROB[0]+run5.bad):
        with tarfile.open('/root/backups/b1229/wave-j-%d.tgz'%time.time(),'w:gz') as z:
            for f in allf:
                if os.path.exists(f):z.add(f)
        for f,h in allf.items():
            os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'w',encoding='utf-8').write(h)
        print('BACKED UP AND WRITTEN',len(allf))
