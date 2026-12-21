#!/usr/bin/env python3
"""Repair the breadcrumbs injected by template-normalize: remove where page already
had its own trail, otherwise relabel from the slug."""
import re, glob, os

ROOT = '/var/www/rushxo.co.uk'
INJ = re.compile(r'<nav class="bc" aria-label="Breadcrumb">(?:(?!</nav>).)*?(?:London borough transfers|Heathrow Airport to Barnet)(?:(?!</nav>).)*?</nav>', re.S)

def name_from_slug(f):
    n = os.path.basename(f).replace('.html', '').replace('-', ' ')
    n = re.sub(r'\b(to|and|upon|on|the)\b', lambda m: m.group(1), n.title(), flags=re.I)
    n = re.sub(r'\bTo\b', 'to', n)
    return n

removed = relabeled = 0
for f in glob.glob(ROOT + '/*-to-*.html'):
    s = open(f, encoding='utf-8', errors='ignore').read()
    m = INJ.search(s)
    if not m:
        continue
    rest = s[:m.start()] + s[m.end():]
    # does the page have its own trail elsewhere? (another breadcrumb nav, or a "Home ›" trail)
    has_own = ('aria-label="Breadcrumb"' in rest) or re.search(r'Home\s*(?:›|&rsaquo;|&gt;)', rest)
    if has_own:
        s = rest
        removed += 1
    else:
        nm = name_from_slug(f)
        nav = ('<nav class="bc" aria-label="Breadcrumb"><a href="/">Home</a> › '
               '<a href="/all-routes.html">All routes</a> › '
               '<a href="/city-to-city-transfers.html">City to city</a> › ' + nm + '</nav>')
        s = s[:m.start()] + nav + s[m.end():]
        relabeled += 1
    open(f, 'w', encoding='utf-8').write(s)

print('removed dup', removed, '| relabeled', relabeled)
