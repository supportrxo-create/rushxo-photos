"""Wave B: 13 new pages across 7 sites. Dry run by default; --apply backs up then writes.
Reads every live donor and sitemap fresh."""
import sys,os,re,json,html,tarfile,time
import gen,run2,content5 as C
e=html.escape
SITE={
 'glt':dict(root='/docker/getlondontransfer/html/',url='https://getlondontransfer.co.uk',
    name='Get London Transfer',shell='d',donor='blog/new-year-eve-taxi-london-airports.html',
    css=dict(acc='#d4a017',ink='inherit',btn='#111827',soft='rgba(127,127,127,.12)',rad='8px',w='860px'),
    cta='Fix the fare when you book the trip: flight tracked, any hour, no surge.',bk=None),
 'hlt':dict(root='/docker/heathrowlicensedtaxis/html/',url='https://heathrowlicensedtaxis.co.uk',
    name='Heathrow Licensed Taxis',shell='d',donor='blog/heathrow-terminals-explained/index.html',
    css=dict(acc='#5b8def',ink='inherit',btn='#0b1a3a',soft='rgba(127,127,127,.12)',rad='8px',w='860px'),
    cta='Tell us the flight, the ship and the bags for one fixed fare.',bk=None),
 'rx':dict(root='/var/www/rushxo.co.uk/',url='https://rushxo.co.uk',name='Rushxo',shell='r2',
    cta='One car, one driver, one invoice for the whole day.',bk='/rushxo-booking.html'),
 'wfc':dict(root='/var/www/woodfordchauffeurcars.co.uk/',url='https://www.woodfordchauffeurcars.co.uk',
    name='Woodford Chauffeur Cars',shell='r2',
    cta='Send your timings and we will confirm the right car.',bk='/booking/'),
 'gat':dict(root='/docker/gatwick-airporttaxis/site/',url='https://gatwick-airporttaxis.com',
    name='Gatwick Airport Taxis',shell='r2',
    cta='Tell us your terminal, flight and bags for a fixed fare.',bk='/booking/'),
 'ltt':dict(root='/docker/lutontaxitransfers/html/',url='https://lutontaxitransfers.co.uk',
    name='Luton Taxi Transfers',shell='r2',
    cta='See your fixed fare online before you pay.',bk='/booking'),
 'ath':dict(root='/docker/airporttaxihire/site/',url='https://airporttaxihire.com',
    name='Airport Taxi Hire',shell='gen',
    cta='Get one price for the whole car, with meet and greet included.',bk='/booking/'),
}
rd=lambda f:open(f,encoding='utf-8').read()
W={};bad=0
NEW={(s,p) for _,s,p,*_ in C.PAGES}
def there(k,h):
    h=h.split('#')[0].split('?')[0]
    if h=='/' or (k,h) in NEW or h.startswith('http'):return True
    r=SITE[k]['root']+h.strip('/')
    return any(os.path.isfile(x) for x in (r,r+'/index.html',r+'.html'))
def links(k,p,b):
    global bad
    for h in set(re.findall(r'href="(/[^"]*)"',b)):
        if not there(k,h):print('MISSING',k,p,h);bad+=1

def dshell(k,path,title,desc,inner,ld):
    c=SITE[k];d=rd(c['root']+c['donor'])
    h=d[:d.index('</header>')+9];tail=d[d.rindex('<footer'):]
    h=re.sub(r'<title>[^<]*</title>','<title>'+e(title)+'</title>',h,count=1)
    h=re.sub(r'<meta[^>]*(?:name="description"|property="og:[^"]*"|name="twitter:[^"]*"|article:)[^>]*>','',h)
    h=re.sub(r'<link[^>]*rel="(?:canonical|alternate)"[^>]*>','',h)
    h=re.sub(r'<script[^>]*ld\+?json[^>]*>.*?</script>','',h,flags=re.S)
    tail=re.sub(r'<script[^>]*ld\+?json[^>]*>.*?</script>','',tail,flags=re.S)
    u=c['url']+path
    ins=('<link rel="canonical" href="%s"><meta name="description" content="%s">'
         '<meta property="og:title" content="%s"><meta property="og:description" content="%s">'
         '<meta property="og:url" content="%s">')%(u,e(desc),e(title),e(desc),u)
    h=h.replace('</head>',ins+gen.css(c['css'])+'<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script></head>',1)
    o=h+'<main id="top"><div class="nb29">'+inner+'</div></main>'+tail
    assert o.count('<h1')==1,(path,o.count('<h1'))
    assert o.count('rel="canonical"')==1,path
    return o

