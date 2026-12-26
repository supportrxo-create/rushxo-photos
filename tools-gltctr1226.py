#!/usr/bin/env python3
# gltctr1226: titles/H1/meta for GLT pages near page 1, Lyft date fix, homepage links. Backup /root/px/gltctr1226.tgz
import re, sys, tarfile, os
R = '/docker/getlondontransfer/html'; APPLY = '--apply' in sys.argv
def meta(h, d):
    return re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + d, h, 1)
E = {
 'pet-friendly-airport-transfer.html': dict(
   title='Pet-Friendly Airport Transfers in London | Dogs &amp; Cats Welcome, Fixed Fares',
   desc='Travel to Heathrow, Gatwick and every London airport with your dog or cat. Pre-booked fixed fares, room for carriers and crates, licensed drivers, 24/7.'),
 'teesside-airport-transfers.html': dict(
   title='Teesside International Airport Transfers | Fixed Fare, Meet &amp; Greet',
   h1=('York Teesside Airport Transfers', 'Teesside International Airport Transfers'),
   desc='Pre-booked private transfers to and from Teesside International Airport. One fixed fare agreed at booking, flight tracking and meet and greet in arrivals.'),
 'blog/airport-transfers-families-child-seats.html': dict(
   title='Airport Transfers for Families: Child Seats, Luggage and Tips | Get London Transfer',
   desc='Planning a London airport transfer with children? UK child seat rules, how to request seats when you book, choosing a vehicle for buggies and luggage.'),
 'london-taxi-for-us-visitors.html': dict(sub=[('Since October 2026', 'Since 30 September 2026'), ('since October 2026', 'since 30 September 2026')]),
}
ch = []
for f, c in E.items():
    p = f'{R}/{f}'; h = open(p, encoding='utf-8').read(); h2 = h
    if 'title' in c:
        h2 = re.sub(r'<title>.*?</title>', f'<title>{c["title"]}</title>', h2, 1, re.S)
        h2 = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + c['title'], h2, 1)
    if 'desc' in c:
        h2 = meta(h2, c['desc']); h2 = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + c['desc'], h2, 1)
    if 'h1' in c: h2 = h2.replace('<h1>' + c['h1'][0], '<h1>' + c['h1'][1], 1)
    for a, b in c.get('sub', []): h2 = h2.replace(a, b)
    print(f, 'changed' if h2 != h else 'same'); ch.append((p, h2))
# homepage links block
p = f'{R}/index.html'; h = open(p, encoding='utf-8').read()
if 'gltctr1226' not in h:
    blk = ('<!--gltctr1226--><section style="max-width:1100px;margin:24px auto;padding:0 20px"><h2>Popular transfers and guides</h2><p>'
      '<a href="/southend-on-sea-to-heathrow-taxi.html">Southend to Heathrow transfers</a> · '
      '<a href="/pet-friendly-airport-transfer.html">Pet-friendly airport taxis</a> · '
      '<a href="/teesside-airport-transfers.html">Teesside International Airport transfers</a> · '
      '<a href="/blog/airport-transfers-families-child-seats.html">Airport transfers with child seats</a> · '
      '<a href="/london-taxi-for-us-visitors.html">London taxis for US visitors</a></p></section>')
    i = h.rfind('<!--hublink1226-->'); i = i if i > 0 else h.rfind('<footer')
    h2 = h[:i] + blk + h[i:]; ch.append((p, h2)); print('index.html block added')
if APPLY:
    with tarfile.open('/root/px/gltctr1226.tgz', 'w:gz') as t:
        for p, _ in ch: t.add(p)
    for p, h2 in ch: open(p, 'w', encoding='utf-8').write(h2)
    print('APPLIED')
