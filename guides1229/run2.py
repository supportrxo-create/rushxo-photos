"""Batch two: build, check and (with --apply) publish. Reads every live file fresh."""
import sys,os,re,json,html,tarfile,time
import gen,content2 as C
e=html.escape
S={
'gat':dict(root='/docker/gatwick-airporttaxis/site/',url='https://gatwick-airporttaxis.com',donor='blog/gatwick-airport-taxi-tips/index.html',name='Gatwick Airport Taxis',sec='blog',hub='blog/index.html',lab='Guides',bk='/booking/',acc='#0ea5a4',ink='#12263a',btn='#12263a',soft='#eef7f8',rad='12px',w='860px',cta='Tell us your terminal, flight and bags for a fixed fare.'),
'ltt':dict(root='/docker/lutontaxitransfers/html/',url='https://lutontaxitransfers.co.uk',donor='guides/book-a-luton-taxi-in-advance/index.html',name='Luton Taxi Transfers',sec='guides',hub='guides/index.html',lab='Travel guides',bk='/booking',acc='#2563eb',ink='#14213d',btn='#14213d',soft='#f1f5fd',rad='8px',w='820px',cta='See your fixed fare online before you pay.'),
'ban':dict(root='/docker/banburytaxis/site/',url='https://banburytaxis.com',donor='blog/airport-taxi-vs-train-tickets-for-groups/index.html',name='Banbury Taxis',sec='blog',hub='blog/index.html',lab='Blog',bk='/book/',acc='#c9a24a',ink='#15110a',btn='#15110a',soft='#faf6ec',rad='4px',w='860px',cta='Get one fixed price for the whole car from Banbury.'),
'wfc':dict(root='/var/www/woodfordchauffeurcars.co.uk/',url='https://www.woodfordchauffeurcars.co.uk',donor='blog/uk-eta-visa-guide-visitors.html',name='Woodford Chauffeur Cars',sec='blog',hub='blog/index.html',lab='Blog',bk='/booking/',acc='#d4a259',ink='#16213a',btn='#16213a',soft='#fbf6ee',rad='16px',w='880px',cta='Send your timings and we will confirm the right car.'),
'rx':dict(root='/var/www/rushxo.co.uk/',url='https://rushxo.co.uk',donor='blog/heathrow-terminal-pickup-guide-for-executives.html',name='Rushxo',sec='blog',hub='blog.html',lab='Blog',bk='/rushxo-booking.html',acc='#c9a84c',ink='#0d1b2a',btn='#0d1b2a',soft='#f5f3ec',rad='10px',w='840px',cta='One car, one driver, one invoice for the whole day.')}
EXTRA='<style>.nb29w{background:#fff;padding:1px 0}.nb29.nb29i{max-width:none;margin:0;padding:6px 0 10px;font-size:inherit;color:inherit}.nb29.nb29i h2{color:inherit}.nb29 ol{margin:0 0 16px;padding-left:24px}.nb29 ol li,.nb29 ul li,.nb29 td,.nb29 strong,.nb29 b,.nb29 label,.nb29 legend,.nb29 span{color:inherit}.nb29 .fst{font-size:13px;padding:12px 0}</style>'
def css(c): return gen.css(c).replace('.nb29 .cards','.nb29 .nbc')+EXTRA
rd=lambda f:open(f,encoding='utf-8').read()
def meta(s,key,val,attr='content',tag='meta'):
    def f(m):
        t=m[0]
        if not re.search(key,t): return t
        return re.sub(r'(%s=")[^"]*'%attr,lambda k:k[1]+val,t,count=1)
    return re.sub(r'<%s\b[^>]*>'%tag,f,s)
