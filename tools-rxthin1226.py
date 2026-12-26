#!/usr/bin/env python3
# Append DeepSeek sections (data-thinfix1226.json) to thin rushxo.co.uk pages.
# Inserts before the last CTA/dark section inside <main> if found, else before </main>,
# else before <footer. Idempotent via <!--thin1226-->. Dry run default; --apply writes.
import json, os, re, sys, shutil, hashlib, html
RX='/var/www/rushxo.co.uk'; APPLY='--apply' in sys.argv
BK='/root/px/rxthin1226'; os.makedirs(BK, exist_ok=True)
D=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'thinfix.json')))
n=skip=miss=0
for slug,secs in sorted(D.items()):
    f=os.path.join(RX,slug+'.html')
    if not os.path.isfile(f): miss+=1; print('MISSING',slug); continue
    s=open(f,encoding='utf-8',errors='replace').read()
    if '<!--thin1226-->' in s: skip+=1; continue
    alt = 'section class="s' in s
    blk='<!--thin1226-->'+''.join(
        ('<section class="s%s"><div class="wrap"><h2>%s</h2>%s</div></section>' % (' alt' if i%2==0 else '', html.escape(x['h2']), x['html'])) if alt else
        ('<section style="max-width:1080px;margin:2rem auto;padding:0 1rem"><h2>%s</h2>%s</section>' % (html.escape(x['h2']), x['html']))
        for i,x in enumerate(secs))
    m=None
    mm=re.search(r'(?is)<main\b.*?</main>',s)
    if mm:
        d=[x for x in re.finditer(r'<section class="s dark"',mm[0])]
        pos = mm.start()+d[-1].start() if d else mm.end()-len('</main>')
    else:
        ft=s.find('<footer'); pos = ft if ft>0 else s.rfind('</body>')
    s2=s[:pos]+blk+s[pos:]
    n+=1
    if APPLY:
        shutil.copy2(f,os.path.join(BK,slug.replace('/','__')+'.html')); open(f,'w',encoding='utf-8').write(s2); shutil.chown(f,'www-data','www-data')
    elif n<=3: print('DRY',slug,'insert at',pos,'of',len(s))
print(('APPLY' if APPLY else 'DRY'),'pages',n,'skipped',skip,'missing',miss)
