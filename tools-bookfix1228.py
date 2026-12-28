#!/usr/bin/env python3
"""Repoint broken 'Book' CTAs from /getlondontransfer-booking/ (403) to
/booking.html (200). Only the bare directory link is changed - real PHP
endpoints under that path are left untouched. [--apply] [--undo]"""
import os,re,sys,glob
APPLY='--apply' in sys.argv; UNDO='--undo' in sys.argv
R='/docker/getlondontransfer/html'
BAD=re.compile(r'href="(?:https?://[^"]*?)?/getlondontransfer-booking/"')
GOOD='href="/booking.html"'
# a link to a real endpoint always has a filename after the slash - those never match above
files=[f for f in glob.glob(R+'/**/*.html',recursive=True)
       if '/bak' not in f and '.bak' not in f and '/backups' not in f and '_backup_promo' not in f]
n=0; inst=0; touched=[]
for f in files:
    s=open(f,encoding='utf-8',errors='replace').read()
    if UNDO:
        if '<!--bookfix1228-->' not in s: continue
        s=s.replace('<!--bookfix1228-->','').replace(GOOD,'href="/getlondontransfer-booking/"')
        if APPLY: open(f,'w',encoding='utf-8').write(s)
        n+=1; continue
    c=len(BAD.findall(s))
    if not c: continue
    s2=BAD.sub(GOOD,s)
    if '<!--bookfix1228-->' not in s2:
        s2=s2.replace('</body>','<!--bookfix1228--></body>',1) if '</body>' in s2 else s2+'<!--bookfix1228-->'
    if APPLY: open(f,'w',encoding='utf-8').write(s2)
    n+=1; inst+=c; touched.append((os.path.relpath(f,R),c))
if UNDO: print('reverted on',n,'pages','APPLIED' if APPLY else 'DRY'); raise SystemExit
print(f'pages with broken booking CTA: {n} | link instances fixed: {inst}','APPLIED' if APPLY else 'DRY')
for p,c in touched[:12]: print(f'   {c}x  {p}')
# safety: confirm deep endpoint links were not touched
deep=0
for f in files:
    deep+=len(re.findall(r'/getlondontransfer-booking/[A-Za-z0-9_\-]+\.(?:php|js|css)',open(f,encoding='utf-8',errors='replace').read()))
print('deep endpoint links left intact:',deep)
