#!/usr/bin/env python3
"""Link the orphaned venue/airport pages from their proven sibling.
/closest-airport-to-o2-arena.html ranks 7.01 and earns clicks; its siblings
have zero inbound links. Reversible. [--apply] [--undo]"""
import os,re,sys,glob
APPLY='--apply' in sys.argv; UNDO='--undo' in sys.argv
R='/docker/getlondontransfer/html'
MARK='<!--orphanfix1228-->'
# orphan -> human label (verified to exist on disk)
ORPHANS=[
 ('/closest-airport-to-wembley-stadium.html','Closest airport to Wembley Stadium'),
 ('/nearest-airport-to-alexandra-palace.html','Nearest airport to Alexandra Palace'),
 ('/nearest-airport-to-emirates-stadium.html','Nearest airport to the Emirates Stadium'),
 ('/nearest-airport-to-stamford-bridge.html','Nearest airport to Stamford Bridge'),
 ('/heathrow-to-reading-transfer.html','Heathrow to Reading transfer'),
 ('/heathrow-to-southampton-cruise-taxi.html','Heathrow to Southampton cruise terminal'),
]
# pages in the same family that DO get traffic - link from these
HOSTS=['/closest-airport-to-o2-arena.html','/nearest-airport-to-tower-bridge.html',
       '/cities/ovo-arena-wembley/index.html']
ORPHANS=[(u,l) for u,l in ORPHANS if os.path.exists(os.path.join(R,u.lstrip('/')))]
CSS=("<style>.ofx{margin:1.4rem 0;padding:.9rem 1.1rem;background:#f4f7fa;border-left:4px solid #10395c;border-radius:6px}"
     ".ofx strong{display:block;color:#10395c;margin-bottom:.5rem}"
     ".ofx ul{margin:.3rem 0 0;padding-left:1.1rem}.ofx li{margin:.25rem 0}</style>")
def block(skip):
    items=[(u,l) for u,l in ORPHANS if u!=skip]
    return (MARK+CSS+'<aside class="ofx"><strong>Other venues and routes</strong><ul>'
            +''.join(f'<li><a href="{u}">{l}</a></li>' for u,l in items)+'</ul></aside>')
n=0
for h in HOSTS:
    f=os.path.join(R,h.lstrip('/'))
    if not os.path.exists(f): print('  host missing:',h); continue
    s=open(f,encoding='utf-8',errors='replace').read()
    if UNDO:
        if MARK not in s: continue
        s=re.sub(MARK+r'<style>[\s\S]*?</aside>','',s)
        if APPLY: open(f,'w',encoding='utf-8').write(s)
        n+=1; continue
    if MARK in s: print('  already linked:',h); continue
    m=re.search(r'</main>',s,re.I) or re.search(r'</body>',s,re.I)
    if not m: print('  no anchor:',h); continue
    s=s[:m.start()]+block(h)+s[m.start():]
    if APPLY: open(f,'w',encoding='utf-8').write(s)
    n+=1; print(f'  linked from {h} ({len(ORPHANS)-1} orphans)')
print(('reverted on ' if UNDO else 'host pages updated: ')+str(n),'APPLIED' if APPLY else 'DRY')
print('orphans that will now have inbound links:',len(ORPHANS))
