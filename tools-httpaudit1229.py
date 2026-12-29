#!/usr/bin/env python3
"""HTTP-aware site auditor.

Why this exists: the earlier filesystem-based auditor produced two false findings on
this estate -- it reported 167 rushxo "orphans" that are really 301 redirect sources,
and 112 TOTG "dead links" that are really extensionless URLs nginx serves fine.
A file on disk is not a served page, and a served page need not be a file on disk.

This version decides everything by HTTP status, fetched origin-direct through Traefik
(--resolve to 127.0.0.1) so it bypasses Cloudflare and runs in about a minute.

Definitions it uses, which the old one got wrong:
  live page   = returns 200
  dead link   = link whose target returns 4xx/5xx
  hop link    = link whose target returns 3xx (works, but wastes a redirect)
  orphan      = a LIVE page with no inbound internal link from any other LIVE page

Usage: python3 httpaudit.py <site-key> [--json out.json]
"""
import os, re, sys, json, subprocess, collections
from concurrent.futures import ThreadPoolExecutor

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

SKIP_DIRS = {'booking-logs', '_backup_promo', 'node_modules', '.git', 'vendor'}
BATCH = 120
WORKERS = 16

def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=600).stdout

def url_of(root, full):
    rel = os.path.relpath(full, root).replace(os.sep, '/')
    if rel.endswith('index.html'):
        rel = rel[:-len('index.html')]
    return '/' + rel.lstrip('/')

def fs_pages(root):
    out = {}
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if f.endswith('.html'):
                full = os.path.join(dp, f)
                out[url_of(root, full)] = full
    return out

def read(p):
    try:
        return open(p, encoding='utf-8', errors='replace').read()
    except Exception:
        return ''

LINK_RE = re.compile(r'<a\b[^>]*?href\s*=\s*["\']([^"\'#?]+)', re.I)
# a usable site-relative path: no whitespace, no quotes, no shell metacharacters
OK_URL = re.compile(r'^/[A-Za-z0-9._~%!$&()*+,;=:@/-]*$')

def links_in(html, base):
    out = set()
    bdir = base.rsplit('/', 1)[0] + '/'
    for h in LINK_RE.findall(html):
        h = h.strip()
        if not h or h.startswith(('mailto:', 'tel:', 'javascript:', 'data:')):
            continue
        if h.startswith(('http://', 'https://')):
            continue                      # external or absolute; skipped for graph
        if not h.startswith('/'):
            h = bdir + h
        h = re.sub(r'/{2,}', '/', h)
        parts, stack = h.split('/'), []
        for p in parts:
            if p == '..':
                if stack: stack.pop()
            elif p != '.':
                stack.append(p)
        cand = '/'.join(stack) or '/'
        if OK_URL.match(cand) and len(cand) < 400:
            out.add(cand)
    return out

def status_map(domain, urls):
    """HTTP status + redirect target for every url, origin-direct, batched."""
    urls = list(urls)
    res = {}
    import tempfile
    def run(chunk):
        # urls go through a curl config file, so no shell quoting can misalign them,
        # and each result carries its own url_effective as the key
        with tempfile.NamedTemporaryFile('w', suffix='.curl', delete=False) as fh:
            for u in chunk:
                # one output directive PER url: a single -o only applies to the
                # first url, and the other bodies would land in stdout and
                # corrupt the parse
                fh.write('url = "https://%s%s"\noutput = "/dev/null"\n' % (domain, u))
            cfg = fh.name
        try:
            out = sh('curl -sk -m 10 --max-redirs 0 '
                     '--resolve %s:443:127.0.0.1 '
                     '-w "RX\\t%%{http_code}\\t%%{url_effective}\\t%%{redirect_url}\\n" -K %s'
                     % (domain, cfg))
        finally:
            os.unlink(cfg)
        pref = 'https://' + domain
        for line in out.splitlines():
            if not line.startswith('RX\t'):
                continue
            f = line.split('\t')
            if len(f) < 3:
                continue
            code, eff = f[1].strip(), f[2].strip()
            red = f[3].strip() if len(f) > 3 else ''
            if eff.startswith(pref):
                res[eff[len(pref):] or '/'] = (code, red)
    chunks = [urls[i:i+BATCH] for i in range(0, len(urls), BATCH)]
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        list(ex.map(run, chunks))
    return res

