#!/usr/bin/env python3
# Extract facts from the 55 ATH not-indexed route pages -> /root/px/ath1226/facts.json
import re, json, html as H
ROOT='/docker/airporttaxihire/site'
slugs=json.load(open('/root/px/ath1226/slugs.json'))
def txt(s): return re.sub(r'\s+',' ',H.unescape(re.sub(r'<[^>]+>',' ',s))).strip()
out={}
for s in slugs:
    h=open(f'{ROOT}/{s}/index.html',encoding='utf-8').read()
    h1=txt(re.search(r'<h1[^>]*>(.*?)</h1>',h,re.S).group(1))
    m=re.search(r'Distance\s*</h3>\s*<p[^>]*>(.*?)</p>',h,re.S); dist=txt(m.group(1)) if m else ''
    m=re.search(r'Journey Time\s*</h3>\s*<p[^>]*>(.*?)</p>',h,re.S); tm=txt(m.group(1)) if m else ''
    t=h[h.find('<table'):h.find('</table>')]
    rows=[[txt(c) for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',r,re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>',t,re.S)]
    prices={r[0]:r[-1] for r in rows[1:] if r and '£' in r[-1]}
    faqs=[txt(q) for q in re.findall(r'<summary[^>]*>(.*?)</summary>',h,re.S)]
    out[s]={'h1':h1,'dist':dist,'time':tm,'prices':prices,'nfaq':len(faqs)}
json.dump(out,open('/root/px/ath1226/facts.json','w'),indent=1)
for s,v in out.items():
    p=v['prices']; print(s[:34].ljust(34),v['dist'][:14].ljust(14),v['time'][:18].ljust(18),'/'.join(x.replace('£','') for x in p.values()),v['nfaq'])
