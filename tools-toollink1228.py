#!/usr/bin/env python3
"""Link the new tools from relevant pages and add them to sitemaps. [--apply]"""
import os,re,sys,glob,datetime
APPLY='--apply' in sys.argv
D=datetime.date.today().isoformat()
def add_sitemap(root,urls):
    sm=os.path.join(root,'sitemap.xml')
    if not os.path.exists(sm): return 'no sitemap'
    x=open(sm,encoding='utf-8').read()
    new=''.join(f'<url><loc>{u}</loc><lastmod>{D}</lastmod><changefreq>monthly</changefreq></url>'
                for u in urls if u not in x)
    if new and '</urlset>' in x:
        x=x.replace('</urlset>',new+'</urlset>')
        if APPLY: open(sm,'w',encoding='utf-8').write(x)
    return f'{new.count("<url>")} added'
# --- rushxo: link both tools from the 60 hotel pages ---
RX='/var/www/rushxo.co.uk'; M='<!--rxtoolbox1228-->'
BOX=(M+'<section class="s" id="rxtools1228"><h2>Plan your trip</h2>'
 '<p><a href="/london-arrival-day-planner.html">London arrival day planner</a> &mdash; '
 'see whether you reach your hotel before check-in opens.<br>'
 '<a href="/car-hire-vs-airport-transfer.html">Car hire or pre-booked transfer?</a> &mdash; '
 'compare the real cost with your own figures.</p></section>')
n=0
for p in sorted(glob.glob(os.path.join(RX,'*hotels*taxi*.html'))):
    s=open(p,encoding='utf-8',errors='replace').read()
    if M in s: continue
    i=s.find('<h2>More from Rushxo')
    if i<0: i=s.find('</main>')
    if i<0: continue
    j=s.rfind('<section',0,i)
    if j<0: j=i
    s2=s[:j]+BOX+s[j:]
    if s2!=s:
        n+=1
        if APPLY: open(p,'w',encoding='utf-8').write(s2)
print('rushxo hotel pages linked',n)
print('rushxo sitemap',add_sitemap(RX,['https://rushxo.co.uk/car-hire-vs-airport-transfer.html',
    'https://rushxo.co.uk/london-arrival-day-planner.html']))
# --- wfc: link cruise planner from cruise pages ---
WF='/var/www/woodfordchauffeurcars.co.uk'; MW='<!--wfctoolbox1228-->'
BW=(MW+'<section class="s" id="wfctool1228"><h2>Plan your departure</h2>'
 '<p><a href="/cruise-departure-planner.html">Cruise departure planner</a> &mdash; '
 'work backwards from boarding to the time you should leave home.</p></section>')
w=0
cand=[p for p in glob.glob(os.path.join(WF,'*.html'))+glob.glob(os.path.join(WF,'*','*','index.html'))
      if re.search(r'cruise|southampton|dover|tilbury|harwich|portsmouth',os.path.basename(os.path.dirname(p))+os.path.basename(p),re.I)]
for p in cand:
    s=open(p,encoding='utf-8',errors='replace').read()
    if MW in s or 'cruise-departure-planner' in s: continue
    i=s.find('</main>')
    if i<0: continue
    j=s.rfind('<section',0,i)
    if j<0: j=i
    s2=s[:j]+BW+s[j:]
    if s2!=s:
        w+=1
        if APPLY: open(p,'w',encoding='utf-8').write(s2)
print('wfc cruise pages linked',w,'of',len(cand))
print('wfc sitemap',add_sitemap(WF,['https://www.woodfordchauffeurcars.co.uk/cruise-departure-planner.html']))
print('lt247 sitemap',add_sitemap('/docker/lutontaxi247/html',
    ['https://lutontaxi247.co.uk/early-flight-wake-up-planner/']))
print('APPLIED' if APPLY else 'DRY')
