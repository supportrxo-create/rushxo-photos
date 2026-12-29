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
    n = 0
    if os.path.exists(LOG + 'l'):
        for line in open(LOG + 'l', encoding='utf-8'):
            try:
                rec = json.loads(line)
            except Exception:
                continue          # a torn last line from a killed run
            if os.path.exists(rec['p']):
                open(rec['p'], 'w', encoding='utf-8').write(rec['o']); n += 1
    elif os.path.exists(LOG):
        for p, o in json.load(open(LOG)).items():
            if os.path.exists(p):
                open(p, 'w', encoding='utf-8').write(o); n += 1
    else:
        print('no log'); sys.exit(1)
    print('reverted %d files' % n); sys.exit(0)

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

# one compiled alternation, applied in a single pass per file: 769 sequential
# str.replace calls over 18k files is what made the first GLT run time out
changed = inst = 0
if rewrite:
    rx = re.compile('href="(' + '|'.join(re.escape(k) for k in
                    sorted(rewrite, key=len, reverse=True)) + ')"')
    sub = lambda m: 'href="%s"' % rewrite[m.group(1)]
else:
    rx = None

# the undo log is written incrementally, one JSON line per file, so an
# interrupted run still leaves a usable record of what it changed
logfh = open(LOG + 'l', 'w', encoding='utf-8') if APPLY else None
for p in files:
    if rx is None:
        break
    try:
        h = open(p, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    out, n = rx.subn(sub, h)
    if n:
        changed += 1; inst += n
        if APPLY:
            logfh.write(json.dumps({'p': p, 'o': h}) + '\n')
            logfh.flush()
            open(p, 'w', encoding='utf-8').write(out)
if logfh:
    logfh.close()

print('%s: %d pages, %d link instances' % ('APPLIED' if APPLY else 'DRY RUN', changed, inst))
if APPLY:
    print('undo log: %sl (one json line per file)' % LOG)