def booklink(k):
    c=SITE[k]
    if c['bk']:return c['bk']
    m=re.search(r'href="(/[^"]*book[^"]*)"',rd(c['root']+'index.html'),re.I)
    b=m[1] if m else '/'
    print(k,'booking link ->',b);return b

def build():
    for key,k,path,title,desc,h1,nxt,body in C.PAGES:
        c=SITE[k];u=c['url']
        bk=booklink(k) if c['bk'] is None else c['bk']
        org={'@type':'Organization','name':c['name'],'url':u+'/'}
        ld={'@context':'https://schema.org','@graph':[
            {'@type':'Article','headline':h1,'description':desc,'datePublished':'2026-12-29',
             'dateModified':'2026-12-29','mainEntityOfPage':u+path,'author':org,'publisher':org},
            gen.crumb({'url':u},[('Home','/'),(h1,path)])]}
        cta='<div class="bx"><p><strong>%s</strong></p><a class="go" href="%s">Get a quote</a></div>'%(e(c['cta']),bk)
        inner=('<p class="cr"><a href="/">Home</a> / %s</p><h1>%s</h1>'
            '<p class="mt">Published 29 December 2026 by %s.</p>')%(e(h1[:46]),e(h1),c['name'])
        inner+=gen.md(body.strip())+cta
        inner+='<h2>Read next</h2><ul>'+''.join('<li><a href="%s">%s</a></li>'%(a,e(t)) for a,t in nxt)+'</ul>'
        links(k,path,inner)
        if c['shell']=='d':
            pg=dshell(k,path,title,desc,inner,ld)
        elif c['shell']=='gen':
            pg=gen.shell(k,rd(c['root']+gen.S[k]['donor']),path,title,desc,inner,ld)
        else:
            pg=run2.shell(k,rd(c['root']+run2.S[k]['donor']),path,title,desc,inner,ld)
        f=c['root']+(path[1:]+'index.html' if path.endswith('/') else path[1:])
        if os.path.exists(f) and 'Published 29 December 2026' not in rd(f):
            print('EXISTS',f);globals()['bad']=bad+1
        W[f]=pg
        print('page',k,path,len(re.sub(r'<[^>]+>',' ',inner).split()),'words')
    # sitemaps
    seen=set()
    for key,k,path,*_ in C.PAGES:
        sm=SITE[k]['root']+'sitemap.xml'
        if not os.path.exists(sm):print('no sitemap',k);continue
        x=W.get(sm) or rd(sm)
        if '</urlset>' not in x:print('NOT URLSET',k);continue
        if SITE[k]['url']+path+'</loc>' in x:continue
        i=x.rindex('</urlset>')
        W[sm]=x[:i]+'<url><loc>%s%s</loc><lastmod>2026-12-29</lastmod></url>\n'%(SITE[k]['url'],path)+x[i:]
        seen.add((k,path))
    print('sitemap additions',len(seen))

if __name__=='__main__':
    GO='--apply' in sys.argv
    build()
    print('files',len(W),'problems',bad)
    if GO and not bad:
        with tarfile.open('/root/backups/b1229/wave-b-%d.tgz'%time.time(),'w:gz') as z:
            for f in W:
                if os.path.exists(f):z.add(f)
        for f,h in W.items():
            os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'w',encoding='utf-8').write(h)
        print('BACKED UP AND WRITTEN')
