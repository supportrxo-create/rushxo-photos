#!/usr/bin/env python3
"""Site audit: broken internal links (whole page), tiny/empty pages, missing title/h1/description,
duplicate titles, stray noindex, cross-domain links between own sites. --fix unwraps broken internal
<a> (keeps text). Backups /root/px/audit1226/<site>/"""
import os, re, sys, shutil, collections, json
SITES = {'glt': ('/docker/getlondontransfer/html', 'getlondontransfer.co.uk'),
 'hlt': ('/docker/heathrowlicensedtaxis/html', 'heathrowlicensedtaxis.co.uk'),
 'lt247': ('/docker/lutontaxi247/html', 'lutontaxi247.com'),
 'ltt': ('/docker/lutontaxitransfers/html', 'lutontaxitransfers.co.uk'),
 'gat': ('/docker/gatwick-airporttaxis/site', 'gatwick-airporttaxis.com'),
 'wfc': ('/var/www/woodfordchauffeurcars.co.uk', 'woodfordchauffeurcars.co.uk'),
 'ban': ('/docker/banburytaxis/site', 'banburytaxis.com')}
OWN = [d for _, d in SITES.values()] + ['rushxo.co.uk', 'taxionthego.co.uk', 'airporttaxihire.com']
FIX = '--fix' in sys.argv
SKIP = ('/cdn-cgi/', 'tel:', 'mailto:', 'sms:', 'whatsapp:', '#', 'javascript:', 'data:')
def exists(root, p):
    p = p.split('#')[0].split('?')[0]
    if p in ('', '/'): return True
    fp = os.path.join(root, p.lstrip('/'))
    if os.path.isfile(fp): return True
    if os.path.isfile(os.path.join(fp, 'index.html')): return True
    if os.path.isfile(fp.rstrip('/') + '.html'): return True
    return False
for site, (root, dom) in SITES.items():
    if not os.path.isdir(root): print(site, 'NOROOT'); continue
    pages = 0; brk = collections.Counter(); brkpages = 0; tiny = []; notitle = []; noh1 = 0; nodesc = 0; noidx = []
    titles = collections.Counter(); cross = collections.Counter(); fixed = 0
    for dp, dn, fn in os.walk(root):
        if any(x in dp for x in ('/assets', '/img', '/images', '/wp-', 'node_modules', '/booking')): continue
        for f in fn:
            if not f.endswith('.html') or '.bak' in f or f.startswith('google'): continue
            p = os.path.join(dp, f); rel = '/' + os.path.relpath(p, root)
            t = open(p, encoding='utf-8', errors='replace').read(); pages += 1
            if len(re.sub(r'<[^>]+>', '', re.sub(r'<(script|style)\b.*?</\1>', '', t, flags=re.S)).split()) < 120: tiny.append(rel)
            m = re.search(r'<title>(.*?)</title>', t, re.S)
            if not m or not m.group(1).strip(): notitle.append(rel)
            else: titles[m.group(1).strip()] += 1
            if '<h1' not in t: noh1 += 1
            if 'name="description"' not in t: nodesc += 1
            if re.search(r'<meta[^>]+robots[^>]+noindex', t, re.I): noidx.append(rel)
            bad = False
            def chk(a):
                nonlocal bad
                h = a.group(2).strip()
                if not h or h.startswith(SKIP): return a.group(0)
                mm = re.match(r'(?:https?:)?//([^/]+)(/.*)?', h)
                if mm:
                    host = mm.group(1).lower().split(':')[0]
                    if host in (dom, 'www.' + dom):
                        h = mm.group(2) or '/'
                    else:
                        for o in OWN:
                            if host.endswith(o) and o != dom: cross[o] += 1
                        return a.group(0)
                tgt = h if h.startswith('/') else '/' + os.path.normpath(os.path.join(os.path.dirname(rel), h)).lstrip('/')
                if exists(root, tgt): return a.group(0)
                brk[tgt.split('#')[0].split('?')[0]] += 1; bad = True
                return a.group(0)
            t2 = re.sub(r'(<a\b[^>]*?href\s*=\s*["\'])([^"\']*)(["\'][^>]*>)', lambda a: chk(a) if True else '', t)
            if bad:
                brkpages += 1
                if FIX:
                    def unwrap(a):
                        h = re.search(r'href\s*=\s*["\']([^"\']*)', a.group(1))
                        h = h.group(1).strip() if h else ''
                        if not h or h.startswith(SKIP): return a.group(0)
                        mm = re.match(r'(?:https?:)?//([^/]+)(/.*)?', h)
                        if mm:
                            if mm.group(1).lower().split(':')[0] not in (dom, 'www.' + dom): return a.group(0)
                            h = mm.group(2) or '/'
                        tgt = h if h.startswith('/') else '/' + os.path.normpath(os.path.join(os.path.dirname(rel), h)).lstrip('/')
                        return a.group(0) if exists(root, tgt) else a.group(2)
                    t3 = re.sub(r'(<a\b[^>]*>)(.*?)</a>', unwrap, t, flags=re.S)
                    if t3 != t:
                        b = os.path.join('/root/px/audit1226', site, rel.lstrip('/')); os.makedirs(os.path.dirname(b), exist_ok=True)
                        if not os.path.exists(b): shutil.copy2(p, b)
                        open(p, 'w', encoding='utf-8').write(t3); fixed += 1
    dup = sum(1 for k, v in titles.items() if v > 1)
    print('== %s pages=%d brokenlinks=%d on %d pages; top=%s' % (site, pages, sum(brk.values()), brkpages, brk.most_common(6)))
    print('   tiny(<120w)=%d %s | notitle=%d | noh1=%d | nodesc=%d | dupTitles=%d | noindex=%d %s | crossdomain=%s %s' % (len(tiny), tiny[:3], len(notitle), noh1, nodesc, dup, len(noidx), noidx[:3], dict(cross), 'FIXED %d' % fixed if FIX else ''))
