#!/usr/bin/env python3
# gltedtcta1226: add Paris + Amsterdam extreme-day-trip transfer CTAs to the GLT guide,
# directly after the "Easy wins" city cards (before "Proper extreme"). Marker guards reruns.
import sys, shutil, os
P = '/docker/getlondontransfer/html/blog/extreme-day-trips-from-london.html'
MARK = '<!--edtcta1226-->'
h = open(P, encoding='utf-8').read()
if MARK in h: sys.exit('already applied')
anchor = '<h3>Proper extreme'
assert h.count(anchor) == 1, 'anchor not unique'

WA = 'https://wa.me/442088889988'
def box(label, title, body, book_txt, links):
    return (f'<aside class="gb-cta" aria-label="{label}"><span class="gb-cta-t">{title}</span><p>{body}</p>'
            f'<div class="gb-btns"><a class="gb-btn gb-btn--book" href="/booking.html">{book_txt}</a>'
            f'<a class="gb-btn gb-btn--wa" href="{WA}" rel="nofollow noopener">WhatsApp us</a></div>'
            f'<small>{links}</small></aside>')

paris = box(
    'Paris extreme day trip transfers',
    'Doing Paris in a day? We handle both ends in London',
    'First flights to Paris leave from <a href="/heathrow-airport-transfers.html">Heathrow</a>, '
    '<a href="/gatwick-airport-transfers.html">Gatwick</a> and <a href="/london-city-airport-transfers.html">London City</a>, '
    'or skip the airport and take an early Eurostar from <a href="/st-pancras-international-transfers.html">St Pancras</a>. '
    'Book a pre-dawn pickup for the way out and a tracked collection when you land or arrive back that night, '
    'both at one fixed fare with no night surcharge.',
    'Book my Paris day-trip transfer',
    'Plan the day: <a href="/blog/extreme-day-trip-paris-from-london.html">Paris extreme day trip guide</a> · '
    'or call <a href="tel:+442088889988">020 8888 9988</a>, 24/7')

amsterdam = box(
    'Amsterdam extreme day trip transfers',
    'Amsterdam and back in a day? Your 4am ride is sorted',
    'Early flights to Amsterdam Schiphol leave from <a href="/heathrow-airport-transfers.html">Heathrow</a>, '
    '<a href="/gatwick-airport-transfers.html">Gatwick</a>, <a href="/luton-airport-transfers.html">Luton</a> and '
    '<a href="/london-city-airport-transfers.html">London City</a>. Tell us your outbound and return flights and we book both '
    'journeys together: collection at any hour, flight tracking on the way home and 60 minutes\u2019 free waiting if you land late.',
    'Book my Amsterdam day-trip transfer',
    'Plan the day: <a href="/blog/extreme-day-trip-amsterdam-from-london.html">Amsterdam extreme day trip guide</a> · '
    'or call <a href="tel:+442088889988">020 8888 9988</a>, 24/7')

block = MARK + paris + amsterdam
apply = '--apply' in sys.argv
if apply:
    b = '/root/px/glt-edt-bak-1226.html'
    if not os.path.exists(b): shutil.copy2(P, b)
    open(P, 'w', encoding='utf-8').write(h.replace(anchor, block + anchor, 1))
    print('APPLIED', len(block), 'chars')
else:
    print('DRY ok, block', len(block), 'chars')
