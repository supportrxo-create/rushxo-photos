#!/usr/bin/env python3
"""hltfix1228: display fixes on heathrowlicensedtaxis.co.uk
  1. light boxes with no text colour (white text on a light background, e.g. #seo-lhr-terminal-cta): give them dark text and readable links
  2. homepage: move the #boast1225 banner from under the fixed header to just after the hero
  3. main menu: label 'Tools' (shorter) and drop the duplicate 'Fleet' link when 'Vehicles' already points to /vehicles/
Backup tar of every changed file first. Usage: python3 hltfix1228.py [--apply]"""
import os, re, sys, glob, tarfile, time
ROOT = '/docker/heathrowlicensedtaxis/html'; BAK = '/root/px/hlttools1228'; APPLY = '--apply' in sys.argv
LIGHT = r'(?:#f8fafc|#f9fafb|#f1f5f9|#fafafa|#fff|#ffffff|#eef2f7|#fffaf0|#f5f7fa|#f7f9fc|white)'
RX = re.compile(r'(<(div|section|aside|p)\b[^>]*?style=")(background(?:-color)?:\s*' + LIGHT + r'\b[^"]*)(")', re.I)
STY = '<style id="lightfix1228">[data-lightfix] a{color:#0b5bd3!important}[data-lightfix] h2,[data-lightfix] h3,[data-lightfix] strong{color:#0f172a!important}</style>'
def block_end(s, start, tag):
    rx = re.compile(r'<(/?)%s\b' % tag, re.I); d = 0
    for m in rx.finditer(s, start):
        d += -1 if m.group(1) else 1
        if d == 0: return s.index('>', m.end()) + 1
    return -1
def fix_light(t):
    n = 0
    def rep(m):
        nonlocal n
        style = m.group(3)
        if re.search(r'(?:^|;)\s*color\s*:', style): return m.group(0)
        n += 1
        return m.group(1).replace('<' + m.group(2), '<' + m.group(2) + ' data-lightfix', 1) + 'color:#0f172a;' + style + m.group(4)
    t2 = RX.sub(rep, t)
    if n and 'id="lightfix1228"' not in t2:
        t2 = t2.replace('</head>', STY + '</head>', 1) if '</head>' in t2 else STY + t2
    return t2, n
def fix_nav(t):
    m = re.search(r'<nav class="m" aria-label="Main">', t)
    if not m: return t
    z = block_end(t, m.start(), 'nav'); nav = t[m.start():z]; n2 = nav
    n2 = n2.replace('id="nav-tools1228"><a href="/tools/">Travel Tools</a>', 'id="nav-tools1228"><a href="/tools/">Tools</a>')
    if re.search(r'href="[^"]*/vehicles/">Vehicles</a>', n2):
        n2 = re.sub(r'\s*<a href="/vehicles/">Fleet</a>', '', n2)
    return t[:m.start()] + n2 + t[z:]
changed = []; stats = {'light': 0, 'nav': 0}
for f in glob.glob(ROOT + '/**/*.html', recursive=True):
    t = open(f, encoding='utf-8', errors='replace').read(); t2, n = fix_light(t)
    if n: stats['light'] += 1
    t3 = fix_nav(t2)
    if t3 != t2: stats['nav'] += 1
    if f == ROOT + '/index.html' and 'id="boast1225"' in t3:
        a = t3.find('<section id="boast1225"')
        if a < 0: a = t3.rfind('<section', 0, t3.find('id="boast1225"'))
        z = block_end(t3, a, 'section'); blk = t3[a:z]; t4 = t3[:a] + t3[z:]
        h = re.search(r'<section class="hero"', t4)
        if h:
            hz = block_end(t4, h.start(), 'section'); t3 = t4[:hz] + blk + t4[hz:]; print('boast1225 moved after the hero')
    if t3 != t: changed.append((f, t3))
print('pages with light boxes fixed', stats['light'], '| menus tidied', stats['nav'], '| files changed', len(changed))
if APPLY and changed:
    tb = os.path.join(BAK, 'fix1228-%d.tar.gz' % int(time.time()))
    with tarfile.open(tb, 'w:gz') as z:
        for f, t in changed: z.add(f, arcname=f.replace(ROOT, '').lstrip('/'))
    print('backup', tb)
    for f, t in changed: open(f, 'w', encoding='utf-8').write(t)
print('hltfix1228', 'APPLIED' if APPLY else 'DRY')
