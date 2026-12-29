#!/usr/bin/env python3
"""TOTG task #1: make static pages interactive and engaging.

For every TOTG page with a plain <h2>Questions</h2> section of h3/p pairs and
no existing <details> accordions:
  - converts the pairs into tappable accordion cards (tg-q style, TOTG-only look)
  - adds FAQPage JSON-LD built from those same visible Q/A pairs (schema always
    mirrors on-page content), only when the page has none
  - adds a small mobile-only quick-book pill linking to the page's own booking
    link, shown under 721px, when the page links to /taxionthego-booking/
Marker tgqa1229 keeps it idempotent. Undo log as usual.
"""
import os, re, sys, json, html

ROOT = '/var/www/taxionthego.co.uk'
LOG = '/root/px/totgcity1229.jsonl'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv
SKIP = {'booking-logs', 'node_modules', '.git'}

if UNDO:
    n = 0
    for line in open(LOG, encoding='utf-8'):
        try:
            r = json.loads(line)
        except Exception:
            continue
        if os.path.exists(r['p']):
            open(r['p'], 'w', encoding='utf-8').write(r['o']); n += 1
    print('reverted %d' % n); sys.exit(0)

CSS = ('<style>/*tgqa1229*/.tg-qa{margin:.4rem 0 1rem}'
       '.tg-q{border:1px solid rgba(125,125,125,.25);border-radius:12px;'
       'margin:.5rem 0;overflow:hidden;background:rgba(125,125,125,.06)}'
       '.tg-q summary{cursor:pointer;list-style:none;padding:.8rem 2.4rem .8rem .95rem;'
       'font-weight:600;position:relative;line-height:1.35}'
       '.tg-q summary::-webkit-details-marker{display:none}'
       '.tg-q summary:after{content:"+";position:absolute;right:.95rem;top:50%;'
       'transform:translateY(-54%);font-size:1.25rem;opacity:.65;transition:transform .18s}'
       '.tg-q[open] summary:after{transform:translateY(-54%) rotate(45deg)}'
       '.tg-q>div{padding:0 .95rem .85rem}.tg-q p{margin:.2rem 0 0}'
       '.tg-go{display:none}'
       '@media(max-width:720px){.tg-go{display:flex;position:fixed;right:14px;bottom:14px;'
       'z-index:60;align-items:center;gap:.45rem;padding:.75rem 1.15rem;border-radius:999px;'
       'background:#16a34a;color:#fff;font-weight:700;text-decoration:none;'
       'box-shadow:0 6px 18px rgba(0,0,0,.3);font-size:.95rem}.tg-go:active{transform:scale(.97)}}'
       '</style>')

QA_SEC = re.compile(r'<h2[^>]*>Questions</h2>([\s\S]*?)(?=<h2|<div class="tgbox"|</main|<footer)')
PAIR = re.compile(r'<h3[^>]*>([\s\S]*?)</h3>\s*<p[^>]*>([\s\S]*?)</p>')

def strip_tags(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
done = skipped = faq_added = pill_added = 0
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if f != 'index.html':
            continue
        p = os.path.join(dp, f)
        h = open(p, encoding='utf-8', errors='replace').read()
        if 'tgqa1229' in h or '<details' in h:
            skipped += 1; continue
        m = QA_SEC.search(h)
        if not m:
            skipped += 1; continue
        pairs = PAIR.findall(m.group(1))
        if not (1 <= len(pairs) <= 12):
            skipped += 1; continue
        # accordion
        acc = ['<div class="tg-qa">']
        for q, a in pairs:
            acc.append('<details class="tg-q"><summary>%s</summary><div><p>%s</p></div></details>'
                       % (q.strip(), a.strip()))
        acc.append('</div>')
        # rebuild: accordion replaces the pairs; keep any trailing non-pair bits
        tail = PAIR.sub('', m.group(1))
        new_sec = '<h2>Questions</h2>' + ''.join(acc) + tail
        out = h[:m.start()] + new_sec + h[m.end():]
        # css once, before </head>
        if '</head>' in out:
            out = out.replace('</head>', CSS + '</head>', 1)
        else:
            skipped += 1; continue
        # schema from the same visible pairs
        if 'FAQPage' not in out:
            ents = [{"@type": "Question", "name": strip_tags(html.unescape(q)),
                     "acceptedAnswer": {"@type": "Answer", "text": strip_tags(html.unescape(a))}}
                    for q, a in pairs]
            block = ('<script type="application/ld+json">'
                     + json.dumps({"@context": "https://schema.org",
                                   "@type": "FAQPage", "mainEntity": ents},
                                  ensure_ascii=False)
                     + '</script>')
            out = out.replace('</head>', block + '</head>', 1)
            faq_added += 1
        # mobile pill
        if '/taxionthego-booking/' in out and 'class="tg-go"' not in out and '</body>' in out:
            out = out.replace('</body>',
                              '<a class="tg-go" href="/taxionthego-booking/">Fixed price quote &rarr;</a></body>', 1)
            pill_added += 1
        out = out.replace('</body>', '<!--tgqa1229--></body>', 1) if '<!--tgqa1229-->' not in out else out
        if out != h:
            done += 1
            if APPLY:
                logfh.write(json.dumps({'p': p, 'o': h}) + '\n'); logfh.flush()
                open(p, 'w', encoding='utf-8').write(out)

print('%s: %d pages converted (%d schema added, %d pills), %d skipped'
      % ('APPLIED' if APPLY else 'DRY RUN', done, faq_added, pill_added, skipped))
if logfh:
    logfh.close()
