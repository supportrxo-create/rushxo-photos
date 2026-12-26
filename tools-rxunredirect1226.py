#!/usr/bin/env python3
# Clear remaining redirect/410 layers for the rxbuild1226 keep-list on rushxo.co.uk.
# For each keep URL still not 200 at the origin: comment exact Redirect/RedirectMatch
# lines naming it in apache confs + .htaccess, drop it from redirect/gone maps
# (rebuilding .dbm where present), then configtest + reload once, and report.
# Dry run by default; --apply writes. Backups: /root/px/rxunredir1226/
import json, os, re, subprocess, shutil, sys, urllib.request
APPLY='--apply' in sys.argv
BK='/root/px/rxunredir1226'; os.makedirs(BK, exist_ok=True)
plan=json.load(open(sys.argv[sys.argv.index('--plan')+1] if '--plan' in sys.argv else '/root/px/rxbuild1226/plan.json'))
keep=sorted(set(plan['built'])|set(plan.get('kept',[])))
def origin(u):
    req=urllib.request.Request('http://127.0.0.1:8080'+u, headers={'Host':'rushxo.co.uk','User-Agent':'Mozilla/5.0'})
    try:
        r=urllib.request.urlopen(req, timeout=10); return r.status, ''
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get('Location','')
    except Exception as e: return 0, str(e)[:50]
bad=[]
for s in keep:
    c,loc=origin('/%s.html'%s)
    if c!=200: bad.append((s,c,loc))
print('keep=%d still-bad=%d'%(len(keep),len(bad)))
for s,c,loc in bad[:20]: print(' ',s,c,loc)
if not bad: sys.exit(0)
CONFS=[p for p in
   [os.path.join('/etc/apache2/rushxo-couk',f) for f in os.listdir('/etc/apache2/rushxo-couk') if f.endswith('.conf')]
  +['/var/www/rushxo.co.uk/.htaccess','/etc/apache2/sites-enabled/zz-rushxo.co.uk.conf']
  +[os.path.join('/etc/apache2/conf-available',f) for f in ('rushxo-410.conf','cleanup-410-rushxo.conf') if os.path.exists('/etc/apache2/conf-available/'+f)]
  +[p for p in ('/etc/apache2/cleanup-410-rushxo.conf','/etc/apache2/cleanup-410-security.conf') if os.path.exists(p)]]
MAPS=[os.path.join('/etc/apache2/rushxo-couk',f) for f in os.listdir('/etc/apache2/rushxo-couk') if f.endswith('.map') and 'rescue' not in f and 'restored' not in f]
MAPS+=[p for p in ('/etc/apache2/rushxo-gone.map','/etc/apache2/consol/rushxo.co.uk.txt','/etc/apache2/consol/cleanup-gone.txt') if os.path.exists(p)]
slugs={s for s,_,_ in bad}
touched=set(); nline=0; nmap=0
def bkup(p):
    d=os.path.join(BK, p.strip('/').replace('/','__'))
    if not os.path.exists(d): shutil.copy2(p,d)
for p in CONFS:
    try: lines=open(p,encoding='utf-8',errors='replace').read().splitlines()
    except OSError: continue
    out=[];hit=False
    for l in lines:
        ls=l.strip()
        if not ls.startswith('#') and re.match(r'(Redirect|RedirectMatch|RewriteRule)\b', ls.split('>')[-1].strip() if '>' in ls else ls) or ls.startswith(('Redirect','RedirectMatch')):
            if any(re.search(r'/'+re.escape(s)+r'\\?\.html', l) or ('/'+s+'.html') in l for s in slugs):
                out.append('# rxunredir1226: '+l); hit=True; nline+=1; continue
        out.append(l)
    if hit:
        touched.add(p)
        if APPLY: bkup(p); open(p,'w').write('\n'.join(out)+'\n')
for p in MAPS:
    try: lines=open(p,encoding='utf-8',errors='replace').read().splitlines()
    except OSError: continue
    out=[l for l in lines if not any(l.split(' ')[0].strip() in ('/'+s+'.html', s+'.html', '/'+s) for s in slugs)]
    if len(out)!=len(lines):
        touched.add(p); nmap+=len(lines)-len(out)
        if APPLY:
            bkup(p); open(p,'w').write('\n'.join(out)+'\n')
            if os.path.exists(p[:p.rfind('.')]+'.map.dir') or os.path.exists(p+'.dir') or os.path.exists(p+'.pag'):
                subprocess.run(['httxt2dbm','-f','SDBM','-i',p,'-o',p],check=False)
print('conf lines commented:%d map lines removed:%d files:%s'%(nline,nmap,sorted(os.path.basename(x) for x in touched)))
if APPLY:
    ct=subprocess.run(['apache2ctl','configtest'],capture_output=True,text=True)
    print('configtest:',ct.returncode, (ct.stderr or '')[:200])
    if ct.returncode==0:
        subprocess.run(['systemctl','reload','apache2'],check=False); print('reloaded')
        still=[(s,)+origin('/%s.html'%s) for s in slugs]
        still=[x for x in still if x[1]!=200]
        print('after reload still-bad=%d'%len(still))
        for x in still[:25]: print(' ',x)
    else: print('NOT RELOADED - configtest failed; backups in',BK)
