"""Read-only probe of the batch-two sites: what serves them, their templates and their guides."""
import re,os,glob,subprocess,html
R={'gat':('https://gatwick-airporttaxis.com','/docker/gatwick-airporttaxis/site/','blog'),
'ltt':('https://lutontaxitransfers.co.uk','/docker/lutontaxitransfers/html/','guides'),
'ban':('https://banburytaxis.com','/docker/banburytaxis/site/','blog'),
'wfc':('https://www.woodfordchauffeurcars.co.uk','/var/www/woodfordchauffeurcars.co.uk/','blog'),
'rx':('https://rushxo.co.uk','/var/www/rushxo.co.uk/','blog')}
def curl(u): return subprocess.run(['curl','-sL','-A','Mozilla/5.0','-w','\n%{http_code} %{url_effective}',u],capture_output=True,text=True).stdout.rsplit('\n',1)
rd=lambda f:open(f,encoding='utf-8',errors='replace').read()
def ti(s): m=re.search(r'<title>([^<]*)',s); return m[1][:70] if m else '-'
def words(s):
    a=s.find('</header>');b=s.rfind('<footer');s=s[a:b]
    s=re.sub(r'<(script|style|svg)[\s\S]*?</\1>',' ',s)
    return len(re.findall(r'\w+',html.unescape(re.sub(r'<[^>]+>',' ',s))))
import sys
for k in sys.argv[1:]:
    u,r,g=R[k]
    b,t=curl(u+'/?p=1229');print('##',k,t,'| live',ti(b),'| disk',ti(rd(r+'index.html')),'| same size',abs(len(b)-len(rd(r+'index.html')))<3000)
    hub=None
    for h in (g+'/index.html',g+'.html'):
        if os.path.exists(r+h): hub=h
    b,t=curl(u+'/'+g+'/?p=1229');print(' hub file',hub,'live',t,ti(b))
    fs=[f for f in glob.glob(r+g+'/**/*.html',recursive=True) if not f.endswith(g+'/index.html')]
    print(' guides',len(fs))
    for w,f in sorted((words(rd(f)),f) for f in fs)[:9]: print('  ',w,f[len(r):][:80])
    f=max(fs,key=os.path.getmtime);s=rd(f)
    print(' donor',f[len(r):],'header',s.count('</header>'),'footer',s.count('<footer'),'main',s.count('<main'),re.findall(r'<link[^>]*canonical[^>]*>',s)[:1])
    print(' css',[x[-60:] for x in re.findall(r'<link[^>]*stylesheet[^>]*>',s)][:3],'noindex','noindex' in s)
    print(' book',sorted({h for h in re.findall(r'href="([^"]*)"',s) if re.search(r'book|quote',h) and 'facebook' not in h})[:5])
    print(' tools',os.listdir(r+'tools')[:6] if os.path.isdir(r+'tools') else None,'sitemaps',[os.path.basename(x) for x in glob.glob(r+'sitemap*.xml')][:8],'in sitemap',(rd(r+'sitemap.xml').count('/'+g+'/') if os.path.exists(r+'sitemap.xml') else None))
