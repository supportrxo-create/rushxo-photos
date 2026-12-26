import re, tarfile
R = '/docker/getlondontransfer/html'
a = R + '/heathrow-to-london-city-airport-taxi.html'; b = R + '/heathrow-to-central-london-taxi.html'
with tarfile.open('/root/px/lcy1226.tgz', 'w:gz') as t: t.add(a); t.add(b)
def retitle(h, t):
    h = re.sub(r'<title>.*?</title>', '<title>' + t + '</title>', h, 1, re.S)
    return re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + t, h, 1)
def note(h, txt):
    if 'lcynote' in h: return h
    i = h.find('</h1>') + 5
    return h[:i] + '<!--lcynote--><p>' + txt + '</p>' + h[i:]
h = open(a, encoding='utf-8').read()
h = retitle(h, 'Heathrow to London City Airport (LCY) Taxi | Fixed Fare, Terminal to Terminal')
h = h.replace('<h1>Heathrow to London City Airport Transfers', '<h1>Heathrow to London City Airport (LCY) Transfers', 1)
h = note(h, 'London City Airport (LCY) is in the Royal Docks in east London, right across town from Heathrow. Going to central London or the City of London instead? See <a href="/heathrow-to-central-london-taxi.html">Heathrow to central London taxis</a>.')
open(a, 'w', encoding='utf-8').write(h)
h = open(b, encoding='utf-8').read()
h = retitle(h, 'Heathrow to Central London &amp; City of London Taxi from £136 | Fixed Fare')
h = note(h, 'This page covers central London, the West End and the City of London (the Square Mile). Flying out of London City Airport (LCY) in the Docklands? See <a href="/heathrow-to-london-city-airport-taxi.html">Heathrow to London City Airport (LCY) taxis</a>.')
open(b, 'w', encoding='utf-8').write(h)
print('done')
