import sys,os,re,json
import gen
GO='--apply' in sys.argv
rd=lambda f:open(f,encoding='utf-8').read()
def book(sk,d):
    if sk in('don','ath'): return '/booking/'
    if sk=='lt': return '/booking'
    c=[h for h in re.findall(r'href="([^"]*)"',d) if re.search(r'book|quote',h)and'whatsapp'not in h]
    print('totg booking candidates',c[:5]); return c[0] if c else '/'
P=gen.build(lambda sk:rd(gen.S[sk]['root']+gen.S[sk]['donor']),book)
new={(s,p) for s,p in P if p[0]=='/'};W={};bad=0
def there(s,h):
    h=h.split('#')[0].split('?')[0]
    if (s,h) in new or h=='/': return True
    r=gen.S[s]['root']+h.strip('/')
    return any(os.path.isfile(x) for x in(r,r+'/index.html',r+'.html'))
for (s,p) in new:
    b=P[s,p];b=b[b.index('<div class="nb29">'):b.index('</main>')]
    for h in set(re.findall(r'href="(/[^"]*)"',b)):
        if not there(s,h): print('MISSING',s,p,h);bad+=1
    f=gen.S[s]['root']+p[1:]+'index.html'
    if os.path.exists(f) and 'class="nb29"' not in rd(f): print('EXISTS',f);bad+=1
    W[f]=P[s,p]
for s,c in gen.S.items():
    M='<!--nb29links-->'
    for f in ['index.html']+([] if c['hub'] else ['guides/index.html']):
        h=rd(c['root']+f)
        if M in h: continue
        t='Travel guides and tools' if f=='index.html' else 'New guides and tools'
        blk=M+P[s,'css']+'<section class="nb29"><h2>%s</h2>%s%s</section>'%(t,P[s,'cards'],'<p><a href="/guides/">See all guides</a></p>' if f=='index.html' else '')
        i=h.rfind('</main>')
        if i<0: i=h.rindex('<footer')
        W[c['root']+f]=h[:i]+blk+h[i:]
    x=rd(c['root']+'sitemap.xml');add=''.join('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n'%(c['url'],p,gen.DATE) for q,p in sorted(new) if q==s and c['url']+p+'</loc>' not in x)
    i=x.rindex('</urlset>');W[c['root']+'sitemap.xml']=x[:i]+add+x[i:]
print('files',len(W),'problems',bad)
if GO and not bad:
    for f,h in W.items():
        os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'w',encoding='utf-8').write(h)
    print('WRITTEN')
