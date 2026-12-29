import re,json,html,os,sys
from content import G,T
S={
'don':dict(root='/docker/taxidoncaster/site/',url='https://taxidoncaster.com',donor='london-to-york-taxi/index.html',name='Taxi Doncaster',acc='#f5b50f',ink='#00112b',btn='#00112b',soft='#f4f6fa',rad='14px',w='860px',cta='Tell us your journey and we will reply with a fixed quote.',hub='Travel guides and tools from Doncaster'),
'ath':dict(root='/docker/airporttaxihire/site/',url='https://airporttaxihire.com',donor='which-london-airport/index.html',name='Airport Taxi Hire',acc='#f97316',ink='#1a1a2e',btn='#111827',soft='#fff7ed',rad='6px',w='780px',cta='Get one price for the whole car, with meet and greet included.',hub='Airport transfer guides and tools'),
'totg':dict(root='/var/www/taxionthego.co.uk/',url='https://taxionthego.co.uk',donor='guides/christmas-days-out-from-south-east-london/index.html',name='Taxi On The Go',acc='#eab308',ink='#1a1a1a',btn='#2a2a2a',soft='#faf8f0',rad='10px',w='820px',cta='Send your stops, dates and passenger numbers for a quote.',hub=None),
'lt':dict(root='/docker/lutontaxi247/html/',url='https://lutontaxi247.com',donor='guides/index.html',name='Luton Taxi 247',acc='#ecc94b',ink='#13241d',btn='#13241d',soft='#f3f8f5',rad='18px',w='840px',cta='Open all night. Send your flight details for a fixed price.',hub=None)}
DATE='2026-12-29'; e=html.escape
def inl(t):
    t=e(t,quote=False)
    t=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',lambda m:'<a href="%s"%s>%s</a>'%(m[2],' rel="noopener"' if m[2].startswith('http') else '',m[1]),t)
    return re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',t)
def md(b):
    o=[];mode=None
    def close():
        nonlocal mode
        if mode=='ul':o.append('</ul>')
        if mode=='tb':o.append('</tbody></table></div>')
        mode=None
    for l in b.strip().split('\n'):
        if l.startswith('- '):
            if mode!='ul':close();o.append('<ul>');mode='ul'
            o.append('<li>'+inl(l[2:])+'</li>')
        elif l.startswith('|'):
            c=[inl(x) for x in l[1:].split('|')]
            if mode!='tb':close();o.append('<div class="tw"><table><thead><tr>'+''.join('<th scope="col">%s</th>'%x for x in c)+'</tr></thead><tbody>');mode='tb'
            else:o.append('<tr>'+''.join('<td>%s</td>'%x for x in c)+'</tr>')
        elif l.startswith('## '):close();o.append('<h2>'+inl(l[3:])+'</h2>')
        else:close();o.append('<p>'+inl(l)+'</p>')
    close();return ''.join(o)
