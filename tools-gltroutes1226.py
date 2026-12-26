#!/usr/bin/env python3
# gltroutes1226: price-led titles from each page's own fare, Reading guide CTA, homepage routes hub, 2 redirects.
import re, sys, tarfile, subprocess
R = '/docker/getlondontransfer/html'; CONF = '/docker/getlondontransfer/nginx/default.conf'; APPLY = '--apply' in sys.argv
T = {
 'brighton-taxi.html': 'Brighton to Gatwick Taxi Price | Fixed Fare from £86 | Get London Transfer',
 'gatwick-to-hemel-hempstead-taxi.html': 'Gatwick to Hemel Hempstead Taxi | Fixed Fare from £131 | Get London Transfer',
 'heathrow-to-newcastle-taxi.html': 'Heathrow to Newcastle Taxi | Fixed Fare from £586 | Get London Transfer',
}
ch = []
for f, t in T.items():
    p = f'{R}/{f}'; h = open(p, encoding='utf-8').read()
    price = re.search(r'£(\d+)', t).group(1)
    assert ('&pound;' + price in h) or ('£' + price in h), f + ' price not on page'
    h2 = re.sub(r'<title>.*?</title>', '<title>' + t + '</title>', h, 1, re.S)
    h2 = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + t, h2, 1)
    ch.append((p, h2)); print(f, 'title set')
# Reading guide CTA -> commercial page (keeps both pages; different intent)
p = f'{R}/blog/heathrow-to-reading.html'; h = open(p, encoding='utf-8').read()
tp = open(f'{R}/heathrow-to-reading-taxi.html', encoding='utf-8').read()
fare = re.search(r'from (?:&pound;|£)(\d+)', tp).group(1)
if 'gltr1226' not in h:
    cta = (f'<!--gltr1226--><div style="border:1px solid #d0d7de;border-left:5px solid #0b5ed7;border-radius:6px;padding:16px 18px;margin:20px 0">'
           f'<p style="margin:0 0 10px"><strong>Travelling with luggage, children or landing late?</strong> A pre-booked car takes you from Heathrow arrivals straight to your Reading address, at one fixed fare from £{fare} for a saloon, with flight tracking.</p>'
           f'<a href="/heathrow-to-reading-taxi.html" style="font-weight:700">See Heathrow to Reading taxi fares</a></div>')
    i = h.find('</p>', h.find('<h1')); h2 = h[:i + 4] + cta + h[i + 4:] if i > 0 else h
    ch.append((p, h2)); print('reading CTA from £' + fare)
# homepage routes hub (canonical URLs only, no unverified claims)
p = f'{R}/index.html'; h = open(p, encoding='utf-8').read()
def li(u, t): return f'<li><a href="{u}">{t}</a></li>'
cols = [('Heathrow routes', [('/heathrow-to-reading-taxi.html', 'Heathrow to Reading taxi'), ('/twickenham-to-heathrow-taxi.html', 'Twickenham to Heathrow taxi'), ('/heathrow-to-gatwick-taxi.html', 'Heathrow to Gatwick taxi'), ('/heathrow-to-southampton-cruise-transfer.html', 'Heathrow to Southampton cruise port'), ('/southend-on-sea-to-heathrow-taxi.html', 'Southend to Heathrow taxi')]),
        ('Gatwick routes', [('/gatwick-to-london-taxi.html', 'Gatwick to London taxi'), ('/london-bridge-to-gatwick-taxi.html', 'London Bridge to Gatwick taxi'), ('/hammersmith-to-gatwick-taxi.html', 'Hammersmith to Gatwick taxi'), ('/excel-london-to-gatwick-taxi.html', 'ExCeL London to Gatwick taxi'), ('/brighton-taxi.html', 'Brighton to Gatwick taxi')]),
        ('Long-distance', [('/gatwick-to-peterborough-taxi.html', 'Gatwick to Peterborough taxi'), ('/heathrow-to-peterborough-taxi.html', 'Heathrow to Peterborough taxi'), ('/heathrow-to-stoke-on-trent-taxi.html', 'Heathrow to Stoke-on-Trent taxi'), ('/gatwick-to-hemel-hempstead-taxi.html', 'Gatwick to Hemel Hempstead taxi'), ('/heathrow-to-newcastle-taxi.html', 'Heathrow to Newcastle taxi')]),
        ('Guides', [('/london-taxi-for-us-visitors.html', 'London taxis for US visitors'), ('/blog/airport-transfers-families-child-seats.html', 'Airport transfers with child seats'), ('/pet-friendly-airport-transfer.html', 'Pet-friendly airport transfers'), ('/blog/heathrow-airport-pickup-meeting-points.html', 'Heathrow arrivals meeting points')])]
if 'gltroutes1226' not in h:
    blk = ('<!--gltroutes1226--><section style="max-width:1100px;margin:32px auto;padding:20px;border-top:1px solid #e2e8f0"><h2>Popular fixed-fare routes</h2>'
           '<p>Pre-booked transfers with flight tracking and a fixed fare agreed before you travel.</p><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:20px">'
           + ''.join(f'<div><h3 style="font-size:1rem">{n}</h3><ul style="list-style:none;padding:0;line-height:1.9">{"".join(li(u, t) for u, t in L)}</ul></div>' for n, L in cols) + '</div></section>')
    h = re.sub(r'<!--gltctr1226-->.*?</section>', '', h, 1, re.S)  # replaced by the fuller block
    i = h.rfind('<!--hublink1226-->'); i = i if i > 0 else h.rfind('<footer')
    ch.append((p, h[:i] + blk + h[i:])); print('homepage hub')
c = open(CONF).read(); add = ''
for a, b in [('/gatwick-to-central-london.html', '/gatwick-to-london-taxi.html'), ('/blog/heathrow-to-southampton-cruise-transfer-guide.html', '/heathrow-to-southampton-cruise-transfer.html')]:
    if f'location = {a} ' not in c: add += f'    location = {a} {{ return 301 https://getlondontransfer.co.uk{b}; }} # gltroutes1226\n'
if APPLY:
    with tarfile.open('/root/px/gltroutes1226.tgz', 'w:gz') as t:
        for p, _ in ch: t.add(p)
        t.add(CONF)
    for p, h2 in ch: open(p, 'w', encoding='utf-8').write(h2)
    if add:
        c = c.replace('    # SEO consolidation 301s 2026-12-21', '    # SEO consolidation 301s 2026-12-21', 1)
        k = c.find('try_files $uri $uri/ $uri.html =404;'); j = c.rfind('\n', 0, c.rfind('location', 0, k))
        orig = open(CONF).read()
        c = c[:j + 1] + add + c[j + 1:]; open(CONF, 'w').write(c)
        t = subprocess.run('docker exec getlondontransfer-web-1 nginx -t', shell=True, capture_output=True, text=True)
        if 'successful' in t.stderr:
            subprocess.run('docker exec getlondontransfer-web-1 nginx -s reload', shell=True); print('nginx reloaded')
        else:
            open(CONF, 'w').write(orig); print('nginx test FAILED, conf restored:', t.stderr[-300:])
    print('APPLIED')
else: print('DRY', repr(add))
