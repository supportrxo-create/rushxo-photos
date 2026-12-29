"""New Year wave A: fact fixes + verified service blocks + 2 new pages.
Dry run by default; --apply backs up then writes. Reads every live file fresh."""
import sys,os,re,json,html,tarfile,time
import gen,content4 as C
e=html.escape
R={'glt':'/docker/getlondontransfer/html/','rx':'/var/www/rushxo.co.uk/',
   'ath':'/docker/airporttaxihire/site/','hlt':'/docker/heathrowlicensedtaxis/html/'}
ACC={'glt':'#d4a017','rx':'#c9a84c','ath':'#f97316','hlt':'#5b8def'}
URL={'glt':'https://getlondontransfer.co.uk','rx':'https://rushxo.co.uk',
     'ath':'https://airporttaxihire.com','hlt':'https://heathrowlicensedtaxis.co.uk'}
GC=dict(acc='#d4a017',ink='inherit',btn='#111827',soft='rgba(127,127,127,.12)',rad='8px',w='860px')
rd=lambda f:open(f,encoding='utf-8').read()
W={};bad=0
def say(*a):print(*a)

# ---------- 1. targeted fact fixes ----------
FIX=[]
for k in ('glt','rx','ath','hlt'):
    f={'glt':'new-years-day-airport-transfers-london.html','rx':'new-years-day-airport-transfers-london.html',
       'ath':'new-years-day-airport-transfers-uk-airports.html','hlt':'new-years-day-airport-transfers-heathrow.html'}[k]
    FIX+=[(R[k]+f,'falling on a Thursday','falling on a Friday'),
          (R[k]+f,'Night buses stop at around 0100, the Tube and Overground do not start until mid-morning on bank holidays',
                  'The Tube runs through the night from New Years Eve but is packed and drops to a reduced service from late morning, and several rail routes are shut for engineering works all day'),
          (R[k]+f,'At that hour there is zero public transport. There are no night buses running to any airport. The first trains do not start until 0700 or later on bank holidays.',
                  'At that hour the services that do run overnight are rammed with people heading home from parties, and several of the rail links to the airports are shut for engineering works all day.'),
          (R[k]+f,'The first trains do not start until 0700 or later on bank holidays.','The first scheduled trains still start too late for a dawn check-in.')]
FIX.append((R['glt']+'new-years-eve-taxi-london.html',
    'Travel on much of the TfL network is often free overnight',
    'Most of the TfL network runs through the night at normal fares'))

# ---------- 2. blocks ----------
def block(k,body):
    return ('<!--ny29--><style>.ny29{max-width:900px;margin:26px auto;padding:6px 16px 12px;'
        'border:2px solid %(a)s;border-radius:12px;line-height:1.6;text-align:left}'
        '.ny29 h2{font-size:22px;margin:12px 0 10px}.ny29 p{margin:0 0 12px}'
        '.ny29 ul{margin:0 0 12px;padding-left:22px}.ny29 li{margin:5px 0}.ny29 .tw{overflow-x:auto}'
        '.ny29 table{width:100%%;border-collapse:collapse;font-size:15px}'
        '.ny29 th,.ny29 td{text-align:left;padding:8px 10px;border-bottom:1px solid rgba(127,127,127,.4);vertical-align:top}'
        '.ny29 th{border-bottom:3px solid %(a)s}.ny29 a{color:inherit;text-decoration:underline}</style>'
        '<div class="ny29">'%{'a':ACC[k]})+gen.md(body.strip())+'</div>'

NEW={('glt',C.GLT_PATH),('ath',C.ATH_PATH)}
def there(k,h):
    h=h.split('#')[0].split('?')[0]
    if h=='/' or (k,h) in NEW or h.startswith('http'):return True
    r=R[k]+h.strip('/')
    return any(os.path.isfile(x) for x in (r,r+'/index.html',r+'.html'))
def links(k,p,b):
    global bad
    for h in set(re.findall(r'href="(/[^"]*)"',b)):
        if not there(k,h):say('MISSING',k,p,h);bad+=1

# ---------- 3. new pages ----------
def gshell(path,title,desc,inner,ld):
    d=rd(R['glt']+'blog/new-year-eve-taxi-london-airports.html')
    h=d[:d.index('</header>')+9];tail=d[d.rindex('<footer'):]
    h=re.sub(r'<title>[^<]*</title>','<title>'+e(title)+'</title>',h,count=1)
    h=re.sub(r'<meta[^>]*(?:name="description"|property="og:[^"]*"|name="twitter:[^"]*"|article:)[^>]*>','',h)
    h=re.sub(r'<link[^>]*rel="(?:canonical|alternate)"[^>]*>','',h)
    h=re.sub(r'<script[^>]*ld\+?json[^>]*>.*?</script>','',h,flags=re.S)
    tail=re.sub(r'<script[^>]*ld\+?json[^>]*>.*?</script>','',tail,flags=re.S)
    u=URL['glt']+path
    ins=('<link rel="canonical" href="%s"><meta name="description" content="%s">'
         '<meta property="og:title" content="%s"><meta property="og:description" content="%s">'
         '<meta property="og:url" content="%s">')%(u,e(desc),e(title),e(desc),u)
    h=h.replace('</head>',ins+gen.css(GC)+'<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script></head>',1)
    o=h+'<main id="top"><div class="nb29">'+inner+'</div></main>'+tail
    assert o.count('<h1')==1,(path,o.count('<h1'))
    assert o.count('rel="canonical"')==1
    return o
