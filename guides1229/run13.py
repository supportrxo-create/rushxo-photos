"""Homepage discovery blocks: every new page gets a homepage body link on its own
site, so crawlers find and index them without manual requests.
Marker-guarded per site; dry run by default; --apply backs up then writes."""
import sys,os,re,tarfile,time,html
import gen
e=html.escape
S={
 'glt':dict(f='/docker/getlondontransfer/html/index.html',acc='#d4a017',mark='glthome29',
   h='New Year and 2027 travel guides',items=[
   ('/london-new-years-day-travel-guide/','Getting around London on New Year\u2019s Day 2027'),
   ('/new-years-day-airport-transfers-london.html','New Year\u2019s Day airport transfers'),
   ('/nye-fireworks-road-closures-london.html','NYE fireworks road closures'),
   ('/blog/2027-bank-holiday-annual-leave-planner.html','2027 bank holidays: the leave planner'),
   ('/blog/heathrow-to-excel-exhibition-transfers.html','Heathrow to ExCeL for exhibitors')]),
 'hlt':dict(f='/docker/heathrowlicensedtaxis/html/index.html',acc='#5b8def',mark='hlthome29',
   h='Latest Heathrow guides',items=[
   ('/blog/heathrow-to-southampton-cruise-transfers/','Heathrow to Southampton cruise port'),
   ('/new-years-day-airport-transfers-heathrow.html','New Year\u2019s Day Heathrow transfers'),
   ('/blog/heathrow-terminals-explained/','Heathrow terminals explained'),
   ('/blog/heathrow-2-litre-liquids-rule/','The 2-litre liquids rule')]),
 'rx':dict(f='/var/www/rushxo.co.uk/index.html',acc='#c9a84c',mark='rxhome29',
   h='New from the blog',items=[
   ('/blog/harley-street-appointment-chauffeur/','Harley Street appointments, driven'),
   ('/blog/southampton-cruise-parking-vs-private-transfer/','Southampton: parking or a driver?'),
   ('/new-years-day-airport-transfers-london.html','New Year\u2019s Day airport transfers')]),
 'ath':dict(f='/docker/airporttaxihire/site/index.html',acc='#f97316',mark='athhome29',
   h='New guides',items=[
   ('/guides/new-years-day-airport-rail-works/','New Year\u2019s Day 2027 rail works, by airport'),
   ('/guides/relocating-to-the-uk-airport-transfer/','Relocating to the UK: the arrival transfer'),
   ('/new-years-day-airport-transfers-uk-airports.html','New Year\u2019s Day airport transfers')]),
 'ltt':dict(f='/docker/lutontaxitransfers/html/index.html',acc='#2563eb',mark='ltthome29',
   h='New guides',items=[
   ('/guides/skip-the-dart-direct-luton-transfers/','Skip the DART: door to terminal'),
   ('/tools/airport-parking-vs-taxi-calculator.html','Parking vs taxi calculator')]),
 'gat':dict(f='/docker/gatwick-airporttaxis/site/index.html',acc='#0ea5a4',mark='gathome29',
   h='New guides',items=[
   ('/blog/ski-bags-family-luggage-gatwick/','Ski bags and family luggage to Gatwick'),
   ('/tools/gatwick-leave-home-planner','When to leave home for Gatwick')]),
}
def block(c):
    lis=''.join('<li><a href="%s">%s</a></li>'%(a,e(t)) for a,t in c['items'])
    return ('<!--%s--><style>.hg29{max-width:1100px;margin:30px auto 10px;padding:0 20px;'
        'font-size:15px;line-height:1.5;text-align:left}.hg29 h2{font-size:17px;margin:0 0 10px}'
        '.hg29 ul{list-style:none;margin:0;padding:0;display:grid;'
        'grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:6px 18px}'
        '.hg29 a{color:inherit;text-decoration:underline}.hg29{border-top:3px solid %s;padding-top:14px}</style>'
        '<section class="hg29"><h2>%s</h2><ul>%s</ul></section>')%(c['mark'],c['acc'],e(c['h']),lis)
if __name__=='__main__':
    GO='--apply' in sys.argv;W={};bad=0
    for k,c in S.items():
        root=os.path.dirname(c['f'])
        for a,_ in c['items']:
            r=root+'/'+a.strip('/')
            if not (os.path.isfile(r) or os.path.isfile(r+'/index.html') or os.path.isfile(r+'.html')):
                print('MISSING',k,a);bad+=1
        s=open(c['f'],encoding='utf-8',errors='surrogateescape').read()
        if c['mark'] in s:print('already there',k);continue
        i=s.rfind('<footer')
        if i<0:print('NO FOOTER',k);bad+=1;continue
        print('insert',k,'| before:',re.sub(r'<[^>]+>|\s+',' ',s[i:i+60])[:40])
        W[c['f']]=s[:i]+block(c)+s[i:]
    print('files',len(W),'problems',bad)
    if GO and not bad:
        with tarfile.open('/root/backups/b1229/home29-%d.tgz'%time.time(),'w:gz') as z:
            for f in W:z.add(f)
        for f,h2 in W.items():open(f,'w',encoding='utf-8',errors='surrogateescape').write(h2)
        print('BACKED UP AND WRITTEN')
