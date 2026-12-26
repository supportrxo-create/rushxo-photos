#!/usr/bin/env python3
# Render data-guides1226.json (140 article/area pages) into the rushxo v2 shell.
# Writes pages + plan2.json, appends slugs to restored-pages.map, regenerates
# sitemap-1226.xml as the union of old + new. Dry run by default; --apply writes.
import json, os, re, sys, glob, time, html, shutil
RX='/var/www/rushxo.co.uk'; HERE=os.path.dirname(os.path.abspath(__file__))
APPLY='--apply' in sys.argv
D=json.load(open(os.path.join(HERE,'guides.json')))
MAPK='/etc/apache2/rushxo-couk/restored-pages.map'
def esc(s): return html.escape(str(s),quote=True)
def template():
    for cand in ('bath-to-heathrow-taxi.html','oxford-to-heathrow-taxi.html'):
        p=os.path.join(RX,cand)
        if os.path.exists(p):
            s=open(p,encoding='utf-8',errors='replace').read()
            m=re.search(r'(?s)^(.*?)<main\b[^>]*>.*</main>(.*)$',s)
            if m: return m[1],m[2]
    raise SystemExit('no template')
def head_swap(head,title,desc,slug):
    head=re.sub(r'<title>.*?</title>','<title>%s</title>'%esc(title),head,flags=re.S)
    head=re.sub(r'(<meta name="description" content=")[^"]*',lambda m:m[1]+esc(desc),head)
    head=re.sub(r'(<link rel="canonical" href=")[^"]*',lambda m:m[1]+'https://rushxo.co.uk/%s.html'%slug,head)
    head=re.sub(r'(<meta property="og:title" content=")[^"]*',lambda m:m[1]+esc(title),head)
    head=re.sub(r'(<meta property="og:description" content=")[^"]*',lambda m:m[1]+esc(desc),head)
    head=re.sub(r'(<meta property="og:url" content=")[^"]*',lambda m:m[1]+'https://rushxo.co.uk/%s.html'%slug,head)
    head=re.sub(r'(?s)<script type="application/ld\+json">.*?</script>','',head)
    return head
def faq_ld(faqs):
    return '<script type="application/ld+json">'+json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":re.sub('<[^>]+>','',a)}} for q,a in faqs]})+'</script>'
def rel_links(slug,live):
    tok=slug.split('-')[0]
    outs=[s for s in sorted(live) if s!=slug and (s.startswith(tok+'-') or ('-'+tok+'-') in s)][:6]
    return outs
BTN='<a class="btn" href="/rushxo-booking.html" style="display:inline-block;background:#F5C518;color:#0b1026;font-weight:800;padding:13px 26px;border-radius:8px;text-decoration:none">%s</a>'
def build(slug,v,live):
    k=v.get('kicker','Rushxo'); h1=v.get('h1') or v['title']
    hero='<div class="hero"><div class="wrap"><p style="letter-spacing:.14em;text-transform:uppercase;font-size:.8rem;font-weight:800">%s</p><h1>%s</h1><p>%s</p><p>%s</p></div></div>'%(esc(k),esc(h1),esc(v['desc']),BTN%'Get a fixed fare')
    parts=[hero]
    for i,s in enumerate(v['sections']):
        parts.append('<section class="s%s"><div class="wrap"><h2>%s</h2>%s</div></section>'%(' alt' if i%2 else '',esc(s['h2']),s['html']))
    faqs=[(q,a) for q,a in v['faqs']]
    fh=''.join('<details class="faq-item"><summary>%s</summary><p>%s</p></details>'%(esc(q),esc(re.sub('<[^>]+>','',a))) for q,a in faqs)
    parts.append('<section class="s%s"><div class="wrap"><h2>FAQs</h2>%s</div></section>'%(' alt' if len(v['sections'])%2 else '',fh)+faq_ld(faqs))
    rl=rel_links(slug,live)
    if rl: parts.append('<section class="s"><div class="wrap"><h2>Related pages</h2><ul>%s</ul></div></section>'%''.join('<li><a href="/%s.html">%s</a></li>'%(s,esc(s.replace('-',' ').title())) for s in rl))
    parts.append('<section class="s dark"><div class="wrap"><h2>Book with Rushxo</h2><p>Fixed per-vehicle fares, agreed before you travel. 24/7, flight tracked, no surge.</p><p>%s</p></div></section>'%(BTN%'Book now \u2192'))
    return '<main>'+''.join(parts)+'</main>'
def main():
    head,tail=template()
    live={os.path.basename(p)[:-5] for p in glob.glob(RX+'/*.html')}
    n=0
    for slug,v in sorted(D.items()):
        page=head_swap(head,v['title'],v['desc'],slug)+build(slug,v,live)+tail
        n+=1
        if APPLY:
            p=os.path.join(RX,slug+'.html'); open(p,'w',encoding='utf-8').write(page); shutil.chown(p,'www-data','www-data')
        elif n<=2: open('/root/px/rxbuild1226/gsample-'+slug+'.html','w').write(page)
        if n<=3 or n%60==0: print(('APPLY ' if APPLY else 'DRY '),slug,'|',v['title'][:50],'| secs:%d w:%s'%(len(v['sections']),v.get('_w')))
    print('DONE pages=%d'%n)
    json.dump({'built':sorted(D)},open('/root/px/rxbuild1226/plan2.json','w'))
    if not APPLY: return
    rp=open(MAPK).read()
    add=['/%s.html 1'%s for s in sorted(D) if ('/%s.html'%s) not in rp]
    open(MAPK,'a').write('\n# rxguides1226\n'+'\n'.join(add)+'\n')
    old=set(re.findall(r'<loc>(https://rushxo\.co\.uk/[^<]+)</loc>',open(os.path.join(RX,'sitemap-1226.xml')).read())) if os.path.exists(os.path.join(RX,'sitemap-1226.xml')) else set()
    allu=sorted(old|{'https://rushxo.co.uk/%s.html'%s for s in D})
    urls=''.join('<url><loc>%s</loc><lastmod>%s</lastmod></url>'%(u,time.strftime('%Y-%m-%d')) for u in allu)
    sp=os.path.join(RX,'sitemap-1226.xml')
    open(sp,'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>'%urls)
    shutil.chown(sp,'www-data','www-data')
    print('map +%d, sitemap urls=%d'%(len(add),len(allu)))
main()
