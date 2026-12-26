#!/usr/bin/env python3
# Rewrite thin titles/descriptions on airporttaxihire.com route pages.
# Title: "X to Y Taxi | Fixed Price from £N | 24/7 Door-to-Door" (<=65 chars trimmed)
# Desc: benefit-rich ~150 chars. Only touches pages whose current desc < 110 chars or title < 50.
import re, os, glob, shutil, sys
S='/docker/airporttaxihire/site'; APPLY='--apply' in sys.argv
BK='/root/px/athmeta1226'; os.makedirs(BK,exist_ok=True)
n=0
for p in glob.glob(S+'/*/index.html'):
    slug=os.path.basename(os.path.dirname(p))
    if '-to-' not in slug: continue
    h=open(p,encoding='utf-8',errors='replace').read()
    t=re.search(r'<title>(.*?)</title>',h,re.S); d=re.search(r'<meta name="description" content="([^"]*)"',h)
    if not t or not d: continue
    if len(t[1])>=50 and len(d[1])>=110: continue
    base=re.sub(r'-(taxi|transfer)$','',slug)
    parts=base.split('-to-'); o=parts[0].replace('-',' ').title(); dst=parts[-1].replace('-',' ').title().replace('Cruise Port','Cruise Port').replace('Studio Tour','Studio Tour')
    pm=re.search(r'<td>Saloon</td><td>[^<]*</td><td>&pound;(\d+)',h) or re.search(r'<title>[^<]*From &pound;(\d+)',h)
    price=pm[1] if pm else None
    nt='%s to %s Taxi | Fixed Price%s | 24/7 Pre-Book'%(o,dst,(' from \u00a3'+price) if price else '')
    if len(nt)>65: nt='%s to %s Taxi | Fixed Price%s'%(o,dst,(' from \u00a3'+price) if price else '')
    nd='Pre-book a fixed-price %s to %s taxi%s. Door-to-door private hire, flight & traffic tracked, free child seats, 24/7 pickups. Price locked when you book.'%(o,dst,(' from \u00a3%s'%price) if price else '')
    h2=re.sub(r'<title>.*?</title>','<title>%s</title>'%nt,h,flags=re.S)
    h2=re.sub(r'(<meta name="description" content=")[^"]*',lambda m:m[1]+nd,h2)
    n+=1
    print(('APPLY ' if APPLY else 'DRY ')+slug,'|',nt,'| D%d'%len(nd))
    if APPLY:
        shutil.copy2(p,BK+'/'+slug+'.html'); open(p,'w',encoding='utf-8').write(h2)
print('DONE',n)
