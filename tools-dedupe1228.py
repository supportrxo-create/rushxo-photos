#!/usr/bin/env python3
"""Differentiate cross-site duplicate station pages per brand. [--apply]"""
import os,re,sys,json,html,glob
APPLY='--apply' in sys.argv; M='<!--brd1228-->'
B=json.load(open('/root/px/branddiff1228.json'))
DUP=json.load(open('/root/px/crossdupes.json'))   # title -> [site codes]
SITES={'HLT':('hlt','/docker/heathrowlicensedtaxis/html'),
 'GAT':('gat','/docker/gatwick-airporttaxis/site'),
 'LTT':('ltt','/docker/lutontaxitransfers/html'),
 'LT247':('lt247','/docker/lutontaxi247/html'),
 'WFC':('wfc','/var/www/woodfordchauffeurcars.co.uk'),
 'GLT':('glt','/docker/getlondontransfer/html'),
 'rushxo':('rushxo','/var/www/rushxo.co.uk')}
TITLE=re.compile(rb'<title>(.*?)</title>',re.S|re.I)
TAGS=re.compile(rb'<[^>]+>'); WS=re.compile(r'\s+')
def esc(t): return html.escape(str(t).strip(),quote=False)
dup_titles={t for t,v in DUP.items() if len(v)>1 and t.lower() not in ('contact us','redirecting…')}
print('duplicate titles to fix:',len(dup_titles))
done=0; per={}
for site,(key,root) in SITES.items():
    prof=B.get(key)
    if not prof: continue
    n=0
    files=[f for f in glob.glob(os.path.join(root,'**','*.html'),recursive=True)
           if '/bak' not in f and '_retired' not in f and '.bak' not in f]
    for f in files:
        try:
            with open(f,'rb') as fh: raw=fh.read()
        except Exception: continue
        m=TITLE.search(raw[:6000])
        if not m: continue
        t=WS.sub(' ',TAGS.sub(b'',m.group(1)).decode('utf-8','replace')).strip()
        if t not in dup_titles: continue
        s=raw.decode('utf-8','replace')
        if M in s: continue
        # 1. make the title distinct
        newt=f"{t} | {prof['title_suffix']}"
        s2=re.sub(r'<title>.*?</title>',lambda _:f'<title>{esc(newt)}</title>',s,count=1,flags=re.S)
        # 2. insert a brand-specific block
        blk=(M+'<section class="brd"><h2>'+esc(prof['h2'])+'</h2><p>'+esc(prof['block'])+'</p>'
             +('<ul>'+''.join(f'<li>{esc(x)}</li>' for x in prof['tips'])+'</ul>' if prof['tips'] else '')
             +'</section>')
        i=s2.find('</main>')
        if i<0: i=s2.find('</body>')
        if i<0: continue
        j=s2.rfind('<section',0,i)
        if j<0: j=i
        s2=s2[:j]+blk+s2[j:]
        if s2!=s:
            n+=1; done+=1
            if APPLY: open(f,'w',encoding='utf-8').write(s2)
    per[site]=n
    print(f'  {site:7} {n:>5} pages differentiated')
print('total',done,'APPLIED' if APPLY else 'DRY')
