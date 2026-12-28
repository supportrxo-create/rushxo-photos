#!/usr/bin/env python3
"""Link health audit: orphans, dead internal links, canonical loops and chains.
Read-only. Usage: linkaudit1228.py <site-root> [--site DOMAIN]"""
import os,re,sys,glob,collections,json
ROOT=sys.argv[1] if len(sys.argv)>1 else '/docker/getlondontransfer/html'
DOM=None
for i,a in enumerate(sys.argv):
    if a=='--site' and i+1<len(sys.argv): DOM=sys.argv[i+1]

files=[f for f in glob.glob(ROOT+'/**/*.html',recursive=True)
       if '/bak' not in f and '.bak' not in f and '/backups' not in f and '_to_delete' not in f]
def url_of(f):
    r=os.path.relpath(f,ROOT).replace('\\','/')
    if r=='index.html': return '/'
    if r.endswith('/index.html'): return '/'+r[:-10]
    return '/'+r
pages={url_of(f):f for f in files}
# alternate spellings that resolve to the same page
alias=set()
for u in pages:
    alias.add(u)
    if u.endswith('/') and u!='/': alias.add(u[:-1]); alias.add(u+'index.html')
    if u.endswith('.html'): alias.add(u[:-5]+'/'); alias.add(u[:-5])
print(f'pages: {len(pages)}')

LINK=re.compile(r'<a\b[^>]*href="([^"#?]*)',re.I)
CANON=re.compile(r'<link rel="canonical" href="([^"]*)"',re.I)
inbound=collections.Counter(); dead=collections.Counter(); deadex={}
canon={}
for f in files:
    s=open(f,encoding='utf-8',errors='replace').read()
    src=url_of(f)
    c=CANON.search(s)
    if c:
        cu=c.group(1)
        if DOM: cu=cu.split(DOM,1)[-1] if DOM in cu else cu
        cu=re.sub(r'^https?://[^/]+','',cu)
        canon[src]=cu or '/'
    seen=set()
    for m in LINK.finditer(s):
        h=m.group(1).strip()
        if not h or h.startswith(('http','mailto:','tel:','javascript:','//','data:')): continue
        if not h.startswith('/'): continue
        if h in seen: continue
        seen.add(h)
        if h in alias:
            tgt=h
            if tgt not in pages:
                for cand in (h.rstrip('/')+'/', h.rstrip('/')+'.html', h+'index.html', h.rstrip('/')):
                    if cand in pages: tgt=cand; break
            inbound[tgt]+=1
        else:
            if re.search(r'\.(png|jpe?g|webp|svg|css|js|ico|pdf|xml|txt|gif|woff2?)$',h,re.I): continue
            dead[h]+=1
            deadex.setdefault(h,src)

# normalise inbound onto canonical page keys
inb=collections.Counter()
for k,v in inbound.items():
    key=k if k in pages else None
    if key is None:
        for cand in (k.rstrip('/')+'/', k.rstrip('/')+'.html', k+'index.html'):
            if cand in pages: key=cand; break
    if key: inb[key]+=v

orphans=[u for u in pages if u!='/' and inb[u]==0]
print(f'\nORPHANS (no internal link anywhere): {len(orphans)}')
for u in sorted(orphans)[:15]: print('   ',u)

print(f'\nDEAD INTERNAL LINK TARGETS: {len(dead)} distinct  ({sum(dead.values())} link instances)')
for h,n in dead.most_common(15): print(f'   {n:>6}x  {h[:66]}   e.g. on {deadex[h][:40]}')

loops=[]; chains=[]
for a,b in canon.items():
    bk=b if b in pages else None
    if bk is None:
        for cand in (b.rstrip('/')+'/', b.rstrip('/')+'.html', b+'index.html'):
            if cand in pages: bk=cand; break
    if not bk or bk==a: continue
    cb=canon.get(bk)
    if cb:
        cbk=cb if cb in pages else None
        if cbk is None:
            for cand in (cb.rstrip('/')+'/', cb.rstrip('/')+'.html', cb+'index.html'):
                if cand in pages: cbk=cand; break
        if cbk==a: loops.append((a,bk))
        elif cbk and cbk!=bk: chains.append((a,bk,cbk))
print(f'\nCANONICAL LOOPS (A->B and B->A): {len(loops)}')
for a,b in loops[:10]: print(f'   {a}  <->  {b}')
print(f'CANONICAL CHAINS (A->B->C): {len(chains)}')
for a,b,c in chains[:10]: print(f'   {a} -> {b} -> {c}')

cross=[(a,b) for a,b in canon.items() if b not in (a,'/') and (b in pages or b.rstrip("/")+".html" in pages)]
print(f'\npages canonicalising to a DIFFERENT page: {len(cross)}')
d=sorted(inb.values())
print(f'\ninbound link distribution: min {d[0] if d else 0} | median {d[len(d)//2] if d else 0} | max {d[-1] if d else 0}')
