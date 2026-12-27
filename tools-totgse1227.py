#!/usr/bin/env python3
"""totgse1227: refocus the taxionthego.co.uk home page on South East London + South East England (Kent, Surrey, Sussex).
Title/description/H1/lead rewritten (no new prices or times), adds a South East links block (own-site links only, existing pages only)
and the 'Browse every route' hubs block. Usage: python3 totgse1227.py [--apply]   Backup: /root/px/totgse1227/index.html"""
import os, re, sys, shutil, html as H
APPLY = '--apply' in sys.argv[1:]
HOME = '/docker/taxionthego/html/index.html'; UK = '/var/www/taxionthego.co.uk'
t0 = t = open(HOME, encoding='utf-8').read()
TITLE = 'South East London &amp; Kent Airport Taxis | Fixed Fares | TaxiOnTheGo'
DESC = ('Pre-booked taxis and airport transfers across South East London and South East England: Bexley, Bromley, Greenwich, Lewisham, '
        'Southwark, Kent, Surrey and Sussex. Fixed fares agreed when you book, 24/7.')
t = re.sub(r'<title>.*?</title>', '<title>%s</title>' % TITLE, t, count=1, flags=re.S)
for pat in (r'(<meta[^>]+name="description"[^>]+content=")[^"]*(")', r'(<meta[^>]+property="og:description"[^>]+content=")[^"]*(")',
            r'(<meta[^>]+name="twitter:description"[^>]+content=")[^"]*(")'):
    t = re.sub(pat, lambda m: m.group(1) + DESC + m.group(2), t, count=1)
for pat in (r'(<meta[^>]+property="og:title"[^>]+content=")[^"]*(")', r'(<meta[^>]+name="twitter:title"[^>]+content=")[^"]*(")'):
    t = re.sub(pat, lambda m: m.group(1) + TITLE + m.group(2), t, count=1)
t = re.sub(r'<h1>London airport transfers, <em>priced before you travel\.</em></h1>',
           '<h1>South East London &amp; South East England taxis, <em>priced before you travel.</em></h1>', t, count=1)
t = re.sub(r'<p class="lead">Heathrow, Gatwick, Stansted, Luton and London City, from any London borough\.',
           '<p class="lead">Airport transfers to Heathrow, Gatwick, Stansted, Luton and London City from Bexley, Bromley, Greenwich, Lewisham and Southwark, and from towns across Kent, Surrey and Sussex.', t, count=1)
t = t.replace('<li>All 32 boroughs</li>', '<li>SE London, Kent, Surrey &amp; Sussex</li>', 1)
def u(path):
    rel = path.strip('/')
    return path if (os.path.exists(os.path.join(UK, rel, 'index.html')) or os.path.exists(os.path.join(UK, rel + '.html')) or
                    os.path.exists(os.path.join('/docker/taxionthego/html', rel + '.html'))) else None
SEL = [('Bexley', '/boroughs/bexley/'), ('Bromley', '/boroughs/bromley/'), ('Greenwich', '/boroughs/greenwich/'), ('Lewisham', '/boroughs/lewisham/'),
       ('Southwark', '/boroughs/southwark/'), ('Bexleyheath', '/bexleyheath-taxi'), ('Beckenham', '/beckenham-taxi'), ('Chislehurst', '/chislehurst-taxi'),
       ('Biggin Hill', '/biggin-hill-taxi'), ('Crayford', '/crayford-taxi')]
SEE = [('Kent', '/counties/kent/'), ('Surrey', '/counties/surrey/'), ('East Sussex', '/counties/east-sussex/'), ('West Sussex', '/counties/west-sussex/'),
       ('London by area', '/hubs/london/'), ('All route hubs', '/hubs/')]
a = [(n, p) for n, p in SEL if u(p)]; b = [(n, p) for n, p in SEE if u(p)]
MARK = '<!--totgse1227-->'
if MARK not in t:
    blk = (MARK + '<section style="padding:34px 0"><div style="width:min(1180px,92%%);margin:0 auto"><h2>Our patch: South East London and the South East</h2>'
           '<p>We are based around South East London and run most of our journeys from here and from Kent, Surrey and Sussex. Pick your area for every route and fare.</p>'
           '<p style="line-height:2"><strong>South East London:</strong> %s</p><p style="line-height:2"><strong>South East England:</strong> %s</p></div></section>') % (
        ' &middot; '.join('<a href="%s">%s</a>' % (p, n) for n, p in a), ' &middot; '.join('<a href="%s">%s</a>' % (p, n) for n, p in b))
    m = re.search(r'</section>', t[t.find('<h1'):]); at = t.find('<h1') + m.end()
    t = t[:at] + blk + t[at:]
print('SE links', a); print('SEE links', b); print('changed', t != t0)
if APPLY and t != t0:
    os.makedirs('/root/px/totgse1227', exist_ok=True)
    if not os.path.exists('/root/px/totgse1227/index.html'): shutil.copy2(HOME, '/root/px/totgse1227/index.html')
    open(HOME, 'w', encoding='utf-8').write(t); print('APPLIED')
