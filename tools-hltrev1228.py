#!/usr/bin/env python3
"""hltrev1228: reverse route pages on HLT ('X to Heathrow') for every 'Heathrow to X' page that has fares, plus two-way links.
Content is departure-focused (when to leave, terminals, check-in, luggage), fares are the route page's own fixed fares. Usage: python3 hltrev1228.py [--apply]"""
import os, re, sys, json
G = {'LIBONLY': True, '__name__': 'lib'}
try: exec(compile(open('/root/px/hlttools1228.py', encoding='utf-8').read(), 'hlttools1228', 'exec'), G)
except SystemExit: pass
APPLY = '--apply' in sys.argv
e, page, PAGES, faq_html, ROOT, MARK, BOOK, DEST, LABEL, CAP, BAK = (G[k] for k in ('e', 'page', 'PAGES', 'faq_html', 'ROOT', 'MARK', 'BOOK', 'DEST', 'LABEL', 'CAP', 'BAK'))
del PAGES[:]
dirs = set(d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d)))
def reverse_of(x):
    for d in (x + '-to-heathrow', x + '-to-heathrow-airport', x + '-to-heathrow-airport-taxi', x + '-to-heathrow-taxi'):
        if d in dirs: return d
VORD = [k for k in ('saloon', 'mpv', 'exec', 'vclass', 'mini') if k in LABEL]
made, linked = 0, 0
pairs = []
for d in DEST:
    slug = d['u'].strip('/')
    if not slug.startswith('heathrow-to-'): continue
    x = slug[len('heathrow-to-'):]; rv = reverse_of(x); n = d['n']
    if not rv:
        rv = x + '-to-heathrow'; made += 1
        rows = ''.join('<tr><td>%s</td><td>%d</td><td>%d</td><td class="r">&pound;%d</td></tr>' % (e(LABEL[k]), CAP[k][0], CAP[k][1], d['p'][k]) for k in VORD if d['p'].get(k))
        sal = d['p'].get('saloon')
        faqs = [('How much is a taxi from %s to Heathrow?' % n, 'Fixed fares from %s to Heathrow start from £%d in a standard saloon, agreed when you book. Larger vehicles are listed above.' % (n, sal) if sal else 'See the fixed fares by vehicle above.'),
                ('How far is %s from Heathrow?' % n, 'About %s miles by road. Allow extra time for traffic at busy times.' % d['mi']),
                ('How early should I leave %s for Heathrow?' % n, 'Heathrow advises arriving 2 hours before UK and European flights and 3 hours before long-haul flights. Add your journey time and a traffic buffer: our when-to-leave calculator works it out.'),
                ('Which terminal do I need?', 'It depends on your airline. Use the terminal finder, then tell us your terminal and flight number when you book so we drop you at the right Departures forecourt.')]
        body = ('<h1>%s to Heathrow Taxi: Fixed Fares to Terminals 2, 3, 4 and 5</h1>' % e(n) +
                '<p class="lead">Pre-booked taxi from %s to Heathrow Airport, about %s miles by road. Fixed fare agreed when you book, a vehicle sized for your group and luggage, and drop-off at your terminal.</p>' % (e(n), d['mi']) +
                '<h2>Fixed fares from %s to Heathrow</h2><table><thead><tr><th>Vehicle</th><th>Passengers</th><th>Large cases</th><th class="r">From</th></tr></thead><tbody>%s</tbody></table>' % (e(n), rows) +
                '<p class="noprint"><a class="btn" href="%s">Book %s to Heathrow</a></p>' % (e(BOOK), e(n)) +
                '<h2>Plan your departure</h2><ul><li><a href="/tools/when-to-leave-for-heathrow/">When to leave %s for Heathrow</a></li><li><a href="/blog/which-heathrow-terminal/">Which terminal is your airline?</a></li>' % e(n) +
                '<li><a href="/tools/heathrow-check-in-times/">Check-in times by airline</a></li><li><a href="/tools/heathrow-hand-luggage-rules/">Hand luggage rules and banned items</a></li><li><a href="/tools/heathrow-departure-checklist/">Departure tick sheet</a></li></ul>'
                '<div class="box"><strong>Coming back?</strong> <a href="%s">Heathrow to %s taxi: fixed fares and meet and greet in Arrivals</a></div>' % (e(d['u']), e(n)) + faq_html(faqs))
        page(rv + '/index.html', '%s to Heathrow Taxi | Fixed Fares from £%s | Heathrow Licensed Taxis' % (n, sal if sal else ''),
             'Taxi from %s to Heathrow Airport: fixed fares by vehicle, about %s miles, drop-off at Terminals 2, 3, 4 and 5. Plan when to leave and book online.' % (n, d['mi']),
             [('Home', '/'), ('Routes', '/hubs/'), ('%s to Heathrow' % n, '/' + rv + '/')], body, faqs)
    pairs.append((slug, rv, n))
for rel, url, html in PAGES:
    p = os.path.join(ROOT, rel)
    if os.path.exists(p) and MARK not in open(p, encoding='utf-8', errors='replace').read(): continue
    if APPLY: os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(html)
# two-way links: forward -> reverse (and existing reverse pages -> forward)
M9 = '<!--hltrevlink1228-->'
def addlink(path, href, text):
    f = os.path.join(ROOT, path, 'index.html')
    if not os.path.exists(f): return 0
    s = open(f, encoding='utf-8', errors='replace').read()
    if M9 in s or ('href="/%s/"' % href.strip('/')) in s or '</main>' not in s: return 0
    box = M9 + '<section style="max-width:1060px;margin:20px auto;padding:14px 20px;border:1px solid rgba(127,127,127,.3);border-radius:14px"><strong>Return journey:</strong> <a href="%s">%s</a></section>' % (href, e(text))
    i = s.rfind('</main>')
    if APPLY: open(f, 'w', encoding='utf-8').write(s[:i] + box + s[i:])
    return 1
for fw, rv, n in pairs:
    linked += addlink(fw, '/' + rv + '/', '%s to Heathrow taxi' % n)
    linked += addlink(rv, '/' + fw + '/', 'Heathrow to %s taxi' % n)
if APPLY:
    smi = os.path.join(ROOT, 'sitemap.xml'); s = open(smi, encoding='utf-8').read(); have = set(re.findall(r'<loc>([^<]+)</loc>', s))
    s = s.replace('</urlset>', ''.join('<url><loc>%s</loc></url>\n' % u for r, u, h in PAGES if u not in have) + '</urlset>'); open(smi, 'w', encoding='utf-8').write(s)
print('reverse pages created', made, 'links added', linked, 'pairs', len(pairs), 'APPLIED' if APPLY else 'DRY')
