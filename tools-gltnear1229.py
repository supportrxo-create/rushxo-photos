#!/usr/bin/env python3
"""Conversion upgrades for getlondontransfer.co.uk 'closest/nearest airport to
X' pages, from the DeepSeek intent review. Per page: (1) fix the char-split
<ul> generator bug (one letter per <li>); (2) CTA box under the answer-first
intro, venue-aware wording; (3) real 'from GBP' fares pulled from the site's own
airport-to-venue route pages, linked, after the distance table; (4) honest
'Tube or pre-booked car?' comparison before the event-day tips; (5) mobile-only
sticky CTA bar. All claims already published on the site; idempotent via
markers. Undo log: /root/px/gltnear1229.jsonl."""
import os, re, json, sys, html

ROOT = '/docker/getlondontransfer/html'
UNDO = '/root/px/gltnear1229.jsonl'
APPLY = '--apply' in sys.argv

AIRPORTS = [('Heathrow', 'heathrow'), ('Gatwick', 'gatwick'),
            ('Stansted', 'stansted'), ('Luton', 'luton'),
            ('London City', 'london-city')]
EVENTY = ('stadium', 'arena', 'o2', 'wembley', 'excel', 'court', 'park')

TABLE_RE = re.compile(r'<table[^>]*>')
DISC = 'Road distances are approximate and vary by route and traffic.</p>'
EVENT_H2 = '<h2 style="margin-top:0;font-size:1.25em">Event-day pickup tips</h2>'

COMPARE = ('<section class="gln-cmp-1229" style="margin:2em 0;padding:1.2em 1.4em;'
           'background:#18202b;border-radius:12px">'
           '<h2 style="margin-top:0;font-size:1.25em">Tube or pre-booked car?</h2>'
           '<ul style="line-height:1.9;padding-left:1.3rem;margin:.4em 0">'
           '<li><b>Travelling light, on your own?</b> The Tube or rail is usually the cheapest way.</li>'
           '<li><b>Luggage or children?</b> A pre-booked car is door-to-door &mdash; no stairs, '
           'no platform changes, child seats on request.</li>'
           '<li><b>Three or four of you?</b> The fare is one fixed price per car, not per person, '
           'so the cost is shared.</li>'
           '<li><b>Event day or an early flight?</b> Your driver is booked in advance, tracks your '
           'flight and waits if it runs late &mdash; the price never surges.</li></ul></section>')

def cta_box(venue, eventy):
    lead = (f'Heading to {venue} on an event day? Lock in a fixed price now &mdash; '
            'it stays the same whatever the demand.') if eventy else \
           (f'Visiting {venue}? Get a fixed door-to-door price in 30 seconds.')
    return ('<section class="gln-cta-1229" style="margin:1.4em 0;padding:1.1em 1.3em;'
            'background:#18202b;border-radius:12px;border:1px solid #2a3648">'
            f'<p style="margin:0 0 .7em">{lead}</p>'
            '<a href="/getlondontransfer-booking/" style="display:inline-block;padding:.7rem 1.5rem;'
            'border-radius:999px;background:#e8b830;color:#111;font-weight:800;text-decoration:none">'
            'Get your fixed price</a> '
            '<a href="tel:+442088889988" style="display:inline-block;padding:.7rem 1.2rem;'
            'border-radius:999px;border:1px solid #2a3648;color:#fff;text-decoration:none;'
            'margin-left:.5em">Call +44 20 8888 9988</a></section>')

BAR = ('<div class="gln-bar-1229" style="position:fixed;bottom:0;left:0;right:0;z-index:70;'
       'display:flex;gap:8px;padding:10px 12px;background:rgba(15,21,32,.96);'
       'border-top:1px solid #2a3648">'
       '<a href="/getlondontransfer-booking/" style="flex:1;text-align:center;background:#e8b830;'
       'color:#111;font-weight:800;padding:12px 6px;border-radius:999px;text-decoration:none">'
       'Get your fixed price</a>'
       '<a href="tel:+442088889988" style="flex:1;text-align:center;background:#18202b;color:#fff;'
       'padding:12px 6px;border-radius:999px;text-decoration:none;border:1px solid #2a3648">'
       'Call us 24/7</a></div>'
       '<style>@media(min-width:768px){.gln-bar-1229{display:none!important}}'
       '@media(max-width:767.9px){body{padding-bottom:70px}}</style>')

