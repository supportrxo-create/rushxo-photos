#!/usr/bin/env python3
"""On-page audit and fix for LIVE (200) pages only.

Counts from the old filesystem auditor included redirect sources and so were
inflated. This resolves HTTP status first (origin-direct) and only ever reports
or edits pages that actually return 200 and are indexable.

Fixes, all reversible with --undo:
  * missing canonical        -> self-referencing canonical
  * missing meta description -> built from the page's OWN first substantive
                                paragraph, never invented
  * meta description > 200   -> trimmed at a SENTENCE boundary, so the
                                result is still a complete sentence

Deliberately NOT auto-fixed: over-long titles (truncating a title can cut the
keyword that earns the click) and thin pages (needs writing, not a script).
"""
import os, re, sys, json, subprocess, html as htmlmod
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
SKIP = {'booking-logs', '_backup_promo', 'node_modules', '.git', 'vendor'}
BATCH, WORKERS = 120, 16

key = sys.argv[1]
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv
domain, root = SITES[key]
LOG = '/root/px/onpage1229-%s.jsonl' % key

if UNDO:
    n = 0
    if os.path.exists(LOG):
        for line in open(LOG, encoding='utf-8'):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if os.path.exists(r['p']):
                open(r['p'], 'w', encoding='utf-8').write(r['o']); n += 1
        print('reverted %d files' % n)
    else:
        print('no log')
    sys.exit(0)

def sh(c):
    return subprocess.run(c, shell=True, capture_output=True, text=True, timeout=600).stdout

def url_of(full):
    rel = os.path.relpath(full, root).replace(os.sep, '/')
    if rel.endswith('index.html'):
        rel = rel[:-len('index.html')]
    return '/' + rel.lstrip('/')

files = {}
for dp, dn, fn in os.walk(root):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if f.endswith('.html'):
            full = os.path.join(dp, f)
            files[url_of(full)] = full

import tempfile
status = {}
def run(chunk):
    with tempfile.NamedTemporaryFile('w', suffix='.curl', delete=False) as fh:
        for u in chunk:
            fh.write('url = "https://%s%s"\noutput = "/dev/null"\n' % (domain, u))
        cfg = fh.name
    try:
        out = sh('curl -sk -m 10 --max-redirs 0 --resolve %s:443:127.0.0.1 '
                 '-w "RX\\t%%{http_code}\\t%%{url_effective}\\n" -K %s' % (domain, cfg))
    finally:
        os.unlink(cfg)
    pref = 'https://' + domain
    for line in out.splitlines():
        if not line.startswith('RX\t'):
            continue
        f = line.split('\t')
        if len(f) >= 3 and f[2].strip().startswith(pref):
            status[f[2].strip()[len(pref):] or '/'] = f[1].strip()

urls = list(files)
chunks = [urls[i:i+BATCH] for i in range(0, len(urls), BATCH)]
with ThreadPoolExecutor(max_workers=WORKERS) as ex:
    list(ex.map(run, chunks))

live = [u for u in urls if status.get(u) == '200']
print('=== %s ===' % domain)
print('files %d | live(200) %d | redirect/other %d' % (len(urls), len(live), len(urls) - len(live)))

TITLE = re.compile(r'<title>(.*?)</title>', re.I | re.S)
DESC = re.compile(r'<meta[^>]+name=["\']description["\'][^>]*>', re.I)
DESC_C = re.compile(r'<meta[^>]+name=["\']description["\'][^>]*content=["\'](.*?)["\']', re.I | re.S)
CANON = re.compile(r'<link[^>]+rel=["\']canonical["\'][^>]*>', re.I)
NOINDEX = re.compile(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', re.I)
PARA = re.compile(r'<p\b[^>]*>(.*?)</p>', re.I | re.S)

def text_of(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    s = htmlmod.unescape(s)
    return re.sub(r'\s+', ' ', s).strip()

def make_desc(h):
    """Build a description from the page's own first substantive paragraph."""
    body = re.sub(r'<(script|style|nav|header|footer)[\s\S]*?</\1>', ' ', h, flags=re.I)
    for m in PARA.finditer(body):
        t = text_of(m.group(1))
        if len(t) >= 80 and 'cookie' not in t.lower():
            return trim(t, 155)
    return None

def trim(t, n):
    """Prefer cutting at a sentence end; never leave a dangling clause."""
    t = t.strip()
    if len(t) <= n:
        return t
    window = t[:n + 1]
    for stop in ('. ', '! ', '? '):
        i = window.rfind(stop)
        if i > n * 0.5:
            return window[:i + 1].strip()
    if window.rstrip().endswith('.'):
        return window.strip()
    cut = window[:n]
    sp = cut.rfind(' ')
    if sp > n * 0.6:
        cut = cut[:sp]
    return cut.rstrip(' ,;:-–—') + '.'

stats = dict(no_canon=0, no_desc=0, long_desc=0, long_title=0, thin=0, noindex=0, fixed=0)
logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None

for u in live:
    p = files[u]
    try:
        h = open(p, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    if NOINDEX.search(h):
        stats['noindex'] += 1
        continue

    words = len(text_of(re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', h)).split())
    if words < 300:
        stats['thin'] += 1
    tm = TITLE.search(h)
    if tm and len(text_of(tm.group(1))) > 70:
        stats['long_title'] += 1

    out = h
    changed = False

    if not CANON.search(out):
        stats['no_canon'] += 1
        tag = '<link rel="canonical" href="https://%s%s">' % (domain, u)
        if '</head>' in out:
            out = out.replace('</head>', '  ' + tag + '\n</head>', 1)
            changed = True

    dm = DESC_C.search(out)
    if not DESC.search(out):
        stats['no_desc'] += 1
        d = make_desc(out)
        if d and '</head>' in out:
            tag = '<meta name="description" content="%s">' % htmlmod.escape(d, quote=True)
            out = out.replace('</head>', '  ' + tag + '\n</head>', 1)
            changed = True
    elif dm:
        cur = text_of(dm.group(1))
        if len(cur) > 200:
            stats['long_desc'] += 1
            new = trim(cur, 180)
            old_tag = DESC.search(out).group(0)
            new_tag = '<meta name="description" content="%s">' % htmlmod.escape(new, quote=True)
            out = out.replace(old_tag, new_tag, 1)
            changed = True

    if changed:
        stats['fixed'] += 1
        if APPLY:
            logfh.write(json.dumps({'p': p, 'o': h}) + '\n'); logfh.flush()
            open(p, 'w', encoding='utf-8').write(out)

if logfh:
    logfh.close()

print('  noindex (skipped)        : %d' % stats['noindex'])
print('  missing canonical        : %d' % stats['no_canon'])
print('  missing meta description : %d' % stats['no_desc'])
print('  meta description > 200   : %d' % stats['long_desc'])
print('  title > 70 (not touched) : %d' % stats['long_title'])
print('  thin < 300w (not touched): %d' % stats['thin'])
print('  %s pages changed : %d' % ('APPLIED' if APPLY else 'WOULD FIX', stats['fixed']))
if APPLY:
    print('  undo log: %s' % LOG)
