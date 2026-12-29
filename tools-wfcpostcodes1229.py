#!/usr/bin/env python3
"""WFC: build /southampton-cruise-terminal-postcodes.html targeting the GSC
query cluster (southampton cruise terminal postcode, SO14 3QN, SO15 1AW,
SO15 1HJ, southampton port postcode). Reuses the head/footer of the existing
heathrow-to-southampton-cruise-terminal.html template; all terminal facts are
public port information verified 29 Dec 2026 (ABP/cruise-line sources). No
prices are shown. Adds the URL to sitemap.xml if present."""
import re, sys, datetime

APPLY = '--apply' in sys.argv
ROOT = '/var/www/woodfordchauffeurcars.co.uk'
TPL = ROOT + '/heathrow-to-southampton-cruise-terminal.html'
OUT = ROOT + '/southampton-cruise-terminal-postcodes.html'
URL = 'https://www.woodfordchauffeurcars.co.uk/southampton-cruise-terminal-postcodes.html'

TITLE = 'Southampton Cruise Terminal Postcodes: Satnav List for All 5 Terminals'
DESC = ('Every Southampton cruise terminal postcode: Ocean SO14 3QN, QEII SO14 3GG, '
        'Horizon SO15 1AW, Mayflower SO15 1HJ, City SO15 1HJ - plus which dock gate to use.')

FAQS = [
    ("What is the postcode for Southampton cruise port?",
     "There is no single postcode for the port - each of the five cruise terminals has its own. "
     "Use SO14 3QN for Ocean, SO14 3GG for QEII, SO15 1AW for Horizon, and SO15 1HJ for Mayflower "
     "or City. If you don't know your terminal yet, wait for your cruise line's e-ticket, which names it."),
    ("Which dock gate do I need?",
     "Dock Gate 4 serves the Eastern Docks terminals (Ocean and QEII). Dock Gate 10 serves the "
     "Western Docks terminals (City, Horizon and Mayflower). Signage from the M271/A33 points to the gates."),
    ("My cruise line hasn't told me the terminal yet. What do I put in the satnav?",
     "Terminals are confirmed by the cruise line close to sailing, usually on your e-ticket. "
     "If you book a chauffeur transfer with us, you don't need to worry - we check the ship's "
     "berth on the day and your driver goes to the right terminal door."),
    ("Can I walk to the terminals from the city centre?",
     "Ocean, City and Horizon are within walking distance of the city centre; QEII and Mayflower "
     "are further out and usually a short taxi ride. With luggage, most passengers prefer a "
     "door-to-door drop at the terminal."),
]

ROWS = [
    ('Ocean Cruise Terminal', '46/47', 'Eastern Docks', 'Gate 4', 'SO14 3QN'),
    ('QEII Cruise Terminal', '38/39', 'Eastern Docks', 'Gate 4', 'SO14 3GG'),
    ('City Cruise Terminal', '101', 'Western Docks', 'Gate 10', 'SO15 1HJ*'),
    ('Horizon Cruise Terminal', '102', 'Western Docks', 'Gate 10', 'SO15 1AW'),
    ('Mayflower Cruise Terminal', '106', 'Western Docks', 'Gate 10', 'SO15 1HJ'),
]

rows_html = ''.join(
    f'<tr><td><strong>{t}</strong></td><td>{b}</td><td>{d}</td><td>{g}</td>'
    f'<td style="white-space:nowrap"><strong>{p}</strong></td></tr>' for t, b, d, g, p in ROWS)

faq_html = ''.join(
    f'<h3>{q}</h3><p>{a}</p>' for q, a in FAQS)