def shell(k,d,path,title,desc,inner,ld):
    c=S[k];u=c['url']+path
    a=d.find('<main') if k=='rx' else d.index('</header>')+9
    b=d.rindex('<footer');h=d[:a];tail=d[b:]
    h=re.sub(r'<title>[^<]*</title>',lambda m:'<title>'+e(title)+'</title>',h,count=1)
    for key,v in [(r'name="description"',e(desc)),(r'(property|name)="(og|twitter):title"',e(title)),(r'(property|name)="(og|twitter):description"',e(desc)),(r'property="og:url"',u)]: h=meta(h,key,v)
    h=meta(h,r'rel="canonical"',u,'href','link')
    h=re.sub(r'<meta[^>]*article:[^>]*>|<link[^>]*hreflang[^>]*>','',h)
    h=re.sub(r'<script[^>]*ld.json[^>]*>.*?</script>','',h,flags=re.S)
    tail=re.sub(r'<script[^>]*ld.json[^>]*>.*?</script>','',tail,flags=re.S)
    h=h.replace('</head>',css(c)+'<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script></head>',1)
    o=h+'<main id="top"><div class="nb29w"><div class="nb29">'+inner+'</div></div></main>'+tail
    assert o.count('<h1')==1,(path,o.count('<h1'))
    assert re.search(r'<link[^>]*canonical[^>]*>',o)[0].count(u)==1,path
    assert re.search(r'<meta[^>]*name="description"[^>]*>',o)[0].count(e(desc))==1,path
    return o
def build(D):
    P={}
    for k,c in S.items():
        hubu='/'+c['sec']+('.html' if k=='rx' else '/')
        cta='<div class="bx"><p><strong>%s</strong></p><a class="go" href="%s">Get a quote</a></div>'%(e(c['cta']),c['bk'])
        org={'@type':'Organization','name':c['name'],'url':c['url']+'/'}
        t=[x for x in C.T if x[0]==k][0]
        for (_,sl,ti,de,h,b) in [x for x in C.G if x[0]==k]:
            p='/%s/%s/'%(c['sec'],sl);rel=''.join('<li><a href="/%s/%s/">%s</a></li>'%(c['sec'],x[1],e(x[4])) for x in C.G if x[0]==k and x[1]!=sl)
            inner='<p class="cr"><a href="/">Home</a> / <a href="%s">%s</a></p><h1>%s</h1><p class="mt">Published 29 December 2026 by %s</p>%s%s<h2>Read next</h2><ul>%s<li><a href="/tools/%s/">%s</a></li></ul>'%(hubu,c['lab'],e(h),c['name'],gen.md(b),cta,rel,t[1],e(t[4]))
            P[k,p]=shell(k,D(k),p,ti,de,inner,{'@context':'https://schema.org','@graph':[{'@type':'Article','headline':h,'description':de,'datePublished':gen.DATE,'dateModified':gen.DATE,'mainEntityOfPage':c['url']+p,'author':org,'publisher':org},gen.crumb(c,[('Home','/'),(c['lab'],hubu),(h,p)])]})
        (_,sl,ti,de,h,lead,f,js,b)=t;p='/tools/%s/'%sl
        f=re.sub(r'\bid="',r'id="nb-',f).strip()
        inner='<p class="cr"><a href="/">Home</a> / <a href="%s">%s</a></p><h1>%s</h1><p>%s</p><form id="nb-form">%s<button class="go sb" type="submit">Work it out</button></form><div class="out" id="nb-out" role="status"></div>%s%s'%(hubu,c['lab'],e(h),e(lead),f,gen.md(b),cta)
        pg=shell(k,D(k),p,ti,de,inner,{'@context':'https://schema.org','@graph':[{'@type':'WebApplication','name':h,'description':de,'url':c['url']+p,'applicationCategory':'TravelApplication','operatingSystem':'Any','offers':{'@type':'Offer','price':'0','priceCurrency':'GBP'}},gen.crumb(c,[('Home','/'),(c['lab'],hubu),(h,p)])]})
        i=pg.index('</main>');P[k,p]=pg[:i]+gen.JS.replace('%%','%').replace('%s',js.strip(),1)+pg[i:]
        items=[('tools',t[1],t[4],t[3])]+[(c['sec'],x[1],x[4],x[3]) for x in C.G if x[0]==k]
        P[k,'cards']='<ul class="nbc">'+''.join('<li><a href="/%s/%s/"><strong>%s</strong></a><br>%s</li>'%(a,b2,e(h2),e(d2)) for a,b2,h2,d2 in items)+'</ul>'
    return P
