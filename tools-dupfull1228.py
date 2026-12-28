#!/usr/bin/env python3
"""Full cross-site duplicate-title scan across every page in the estate."""
import os,re,glob,json
from collections import defaultdict
SITES={'HLT':'/docker/heathrowlicensedtaxis/html','GLT':'/docker/getlondontransfer/html',
 'GAT':'/docker/gatwick-airporttaxis/site','LT247':'/docker/lutontaxi247/html',
 'LTT':'/docker/lutontaxitransfers/html','rushxo':'/var/www/rushxo.co.uk',
 'TOTG':'/var/www/taxionthego.co.uk','WFC':'/var/www/woodfordchauffeurcars.co.uk',
 'Banbury':'/docker/banburytaxis/site'}
TITLE=re.compile(rb'<title>(.*?)</title>',re.S|re.I)
TAGS=re.compile(rb'<[^>]+>')
WS=re.compile(r'\s+')
t2=defaultdict(set); t2f=defaultdict(list); per={}
for name,root in SITES.items():
    files=[f for f in glob.glob(os.path.join(root,'**','*.html'),recursive=True)
           if '/bak' not in f and '_retired' not in f and '.bak' not in f]
    per[name]=len(files); seen=0
    for f in files:
        try:
            with open(f,'rb') as fh: head=fh.read(6000)
        except Exception: continue
        m=TITLE.search(head)
        if not m: continue
        t=WS.sub(' ',TAGS.sub(b'',m.group(1)).decode('utf-8','replace')).strip()
        if not t or t.lower() in ('redirecting…','redirecting...','untitled'): continue
        t2[t].add(name); t2f[t].append((name,os.path.relpath(f,root))); seen+=1
    print(name,len(files),'titles read',seen,flush=True)
cross={t:v for t,v in t2.items() if len(v)>1}
print('\nTOTAL distinct titles',len(t2))
print('CROSS-SITE DUPLICATE TITLES:',len(cross))
pairs=defaultdict(int)
for t,v in cross.items():
    for a in sorted(v):
        for b in sorted(v):
            if a<b: pairs[(a,b)]+=1
print('\nBy site pair:')
for (a,b),c in sorted(pairs.items(),key=lambda x:-x[1]): print(f'  {a:8} x {b:8} {c:>5}')
# what kind of pages are they
kinds=defaultdict(int)
for t in cross:
    low=t.lower()
    if 'station' in low: kinds['station route']+=1
    elif any(k in low for k in ('heathrow','gatwick','stansted','luton','city airport','southend')): kinds['airport route']+=1
    else: kinds['other']+=1
print('\nBy page type:',dict(kinds))
json.dump({t:sorted(v) for t,v in cross.items()},open('/root/px/crossdupes.json','w'))
print('\nSample 15:')
for t in list(cross)[:15]: print('  ','/'.join(sorted(cross[t])),'|',t[:75])