import json
faq_ld = json.dumps({
    "@context": "https://schema.org", "@type": "FAQPage",
    "mainEntity": [{"@type": "Question", "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS]})

MAIN = f'''<main id="main"><div class="wrap" style="padding-top:18px"><nav aria-label="Breadcrumb" class="crumbs"><!--wfccat1226--><a href="/">Home</a> &rsaquo; <a href="/cruise-transfers/international/">Cruise Transfers</a> &rsaquo; <a href="/southampton-cruise-transfers.html">Southampton cruise transfers</a> &rsaquo; Terminal postcodes</nav></div>
<section class="hero" style="padding-top:18px"><div class="wrap">
<div class="eyebrow">Port of Southampton &middot; satnav guide</div><h1>Southampton Cruise Terminal Postcodes</h1>
<p class="pv-sum">The port has <strong>five cruise terminals across two dock areas</strong>, and each has its own satnav postcode: <strong>Ocean SO14 3QN</strong>, <strong>QEII SO14 3GG</strong>, <strong>Horizon SO15 1AW</strong>, <strong>Mayflower SO15 1HJ</strong> and <strong>City SO15 1HJ</strong>. Putting in the wrong one can send you to the wrong dock gate on a morning when every minute counts.</p>
<div class="answer-capsule" style="border-left:4px solid #c9a227;background:rgba(201,162,39,.08);padding:14px 18px;margin:16px 0 20px;border-radius:6px;font-size:17px;line-height:1.55"><p style="margin:0"><strong>Quick answer:</strong> Eastern Docks (Dock Gate 4) &mdash; Ocean <strong>SO14 3QN</strong>, QEII <strong>SO14 3GG</strong>. Western Docks (Dock Gate 10) &mdash; City and Mayflower <strong>SO15 1HJ</strong>, Horizon <strong>SO15 1AW</strong>.</p></div>
</div></section>
<section><div class="wrap">
<h2 id="s0">All five terminal postcodes at a glance</h2>
<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;min-width:560px"><thead><tr><th style="text-align:left">Terminal</th><th style="text-align:left">Berth</th><th style="text-align:left">Dock area</th><th style="text-align:left">Dock gate</th><th style="text-align:left">Satnav postcode</th></tr></thead><tbody>{rows_html}</tbody></table></div>
<p style="font-size:.95em">*Some directories list City Cruise Terminal as SO15 1BS; cruise lines that sail from it publish SO15 1HJ for satnavs, so that is the safer entry. Terminal allocations are set by the port and your cruise line &mdash; always double-check the terminal named on your e-ticket.</p>
<h2 id="s1">Which dock gate do you need?</h2>
<p><strong>Dock Gate 4 (Eastern Docks):</strong> for Ocean and QEII. After the security barrier the Ocean terminal is straight in front of you; QEII sits further along the Eastern Docks, about a five-minute drive inside the port.</p>
<p><strong>Dock Gate 10 (Western Docks):</strong> for City, Horizon and Mayflower. Past the barrier, City is to your left, Horizon ahead to the right, and Mayflower to the right further west.</p>
<h2 id="s2">Booked a cruise but no terminal named yet?</h2>
<p>Cruise lines usually confirm the terminal on your e-ticket in the weeks before sailing, and allocations can move. If you book your transfer with us, the postcode question disappears: we check the ship's berth on sailing day and your chauffeur drops you at the terminal door, luggage and all.</p>
<div class="answer-capsule" style="border-left:4px solid #c9a227;background:rgba(201,162,39,.08);padding:14px 18px;margin:16px 0 20px;border-radius:6px"><p style="margin:0 0 8px"><strong>Travelling to Southampton for a cruise?</strong> Fixed-quote chauffeur transfers to any Southampton terminal, with a name-board meet at the airport and flight tracking for fly-cruise arrivals.</p><p style="margin:0"><a href="/southampton-cruise-transfers.html"><strong>Southampton cruise transfers &rarr;</strong></a> &nbsp;&middot;&nbsp; <a href="/heathrow-to-southampton-cruise-terminal.html">Heathrow to Southampton cruise terminal</a> &nbsp;&middot;&nbsp; <a href="tel:+442036678510">020 3667 8510</a></p></div>
<h2 id="s3">Southampton terminal postcodes: your questions answered</h2>
{faq_html}
</div></section>
<script type="application/ld+json">{faq_ld}</script>
</main>'''

tpl = open(TPL, encoding='utf-8').read()
i = tpl.find('<main')
j = tpl.find('</main>')
assert i > 0 and j > i, 'main not found in template'
head, tail = tpl[:i], tpl[j + len('</main>'):]

# head swaps
head = re.sub(r'<title>.*?</title>', '<title>' + TITLE + '</title>', head, 1, re.S)
head = re.sub(r'(<meta name="description" content=")[^"]*(")', r'\g<1>' + DESC + r'\g<2>', head, 1)
head = re.sub(r'(<link[^>]*rel="canonical"[^>]*href=")[^"]*(")', r'\g<1>' + URL + r'\g<2>', head, 1)
head = re.sub(r'(<link href=")[^"]*(" rel="canonical")', r'\g<1>' + URL + r'\g<2>', head, 1)
head = re.sub(r'(<meta property="og:title" content=")[^"]*(")', r'\g<1>' + TITLE + r'\g<2>', head, 1)
head = re.sub(r'(<meta property="og:description" content=")[^"]*(")', r'\g<1>' + DESC + r'\g<2>', head, 1)
head = re.sub(r'(<meta property="og:url" content=")[^"]*(")', r'\g<1>' + URL + r'\g<2>', head, 1)
# drop template structured data (route-specific); page carries its own FAQ ld+json
head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)

page = head + MAIN + tail
print('page bytes:', len(page), '| canonical set:', URL in page, '| faqs:', len(FAQS))
if APPLY:
    open(OUT, 'w', encoding='utf-8').write(page)
    # sitemap
    try:
        sm = open(ROOT + '/sitemap.xml', encoding='utf-8').read()
        if URL not in sm and '</urlset>' in sm:
            today = datetime.date.today().isoformat()
            entry = f'<url><loc>{URL}</loc><lastmod>{today}</lastmod></url>'
            sm = sm.replace('</urlset>', entry + '</urlset>')
            open(ROOT + '/sitemap.xml', 'w', encoding='utf-8').write(sm)
            print('sitemap: added')
        else:
            print('sitemap: already present or no urlset')
    except FileNotFoundError:
        print('sitemap: none found')
    print('WROTE', OUT)
else:
    print('DRY RUN (no write)')