def css(c):
    return ('<style>.nb29{max-width:%(w)s;margin:0 auto;padding:36px 20px 56px;color:%(ink)s;line-height:1.7;font-size:17px;text-align:left}.nb29 *{box-sizing:border-box}.nb29 h1{font-size:clamp(28px,5vw,42px);line-height:1.15;margin:10px 0 12px;color:%(ink)s}.nb29 h2{font-size:24px;line-height:1.3;margin:34px 0 10px;color:%(ink)s}.nb29 p{margin:0 0 14px;color:inherit}.nb29 ul{margin:0 0 16px;padding-left:22px;list-style:disc}.nb29 li{margin:6px 0}.nb29 .cr,.nb29 .mt{font-size:14px;opacity:.75}.nb29 a:not(.go){color:#0b57a4;text-decoration:underline}.nb29 .tw{overflow-x:auto;margin:0 0 18px}.nb29 table{width:100%%;border-collapse:collapse;font-size:16px}.nb29 th,.nb29 td{text-align:left;padding:10px 12px;border-bottom:1px solid #d9dee6;color:%(ink)s;background:#fff}.nb29 th{background:%(soft)s;border-bottom:3px solid %(acc)s}.nb29 .bx{background:%(soft)s;border-left:5px solid %(acc)s;border-radius:%(rad)s;padding:20px;margin:28px 0}.nb29 .go{display:inline-block;background:%(btn)s;color:#fff!important;padding:13px 24px;border:0;border-radius:%(rad)s;font:700 16px/1.3 inherit;font-family:inherit;text-decoration:none;cursor:pointer}.nb29 form{background:%(soft)s;border-top:5px solid %(acc)s;border-radius:%(rad)s;padding:22px;display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px}.nb29 label{display:block;font-weight:600;font-size:15px;color:%(ink)s}.nb29 input,.nb29 select{display:block;width:100%%;min-height:46px;margin-top:6px;padding:9px 11px;border:1px solid #8a94a3;border-radius:8px;font:16px inherit;font-family:inherit;background:#fff;color:#111}.nb29 fieldset{border:1px solid #c6ccd6;border-radius:%(rad)s;padding:14px;display:grid;gap:12px;margin:0;min-width:0}.nb29 legend{font-weight:700;padding:0 6px}.nb29 .legs,.nb29 .go.sb{grid-column:1/-1}.nb29 .legs p{display:grid;grid-template-columns:2fr 1fr 1fr;gap:8px;margin:0 0 8px;font-size:14px;align-items:end}.nb29 .out{margin:18px 0;padding:18px;border-radius:%(rad)s;border:2px solid %(acc)s;background:#fff;color:%(ink)s}.nb29 .out:empty{display:none}.nb29 .out strong{font-size:22px;line-height:1.3}.nb29 .cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;padding:0;list-style:none}.nb29 .cards li{margin:0;padding:18px;background:%(soft)s;border-radius:%(rad)s;border-top:4px solid %(acc)s}</style>')%c