def art(k,path,h1,desc):
    org={'@type':'Organization','name':{'glt':'Get London Transfer','ath':'Airport Taxi Hire'}[k],'url':URL[k]+'/'}
    return {'@context':'https://schema.org','@graph':[
        {'@type':'Article','headline':h1,'description':desc,'datePublished':'2026-12-29','dateModified':'2026-12-29',
         'mainEntityOfPage':URL[k]+path,'author':org,'publisher':org},
        gen.crumb({'url':URL[k]},[('Home','/'),(h1,path)])]}

def build():
    # GLT booking href, detected from its own homepage
    m=re.search(r'href="(/[^"]*book[^"]*)"',rd(R['glt']+'index.html'),re.I)
    gbk=m[1] if m else '/new-years-day-airport-transfers-london.html'
    say('glt booking link ->',gbk)
    cta=lambda txt,href:'<div class="bx"><p><strong>%s</strong></p><a class="go" href="%s">Get a fixed quote</a></div>'%(e(txt),href)
    # GLT page
    inner=('<p class="cr"><a href="/">Home</a> / New Year 2027</p><h1>%s</h1>'
        '<p class="mt">Published 29 December 2026 by Get London Transfer. Service details checked 29 December; recheck close to travel.</p>'
        %e(C.GLT_TITLE))+gen.md(C.GLT_BODY.strip())+cta(
        'Fix your New Year fare now: flight tracked, any hour, no surge.',gbk)+(
        '<h2>Read next</h2><ul>'
        '<li><a href="/new-years-day-airport-transfers-london.html">New Year\'s Day 2027 airport transfers</a></li>'
        '<li><a href="/nye-fireworks-road-closures-london.html">NYE fireworks road closures</a></li>'
        '<li><a href="/blog/new-year-eve-taxi-london-airports.html">New Year\'s Eve airport taxis</a></li></ul>')
    W[R['glt']+C.GLT_PATH[1:]+'index.html']=gshell(C.GLT_PATH,C.GLT_TITLE+' | Get London Transfer',C.GLT_DESC,inner,
        art('glt',C.GLT_PATH,C.GLT_TITLE,C.GLT_DESC))
    links('glt',C.GLT_PATH,inner)
    # ATH page via gen.shell
    d=rd(R['ath']+gen.S['ath']['donor'])
    inner=('<p class="cr"><a href="/">Home</a> / <a href="/guides/">Guides</a></p><h1>%s</h1>'
        '<p class="mt">Published 29 December 2026 by Airport Taxi Hire. Checked 29 December; recheck close to travel.</p>'
        %e(C.ATH_TITLE))+gen.md(C.ATH_BODY.strip())+cta(
        'One fixed price for the whole car, with meet and greet included.','/booking/')+(
        '<h2>Read next</h2><ul>'
        '<li><a href="/new-years-day-airport-transfers-uk-airports.html">New Year\'s Day airport transfers</a></li>'
        '<li><a href="/nye-fireworks-road-closures-uk-airports.html">NYE road closures and UK airports</a></li></ul>')
    pg=gen.shell('ath',d,C.ATH_PATH,C.ATH_TITLE+' | Airport Taxi Hire',C.ATH_DESC,inner,
        art('ath',C.ATH_PATH,C.ATH_TITLE,C.ATH_DESC))
    W[R['ath']+C.ATH_PATH[1:]+'index.html']=pg
    links('ath',C.ATH_PATH,inner)

if __name__=='__main__':
    GO='--apply' in sys.argv
    build()
    # fixes
    for f,a,b in FIX:
        if not os.path.exists(f):say('NOFILE',f);continue
        s=W.get(f) or rd(f);n=s.count(a)
        if n==0:say('fix absent (%s) %s'%(a[:34],f[-52:]));continue
        if n>1:say('FIX x%d, refusing'%n,f[-50:]);bad+=1;continue
        W[f]=s.replace(a,b);say('fix ok (%s...) %s'%(a[:30],f[-52:]))
    # blocks: insert before first <h2 after the <h1>
    for (k,fn),body in C.B.items():
        f=R[k]+fn;s=W.get(f) or rd(f)
        if '<!--ny29-->' in s:say('block already there',f[-50:]);continue
        i=s.find('<h1');j=s.find('<h2',max(i,0))
        if j<0:say('NO H2',f);bad+=1;continue
        blk=block(k,body);links(k,fn,blk)
        say('block %s %s | before: %s'%(k,fn[-44:],re.sub(r'<[^>]+>|\s+',' ',s[j:j+70])))
        W[f]=s[:j]+blk+s[j:]
    # sitemaps
    for k,p in sorted(NEW):
        sm=R[k]+'sitemap.xml'
        if not os.path.exists(sm):say('no sitemap',k);continue
        x=W.get(sm) or rd(sm)
        if '</urlset>' not in x:say('NOT URLSET',k);bad+=1;continue
        if URL[k]+p+'</loc>' in x:say('sitemap has it',k);continue
        i=x.rindex('</urlset>')
        W[sm]=x[:i]+'<url><loc>%s%s</loc><lastmod>2026-12-29</lastmod></url>\n'%(URL[k],p)+x[i:]
        say('sitemap +',k,p)
    say('files',len(W),'problems',bad)
    if GO and not bad:
        with tarfile.open('/root/backups/b1229/ny29-%d.tgz'%time.time(),'w:gz') as z:
            for f in W:
                if os.path.exists(f):z.add(f)
        for f,h in W.items():
            os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'w',encoding='utf-8').write(h)
        say('BACKED UP AND WRITTEN')
