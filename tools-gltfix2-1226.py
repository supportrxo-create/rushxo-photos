#!/usr/bin/env python3
# gltfix2-1226: fare-led titles (page's own fare), wrong canonical fix, borough 301, guide CTA, strip redirected URLs from sitemaps.
import re, sys, tarfile, subprocess, glob
R = '/docker/getlondontransfer/html'; CONF = '/docker/getlondontransfer/nginx/default.conf'; APPLY = '--apply' in sys.argv
ch = []
def page(f): return open(f'{R}/{f}', encoding='utf-8').read()
T = {'euston-to-london-city-taxi.html': ('122', 'Euston to London City Airport Taxi from £122 | Fixed Fare vs DLR | Get London Transfer'),
     'gatwick-to-buckingham-palace-taxi.html': ('75', 'Gatwick to Buckingham Palace Taxi from £75 | Fixed Fare | Get London Transfer'),
     'gatwick-to-park-plaza-westminster-bridge-taxi.html': ('75', 'Gatwick to Park Plaza Westminster Bridge Taxi from £75 | Fixed Fare')}
for f, (fare, t) in T.items():
    h = page(f); first = re.search(r'from (?:&pound;|£)(\d+)', h)
    if not first or first.group(1) != fare: print('SKIP', f, 'first fare on page is', first and first.group(1)); continue
    h2 = re.sub(r'<title>.*?</title>', '<title>' + t + '</title>', h, 1, re.S)
    h2 = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + t, h2, 1); ch.append((f'{R}/{f}', h2)); print('title', f)
f = 'london-city-to-heathrow-transfer.html'; h = page(f)
h2 = h.replace('href="https://getlondontransfer.co.uk/city-of-london-to-heathrow-taxi.html"', 'href="https://getlondontransfer.co.uk/london-city-to-heathrow-transfer.html"', 1)
if h2 != h: ch.append((f'{R}/{f}', h2)); print('canonical fixed', f)
f = 'blog/heathrow-to-gatwick-train-coach-or-taxi.html'; h = page(f)
fare = re.search(r'from (?:&pound;|£)(\d+)', page('heathrow-to-gatwick-taxi.html')).group(1)
if 'gltr1226' not in h:
    cta = (f'<!--gltr1226--><div style="border:1px solid #d0d7de;border-left:5px solid #0b5ed7;border-radius:6px;padding:16px 18px;margin:20px 0"><p style="margin:0 0 10px"><strong>Connecting between airports with luggage?</strong> A pre-booked car goes terminal to terminal at one fixed fare from £{fare} for a saloon, with your flight tracked.</p>'
           f'<a href="/heathrow-to-gatwick-taxi.html" style="font-weight:700">See Heathrow to Gatwick taxi fares</a></div>')
    i = h.find('</p>', h.find('<h1')); ch.append((f'{R}/{f}', h[:i + 4] + cta + h[i + 4:])); print('guide CTA £' + fare)
c = open(CONF).read(); add = ''
if 'location = /hammersmith-and-fulham-to-gatwick-taxi.html ' not in c:
    add = '    location = /hammersmith-and-fulham-to-gatwick-taxi.html { return 301 https://getlondontransfer.co.uk/hammersmith-to-gatwick-taxi.html; } # gltfix2\n'
red = set(re.findall(r'location = (/[^ ]+\.html) \{ return 30[18]', c + add))
sm_ch = []
for sm in glob.glob(f'{R}/sitemap*.xml'):
    x = open(sm, encoding='utf-8').read()
    x2, n = re.subn(r'\s*<url>\s*<loc>https://getlondontransfer\.co\.uk(/[^<]+)</loc>.*?</url>', lambda m: '' if m.group(1) in red else m.group(0), x, flags=re.S)
    removed = x.count('<url>') - x2.count('<url>')
    print(sm.split('/')[-1], 'redirected URLs removed:', removed)
    if removed: sm_ch.append((sm, x2))
if APPLY:
    with tarfile.open('/root/px/gltfix2-1226.tgz', 'w:gz') as t:
        for p, _ in ch + sm_ch: t.add(p)
        t.add(CONF)
    for p, h2 in ch + sm_ch: open(p, 'w', encoding='utf-8').write(h2)
    if add:
        orig = c; k = c.find('try_files $uri $uri/ $uri.html =404;'); j = c.rfind('\n', 0, c.rfind('location', 0, k))
        open(CONF, 'w').write(c[:j + 1] + add + c[j + 1:])
        t = subprocess.run('docker exec getlondontransfer-web-1 nginx -t', shell=True, capture_output=True, text=True)
        if 'successful' in t.stderr: subprocess.run('docker exec getlondontransfer-web-1 nginx -s reload', shell=True); print('nginx reloaded')
        else: open(CONF, 'w').write(orig); print('nginx test FAILED, restored')
    print('APPLIED')