JS='''<script>(function(){function V(i){return document.getElementById('nb-'+i).value}function M(i){var m=/^(\\d+):(\\d+)/.exec(V(i));return m?m[1]*60+ +m[2]:null}function E(s){return String(s).replace(/[&<>"]/g,function(c){return'&#'+c.charCodeAt(0)+';'})}function F(n){n=Math.round(n);var d=Math.floor(n/1440),m=n-d*1440,h=Math.floor(m/60),p=m%%60,s=(h%%12||12)+(p?'.'+(p<10?'0':'')+p:'')+(h<12?'am':'pm');if(m===0)s='midnight';if(m===720)s='noon';return s+(d<0?' the day before':d>0?' the next day':'')}function run(){%s}document.getElementById('nb-form').addEventListener('submit',function(e){e.preventDefault();document.getElementById('nb-out').innerHTML=run()})})()</script>'''
def shell(sk,d,path,title,desc,inner,ld):
    c=S[sk];s=d;u=c['url']+path
    s=re.sub(r'<title>[^<]*</title>',lambda m:'<title>'+e(title)+'</title>',s,count=1)
    s=re.sub(r'(<meta[^>]*name="description"[^>]*content=")[^"]*',lambda m:m[1]+e(desc),s)
    s=re.sub(r'(<meta[^>]*(?:og|twitter):title"[^>]*content=")[^"]*',lambda m:m[1]+e(title),s)
    s=re.sub(r'(<meta[^>]*(?:og|twitter):description"[^>]*content=")[^"]*',lambda m:m[1]+e(desc),s)
    s=re.sub(r'(<meta[^>]*og:url"[^>]*content=")[^"]*',lambda m:m[1]+u,s)
    s=re.sub(r'(<link[^>]*rel="canonical"[^>]*href=")[^"]*',lambda m:m[1]+u,s)
    s=re.sub(r'<meta[^>]*article:[^>]*>','',s)
    s=re.sub(r'<script[^>]*ld.json[^>]*>.*?</script>','',s,flags=re.S)
    s=re.sub(r' aria-current="page"','',s)
    i=s.index('</header>')+9;j=s.rindex('<footer')
    tail=s[j:]
    head=s[:i].replace('</head>',css(c)+'<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+'</script></head>',1)
    out=head+'<main id="top"><div class="nb29">'+inner+'</div></main>'+tail
    assert out.count('<h1')==1,(path,out.count('<h1'));assert u in out
    return out
def crumb(c,tr):
    return {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':n+1,'name':a,'item':c['url']+b} for n,(a,b) in enumerate(tr)]}
def build(read,book):
    P={}
    for sk,c in S.items():
        d=read(sk);bk=book(sk,d)
        def cta(): return '<div class="bx"><p><strong>%s</strong></p><a class="go" href="%s">Get a quote</a></div>'%(c['cta'],bk)
        gs=[x for x in G if x[0]==sk];t=[x for x in T if x[0]==sk][0]
        for (_,sl,ti,de,h,b) in gs:
            p='/guides/%s/'%sl;rel=''.join('<li><a href="/guides/%s/">%s</a></li>'%(x[1],e(x[4])) for x in gs if x[1]!=sl)
            inner='<p class="cr"><a href="/">Home</a> / <a href="/guides/">Guides</a></p><h1>%s</h1><p class="mt">Published 29 December 2026 by %s</p>%s%s<h2>More guides</h2><ul>%s<li><a href="/tools/%s/">%s</a></li></ul>'%(e(h),c['name'],md(b),cta(),rel,t[1],e(t[4]))
            ld={'@context':'https://schema.org','@graph':[{'@type':'Article','headline':h,'description':de,'datePublished':DATE,'dateModified':DATE,'mainEntityOfPage':c['url']+p,'author':{'@type':'Organization','name':c['name'],'url':c['url']+'/'},'publisher':{'@type':'Organization','name':c['name'],'url':c['url']+'/'}},crumb(c,[('Home','/'),('Guides','/guides/'),(h,p)])]}
            P[sk,p]=shell(sk,d,p,ti,de,inner,ld)
        (_,sl,ti,de,h,lead,f,js,b)=t;p='/tools/%s/'%sl
        f=re.sub(r'\bid="',r'id="nb-',f)
        inner='<p class="cr"><a href="/">Home</a> / <a href="/guides/">Guides and tools</a></p><h1>%s</h1><p>%s</p><form id="nb-form">%s<button class="go sb" type="submit">Work it out</button></form><div class="out" id="nb-out" role="status"></div>%s%s'%(e(h),e(lead),f.strip(),md(b),cta())
        ld={'@context':'https://schema.org','@graph':[{'@type':'WebApplication','name':h,'description':de,'url':c['url']+p,'applicationCategory':'TravelApplication','operatingSystem':'Any','offers':{'@type':'Offer','price':'0','priceCurrency':'GBP'}},crumb(c,[('Home','/'),('Guides','/guides/'),(h,p)])]}
        pg=shell(sk,d,p,ti,de,inner,ld);k=pg.index('</main>');P[sk,p]=pg[:k]+JS.replace('%%','%').replace('%s',js.strip(),1)+pg[k:]
        cards='<ul class="cards">'+''.join('<li><a href="/%s/%s/"><strong>%s</strong></a><br>%s</li>'%(k2,x[1],e(x[4]),e(x[3])) for k2,x in [('tools',t)]+[('guides',x) for x in gs])+'</ul>'
        P[sk,'cards']=cards
        if c['hub']:
            de='Practical guides and free planning tools from %s: %s.'%(c['name'],'airports, early flights and train or taxi choices' if sk=='don' else 'children, delays, booking details and airport choice')
            extra='<h2>More tools</h2><ul><li><a href="%s</a></li></ul>'%('/tools/return-vs-one-way-saving-calculator.html">Return or two one-way taxis?' if sk=='don' else '/tools/flight-arrival-clock-calculator.html">Flight arrival clock calculator')
            P[sk,'/guides/']=shell(sk,d,'/guides/',c['hub']+' | '+c['name'],de,'<p class="cr"><a href="/">Home</a> / Guides</p><h1>%s</h1><p>%s</p>%s%s%s'%(c['hub'],de,cards,extra,cta()),{'@context':'https://schema.org','@graph':[{'@type':'CollectionPage','name':c['hub'],'url':c['url']+'/guides/'},crumb(c,[('Home','/'),('Guides','/guides/')])]})
        P[sk,'css']=css(c)
    return P
