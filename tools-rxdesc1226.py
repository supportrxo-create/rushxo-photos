#!/usr/bin/env python3
# Rebuild short (<90) / missing meta descriptions on rushxo.co.uk.
# Source text: the pre-fix original description (backup in /root/px/rxseofix1226) or the
# page's own intro paragraphs. Packs whole sentences up to 155 chars; if the first sentence
# alone is >155, cuts at a word boundary with an ellipsis. Updates og:description too.
# Dry run default; --apply writes.
import json, os, re, sys, html, hashlib, glob
RX='/var/www/rushxo.co.uk'; APPLY='--apply' in sys.argv
BKD='/root/px/rxseofix1226'
C=json.load(open('/root/px/rxcrawl1226/crawl.json')); P=C['pages']
targets=[p for p,r in P.items() if r.get('s')==200 and not r.get('ni') and p.endswith('.html') and len(r.get('d',''))<90]
def sents(t):
    t=re.sub(r'\s+',' ',t).strip()
    return [x.strip() for x in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9£])',t) if x.strip()]
def pack(parts,lim=155):
    out=''
    for s in parts:
        if s.endswith(('?',)) and out: continue
        c=(out+' '+s).strip()
        if len(c)<=lim: out=c
    if len(out)<90:
        for s in parts:
            if s in out: continue
            room=lim-len(out)-1
            if room<40: break
            seg=s[:room]
            k=max(seg.rfind(', '),seg.rfind(' and '),seg.rfind(' with '))
            if k>=25:
                out=(out+' '+seg[:k].rstrip(' ,')+'.').strip(); break
    if not out and parts:
        s=parts[0][:lim]; out=s[:s.rfind(' ')].rstrip(' ,;:-')+'\u2026'
    return re.sub(r',\s*\.','.',out)
n=0; ex=[]
for p in targets:
    f=os.path.join(RX,p.lstrip('/'))
    if not os.path.isfile(f): continue
    s=open(f,encoding='utf-8',errors='replace').read()
    src=[]
    b=os.path.join(BKD,hashlib.md5(f.encode()).hexdigest()[:10]+'-'+os.path.basename(f))
    if os.path.exists(b):
        m=re.search(r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']*)',open(b,encoding='utf-8',errors='replace').read(),re.I)
        if m: src+=sents(html.unescape(m[1]))
    mm=re.search(r'(?is)<main\b.*?</main>',s); body=mm[0] if mm else s
    for x in re.findall(r'(?is)<p\b[^>]*>(.*?)</p>',body)[:4]:
        t=html.unescape(re.sub(r'<[^>]+>','',x)).strip()
        if len(t)>40: src+=sents(t)
    seen=[];[seen.append(x) for x in src if x not in seen]
    nd=pack(seen)
    m=re.search(r'(<meta\s+name=["\']description["\']\s+content=["\'])([^"\']*)(["\'])',s,re.I)
    cur=html.unescape(m[2]) if m else ''
    if len(nd)<=len(cur) or len(nd)<90: continue
    e=html.escape(nd,quote=True)
    if m: s=s[:m.start(2)]+e+s[m.end(2):]
    else:
        h=s.find('</head>'); s=s[:h]+'<meta name="description" content="%s">'%e+s[h:]
    mo=re.search(r'(<meta\s+property=["\']og:description["\']\s+content=["\'])([^"\']*)',s,re.I)
    if mo: s=s[:mo.start(2)]+e+s[mo.end(2):]
    n+=1
    if len(ex)<5: ex.append((p,len(cur),len(nd),nd))
    if APPLY: open(f,'w',encoding='utf-8').write(s)
print(('APPLY' if APPLY else 'DRY'),'targets',len(targets),'improved',n)
for x in ex: print(' ',x)
