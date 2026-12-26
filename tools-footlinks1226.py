#!/usr/bin/env python3
"""Footer link audit: in each site's <footer>, remove <a> links that point to another domain
(cross-domain) or to an internal path that does not exist on disk (broken). Keeps tel:, mailto:,
#anchors, and links to the site's own domain. Unwraps removed links' list items when the <li> holds only that link.
Usage: python3 footlinks.py [--site=x] [--apply]   Backups /root/px/footlinks1226/<site>/"""
import os, re, sys, shutil, collections
SITES = {'glt': ('/docker/getlondontransfer/html', 'getlondontransfer.co.uk'),
         'hlt': ('/docker/heathrowlicensedtaxis/html', 'heathrowlicensedtaxis.co.uk'),
         'lt247': ('/docker/lutontaxi247/html', 'lutontaxi247.com'),
         'ltt': ('/docker/lutontaxitransfers/html', 'lutontaxitransfers.co.uk'),
         'gat': ('/docker/gatwick-airporttaxis/site', 'gatwick-airporttaxis.com'),
         'wfc': ('/var/www/woodfordchauffeurcars.co.uk', 'woodfordchauffeurcars.co.uk'),
         'ban': ('/docker/banburytaxis/site', 'banburytaxis.com')}
A = dict(a[2:].split('=', 1) if '=' in a else (a[2:], '1') for a in sys.argv[1:] if a.startswith('--'))
APPLY = 'apply' in A
ALLOW_EXT = ('/cdn-cgi/', 'tel:', 'mailto:', 'sms:', 'whatsapp:', '#', 'javascript:')
SOCIAL = ('wa.me', 'whatsapp.com')  # booking/contact channels kept
def exists(root, href):
    p = href.split('#')[0].split('?')[0]
    if not p or p == '/': return True
    fp = os.path.join(root, p.lstrip('/'))
    return any(os.path.exists(x) for x in (fp, fp + 'index.html' if fp.endswith('/') else fp + '/index.html', fp + '.html', fp.rstrip('/') + '.html'))
for site, (root, dom) in SITES.items():
    if A.get('site') and A['site'] != site: continue
    if not os.path.isdir(root): print(site, 'NOROOT'); continue
    files = changed = 0; ext = collections.Counter(); brk = collections.Counter()
    for dp, dn, fn in os.walk(root):
        if any(x in dp for x in ('/assets', '/img', '/images', '/wp-', 'node_modules')): continue
        for f in fn:
            if not f.endswith('.html') or '.bak' in f: continue
            p = os.path.join(dp, f); t = open(p, encoding='utf-8', errors='replace').read()
            m = None
            for m in re.finditer(r'<footer\b.*?</footer>', t, re.S): pass
            if not m: continue
            files += 1; foot = m.group(0)
            def fix(a):
                href = (re.search(r'href\s*=\s*["\']([^"\']*)', a.group(0)) or [None, ''])[1].strip()
                if href.startswith(ALLOW_EXT) or not href: return a.group(0)
                if re.match(r'(https?:)?//', href):
                    host = re.sub(r'^(https?:)?//', '', href).split('/')[0].lower().split(':')[0]
                    if host == dom or host.endswith('.' + dom) or any(s in host for s in SOCIAL): 
                        path = '/' + href.split(host, 1)[1].lstrip('/') if host in href else '/'
                        if host == dom and not exists(root, path): brk[path] += 1; return ''
                        return a.group(0)
                    ext[host] += 1; return ''
                rel = href if href.startswith('/') else '/' + os.path.relpath(os.path.join(dp, href), root)
                if not exists(root, rel): brk[rel] += 1; return ''
                return a.group(0)
            nf = re.sub(r'<a\b[^>]*>.*?</a>', fix, foot, flags=re.S)
            nf = re.sub(r'<li[^>]*>\s*</li>', '', nf)
            nf = re.sub(r'(\s*(&middot;|·|\||&bull;|•)\s*){2,}', r' \2 ', nf)
            if nf != foot:
                changed += 1
                if APPLY:
                    b = os.path.join('/root/px/footlinks1226', site, os.path.relpath(p, root)); os.makedirs(os.path.dirname(b), exist_ok=True)
                    if not os.path.exists(b): shutil.copy2(p, b)
                    open(p, 'w', encoding='utf-8').write(t[:m.start()] + nf + t[m.end():])
    print(site, 'footers', files, 'changed', changed, 'ext', dict(ext.most_common(8)), 'broken', dict(brk.most_common(8)), 'APPLIED' if APPLY else 'DRY')
