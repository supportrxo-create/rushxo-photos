#!/usr/bin/env python3
"""Page-by-page audit of taxionthego.co.uk. Read-only."""
import os,re,glob,collections,json
R='/var/www/taxionthego.co.uk'
DOM='taxionthego.co.uk'
files=[f for f in glob.glob(R+'/**/*.html',recursive=True)
       if '/bak' not in f and '.bak' not in f and '/backups' not in f and '_to_delete' not in f]
def url_of(f):
    r=os.path.relpath(f,R).replace('\\','/')
    return '/' if r=='index.html' else ('/'+r[:-10] if r.endswith('/index.html') else '/'+r)
pages={url_of(f):f for f in files}
alias=set()
for u in pages:
    alias.add(u)
    if u.endswith('/') and u!='/': alias.add(u[:-1]); alias.add(u+'index.html')
    if u.endswith('.html'): alias.add(u[:-5]+'/'); alias.add(u[:-5])

issues=collections.defaultdict(list)
inbound=collections.Counter(); dead=collections.Counter(); deadsrc={}
canon={}; titles=collections.Counter(); titlemap=collections.defaultdict(list)
LINK=re.compile(r'<a\b[^>]*href="([^"#?]*)',re.I)
for f in files:
    s=open(f,encoding='utf-8',errors='replace').read()
    u=url_of(f)
    m=re.search(r'<main[\s\S]*?</main>',s,re.I)
    body=m.group(0) if m else s
    w=len(re.sub(r'<[^>]+>',' ',body).split())
    t=re.search(r'<title>(.*?)</title>',s,re.S)
    tt=re.sub(r'\s+',' ',t.group(1)).strip() if t else None
    d=re.search(r'<meta name="description" content="([^"]*)"',s,re.I)
    h1=re.findall(r'<h1[^>]*>',s,re.I)
    c=re.search(r'<link rel="canonical" href="([^"]*)"',s,re.I)
    if c: canon[u]=re.sub(r'^https?://[^/]+','',c.group(1)) or '/'
    # per-page issues
    if w<300: issues['thin (<300 words)'].append((u,w))
    if not tt: issues['missing <title>'].append((u,0))
    elif len(tt)>70: issues['title over 70 chars'].append((u,len(tt)))
    if not d: issues['missing meta description'].append((u,0))
    elif len(d.group(1))>165: issues['meta description over 165'].append((u,len(d.group(1))))
    if not h1: issues['missing <h1>'].append((u,0))
    elif len(h1)>1: issues['multiple <h1>'].append((u,len(h1)))
    if not c: issues['missing canonical'].append((u,0))
    if re.search(r'<meta name="robots"[^>]*noindex',s,re.I): issues['noindex'].append((u,0))
    if re.search(r'amp;(?:#x27|amp|pound|quot|nbsp)',s): issues['double-encoded entities'].append((u,0))
    if tt: titles[tt]+=1; titlemap[tt].append(u)
    if not re.search(r'<img[^>]*alt=',s,re.I) and re.search(r'<img',s,re.I): issues['images without alt'].append((u,0))
    seen=set()
    for mm in LINK.finditer(s):
        h=mm.group(1).strip()
        if not h or h.startswith(('http','mailto:','tel:','javascript:','//','data:')) or not h.startswith('/'): continue
        if h in seen: continue
        seen.add(h)
        if h in alias:
            k=h if h in pages else next((x for x in (h.rstrip('/')+'/',h.rstrip('/')+'.html',h+'index.html') if x in pages), None)
            if k: inbound[k]+=1
        elif not re.search(r'\.(png|jpe?g|webp|svg|css|js|ico|pdf|xml|txt|gif|woff2?)$',h,re.I):
            dead[h]+=1; deadsrc.setdefault(h,u)
orph=[u for u in pages if u!='/' and inbound[u]==0]
loops=[];chains=[]
for a,b in canon.items():
    bk=b if b in pages else next((x for x in (b.rstrip('/')+'/',b.rstrip('/')+'.html',b+'index.html') if x in pages),None)
    if not bk or bk==a: continue
    cb=canon.get(bk)
    if cb:
        ck=cb if cb in pages else next((x for x in (cb.rstrip('/')+'/',cb.rstrip('/')+'.html',cb+'index.html') if x in pages),None)
        if ck==a: loops.append((a,bk))
        elif ck and ck!=bk: chains.append((a,bk,ck))
print(f'TAXIONTHEGO.CO.UK  |  {len(pages)} pages audited\n'+'='*62)
order=['missing <title>','missing <h1>','multiple <h1>','missing canonical','missing meta description',
       'thin (<300 words)','title over 70 chars','meta description over 165','double-encoded entities',
       'images without alt','noindex']
for k in order:
    v=issues.get(k,[])
    print(f'{k:30} {len(v):>5}')
    for u,n in sorted(v,key=lambda x:x[1])[:4]:
        print(f'      {u[:58]}{"  ("+str(n)+")" if n else ""}')
dupt=[(t,n) for t,n in titles.items() if n>1]
print(f'{"duplicate titles":30} {len(dupt):>5}')
for t,n in sorted(dupt,key=lambda x:-x[1])[:4]: print(f'      {n}x  {t[:52]}')
print('-'*62)
print(f'{"orphan pages":30} {len(orph):>5}')
for u in sorted(orph)[:8]: print('      ',u)
print(f'{"dead internal links":30} {len(dead):>5} distinct ({sum(dead.values())} instances)')
for h,n in dead.most_common(8): print(f'      {n}x {h[:50]}  e.g. {deadsrc[h][:32]}')
print(f'{"canonical loops":30} {len(loops):>5}')
print(f'{"canonical chains":30} {len(chains):>5}')
for a,b,c in chains[:5]: print(f'      {a} -> {b} -> {c}')
d=sorted(inbound.values())
print(f'\ninbound links: min {d[0] if d else 0} median {d[len(d)//2] if d else 0} max {d[-1] if d else 0}')
