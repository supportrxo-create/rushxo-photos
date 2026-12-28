#!/usr/bin/env python3
"""Flatten canonical chains A->B->C so A points straight at C. [--apply]"""
import os,re,sys,glob
APPLY='--apply' in sys.argv
ROOT='/docker/getlondontransfer/html'
files=[f for f in glob.glob(ROOT+'/**/*.html',recursive=True)
       if '/bak' not in f and '.bak' not in f and '/backups' not in f]
def url_of(f):
    r=os.path.relpath(f,ROOT).replace('\\','/')
    return '/' if r=='index.html' else ('/'+r[:-10] if r.endswith('/index.html') else '/'+r)
pages={url_of(f):f for f in files}
CANON=re.compile(r'<link rel="canonical" href="([^"]*)"',re.I)
canon={}
for f in files:
    s=open(f,encoding='utf-8',errors='replace').read()
    m=CANON.search(s)
    if m:
        u=re.sub(r'^https?://[^/]+','',m.group(1)) or '/'
        canon[url_of(f)]=u
def resolve(u,depth=0):
    """follow the chain to its end"""
    if depth>6: return u
    nxt=canon.get(u)
    if not nxt or nxt==u: return u
    if nxt not in pages: return u
    if canon.get(nxt)==u: return u          # loop - stop
    return resolve(nxt,depth+1)
fixed=[]
for a,b in list(canon.items()):
    if b==a or b not in pages: continue
    final=resolve(b)
    if final!=b and final in pages:
        f=pages[a]
        s=open(f,encoding='utf-8',errors='replace').read()
        new=f'https://getlondontransfer.co.uk{final}'
        s2=re.sub(r'(<link rel="canonical" href=")[^"]*(")',lambda m:m.group(1)+new+m.group(2),s,count=1)
        if s2!=s:
            if APPLY: open(f,'w',encoding='utf-8').write(s2)
            fixed.append((a,b,final))
print(f'chains flattened: {len(fixed)}','APPLIED' if APPLY else 'DRY')
for a,b,c in fixed: print(f'   {a}\n      was -> {b}\n      now -> {c}')
