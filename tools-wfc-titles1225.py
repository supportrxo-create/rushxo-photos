#!/usr/bin/env python3
"""WFC route pages -> exemplar title format:
  "{A} to {B} <Taxi|Cruise Transfer> | Book Now Transfers | From £N"
Prices come from the site's own fare engine (/root/pricing: reprice helpers + fare.price),
same source as the exemplar page. Pages whose price can't be computed keep their title.
Backups in /root/px/wfcTitles/. Run: python3 tools-wfc-titles1225.py [--apply]
"""
import sys, os, re, glob, shutil, html

sys.path.insert(0, '/root/pricing')
import reprice as rp
import fare

W = '/var/www/woodfordchauffeurcars.co.uk'
BK = '/root/px/wfcTitles'
os.makedirs(BK, exist_ok=True)
APPLY = '--apply' in sys.argv

def pretty(slugpart):
    s = slugpart.replace('-', ' ').strip()
    s = re.sub(r'\b(\w)', lambda m: m.group(1).upper(), s)
    for a, b in [('Heathrow Airport', 'Heathrow'), ('Gatwick Airport', 'Gatwick'),
                 ('Upon', 'upon'), ('On ', 'on '), ('And ', 'and '), ('De ', 'de '),
                 ('To ', 'to '), ('Of ', 'of ')]:
        s = s.replace(a, b)
    return s

done = skip_nop = skip_miles = skip_route = already = 0
for f in sorted(glob.glob(W + '/*-to-*.html')):
    fn = os.path.basename(f)
    try:
        s = open(f, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    if '| Book Now Transfers |' in s[:4000]:
        already += 1
        continue
    r = rp.route_of_page(fn, s)
    if not r:
        skip_route += 1
        continue
    pu, dr = r[0], r[1]
    text = rp.text_of(s)
    miles = None
    try:
        miles = rp.widget_miles(s, pu, dr)
    except Exception:
        pass
    if not miles:
        try:
            miles = rp.road_miles(pu, dr)
        except Exception:
            pass
    if not miles:
        mm = rp.MILES.search(text)
        if mm:
            miles = float(mm.group(1))
    if not miles:
        try:
            miles = rp.geo_miles(pu, dr)
        except Exception:
            pass
    if not miles:
        skip_miles += 1
        continue
    try:
        prices = [fare.price(v, miles, pu, dr) for v in fare.VEHS]
        pmin = int(min(p for p in prices if p))
    except Exception as e:
        skip_miles += 1
        continue
    base = re.match(r'^(.*?)(?:-taxi|-taxis|-transfer|-transfers|-cab|-minicab)?\.html$', fn).group(1)
    A, B = base.split('-to-', 1)
    A, B = pretty(A), pretty(B)
    kind = 'Cruise Transfer' if 'cruise' in fn else 'Taxi'
    ti = '%s to %s %s | Book Now Transfers | From \u00a3%d' % (A, B, kind, pmin)
    de = ('Fixed-price %s to %s chauffeur transfer from \u00a3%d per car. Professional driver, '
          'meet and greet, flight tracking, card payment. Book now online or on WhatsApp.' % (A, B, pmin))
    ns = re.sub(r'<title>.*?</title>', '<title>' + ti + '</title>', s, count=1, flags=re.S)
    ns = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + de + m.group(2), ns, count=1)
    ns = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + ti.replace('"', '') + m.group(2), ns, count=1)
    if ns == s:
        skip_nop += 1
        continue
    if APPLY:
        shutil.copy2(f, os.path.join(BK, fn))
        open(f, 'w', encoding='utf-8').write(ns)
    done += 1
    if done <= 8 or done % 80 == 0:
        print(('APPLIED ' if APPLY else 'WOULD ') + fn + ' -> ' + ti)
print('done=%d already=%d no_route=%d no_price=%d nop=%d apply=%s' % (done, already, skip_route, skip_miles, skip_nop, APPLY))
