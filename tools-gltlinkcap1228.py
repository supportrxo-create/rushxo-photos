#!/usr/bin/env python3
"""Cap runaway in-main route-link dumps on GLT hub pages.

Keeps the first KEEP links of each oversized list visible; moves the remainder
into a <details> block so they stay crawlable and reachable but stop dominating
the page. No URL is removed.  [--apply]
"""
import re,sys,os,glob
APPLY='--apply' in sys.argv
ROOT='/docker/getlondontransfer/html'
KEEP=60          # visible links per oversized list
TRIGGER=120      # only touch lists bigger than this
MARK='<!--linkcap1228-->'
targets=sys.argv[1:]
targets=[t for t in targets if not t.startswith('--')]
if not targets:
    targets=[os.path.basename(f) for f in glob.glob(os.path.join(ROOT,'*-airport-transfers.html'))]
LI=re.compile(r'<li\b[^>]*>[\s\S]*?</li>',re.I)
tot=0
for name in targets:
    f=os.path.join(ROOT,name)
    if not os.path.exists(f): print('MISSING',name); continue
    s=open(f,encoding='utf-8',errors='replace').read()
    if MARK in s: print('already capped',name); continue
    before=len(re.findall(r'<a [^>]*href="/',s))
    out=[];pos=0;changed=0
    for m in re.finditer(r'<ul\b[^>]*>[\s\S]*?</ul>',s,re.I):
        block=m.group(0)
        items=LI.findall(block)
        nlinks=len(re.findall(r'<a [^>]*href="/',block))
        if len(items)<=TRIGGER or nlinks<=TRIGGER: continue
        head=items[:KEEP]; tail=items[KEEP:]
        open_tag=re.match(r'<ul\b[^>]*>',block,re.I).group(0)
        new=(MARK+open_tag+''.join(head)+'</ul>'
             +'<details class="morelinks"><summary>Show all '+str(len(items))
             +' routes</summary>'+open_tag+''.join(tail)+'</ul></details>')
        out.append((m.start(),m.end(),new)); changed+=1
    if not out: print(f'{name}: no oversized list (links={before})'); continue
    for st,en,new in reversed(out): s=s[:st]+new+s[en:]
    after=len(re.findall(r'<a [^>]*href="/',s))
    visible=after-sum(len(re.findall(r'<a [^>]*href="/',n)) for _,_,n in out if False)
    vis=len(re.findall(r'<a [^>]*href="/',re.sub(r'<details class="morelinks">[\s\S]*?</details>','',s)))
    print(f'{name}: lists capped {changed}  links total {before} -> {after} (visible above fold-list: {vis})')
    tot+=1
    if APPLY: open(f,'w',encoding='utf-8').write(s)
print('pages changed',tot,'APPLIED' if APPLY else 'DRY')