def fix_charsplit(s):
    fixed = 0
    def repl(m):
        nonlocal fixed
        items = re.findall(r'<li>(.*?)</li>', m.group(0), re.S)
        if len(items) >= 20 and sum(1 for i in items if len(i) <= 1) >= 0.8 * len(items):
            fixed += 1
            return '<p>' + html.escape(''.join(items), quote=False).replace('&amp;', '&') + '</p>'
        return m.group(0)
    s = re.sub(r'<ul>(?:<li>.*?</li>)+</ul>', repl, s, flags=re.S)
    return s, fixed

def fares_line(venue_slug):
    parts = []
    for name, aslug in AIRPORTS:
        rp = None
        for cand in (f'{aslug}-to-{venue_slug}-taxi.html', f'{aslug}-to-{venue_slug}.html',
                     f'{aslug}-airport-to-{venue_slug}-taxi.html'):
            cp = os.path.join(ROOT, cand)
            if os.path.isfile(cp):
                rp = cp
                break
        if rp is None:
            continue
        try:
            m = re.search(r'from \u00a3(\d+)', open(rp, encoding='utf-8').read())
        except Exception:
            continue
        if m:
            parts.append(f'<a href="/{os.path.basename(rp)}" style="color:#e8b830">'
                         f'{name} from &pound;{m.group(1)}</a>')
    if not parts:
        return ''
    return ('<p class="gln-fares-1229" style="margin:.6em 0 0">Fixed taxi fares, one price '
            'per car: ' + ' &middot; '.join(parts) + '. Exact price confirmed when you book.</p>')

pages = fares_n = boxes = cmps = bars = charfix = 0
log = open(UNDO, 'w') if APPLY else None
for f in sorted(os.listdir(ROOT)):
    if not (f.startswith('closest-airport-to-') or f.startswith('nearest-airport-to-')) \
            or not f.endswith('.html'):
        continue
    p = os.path.join(ROOT, f)
    s = open(p, encoding='utf-8').read()
    orig = s
    did = []
    venue_slug = re.sub(r'^(closest|nearest)-airport-to-', '', f)[:-5]
    tm = re.search(r'<title>(?:Closest|Nearest) Airport to ([^|<]+?)\s*[|<]', s)
    venue = tm.group(1).strip() if tm else venue_slug.replace('-', ' ').title()
    s, n = fix_charsplit(s)
    if n:
        did.append('charfix:%d' % n)
        charfix += n
    if 'gln-cta-1229' not in s:
        tm2 = TABLE_RE.search(s)
        if tm2:
            s = s[:tm2.start()] + cta_box(venue, any(k in venue_slug for k in EVENTY)) + s[tm2.start():]
            did.append('cta')
            boxes += 1
    if 'gln-fares-1229' not in s:
        fl = fares_line(venue_slug)
        if fl:
            if DISC in s:
                s = s.replace(DISC, DISC + fl, 1)
                did.append('fares')
                fares_n += 1
            elif '</table>' in s:
                s = s.replace('</table>', '</table>' + fl, 1)
                did.append('fares')
                fares_n += 1
    if 'gln-cmp-1229' not in s:
        i = s.find(EVENT_H2)
        if i < 0:
            wm = re.search(r'<h2[^>]*>What.{0,8}s included', s)
            i = wm.start() if wm else -1
        if i > -1:
            j = s.rfind('<section', 0, i)
            anchor = j if j > -1 and i - j < 400 else i
            s = s[:anchor] + COMPARE + s[anchor:]
            did.append('cmp')
            cmps += 1
    if 'gln-bar-1229' not in s and '</body>' in s:
        s = s.replace('</body>', BAR + '</body>', 1)
        did.append('bar')
        bars += 1
    if did and s != orig:
        pages += 1
        if APPLY:
            log.write(json.dumps({'path': p, 'did': did}) + '\n')
            open(p, 'w', encoding='utf-8').write(s)
if log:
    log.close()
print(('APPLIED' if APPLY else 'DRY RUN') + f': {pages} pages | cta {boxes} | fares {fares_n}'
      f' | compare {cmps} | bars {bars} | charsplit fixed {charfix}')
