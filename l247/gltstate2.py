import re, os, subprocess
R = '/docker/getlondontransfer/html'
P = ['blog/gatwick-to-heathrow-airport-transfer.html','blog/heathrow-to-gatwick-train-coach-or-taxi.html','luton-to-gatwick.html','luton-to-gatwick-taxi.html','luton-to-luton.html','heathrow-to-stansted-transfer.html','london-city-to-heathrow-transfer.html','hammersmith-and-fulham-to-gatwick-taxi.html','gatwick-to-excel-centre.html','euston-to-london-city-taxi.html','gatwick-to-buckingham-palace-taxi.html','stratford-to-london-city-taxi.html','paddington-station-to-excel-london-taxi.html','liverpool-street-to-london-city-taxi.html','gatwick-to-park-plaza-westminster-bridge-taxi.html','legoland-windsor-taxi.html','gatwick-to-heathrow-taxi.html','gatwick-to-central-london.html']
P0 = ['twickenham-to-heathrow-taxi.html', 'gatwick-to-peterborough-taxi.html', 'london-bridge-to-gatwick-taxi.html', 'brighton-taxi.html',
     'heathrow-to-stoke-on-trent-taxi.html', 'gatwick-to-hemel-hempstead-taxi.html', 'heathrow-to-newcastle-taxi.html', 'heathrow-to-peterborough-taxi.html',
     'hammersmith-to-gatwick.html', 'excel-london-to-gatwick-taxi.html',
     'blog/heathrow-to-reading.html', 'heathrow-to-reading-transfer.html', 'heathrow-to-reading-taxi.html',
     'heathrow-to-gatwick-taxi.html', 'heathrow-to-gatwick-transfer.html', 'gatwick-to-heathrow-transfers.html', 'gatwick-to-heathrow-transfer.html',
     'gatwick-to-london-taxi.html', 'gatwick-to-central-london.html',
     'heathrow-to-southampton-cruise-transfer.html', 'blog/heathrow-to-southampton-cruise-transfer-guide.html',
     'blog/heathrow-airport-pickup-meeting-points.html', 'is-uber-available-heathrow.html']
for f in P:
    p = f'{R}/{f}'
    code = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code} %{redirect_url}', 'https://getlondontransfer.co.uk/' + f], capture_output=True, text=True).stdout
    if not os.path.exists(p): print(f'{f} | NOFILE | live {code}'); continue
    h = open(p, encoding='utf-8', errors='ignore').read()
    t = (re.search(r'<title>(.*?)</title>', h, re.S) or [None, ''])[1][:80]
    c = (re.search(r'rel="canonical" href="https://getlondontransfer\.co\.uk/([^"]*)"', h) or [None, '?'])[1]
    pr = re.findall(r'(?:&pound;|£)(\d{2,3})', re.sub(r'<script.*?</script>', '', h, flags=re.S))[:4]
    rob = 'NOINDEX' if re.search(r'name="robots"[^>]*noindex', h) else ''
    print(f'{f} | live {code} | canon {c} {rob} | £{pr} | {t}')
