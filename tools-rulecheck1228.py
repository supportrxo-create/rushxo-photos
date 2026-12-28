#!/usr/bin/env python3
"""Run every rule found elsewhere today against a site. Read-only."""
import os,re,sys,glob,collections,json
SITES={'rushxo':'/var/www/rushxo.co.uk','totg':'/var/www/taxionthego.co.uk'}
def slug_of(f,root):
    r=os.path.relpath(f,root)
    return r[:-11] if r.endswith('/index.html') else (r[:-5] if r.endswith('.html') else r)
for key,R in SITES.items():
    files=[f for f in glob.glob(R+'/**/*.html',recursive=True)
           if '/bak' not in f and '.bak' not in f and '/backups' not in f and '_to_delete' not in f]
    print('='*72); print(key.upper(),R,'|',len(files),'pages')
    slugs={}; thin=[]; noncanon=0; selfcanon=0; enc=0; lowprice=collections.Counter()
    titles=collections.Counter(); dupsame=0; h1miss=0; noindex=0
    RX_LOW=re.compile(r'(?:from|start(?:s|ing)? from|fares? from)\s*(?:&pound;|\u00a3)\s*(\d{1,4})',re.I)
    canon_map={}
    for f in files:
        s=open(f,encoding='utf-8',errors='replace').read()
        sl=slug_of(f,R); slugs[sl]=f
        m=re.search(r'<main[\s\S]*?</main>',s,re.I)
        w=len(re.sub(r'<[^>]+>',' ',m.group(0) if m else s).split())
        if w<300: thin.append((sl,w))
        c=re.search(r'<link rel="canonical" href="([^"]*)"',s)
        if not c: noncanon+=1
        else:
            canon_map[sl]=c.group(1).rstrip('/').split('/')[-1]
        if re.search(r'amp;(?:#x27|amp|pound|quot|nbsp);?',s): enc+=1
        if not re.search(r'<h1',s,re.I): h1miss+=1
        if re.search(r'<meta name="robots"[^>]*noindex',s,re.I): noindex+=1
        t=re.search(r'<title>(.*?)</title>',s,re.S)
        if t: titles[re.sub(r'\s+',' ',t.group(1)).strip()]+=1
        for mm in RX_LOW.finditer(s):
            v=int(mm.group(1))
            if v<65: lowprice[v]+=1
    # duplicate URL pairs
    pairs=[s for s in slugs if s+'-taxi' in slugs]
    # reverse-route gaps
    RT=re.compile(r'^(.+?)-to-(.+?)(?:-taxi)?$')
    rev_missing=0
    for s in slugs:
        m=RT.match(s)
        if not m: continue
        a,b=m.group(1),m.group(2)
        if f'{b}-to-{a}' not in slugs and f'{b}-to-{a}-taxi' not in slugs: rev_missing+=1
    dup_titles=[(t,n) for t,n in titles.items() if n>1]
    print(f'  thin pages (<300 words)      : {len(thin)}')
    print(f'  missing canonical            : {noncanon}')
    print(f'  double-encoded entities      : {enc}')
    print(f'  missing <h1>                 : {h1miss}')
    print(f'  noindex pages                : {noindex}')
    print(f'  duplicate URL pairs (bare/-taxi): {len(pairs)}')
    print(f'  routes with no reverse page  : {rev_missing}')
    print(f'  duplicate titles within site : {len(dup_titles)} (worst: {sorted(dup_titles,key=lambda x:-x[1])[:2]})')
    print(f'  sub-GBP65 "from" claims      : {sum(lowprice.values())} occurrences {dict(lowprice.most_common(5))}')
    if thin: print(f'  thinnest: {sorted(thin,key=lambda x:x[1])[:5]}')
