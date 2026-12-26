import json,re,os,sys,html,shutil,glob
H=os.path.dirname(os.path.abspath(__file__));W='/var/www/woodfordchauffeurcars.co.uk/';B='/root/glt-backups/wfc60-20261226/'
D=json.load(open(H+'/data.json'));go=sys.argv[1:]==['go'];e=lambda x:html.escape(x,quote=False)
def name(s):
    t=re.sub('-(taxi|transfer)$','',s).split('-to-')
    c=lambda x:' '.join(w if w in('upon',) else {'excel':'ExCeL'}.get(w,w.capitalize()) for w in x.split('-')).replace('Stratford upon Avon','Stratford-upon-Avon')
    return [c(x) for x in t]
def block(s,d):
    n=name(s)
    if s=='uber-vs-taxi-gatwick-cost': a,b,c,q='How to compare the two fairly','What to check in the price','When each one is likely to be cheaper','Uber or taxi to Gatwick: questions'
    elif s=='taxi-to-gatwick-south-terminal': a,b,c,q='Gatwick South Terminal: how it works','Getting to South Terminal by road','Where to go at South Terminal','South Terminal questions'
    else:
        j=' to '.join(n);o=n[1] if s.startswith('heathrow') else n[0]
        a,b,c,q=f'{j}: what to know before you book','The road, and where it slows',('Where to be dropped off or collected: ' if s.startswith('heathrow') else 'Where to be picked up: ')+o,f'{j}: your questions'
    r=f'<!--wfc60--><section class="sc"><div class="w"><p class="ey">In detail</p><h2>{e(a)}</h2><p>{e(d["I"])}</p><h3>{e(b)}</h3><p>{e(d["R"])}</p><h3>{e(c)}</h3><ul>'
    r+=''.join(f'<li><strong>{e(x)}:</strong> {e(y)}{"" if y.endswith(".") else "."}</li>' for x,y in d['P'])+f'</ul><h3>{e(q)}</h3>'
    return r+''.join(f'<p><strong>{e(x)}</strong><br>{e(y)}</p>' for x,y in d['Q'])+'</div></section><!--/wfc60-->'
def sec(t,h):
    for m in re.finditer(r'<section\b(?:(?!<section\b).)*?</section>',t,re.S):
        if h in m[0]: return m
    return None
def fix(t):
    t=re.sub(r'((?:Junction|junction) (?:9|1\d|2[0-4])\b[^.<]{0,60}?)(?<!anti)clockwise(?=[^.<]{0,40}(?:Junction|junction) 7\b)',r'\1anticlockwise',t)
    t=re.sub(r'\s*On a 7am flight leaving Abingdon[^.<]*(?:\.|(?=<))','',t)
    return t
R={'bromley-to-heathrow-taxi':[('south to the M25 at Junction 6 and clockwise','south to the M25 at Junction 4 and clockwise')],
'redhill-to-heathrow-taxi':[('joins the M23 at Junction 8, then the M25 at Junction 7, heading clockwise','goes through Reigate to the M25 at Junction 8, heading clockwise')],
'ealing-to-gatwick-taxi':[('go clockwise round from there','go anticlockwise round from there')],
'heathrow-to-ascot-taxi':[('about 26 miles','about 13 miles'),('26 miles','13 miles')]}
out={};pos={}
for s,d in D.items():
    f=W+s+'.html';t0=t=open(f,encoding='utf-8').read()
    t=re.sub(r'<!--wfc60-->.*?<!--/wfc60-->','',t,flags=re.S);t=fix(t)
    for i,(a,b) in enumerate(R.get(s,[])):
        if a not in t and not i: print('MISS',s,a)
        t=t.replace(a,b)
    m=sec(t,'Why a local driver matters')
    if m and len(re.sub('<[^>]+>','',m[0]))<160: t=t.replace(m[0],'',1)
    b=block(s,d);k=None
    for h in ('>Common questions<','>Useful links<','>How to book<'):
        m=sec(t,h)
        if m: t=t[:m.start()]+b+t[m.start():];k=h;break
    if not k:
        i=t.rfind('</main>') if '</main>' in t else t.find('<footer');assert i>0,s;t=t[:i]+b+t[i:];k='end'
    pos[k]=pos.get(k,0)+1;out[f]=t
    for j in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>',t,re.S): json.loads(j)
g=0
for f in glob.glob(W+'*.html'):
    if f in out: continue
    t=open(f,encoding='utf-8',errors='surrogateescape').read();u=fix(t)
    if u!=t: out[f]=u;g+=1
print('pages',len(D),pos,'other pages with wrong M25 direction or stray line',g)
x=W+'sitemap.xml'
if os.path.isfile(x):
    t=open(x).read();n=0
    for s in D:
        t,c=re.subn(r'(<loc>[^<]*/'+s+r'(?:\.html)?</loc>\s*<lastmod>)[^<]*',r'\g<1>2026-12-26',t);n+=c
    print('sitemap',n);out[x]=t
if go:
    for f,t in out.items():
        d=B+f[len(W):];os.makedirs(os.path.dirname(d),exist_ok=True)
        if not os.path.exists(d): shutil.copy2(f,d)
        open(f,'w',encoding='utf-8',errors='surrogateescape').write(t)
    print('APPLIED',len(out))
