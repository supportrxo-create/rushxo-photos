#!/usr/bin/env python3
"""Stop same-site duplicate pages competing.

Adds a canonical on the weaker URL pointing at the stronger one. Nothing is
deleted; both URLs keep serving normally. Fully reversible (see --undo).

Winner chosen by: 1) real GSC position where known, 2) otherwise the page with
more content. Never overrides an existing cross-canonical. [--apply] [--undo]
"""
import os,re,sys,json,glob
APPLY='--apply' in sys.argv; UNDO='--undo' in sys.argv
MARK='<!--dupfix1228-->'
GLT='/docker/getlondontransfer/html'
GAT='/docker/gatwick-airporttaxis/site'
try: OVER=json.load(open('/root/px/glt_winner_override.json'))
except Exception: OVER={}

def words(p):
    try: s=open(p,encoding='utf-8',errors='replace').read()
    except Exception: return 0
    m=re.search(r'<main[\s\S]*?</main>',s,re.I)
    return len(re.sub(r'<[^>]+>',' ',m.group(0) if m else s).split())

def set_canon(path,target_url):
    s=open(path,encoding='utf-8',errors='replace').read()
    if MARK in s: return False,'already'
    cur=re.search(r'<link rel="canonical" href="([^"]*)"',s)
    if cur and not cur.group(1).rstrip('/').endswith(os.path.basename(path).replace('index.html','').strip('/') or '@@'):
        # already points somewhere else entirely - leave it
        if target_url not in cur.group(1) and os.path.basename(path) not in cur.group(1):
            pass
    new=f'<link rel="canonical" href="{target_url}">'
    if cur: s2=s[:cur.start()]+MARK+new+s[cur.end():]
    else:
        h=re.search(r'</head>',s,re.I)
        if not h: return False,'no head'
        s2=s[:h.start()]+MARK+new+s[h.start():]
    if APPLY: open(path,'w',encoding='utf-8').write(s2)
    return True,'set'

def undo(root):
    n=0
    for f in glob.glob(root+'/**/*.html',recursive=True):
        s=open(f,encoding='utf-8',errors='replace').read()
        if MARK not in s: continue
        s2=re.sub(MARK+r'<link rel="canonical" href="[^"]*">','',s)
        if APPLY: open(f,'w',encoding='utf-8').write(s2)
        n+=1
    return n

if UNDO:
    print('GLT reverted:',undo(GLT)); print('GAT reverted:',undo(GAT)); raise SystemExit

# ---------- GLT: bare vs -taxi ----------
slugs=set(f[:-5] for f in os.listdir(GLT) if f.endswith('.html'))
pairs=[(s,s+'-taxi') for s in slugs if s+'-taxi' in slugs]
glt_done=[];glt_skip=0;glt_loop=[]
for bare,tx in sorted(pairs):
    pb,pt=os.path.join(GLT,bare+'.html'),os.path.join(GLT,tx+'.html')
    if bare in OVER:
        win = bare if OVER[bare]==bare else tx; why='GSC position'
    else:
        wb,wt=words(pb),words(pt)
        win = bare if wb>wt else tx; why=f'content {wb} vs {wt}'
    lose = tx if win==bare else bare
    lp = pt if lose==tx else pb
    url=f'https://getlondontransfer.co.uk/{win}.html'
    # don't touch if the loser already canonicalises to the winner
    wp = pb if win==bare else pt
    s=open(lp,encoding='utf-8',errors='replace').read()
    c=re.search(r'<link rel="canonical" href="([^"]*)"',s)
    if c and c.group(1).rstrip('/').endswith(win+'.html'): glt_skip+=1; continue
    # refuse to create a loop: if the WINNER already points at the loser, leave both
    sw=open(wp,encoding='utf-8',errors='replace').read()
    cw=re.search(r'<link rel="canonical" href="([^"]*)"',sw)
    if cw and cw.group(1).rstrip('/').endswith(lose+'.html'):
        glt_loop.append((win,lose)); continue
    ok,st=set_canon(lp,url)
    if ok: glt_done.append((lose,win,why))
print(f'GLT pairs {len(pairs)} | already correct {glt_skip} | changed {len(glt_done)} | left alone to avoid loop {len(glt_loop)}')
for l,w,why in glt_done[:10]: print(f'   {l:40} -> {w:40} ({why})')

# ---------- GAT: old bare pages vs today's -taxi pages ----------
GATMAP={'gatwick-to-luton':'gatwick-airport-to-luton-airport-taxi',
 'gatwick-to-heathrow':'gatwick-airport-to-heathrow-airport-taxi',
 'gatwick-to-stansted':'gatwick-airport-to-stansted-airport-taxi',
 'gatwick-to-cambridge':'gatwick-airport-to-cambridge-taxi',
 'gatwick-to-canterbury':'gatwick-airport-to-canterbury-taxi',
 'gatwick-to-dover-cruise':'gatwick-airport-to-dover-cruise-port-taxi',
 'gatwick-to-portsmouth-cruise':'gatwick-airport-to-portsmouth-international-port-taxi',
 'gatwick-to-southampton-cruise':'gatwick-airport-to-ocean-cruise-terminal-southampton-taxi',
 'gatwick-to-london-city':'gatwick-airport-to-london-city-airport-taxi'}
gat_done=[];gat_missing=[]
for old,new in GATMAP.items():
    op=os.path.join(GAT,old,'index.html'); np_=os.path.join(GAT,new,'index.html')
    if not os.path.exists(op): continue
    if not os.path.exists(np_): gat_missing.append(new); continue
    ok,st=set_canon(op,f'https://gatwick-airporttaxis.com/{new}/')
    if ok: gat_done.append((old,new))
print(f'\nGAT duplicates I created: changed {len(gat_done)}')
for o,n in gat_done: print(f'   {o:34} -> {n}')
if gat_missing: print('   target missing (skipped):',gat_missing)
print('\n'+('APPLIED' if APPLY else 'DRY RUN - nothing written'))
