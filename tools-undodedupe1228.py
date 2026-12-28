#!/usr/bin/env python3
"""Reverse the brd1228 brand differentiation. [--apply]"""
import os,re,sys,glob,json
APPLY='--apply' in sys.argv; M='<!--brd1228-->'
B=json.load(open('/root/px/branddiff1228.json'))
ROOTS={'hlt':'/docker/heathrowlicensedtaxis/html','gat':'/docker/gatwick-airporttaxis/site',
 'ltt':'/docker/lutontaxitransfers/html','lt247':'/docker/lutontaxi247/html',
 'wfc':'/var/www/woodfordchauffeurcars.co.uk','glt':'/docker/getlondontransfer/html',
 'rushxo':'/var/www/rushxo.co.uk'}
SEC=re.compile(re.escape(M)+r'<section class="brd">.*?</section>',re.S)
n=0
for key,root in ROOTS.items():
    suf=B.get(key,{}).get('title_suffix')
    if not suf: continue
    files=[f for f in glob.glob(os.path.join(root,'**','*.html'),recursive=True)
           if '/bak' not in f and '.bak' not in f]
    c=0
    for f in files:
        try: s=open(f,encoding='utf-8',errors='replace').read()
        except Exception: continue
        if M not in s: continue
        s2=SEC.sub('',s,count=1)
        s2=re.sub(r'(<title>.*?)\s*\|\s*'+re.escape(suf)+r'(</title>)',
                  lambda m:m.group(1)+m.group(2),s2,count=1,flags=re.S)
        if s2!=s:
            c+=1
            if APPLY: open(f,'w',encoding='utf-8').write(s2)
    print(f'  {key:7} {c:>5}'); n+=c
print('reversible pages',n,'APPLIED' if APPLY else 'DRY')
