#!/usr/bin/env python3
"""Scan gatwick-airporttaxis for origins, existing gatwick pages, and fare data."""
import os,re,glob,json,collections
ROOT='/docker/gatwick-airporttaxis/site'
files=glob.glob(os.path.join(ROOT,'**','*.html'),recursive=True)
slug=lambda f: os.path.basename(os.path.dirname(f)) if os.path.basename(f)=='index.html' else os.path.basename(f)[:-5]
R=re.compile(r'^(.+?)-to-(.+?)-taxi$')
origins=collections.Counter(); dests=collections.Counter()
have=set(); allslugs=set()
for f in files:
    s=slug(f); allslugs.add(s)
    m=R.match(s)
    if not m: continue
    a,b=m.group(1),m.group(2)
    origins[a]+=1; dests[b]+=1
    if 'gatwick' in a or 'gatwick' in b: have.add(s)

# fare table rows: label | desc | £n   (two known formats)
ROW=re.compile(r'<tr>\s*<td[^>]*>\s*([A-Za-z][^<]{0,40}?)\s*</td>\s*<td[^>]*>([^<]{0,120})</td>\s*<td[^>]*>\s*(?:<b>)?\s*(?:from\s*)?(?:&pound;|\u00a3)\s*(\d+)',re.I)
ROW2=re.compile(r'<td[^>]*>\s*([A-Za-z][^<]{0,40}?)\s*</td>.{0,200}?<td[^>]*class="price"[^>]*>\s*(?:from\s*)?(?:&pound;|\u00a3)\s*(\d+)',re.I|re.S)
fares={}
for f in files:
    s=slug(f)
    if 'gatwick' not in s: continue
    try: t=open(f,encoding='utf-8',errors='replace').read()
    except Exception: continue
    d={}
    for m in ROW.finditer(t): d[m.group(1).strip().lower()]=int(m.group(3))
    if not d:
        for m in ROW2.finditer(t): d[m.group(1).strip().lower()]=int(m.group(2))
    if d: fares[s]=d

out={'total_files':len(files),'gatwick_pages':sorted(have),
     'origins':origins.most_common(),'dests':dests.most_common(),
     'fares':fares,'allslugs':sorted(allslugs)}
json.dump(out,open('/root/px/gatscan.json','w'))
print('files',len(files))
print('gatwick route pages',len(have))
print('distinct origins',len(origins),'distinct dests',len(dests))
print('gatwick pages with fare tables',len(fares))
print('sample fares:',json.dumps(dict(list(fares.items())[:3]),indent=0)[:400])