def fetch_body(domain, u):
    return sh('curl -sk -m 10 --resolve %s:443:127.0.0.1 "https://%s%s"' % (domain, domain, u))

def main():
    key = sys.argv[1]
    domain, root = SITES[key]
    print('=== %s (%s) ===' % (domain, root))

    fsmap = fs_pages(root)
    print('files on disk        : %d' % len(fsmap))

    # every link target mentioned anywhere, so extensionless served URLs are discovered
    outlinks = {}
    targets = set()
    for u, path in fsmap.items():
        ls = links_in(read(path), u)
        outlinks[u] = ls
        targets |= ls
    candidates = set(fsmap) | targets
    print('candidate urls       : %d  (disk + every link target)' % len(candidates))

    st = status_map(domain, candidates)
    buckets = collections.Counter(v[0] for v in st.values())
    print('http status          : %s' % dict(sorted(buckets.items())))

    live = {u for u, v in st.items() if v[0] == '200'}
    print('LIVE pages (200)     : %d' % len(live))

    # live urls with no file on disk -> fetch so their outlinks count in the graph
    extra = [u for u in live if u not in fsmap]
    if extra:
        print('live, not on disk    : %d  (extensionless/served urls - fetching)' % len(extra))
        with ThreadPoolExecutor(max_workers=WORKERS) as ex:
            for u, body in zip(extra, ex.map(lambda x: fetch_body(domain, x), extra)):
                outlinks[u] = links_in(body, u)

    # graph over live pages only
    inbound = collections.Counter()
    dead, hop = collections.Counter(), collections.Counter()
    dead_src, hop_src = {}, {}
    for src in live:
        for t in outlinks.get(src, ()):
            code = st.get(t, ('???', ''))[0]
            if code == '200':
                if t != src:
                    inbound[t] += 1
            elif code.startswith(('4', '5')):
                dead[t] += 1; dead_src.setdefault(t, src)
            elif code.startswith('3'):
                hop[t] += 1; hop_src.setdefault(t, src)

    orphans = sorted(u for u in live if inbound[u] == 0 and u != '/')
    print()
    print('--- RESULTS (live pages only) ---')
    print('orphans (live, 0 inbound) : %d' % len(orphans))
    for u in orphans[:15]:
        print('      %s' % u)
    if len(orphans) > 15:
        print('      ... and %d more' % (len(orphans) - 15))

    print('DEAD links (4xx/5xx)      : %d distinct, %d instances' % (len(dead), sum(dead.values())))
    for t, c in dead.most_common(10):
        print('      %5dx %-46s [%s] e.g. from %s' % (c, t, st.get(t, ('?',))[0], dead_src[t]))

    print('HOP links (3xx, wasteful)  : %d distinct, %d instances' % (len(hop), sum(hop.values())))
    for t, c in hop.most_common(10):
        tgt = st.get(t, ('', ''))[1]
        tgt = tgt.replace('https://' + domain, '') or '?'
        print('      %5dx %-40s -> %s' % (c, t, tgt))

    if inbound:
        vals = sorted(inbound[u] for u in live)
        print('inbound links             : min %d median %d max %d'
              % (vals[0], vals[len(vals)//2], vals[-1]))

    if '--json' in sys.argv:
        out = sys.argv[sys.argv.index('--json') + 1]
        json.dump({'domain': domain, 'live': sorted(live), 'orphans': orphans,
                   'dead': dead, 'hop': hop,
                   'status': {u: v[0] for u, v in st.items()}}, open(out, 'w'))
        print('json: %s' % out)

main()
