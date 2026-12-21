#!/usr/bin/env python3
"""Normalize rushxo route-page outliers to the dominant template's chrome:
breadcrumb, FAQ (from page's own fares only), related-routes block. No invented prices."""
import re, glob, os, html as H

ROOT = '/var/www/rushxo.co.uk'
DONOR = ROOT + '/haywards-heath-to-gatwick-taxi.html'
d = open(DONOR, encoding='utf-8', errors='ignore').read()

bc_m = re.search(r'<nav class="bc"[^>]*>.*?</nav>', d, re.S)
BC_TPL = bc_m.group(0) if bc_m else ''

def route_name(s, f):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    if m:
        t = re.sub(r'<[^>]+>', '', m.group(1))
        t = re.sub(r'\s*[—-]\s*Fixed.*$', '', t, flags=re.I).strip()
        if t: return t[:90]
    return os.path.basename(f).replace('.html', '').replace('-', ' ').title()

def make_bc(name):
    if not BC_TPL: return ''
    nav = BC_TPL
    # replace the last crumb text with this route's name, keep Home/All routes links
    nav = re.sub(r'(>)([^<>]{3,80})(</(?:span|li|nav)>\s*$)', lambda m: m.group(1)+H.escape(name)+m.group(3), nav)
    return nav

def siblings(f):
    base = os.path.basename(f)
    org = base.split('-to-')[0]
    out = []
    for g in sorted(glob.glob(ROOT + '/' + org + '-to-*.html')):
        if g != f and len(out) < 6:
            n = os.path.basename(g).replace('.html','').replace('-',' ').title()
            out.append(f'<li><a href="/{os.path.basename(g)}">{n}</a></li>')
    return out

changed = {'bc':0,'faq':0,'rel':0}
files = glob.glob(ROOT + '/*-to-*.html')
for f in files:
    s = open(f, encoding='utf-8', errors='ignore').read()
    orig = s
    name = route_name(s, f)

    if 'aria-label="Breadcrumb"' not in s and BC_TPL:
        nav = make_bc(name)
        m = re.search(r'<h1', s)
        if m and nav:
            s = s[:m.start()] + nav + s[m.start():]
            changed['bc'] += 1

    if 'Other pick-ups' not in s and 'More from Rushxo' not in s and 'rx-more' not in s:
        sib = siblings(f)
        rel = ('<section class="rx-more" style="max-width:980px;margin:2rem auto;padding:0 1rem">'
               '<h2>More from Rushxo</h2><ul class="rl">'
               '<li><a href="/heathrow-airport-transfer.html">Heathrow airport transfers</a></li>'
               '<li><a href="/airport-transfers.html">UK airport transfers</a></li>'
               '<li><a href="/city-to-city-transfers.html">City to city transfers</a></li>'
               + ''.join(sib) + '</ul></section>')
        m = re.search(r'<footer', s)
        if m:
            s = s[:m.start()] + rel + s[m.start():]
            changed['rel'] += 1

    if 'FAQPage' not in s and 'How much is a taxi' not in s and 'rx-faq' not in s:
        fares = re.findall(r'£(\d{2,3})\b', s)
        q1 = ('<h3>How much is a taxi for ' + H.escape(name) + '?</h3><p>Fares are fixed and confirmed in writing '
              'before you travel' + (f', from £{min(map(int,fares))} for a saloon car' if fares else '') +
              '. The price covers the whole vehicle, not per passenger.</p>')
        q2 = ('<h3>How do I book?</h3><p>Book online, by phone or on WhatsApp. You get a named driver, '
              'flight or ship tracking where relevant, and free waiting time at pick-up.</p>')
        faq = ('<section class="rx-faq" style="max-width:980px;margin:2rem auto;padding:0 1rem">'
               '<h2>Frequently asked questions</h2>' + q1 + q2 + '</section>')
        m = re.search(r'<section class="rx-more"|<footer', s)
        if m:
            s = s[:m.start()] + faq + s[m.start():]
            changed['faq'] += 1

    if s != orig:
        open(f, 'w', encoding='utf-8').write(s)

print('files', len(files), '| breadcrumbs added', changed['bc'], '| related blocks', changed['rel'], '| faqs', changed['faq'])
