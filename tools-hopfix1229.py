#!/usr/bin/env python3
"""Flatten internal redirect hops: rewrite links that 3xx to their final 200 target.

Only rewrites when the whole chain resolves, same-domain, to a 200. Anything that
ends on a 4xx/5xx, leaves the domain, or loops is left alone and reported, because
those need a decision rather than a rewrite.
"""
import os, re, sys, json, subprocess, collections
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SITES = {
    'rushxo':  ('rushxo.co.uk',                '/var/www/rushxo.co.uk'),
    'totg':    ('taxionthego.co.uk',           '/var/www/taxionthego.co.uk'),
    'wfc':     ('www.woodfordchauffeurcars.co.uk', '/var/www/woodfordchauffeurcars.co.uk'),
    'glt':     ('getlondontransfer.co.uk',     '/docker/getlondontransfer/html'),
    'hlt':     ('heathrowlicensedtaxis.co.uk', '/docker/heathrowlicensedtaxis/html'),
    'gat':     ('gatwick-airporttaxis.com',    '/docker/gatwick-airporttaxis/site'),
    'lt247':   ('lutontaxi247.com',            '/docker/lutontaxi247/html'),
    'ltt':     ('lutontaxitransfers.co.uk',    '/docker/lutontaxitransfers/html'),
    'banbury': ('banburytaxis.com',            '/docker/banburytaxis/site'),
}
SKIP = {'booking-logs', '_backup_promo', 'node_modules', '.git', 'vendor'}
LINK_RE = re.compile(r'<a\b[^>]*?href\s*=\s*["\']([^"\'#?]+)', re.I)
OK_URL = re.compile(r'^/[A-Za-z0-9._~%!$&()*+,;=:@/-]*$')

key = sys.argv[1]
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv
domain, root = SITES[key]
LOG = '/root/px/hopfix1229-%s.json' % key

if UNDO:
    if not os.path.exists(LOG):
        print('no log'); sys.exit(1)
    for p, o in json.load(open(LOG)).items():
        if os.path.exists(p):
            open(p, 'w', encoding='utf-8').write(o)
    print('reverted'); sys.exit(0)

def sh(c):
    return subprocess.run(c, shell=True, capture_output=True, text=True, timeout=600).stdout

def resolve(u):
    """Follow the redirect chain; return final path, or None if unusable."""
    cur, seen = u, set()
    for _ in range(6):
        if cur in seen:
            return None
        seen.add(cur)
        out = sh('curl -sk -o /dev/null -m 10 --max-redirs 0 --resolve %s:443:127.0.0.1 '
                 '-w "%%{http_code}\\t%%{redirect_url}" "https://%s%s"' % (domain, domain, cur))
        f = out.split('\t')
        code = f[0].strip()
        if code == '200':
            return cur
        if not code.startswith('3'):
            return None
        tgt = (f[1] if len(f) > 1 else '').strip()
        pref = 'https://' + domain
        if not tgt.startswith(pref):
            return None
        cur = tgt[len(pref):] or '/'
        if not OK_URL.match(cur):
            return None
    return None

# collect every internal link target
targets = set()
files = []
for dp, dn, fn in os.walk(root):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if f.endswith('.html'):
            files.append(os.path.join(dp, f))
for p in files:
    try:
        h = open(p, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    for t in LINK_RE.findall(h):
        t = t.strip()
        if t.startswith('/') and OK_URL.match(t) and len(t) < 400:
            targets.add(t)

print('%s: %d files, %d distinct internal link targets' % (domain, len(files), len(targets)))
with ThreadPoolExecutor(max_workers=16) as ex:
    finals = dict(zip(targets, ex.map(resolve, targets)))

rewrite = {u: v for u, v in finals.items() if v and v != u}
unresolved = [u for u, v in finals.items() if v is None]
print('redirecting targets to flatten : %d' % len(rewrite))
print('targets left alone (dead/loop/external) : %d' % len(unresolved))
for u in unresolved[:8]:
    print('      %s' % u)

orig, changed, inst = {}, 0, 0
for p in files:
    try:
        h = open(p, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    out, n = h, 0
    for bad, good in rewrite.items():
        pat = 'href="%s"' % bad
        c = out.count(pat)
        if c:
            out = out.replace(pat, 'href="%s"' % good)
            n += c
    if n:
        changed += 1; inst += n
        orig[p] = h
        if APPLY:
            open(p, 'w', encoding='utf-8').write(out)

print('%s: %d pages, %d link instances' % ('APPLIED' if APPLY else 'DRY RUN', changed, inst))
if APPLY:
    json.dump(orig, open(LOG, 'w'))
    print('undo log: %s' % LOG)
