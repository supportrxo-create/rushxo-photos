"""Wave F: 4 B2B pages + GLT <c2>-to-<h2> fix + homepage block links.
Dry run by default; --apply backs up then writes."""
import sys,os,re,tarfile,time,html
import run5,content15
e=html.escape
run5.C=content15
run5.NEW={(s,p) for _,s,p,*_ in content15.PAGES}

def c2fix():
    root='/docker/getlondontransfer/html/'
    out={};prob=0
    for dp,_,fs in os.walk(root):
        if 'getlondontransfer-booking' in dp:continue
        for fn in fs:
            if not fn.endswith('.html'):continue
            f=os.path.join(dp,fn)
            try:s=open(f,encoding='utf-8').read()
            except Exception:continue
            if '<c2' not in s:continue
            if s.count('<c2>')!=s.count('</c2>') or re.search(r'<c2[^>]',s.replace('<c2>','')):
                print('UNBALANCED/ATTR',f);prob+=1;continue
            out[f]=s.replace('<c2>','<h2>').replace('</c2>','</h2>')
    return out,prob

HOME={'glt':('/docker/getlondontransfer/html/index.html','glthome29',
        [('/blog/eurotunnel-folkestone-terminal-transfers/','Eurotunnel LeShuttle transfers'),
         ('/blog/embassy-diplomatic-transfers-london/','Embassy and diplomatic transfers')]),
      'hlt':('/docker/heathrowlicensedtaxis/html/index.html','hlthome29',
        [('/blog/student-airport-transfers-heathrow/','Student airport transfers')]),
      'rx':('/var/www/rushxo.co.uk/index.html','rxhome29',
        [('/blog/film-tv-production-transport-london/','Film and TV production transport')])}

def homelinks():
    out={};prob=0
    for k,(f,mark,items) in HOME.items():
        s=open(f,encoding='utf-8').read()
        m='<!--%s-->'%mark
        if m not in s:print('NO MARKER',k);prob+=1;continue
        i=s.index(m);j=s.index('</ul></section>',i)
        add=''.join('<li><a href="%s">%s</a></li>'%(a,e(t)) for a,t in items if 'href="%s"'%a not in s)
        if not add:continue
        out[f]=s[:j]+add+s[j:]
    return out,prob

if __name__=='__main__':
    GO='--apply' in sys.argv
    run5.build()
    for f in list(run5.W):
        if f.startswith(run5.SITE['hlt']['root']) and f.endswith('index.html') and '<main id="top">' in run5.W[f]:
            run5.W[f]=run5.W[f].replace('<main id="top">','<main id="top" style="padding-top:110px">',1)
    fix,p1=c2fix()
    hl,p2=homelinks()
    prob=run5.bad+p1+p2
    print('pages',len(run5.W),'c2 files',len(fix),'home files',len(hl),'problems',prob)
    if GO and not prob:
        allf={**run5.W,**fix,**hl}
        with tarfile.open('/root/backups/b1229/wave-f-%d.tgz'%time.time(),'w:gz') as z:
            for f in allf:
                if os.path.exists(f):z.add(f)
        for f,h in allf.items():
            os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'w',encoding='utf-8').write(h)
        print('BACKED UP AND WRITTEN',len(allf))
