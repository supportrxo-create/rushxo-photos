#!/usr/bin/env python3
# fontlock1226: one font family per transfer site (body + headings + boxes + buttons),
# plus white text on every photo/dark box heading (fixes .xsl h3 dark-on-dark).
# Per site, the dominant font-family across its pages is detected and locked in.
# Idempotent: replaces <style id="fontlock1226"> if present. Dry run default; --apply writes.
import os, re, sys, glob, shutil, collections
APPLY = '--apply' in sys.argv; BK = '/root/px/fontlock1226'
src = open(__file__.replace('fontlock', 'boxfix')).read() if os.path.exists(__file__.replace('fontlock', 'boxfix')) else ''
ROOTS = {}
exec(re.search(r"ROOTS\s*=\s*\{.*?\}", open(sys.argv[sys.argv.index('--boxfix')+1]).read() if '--boxfix' in sys.argv else src, re.S)[0])
SKIP = re.compile(r'(\.bak|/backups?/|/archive/|/_old|/amp/|/node_modules/)')
GENERIC = {'serif','sans-serif','monospace','system-ui','inherit','initial','-apple-system','blinkmacsystemfont','arial','helvetica','georgia','times new roman','segoe ui','roboto','cursive'}
def fams(h):
    for m in re.finditer(r'font-family\s*:\s*([^;}"\']+(?:\'[^\']*\'[^;}"]*)*)', h):
        v = m[1].replace('!important','').strip()
        first = v.split(',')[0].strip().strip('"\'').lower()
        yield first, v
CARD = ('.xsl h1,.xsl h2,.xsl h3,.xsl h4,.xsl p,.xsl strong,'
        '[style*="background-image"] h1,[style*="background-image"] h2,[style*="background-image"] h3,[style*="background-image"] h4,'
        '[style*="background-image"] p,[style*="background-image"] li,[style*="background-image"] strong')
for k, root in ROOTS.items():
    if not os.path.isdir(root): print(k, 'missing'); continue
    pages = [p for p in glob.glob(root + '/**/*.html', recursive=True) if not SKIP.search(p)]
    cnt = collections.Counter(); full = {}
    for p in pages[:400]:
        h = open(p, encoding='utf-8', errors='replace').read()
        h = re.sub(r'<style id="fontlock1226">.*?</style>', '', h, flags=re.S)
        for first, v in fams(h):
            cnt[first] += 1; full.setdefault(first, v)
    named = [(f, n) for f, n in cnt.most_common() if f not in GENERIC]
    if named: fam = full[named[0][0]]
    else: fam = "system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif"
    if k == 'wfc': fam = 'var(--b),system-ui,sans-serif'
    fam = re.sub(r'\s+', ' ', fam).strip().rstrip(',')
    css = ('<style id="fontlock1226">'
           'html,body,h1,h2,h3,h4,h5,h6,p,li,a,span,button,input,select,textarea,label,td,th,'
           '.xsl,.xsl *,[class*="ax"],[class*="ax"] *,.bcw{font-family:%s!important}'
           'h1,h2,h3{letter-spacing:normal}'
           '%s{color:#fff!important;text-shadow:0 2px 10px rgba(0,0,0,.65)}'
           '</style>') % (fam, CARD)
    n = 0
    for p in pages:
        h = open(p, encoding='utf-8', errors='replace').read()
        if '</head>' not in h: continue
        if '<style id="fontlock1226">' in h:
            h2 = re.sub(r'<style id="fontlock1226">.*?</style>', css, h, count=1, flags=re.S)
        else:
            i = h.rfind('</head>'); h2 = h[:i] + css + h[i:]
        if h2 != h:
            n += 1
            if APPLY:
                b = os.path.join(BK, k, os.path.relpath(p, root))
                if not os.path.exists(b): os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(p, b)
                open(p, 'w', encoding='utf-8').write(h2)
    print('%-5s font=%-55s pages=%d top=%s' % (k, fam[:55], n, named[:3]))
print('APPLY' if APPLY else 'DRY')
