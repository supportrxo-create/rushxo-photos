#!/usr/bin/env python3
"""GLT: publish an official notice page about the High Court judgment
against GLT Transfers Limited, link the sealed order PDF, add to sitemap,
and link from the homepage. Donor shell = an existing route page."""
import re, os, glob, shutil

ROOT = '/docker/getlondontransfer/html'
SLUG = 'official-notice-glt-transfers-judgment'
URL = 'https://getlondontransfer.co.uk/' + SLUG + '.html'
PDF = '/documents/IP-2026-MAN-000113-order.pdf'

donor = None
for fp in sorted(glob.glob(ROOT + '/*-to-*.html')):
    s = open(fp, encoding='utf-8').read()
    if 'rel="canonical"' in s and '<h1' in s and '<footer' in s:
        donor = fp; break
assert donor, 'no donor'
s = open(donor, encoding='utf-8').read()

TITLE = 'Official Notice: High Court Judgment Against GLT Transfers Limited | Get London Transfer'
DESC = 'Get London Transfer Ltd has obtained High Court judgment (IPEC, claim IP-2026-MAN-000113) against GLT Transfers Limited in its passing-off claim. Read the sealed order.'
H1 = 'Official notice: High Court judgment against GLT Transfers Limited'

s = re.sub(r'<title[^>]*>.*?</title>', '<title>' + TITLE + '</title>', s, 1, re.S)
s = re.sub(r'(<meta\s+name="description"\s+content=")[^"]*(")', r'\g<1>' + DESC + r'\g<2>', s, 1)
s = re.sub(r'(<link\s+rel="canonical"\s+href=")[^"]*(")', r'\g<1>' + URL + r'\g<2>', s, 1)
# strip any og/twitter stale bits minimally left as-is; strip JSON-LD from donor to avoid wrong schema
s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)

m = re.search(r'<h1[^>]*>.*?</h1>', s, re.S)
assert m, 'no h1'
head_part = s[:m.start()]
foot_i = s.find('<footer', m.end())
assert foot_i > -1, 'no footer'
foot_part = s[foot_i:]

body = '''<h1>''' + H1 + '''</h1>
<main style="max-width:860px;margin:0 auto;padding:0 1rem 2rem">
<p><b>Get London Transfer Ltd</b> (getlondontransfer.co.uk) is not connected with, and has no association with, a company called <b>GLT Transfers Limited</b>.</p>
<p>On <b>25 November 2026</b>, in claim number <b>IP-2026-MAN-000113</b> before the Intellectual Property Enterprise Court (Small Claims Track), Business and Property Courts in Manchester, the High Court entered <b>judgment for Get London Transfer Ltd against GLT Transfers Limited</b> in our passing-off claim. The court noted that the defendant had filed neither an acknowledgment of service nor a defence, and ordered that damages and costs be determined by the court. A hearing to assess the amount payable has been listed for <b>1 March 2027</b>.</p>
<p><a href="''' + PDF + '''" style="display:inline-block;background:#d4a259;color:#fff;font-weight:700;padding:.7rem 1.2rem;border-radius:8px;text-decoration:none">Download the sealed court order and notice of hearing (PDF)</a></p>
<h2 style="font-size:1.12rem">Why this matters to customers</h2>
<p>Our passing-off claim concerned the use of a name and get-up similar to ours. If you intended to book with Get London Transfer Ltd, please check that you are on <b>getlondontransfer.co.uk</b> and using the contact details published on this site. If you believe you dealt with GLT Transfers Limited while intending to book with us, we would be grateful if you contacted us through the details on this site, as such instances are relevant to the court&rsquo;s assessment.</p>
<p style="font-size:.85rem;color:#8aa">This notice summarises a sealed order of the High Court of Justice dated 25 November 2026 and a notice of hearing dated 18 December 2026, both available in full via the link above.</p>
</main>
'''
out = head_part + body + foot_part
open(os.path.join(ROOT, SLUG + '.html'), 'w', encoding='utf-8').write(out)
print('page written from donor', os.path.basename(donor))

sm = os.path.join(ROOT, 'sitemap.xml')
if os.path.exists(sm):
    x = open(sm, encoding='utf-8').read()
    if URL not in x:
        x = x.replace('</urlset>', '<url><loc>' + URL + '</loc><lastmod>2026-12-29</lastmod></url>\n</urlset>')
        open(sm, 'w', encoding='utf-8').write(x)
        print('sitemap updated')

hp = os.path.join(ROOT, 'index.html')
h = open(hp, encoding='utf-8').read()
if SLUG not in h and '<footer' in h:
    box = '<div style="max-width:860px;margin:1rem auto;padding:.8rem 1rem;background:#18202b;border-radius:10px"><b style="color:#d4a259">Official notice</b><br><span style="font-size:.88rem;color:#dbe4ef">High Court judgment obtained against GLT Transfers Limited (passing off) &mdash; <a href="/' + SLUG + '.html" style="color:#d4a259">read the notice and court order</a>.</span></div>'
    i = h.find('<footer')
    h = h[:i] + box + h[i:]
    open(hp, 'w', encoding='utf-8').write(h)
    print('homepage linked')
print('done')
