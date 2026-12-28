#!/usr/bin/env python3
"""(a) add a self-canonical to TOTG pages that have none
   (b) noindex the 60 thin translated rushxo pages until they're enriched
Both reversible: --undo removes only what this script added. [--apply] [--undo]"""
import os,re,sys,glob
APPLY='--apply' in sys.argv; UNDO='--undo' in sys.argv
TOTG='/var/www/taxionthego.co.uk'; RXO='/var/www/rushxo.co.uk'
MC='<!--selfcanon1228-->'; MN='<!--thinnoindex1228-->'

def totg_url(f):
    r=os.path.relpath(f,TOTG).replace('\\','/')
    if r=='index.html': return 'https://taxionthego.co.uk/'
    if r.endswith('/index.html'): return 'https://taxionthego.co.uk/'+r[:-10]
    return 'https://taxionthego.co.uk/'+r

def files(root):
    return [f for f in glob.glob(root+'/**/*.html',recursive=True)
            if '/bak' not in f and '.bak' not in f and '/backups' not in f and '_to_delete' not in f]

if UNDO:
    n=m=0
    for f in files(TOTG):
        s=open(f,encoding='utf-8',errors='replace').read()
        if MC in s:
            s=re.sub(MC+r'<link rel="canonical" href="[^"]*">','',s)
            if APPLY: open(f,'w',encoding='utf-8').write(s)
            n+=1
    for f in glob.glob(RXO+'/[aezf][rsnh]/*/index.html'):
        s=open(f,encoding='utf-8',errors='replace').read()
        if MN in s:
            s=re.sub(MN+r'<meta name="robots" content="noindex,follow">','',s)
            if APPLY: open(f,'w',encoding='utf-8').write(s)
            m+=1
    print('canonicals removed',n,'| noindex removed',m, 'APPLIED' if APPLY else 'DRY'); raise SystemExit

# (a) TOTG self-canonicals
added=0; skipped=0
for f in files(TOTG):
    s=open(f,encoding='utf-8',errors='replace').read()
    if re.search(r'<link rel="canonical"',s,re.I): skipped+=1; continue
    h=re.search(r'</head>',s,re.I)
    if not h: continue
    tag=f'{MC}<link rel="canonical" href="{totg_url(f)}">'
    if APPLY: open(f,'w',encoding='utf-8').write(s[:h.start()]+tag+s[h.start():])
    added+=1
print(f'TOTG: self-canonical added {added} | already had one {skipped}')

# (b) noindex thin translated rushxo pages
lang=sorted(glob.glob(RXO+'/[aezf][rsnh]/*/index.html'))
nx=0; already=0
for f in lang:
    s=open(f,encoding='utf-8',errors='replace').read()
    if re.search(r'<meta name="robots"[^>]*noindex',s,re.I): already+=1; continue
    h=re.search(r'</head>',s,re.I)
    if not h: continue
    tag=f'{MN}<meta name="robots" content="noindex,follow">'
    if APPLY: open(f,'w',encoding='utf-8').write(s[:h.start()]+tag+s[h.start():])
    nx+=1
print(f'rushxo translated pages: noindex added {nx} | already noindex {already} | total found {len(lang)}')
print('APPLIED' if APPLY else 'DRY RUN')
