#!/usr/bin/env python3
"""2026-12-26 improvement pass.
  footer   taxionthego.co.uk: fill the empty 24/7 phone / WhatsApp footer lines. The number is
           never in the HTML or rendered text: the links say "Call us 24/7" / "WhatsApp us" and
           build tel: / wa.me only when a visitor clicks (Google does not click).
  wfchdr   woodfordchauffeurcars.co.uk: add "Cities" to the older route-page header (header.hd).
  rxsmap   rushxo.co.uk: drop sitemap URLs that do not answer 200 on the origin (redirects, 404, 410).
Usage: python3 tools-improve1226.py <mode> [--apply]       Backups: /root/px/improve1226/<mode>/
"""
import os, re, sys, glob, time, subprocess, concurrent.futures
MODE = sys.argv[1]; APPLY = '--apply' in sys.argv
BK = '/root/px/improve1226/' + MODE; os.makedirs(BK, exist_ok=True)
TS = time.strftime('%Y%m%d-%H%M%S')
rd = lambda p: open(p, encoding='utf-8', errors='replace').read()
def backup(files):
    if files:
        lst = os.path.join(BK, 'files-%s.txt' % TS)
        open(lst, 'w').write('\n'.join(files) + '\n')
        subprocess.run(['tar', 'czf', os.path.join(BK, 'before-%s.tgz' % TS), '-P', '-T', lst], check=True)
        print('backup', os.path.join(BK, 'before-%s.tgz' % TS))
def write(f, s):
    st = os.stat(f); open(f, 'w', encoding='utf-8').write(s); os.chown(f, st.st_uid, st.st_gid)

if MODE == 'footer':
    files = [f for f in glob.glob('/docker/taxionthego/html/*.html') + glob.glob('/var/www/taxionthego.co.uk/*.html') + glob.glob('/var/www/taxionthego.co.uk/*/index.html')
             if 'fa-solid fa-phone"></i></li>' in rd(f) and '.bak' not in f]
    PH = '<li><i class="fa-solid fa-phone"></i><a href="#contact" data-c1226="t" rel="nofollow">Call us 24/7</a></li>'
    WA = '<li><i class="fa-brands fa-whatsapp"></i><a href="#contact" data-c1226="w" rel="nofollow">WhatsApp us</a></li>'
    JS = ("<script id=\"c1226\">(function(){var n=['44','20','8888','9988'];document.addEventListener('click',function(e){"
          "var a=e.target.closest&&e.target.closest('a[data-c1226]');if(!a)return;e.preventDefault();var d=n.join('');"
          "var shown='+'+n[0]+' '+n[1]+' '+n[2]+' '+n[3];a.textContent=shown;"
          "location.href=a.getAttribute('data-c1226')=='t'?'tel:+'+d:'https://wa.me/'+d;});})();</script>")
    print('pages', len(files))
    if APPLY:
        backup(files)
        for f in files:
            s = rd(f)
            s = s.replace('<li><i class="fa-solid fa-phone"></i></li>', PH, 1).replace('<li><i class="fa-brands fa-whatsapp"></i></li>', WA, 1)
            if 'id="c1226"' not in s:
                s = s.replace('</body>', JS + '</body>', 1)
            write(f, s)
        print('updated', len(files))

elif MODE == 'wfchdr':
    W = '/var/www/woodfordchauffeurcars.co.uk'
    files = []
    for f in glob.glob(W + '/*.html'):
        s = rd(f); m = re.search(r'<header class="hd">.*?</header>', s, re.S)
        if m and '<a href="/">Transfers</a>' in m.group(0) and '/cities/' not in m.group(0):
            files.append(f)
    print('pages', len(files))
    if APPLY:
        backup(files)
        for f in files:
            s = rd(f); m = re.search(r'<header class="hd">.*?</header>', s, re.S)
            new = m.group(0).replace('<a href="/">Transfers</a>', '<a href="/">Transfers</a><a href="/cities/">Cities</a>', 1)
            write(f, s[:m.start()] + new + s[m.end():])
        print('updated', len(files))

elif MODE == 'rxsmap':
    R = '/var/www/rushxo.co.uk'; HOST = 'rushxo.co.uk'
    idx = rd(R + '/sitemap-index.xml')
    maps = [R + '/' + os.path.basename(u) for u in re.findall(r'<loc>\s*([^<]+?)\s*</loc>', idx)]
    maps += [R + '/' + os.path.basename(u) for u in re.findall(r'(?im)^sitemap:\s*(\S+)', rd(R + '/robots.txt'))]
    maps = [m for m in dict.fromkeys(maps) if not m.endswith('sitemap-index.xml')]
    if R + '/sitemap.xml' not in maps and os.path.isfile(R + '/sitemap.xml'):
        maps.append(R + '/sitemap.xml')
    urls = {}
    for m in maps:
        if os.path.isfile(m):
            for u in re.findall(r'<loc>\s*([^<]+?)\s*</loc>', rd(m)):
                urls.setdefault(u, []).append(m)
    def check(u):
        p = re.sub(r'^https?://[^/]+', '', u)
        r = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}', '--max-time', '20', '--resolve', HOST + ':443:127.0.0.1', 'https://' + HOST + p], capture_output=True, text=True)
        return u, r.stdout.strip()
    res = {}
    with concurrent.futures.ThreadPoolExecutor(16) as ex:
        for u, c in ex.map(check, list(urls)):
            res[u] = c
    from collections import Counter
    print('sitemaps', len(maps), 'urls', len(urls), Counter(res.values()))
    bad = sorted(u for u, c in res.items() if c != '200')
    print('drop', len(bad), bad[:15])
    open(os.path.join(BK, 'drop-%s.txt' % TS), 'w').write('\n'.join('%s %s' % (res[u], u) for u in bad) + '\n')
    if APPLY and bad:
        touched = sorted({m for u in bad for m in urls[u]})
        backup(touched)
        badset = set(bad)
        for m in touched:
            s = rd(m)
            s2 = re.sub(r'<url>\s*<loc>\s*([^<]+?)\s*</loc>.*?</url>\s*', lambda x: '' if x.group(1) in badset else x.group(0), s, flags=re.S)
            write(m, s2)
            print(os.path.basename(m), s.count('<url>'), '->', s2.count('<url>'))