def insert_at(k,s,anchor):
    if anchor:
        m=re.search(r'<h[23][^>]*>\s*'+re.escape(anchor),s);assert m,('anchor',anchor)
        i=s.rfind('</section>',0,m.start());j=s.rfind('<section',0,m.start())
        # heading inside an open section (or no sections at all): go right before the heading, inline
        return (m.start(),True) if j>=i else (i+10,False)
    m=re.search(r'<section class="cta-banner"',s);assert m
    return m.start(),False
if __name__=='__main__':
    GO='--apply' in sys.argv;P=build(lambda k:rd(S[k]['root']+S[k]['donor']));W={};bad=0
    new={x for x in P if x[1][0]=='/'}
    def there(k,h):
        h=h.split('#')[0].split('?')[0]
        if (k,h) in new or h=='/': return True
        r=S[k]['root']+h.strip('/');return any(os.path.isfile(x) for x in(r,r+'/index.html',r+'.html'))
    def links(k,p,b):
        global bad
        for h in set(re.findall(r'href="(/[^"]*)"',b)):
            if not there(k,h): print('MISSING',k,p,h);bad+=1
    for k,p in sorted(new):
        b=P[k,p];links(k,p,b[b.index('<div class="nb29">'):b.index('</main>')]);f=S[k]['root']+p[1:]+'index.html'
        if os.path.exists(f) and 'class="nb29"' not in rd(f): print('EXISTS',f);bad+=1
        W[f]=P[k,p]
    M='<!--nb29links-->'
    def put(f,h):
        W[f]=h
    for k,f,an,body in C.I:
        p=S[k]['root']+f;s=W.get(p) or rd(p)
        if '<!--nb29more-->' in s: print('done already',f);continue
        b=gen.md(body);links(k,f,b);i,inl=insert_at(k,s,an)
        blk='<!--nb29more-->'+css(S[k])+('<div class="nb29 nb29i">' if inl else '<div class="nb29w"><div class="nb29">')+b+('</div>' if inl else '</div></div>')
        print('improve',k,'inline' if inl else 'section',f[-50:],'| before:',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s[i-160:i]))[-38:],'| after:',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',s[i:i+300]))[:38]);put(p,s[:i]+blk+s[i:])
    for k,c in S.items():
        for f,t in [('index.html','Travel guides and tools'),(c['hub'],'New guides and tools')]:
            p=c['root']+f;s=W.get(p) or rd(p)
            if M in s: continue
            blk=M+css(c)+'<div class="nb29w"><section class="nb29"><h2>%s</h2>%s</section></div>'%(t,P[k,'cards'])
            i=s.rfind('</main>');j=s.rindex('<footer')
            i=j if i<0 or i>j else i
            put(p,s[:i]+blk+s[i:])
        x=rd(c['root']+'sitemap.xml');add=''.join('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n'%(c['url'],p,gen.DATE) for q,p in sorted(new) if q==k and c['url']+p+'</loc>' not in x)
        if '</urlset>' not in x: print('NOT A URLSET',k);bad+=1;continue
        i=x.rindex('</urlset>');put(c['root']+'sitemap.xml',x[:i]+add+x[i:])
    print('files',len(W),'new',len(new),'problems',bad)
    if GO and not bad:
        with tarfile.open('/root/backups/b1229/batch2-%d.tgz'%time.time(),'w:gz') as z:
            for f in W:
                if os.path.exists(f): z.add(f)
        for f,h in W.items():
            os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'w',encoding='utf-8').write(h)
        print('BACKED UP AND WRITTEN')
