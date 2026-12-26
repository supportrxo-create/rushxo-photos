#!/usr/bin/env python3
# rxindex1226: resolve sitemap/noindex conflicts on rushxo.co.uk
#  1. drop every noindex (or non-200) URL from all sitemap XML files
#  2. remove the robots noindex meta from 10 unique pages wrongly hidden
# Dry run default; --apply writes. Backups /root/px/rxindex1226/.
import json, os, re, sys, glob, shutil
RX='/var/www/rushxo.co.uk'; APPLY='--apply' in sys.argv
BK='/root/px/rxindex1226'; os.makedirs(BK, exist_ok=True)
UNHIDE=['brands-hatch-taxi','kensington-hotels-airport-transfer','kings-cross-hotels-airport-transfer',
 'london-bridge-tower-hill-hotels-airport-transfer','mayfair-west-end-hotels-airport-transfer',
 'paddington-bayswater-hotels-airport-transfer','shoreditch-east-london-hotels-airport-transfer',
 'westminster-hotels-airport-transfer','the-valley-charlton-taxi','victoria-to-heathrow-taxi']
C=json.load(open('/root/px/rxcrawl1226/crawl.json')); P=C['pages']
unhide={'/%s.html'%s for s in UNHIDE}
drop={p for p,r in P.items() if (r.get('ni') and p not in unhide) or r.get('s')!=200}
# 1 sitemaps
tot=0
for f in glob.glob(RX+'/sitemap*.xml'):
    if '.bak' in f: continue
    s=open(f,encoding='utf-8',errors='replace').read()
    if '<urlset' not in s: continue
    blocks=re.findall(r'(?s)<url>.*?</url>',s)
    keep=[]; n=0
    for b in blocks:
        m=re.search(r'<loc>\s*https?://(?:www\.)?rushxo\.co\.uk(/[^<\s]*)\s*</loc>',b)
        if m and m[1] in drop: n+=1; continue
        keep.append(b)
    if n:
        tot+=n
        head=s[:s.find('<url>')] if '<url>' in s else s[:s.find('>',s.find('<urlset'))+1]
        out=head+''.join(keep)+'</urlset>\n'
        print('%s: -%d (%d left)'%(os.path.basename(f),n,len(keep)))
        if APPLY: shutil.copy2(f,os.path.join(BK,os.path.basename(f))); open(f,'w').write(out)
print('sitemap entries removed:',tot)
# 2 unhide
for s in UNHIDE:
    f=os.path.join(RX,s+'.html')
    if not os.path.isfile(f): print('missing',s); continue
    h=open(f,encoding='utf-8',errors='replace').read()
    h2=re.sub(r'<meta\s+name=["\']robots["\']\s+content=["\'][^"\']*noindex[^"\']*["\']\s*/?>','<meta name="robots" content="index, follow, max-image-preview:large">',h,flags=re.I)
    print(('UNHIDE ' if h2!=h else 'NOCHANGE ')+s)
    if APPLY and h2!=h: shutil.copy2(f,os.path.join(BK,s+'.html')); open(f,'w').write(h2)
print('APPLY' if APPLY else 'DRY')
