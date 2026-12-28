#!/usr/bin/env python3
"""Link GLT city pages to the new MPV pages and add the URLs to the sitemap. [--apply]"""
import os,re,sys,glob,datetime
ROOT='/docker/getlondontransfer/html'; APPLY='--apply' in sys.argv; M='<!--mpvlink1228-->'
AREAS=[('newham','Newham'),('tower-hamlets','Tower Hamlets'),('hackney','Hackney'),
 ('waltham-forest','Waltham Forest'),('redbridge','Redbridge'),
 ('barking-and-dagenham','Barking and Dagenham'),('havering','Havering'),
 ('ilford','Ilford'),('romford','Romford'),('stratford','Stratford'),
 ('walthamstow','Walthamstow'),('chingford','Chingford'),('woodford','Woodford')]
BOX=('{M}<div style="background:var(--panel,#111B30);border:1px solid var(--line,#22304D);'
 'border-radius:12px;padding:14px 16px;margin:16px 0"><b>Travelling as a group?</b> '
 '<a href="/east-london-mpv/{s}/">{n} MPV airport transfers</a> &mdash; up to 6 passengers and 4 large cases, '
 'to and from every London airport.</div>')
n=0
for s,nm in AREAS:
    p=os.path.join(ROOT,'cities',s,'index.html')
    if not os.path.exists(p): print('no city page',s); continue
    t=open(p,encoding='utf-8',errors='replace').read()
    if M in t: print('already linked',s); continue
    m=re.search(r'</h1>',t)
    if not m: print('no h1',s); continue
    box=BOX.format(M=M,s=s,n=nm)
    t2=t[:m.end()]+box+t[m.end():]
    if APPLY: open(p,'w',encoding='utf-8').write(t2)
    n+=1
print('city pages linked',n)
# sitemap
urls=['https://getlondontransfer.co.uk/east-london-mpv/']+ \
     [f'https://getlondontransfer.co.uk/east-london-mpv/{s}/' for s,_ in AREAS]+ \
     ['https://getlondontransfer.co.uk/tools/group-fare-splitter/',
      'https://getlondontransfer.co.uk/tools/mpv-luggage-fit/']
urls=[u for u in urls if os.path.exists(os.path.join(ROOT,u.split('.co.uk/')[1],'index.html'))]
sm=os.path.join(ROOT,'sitemap.xml'); added=0
if os.path.exists(sm):
    x=open(sm,encoding='utf-8').read()
    d=datetime.date.today().isoformat()
    new=''.join(f'<url><loc>{u}</loc><lastmod>{d}</lastmod><changefreq>weekly</changefreq></url>'
                for u in urls if u not in x)
    added=new.count('<url>')
    if new and '</urlset>' in x:
        x=x.replace('</urlset>',new+'</urlset>')
        if APPLY: open(sm,'w',encoding='utf-8').write(x)
else: print('no sitemap.xml at root')
print('sitemap urls added',added,'of',len(urls),'APPLIED' if APPLY else 'DRY')
