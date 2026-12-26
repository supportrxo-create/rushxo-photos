#!/usr/bin/env python3
"""Read-only audit for the two GSC exports of 2026-12-26 (rushxo.co.uk, airporttaxihire.com)."""
import json,os,re,sys,glob,collections
RX='/var/www/rushxo.co.uk'; ATH='/docker/airporttaxihire/site'
def rd(p):
    try: return open(p,encoding='utf-8',errors='replace').read()
    except OSError: return ''
def words(h):
    h=re.sub(r'(?is)<(script|style|header|footer|nav|noscript)\b.*?</\1>',' ',h)
    return len(re.sub(r'<[^>]+>',' ',h).split())
mode=sys.argv[1]
if mode=='ath':
    pages={os.path.dirname(p)[len(ATH):]+'/':p for p in glob.glob(ATH+'/**/index.html',recursive=True)}
    sm=set(re.findall(r'<loc>https?://[^/]+(/[^<]*)</loc>',''.join(rd(p) for p in glob.glob(ATH+'/sitemap*.xml'))))
    inl=collections.Counter()
    for u,p in pages.items():
        for h in set(re.findall(r'href="(?:https?://(?:www\.)?airporttaxihire\.com)?(/[^"#?]*)',rd(p))): inl[h]+= h!=u
    print('pages',len(pages),'sitemap',len(sm),'missing-from-sitemap',sorted(set(pages)-sm)[:12],'sitemap-dead',[s for s in sm if s not in pages and not os.path.exists(ATH+s)][:8])
    print('robots:',rd(ATH+'/robots.txt')[:300].replace('\n',' | '))
    print('sitemaps',glob.glob(ATH+'/sitemap*'), rd(ATH+'/sitemap.xml')[:400].replace('\n',' '))
    for u in sys.argv[2:] or sorted(pages):
        h=rd(pages.get(u,''))
        t=re.search(r'<title>(.*?)</title>',h,re.S); d=re.search(r'<meta name="description" content="([^"]*)"',h)
        print(u,words(h),'T%d'%len(t[1]) if t else 'T-','D%d'%len(d[1]) if d else 'D-','h1:%d'%len(re.findall('<h1',h)),'faq:%d'%h.count('"FAQPage"'),'det:%d'%h.count('<details'),'in:%d'%inl[u],'can:'+('ok' if 'rel="canonical" href="https://airporttaxihire.com'+u+'"' in h else 'BAD'),'noidx' if re.search(r'<meta[^>]*noindex',h) else '','N' if u not in sm else '')
if mode=='rx':
    L=json.load(open('/root/px/ni/urls.json'))
    live={os.path.basename(p)[:-5] for p in glob.glob(RX+'/*.html')}
    AL=[('heathrow-airport-lhr','heathrow'),('heathrow-lhr','heathrow'),('heathrow-airport-tw6','heathrow'),('heathrow-airport','heathrow'),('gatwick-airport-rh6','gatwick'),('gatwick-airport','gatwick'),('luton-airport-ltn','luton'),('luton-airport','luton'),('stansted-airport-stn','stansted'),('stansted-airport','stansted'),('london-city-airport','london-city'),('southampton-city-cruise-terminal','soton-cruise'),('southampton-ocean-terminal','soton-cruise'),('southampton-mayflower-terminal','soton-cruise'),('southampton-cruise-terminal','soton-cruise'),('southampton-cruise-port','soton-cruise'),('southampton-cruise','soton-cruise'),('kings-cross-station','kings-cross'),('-upon-thames','')]
    def norm(s):
        for a,b in AL: s=s.replace(a,b)
        s=re.sub(r'-(taxi|transfer|transfers)$','',s)
        return re.sub(r'-(?!t\d)[a-z]{1,2}\d{1,2}[a-z]?(?=-|$)','',s)
    nl=collections.defaultdict(list)
    for s in live: nl[norm(s)].append(s)
    tw=[];ex=[];new=[]
    for i,u in enumerate(L):
        s=u[1:-5] if u.endswith('.html') else None
        if not s or '/' in s: continue
        if s in live: ex.append((i,words(rd(RX+u)))); continue
        t=[x for x in nl.get(norm(s),[]) if x!=s]
        if t: tw.append((i,t[0]))
        else: new.append(i)
    if sys.argv[2]=='tw': print(len(tw),len(ex),len(new)); print(' '.join('%d=%s'%x for x in tw))
    if sys.argv[2]=='ex': print(' '.join('%d:%d'%x for x in ex))
