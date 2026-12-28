#!/usr/bin/env python3
"""Estate audit: boilerplate ratio, duplicate titles, cannibalisation, doorway risk."""
import os,re,sys,glob,random,hashlib,json
from collections import Counter,defaultdict
SITES={
 'HLT':'/docker/heathrowlicensedtaxis/html','GLT':'/docker/getlondontransfer/html',
 'GAT':'/docker/gatwick-airporttaxis/site','LT247':'/docker/lutontaxi247/html',
 'LTT':'/docker/lutontaxitransfers/html','rushxo':'/var/www/rushxo.co.uk',
 'TOTG':'/var/www/taxionthego.co.uk','WFC':'/var/www/woodfordchauffeurcars.co.uk',
 'Banbury':'/docker/banburytaxis/site'}
TAG=re.compile(r'<(script|style)[^>]*>.*?</\1>',re.S|re.I)
STRIP=re.compile(r'<[^>]+>')
TITLE=re.compile(r'<title>(.*?)</title>',re.S|re.I)
H1=re.compile(r'<h1[^>]*>(.*?)</h1>',re.S|re.I)
WS=re.compile(r'\s+')
random.seed(7)
def text(p):
    try: s=open(p,encoding='utf-8',errors='replace').read()
    except Exception: return None,None,None
    t=TITLE.search(s); h=H1.search(s)
    body=WS.sub(' ',STRIP.sub(' ',TAG.sub(' ',s))).strip()
    return (WS.sub(' ',STRIP.sub('',t.group(1))).strip() if t else ''), \
           (WS.sub(' ',STRIP.sub('',h.group(1))).strip() if h else ''), body
rows=[];alltitles=defaultdict(list)
for name,root in SITES.items():
    files=glob.glob(os.path.join(root,'**','*.html'),recursive=True)
    files=[f for f in files if '/bak' not in f and '_retired' not in f and '.bak' not in f]
    if not files: continue
    samp=random.sample(files,min(400,len(files)))
    sents=Counter(); docs=[]
    titles=Counter(); h1s=Counter(); thin=0
    for f in samp:
        t,h,b=text(f)
        if b is None: continue
        if t: titles[t]+=1; alltitles[t].append(name)
        if h: h1s[h]+=1
        words=b.split()
        if len(words)<220: thin+=1
        ss=[x.strip() for x in re.split(r'(?<=[.!?])\s+',b) if len(x.split())>6]
        docs.append(ss)
        for x in set(ss): sents[x]+=1
    n=len(docs) or 1
    # a sentence on >60% of sampled pages is boilerplate
    boiler={s for s,c in sents.items() if c> n*0.6}
    ratios=[]
    for ss in docs:
        if not ss: continue
        bw=sum(len(s.split()) for s in ss if s in boiler)
        tw=sum(len(s.split()) for s in ss) or 1
        ratios.append(bw/tw)
    avg=sum(ratios)/len(ratios) if ratios else 0
    duptitle=sum(c-1 for c in titles.values() if c>1)
    duph1=sum(c-1 for c in h1s.values() if c>1)
    rows.append((name,len(files),round(avg*100),round(thin*100/n),
                 round(duptitle*100/n),round(duph1*100/n)))
print(f"{'SITE':9}{'PAGES':>8}{'BOILER%':>9}{'THIN%':>7}{'DUPTITLE%':>11}{'DUPH1%':>8}")
for r in sorted(rows,key=lambda x:-x[2]):
    print(f"{r[0]:9}{r[1]:>8}{r[2]:>9}{r[3]:>7}{r[4]:>11}{r[5]:>8}")
print("\nCROSS-SITE DUPLICATE TITLES (same title on 2+ different domains) - cannibalisation:")
x=[(t,sorted(set(v))) for t,v in alltitles.items() if len(set(v))>1]
print(' count:',len(x))
for t,v in x[:12]: print('  ','/'.join(v),'|',t[:80])
