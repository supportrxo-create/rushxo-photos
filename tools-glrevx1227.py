#!/usr/bin/env python3
# glrevx1227: list direction-specific blocks in held reverse pages (text only), numbered, for rewriting.
# usage: glrevx1227.py <page.html>   -> prints  ID<TAB>heading<TAB>plain text
import re, sys, html
h = open(sys.argv[1], encoding='utf-8').read()
KEY = re.compile(r'(road out of|road into|car versus rail|demand comes from|04:00 run|pickup points across|drop-off points across|getting there|route from|on the way to|quicker than public transport|towards)', re.I)
blocks = []
for m in re.finditer(r'<section\b[^>]*>(?:(?!<section\b|</section>).)*?</section>', h, re.S):
    b = m.group(0)
    hd = re.search(r'<h2[^>]*>(.*?)</h2>', b, re.S)
    t = re.sub(r'<[^>]+>', ' ', re.sub(r'<(script|style)\b.*?</\1>', '', b, flags=re.S)); t = html.unescape(re.sub(r'\s+', ' ', t)).strip()
    hdt = html.unescape(re.sub(r'<[^>]+>', '', hd.group(1))).strip() if hd else ''
    if KEY.search(hdt) or (not hdt and KEY.search(t[:200])):
        blocks.append((m.start(), hdt, t))
for i, (pos, hd, t) in enumerate(blocks):
    print('S%d\t%s\t%s' % (i, hd, t[:1500]))
