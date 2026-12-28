#!/usr/bin/env python3
"""Add Southend to the GLT sitewide airport nav. It is the only London airport
hub missing from the template (192 inbound links vs ~17,900 for the others).
Reversible. [--apply] [--undo]"""
import os,re,sys,glob
APPLY='--apply' in sys.argv; UNDO='--undo' in sys.argv
R='/docker/getlondontransfer/html'
ANCHOR='<li><a href="/london-city-airport-transfers.html">London City Airport Transfers</a></li>'
NEW='<li><a href="/southend-airport-transfers.html">Southend Airport Transfers</a></li>'

hub=os.path.join(R,'southend-airport-transfers.html')
if not UNDO:
    s=open(hub,encoding='utf-8',errors='replace').read()
    m=re.search(r'<main[\s\S]*?</main>',s,re.I)
    body=m.group(0) if m else s
    t=re.search(r'<title>(.*?)</title>',s,re.S)
    print('SOUTHEND HUB CHECK')
    print('   title :',re.sub(r'\s+',' ',t.group(1))[:78] if t else 'NONE')
    print('   words :',len(re.sub(r'<[^>]+>',' ',body).split()))
    print('   canon :','yes' if re.search(r'<link rel="canonical"',s) else 'NO')
    print('   noindex:','YES - do not link' if re.search(r'<meta name="robots"[^>]*noindex',s,re.I) else 'no')
    print()

files=[f for f in glob.glob(R+'/**/*.html',recursive=True)
       if '/bak' not in f and '.bak' not in f and '/backups' not in f]
n=0; already=0; noanchor=0
for f in files:
    s=open(f,encoding='utf-8',errors='replace').read()
    if UNDO:
        if NEW not in s: continue
        s=s.replace(NEW,'')
        if APPLY: open(f,'w',encoding='utf-8').write(s)
        n+=1; continue
    if NEW in s: already+=1; continue
    if ANCHOR not in s: noanchor+=1; continue
    s=s.replace(ANCHOR,ANCHOR+NEW,1)
    if APPLY: open(f,'w',encoding='utf-8').write(s)
    n+=1
if UNDO: print('reverted on',n,'pages','APPLIED' if APPLY else 'DRY')
else: print(f'pages to add Southend nav link: {n} | already had it: {already} | nav anchor absent: {noanchor}','APPLIED' if APPLY else 'DRY')
