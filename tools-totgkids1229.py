#!/usr/bin/env python3
"""TOTG task #7: deepen the 62 thin hub-child pages (venues, stations,
counties, cruise) and noindex the near-empty directory letter pages.

Each thin child gets, before its footer:
  - a type-aware practical section (approved claims only: fixed fare agreed at
    booking, pre-agreed pickup point, cars for groups and luggage, flight/ship
    tracking only where airports/ports are involved)
  - a "Where we drive from here" block: the title + meta description of each
    route/borough page this page already links to (unique per page, pulled from
    the target pages themselves)
  - three accordion Q&As with matching FAQPage JSON-LD
Directory pages under 100 words on rushxo + TOTG get noindex,follow.
Marker tgkids1229; undo log as usual.
"""
import os, re, sys, json

TOTG = '/var/www/taxionthego.co.uk'
RX = '/var/www/rushxo.co.uk'
LOG = '/root/px/totgkids1229.jsonl'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv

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

def words(h):
    t = re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>', '', h)
    return len(re.sub(r'<[^>]+>', ' ', t).split())

def page_meta(path):
    try:
        h = open(path, encoding='utf-8', errors='replace').read()
    except Exception:
        return None
    t = re.search(r'<title>([^<|]*)', h)
    d = re.search(r'name="description" content="([^"]*)', h)
    return (t.group(1).strip() if t else None,
            d.group(1).strip() if d else '')

def kind_of(rel):
    if '/london-stations/' in rel: return 'station'
    if '/events-' in rel: return 'venue'
    if '/cruise-ports/' in rel: return 'port'
    if '/counties/' in rel: return 'county'
    return 'area'

INTRO = {
 'station': 'Station pickups work best with a pre-agreed meeting point &mdash; a forecourt, a named entrance or a short-stay bay &mdash; so you are not circling while the driver waits somewhere else. The fare is fixed when you book, the price covers the whole car, and cars for groups and luggage are available.',
 'venue': 'Event-day traffic and road closures make kerbside guesswork miserable, so we agree the exact pickup point with you in advance &mdash; usually a side street or landmark a short walk from the exits. Your fare is fixed when you book, so the price does not move with the crowds, and larger cars for groups are available.',
 'port': 'For sailings we track your ship, so a late docking moves the pickup rather than costing you the car, and the driver can meet you with a name board. The fare is agreed when you book and covers the whole car, with room for cruise luggage.',
 'county': 'We cover this county with pre-booked, fixed-fare private hire: door-to-door pickups, airport and port runs with flight and ship tracking, and cars for groups and luggage. The price is agreed when you book.',
 'area': 'Pre-booked private hire with the fare agreed at booking: door-to-door pickups, airport runs with flight tracking, and cars sized for groups and luggage.',
}

QA = {
 'station': [('Where exactly will the driver meet me?', 'At a point agreed when you book &mdash; a forecourt, entrance or short-stay bay &mdash; so you know where to walk the moment you arrive.'),
             ('Is the price fixed?', 'Yes. The fare is agreed when you book and covers the whole car, not each seat.'),
             ('Can you take a group with luggage?', 'Yes &mdash; tell us the party size and bags when booking and a larger car is arranged.')],
 'venue': [('How do pickups work after an event?', 'We agree a pickup point with you in advance, usually a short walk from the exits, away from the worst closures.'),
           ('Will the fare surge on event days?', 'No. The fare is fixed when you book &mdash; busy nights cost the same as quiet ones.'),
           ('Can a group travel together?', 'Yes, cars for groups and luggage are available; give your party size when booking.')],
 'port': [('What if the ship docks late?', 'We track your ship, so the pickup moves with it at no extra charge.'),
          ('Will the driver meet us inside the terminal?', 'Meet and greet with a name board can be arranged; kerbside pickup is also available.'),
          ('Is there room for cruise luggage?', 'Yes &mdash; say how many cases when you book and the right size of car is arranged.')],
 'county': [('Do you cover the whole county?', 'Yes &mdash; pickups are door-to-door anywhere in the county, pre-booked with a fixed fare.'),
            ('Is the fare fixed?', 'Yes. The fare is agreed when you book and that is what you pay.'),
            ('Do you do airport runs from here?', 'Yes &mdash; airport transfers with flight tracking and meet and greet are the core of what we do.')],
}
QA['area'] = QA['county']

CSS_NEEDED = 'tgqa1229'

def enrich(path, rel, h):
    kind = kind_of(rel)
    base = os.path.dirname(path)
    # linked internal pages -> unique link block
    hrefs = []
    for m in re.finditer(r'href="(/(?:routes|boroughs|cities|counties)/[a-z0-9-]+/)"', h):
        u = m.group(1)
        if u not in hrefs:
            hrefs.append(u)
    items = []
    for u in hrefs[:10]:
        pm = page_meta(os.path.join(TOTG, u.strip('/'), 'index.html'))
        if pm and pm[0]:
            items.append('<li><a href="%s">%s</a>%s</li>'
                         % (u, pm[0], (' &mdash; ' + pm[1]) if pm[1] else ''))
    linkblock = ('<h2>Where we drive from here</h2><ul class="tgkids">%s</ul>' % ''.join(items)) if len(items) >= 2 else ''
    qa = QA[kind]
    qa_html = '<div class="tg-qa">' + ''.join(
        '<details class="tg-q"><summary>%s</summary><div><p>%s</p></div></details>' % (q, a)
        for q, a in qa) + '</div>'
    sec = ('<section class="tgkids1229"><h2>How it works here</h2><p>%s</p>%s'
           '<h2>Questions</h2>%s</section>' % (INTRO[kind], linkblock, qa_html))
    if '<footer' in h:
        out = h.replace('<footer', sec + '<footer', 1)
    elif '</main>' in h:
        out = h.replace('</main>', sec + '</main>', 1)
    else:
        return None
    if 'FAQPage' not in out:
        ents = [{"@type": "Question", "name": re.sub(r'&\w+;', ' ', q),
                 "acceptedAnswer": {"@type": "Answer", "text": re.sub(r'&\w+;', ' ', a)}}
                for q, a in qa]
        out = out.replace('</head>', '<script type="application/ld+json">%s</script></head>'
                          % json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
                                        "mainEntity": ents}, ensure_ascii=False), 1)
    if CSS_NEEDED not in out:
        out = out.replace('</head>', '<style>/*tgqa1229*/.tg-qa{margin:.4rem 0 1rem}.tg-q{border:1px solid rgba(125,125,125,.25);border-radius:12px;margin:.5rem 0;overflow:hidden;background:rgba(125,125,125,.06)}.tg-q summary{cursor:pointer;list-style:none;padding:.8rem 2.4rem .8rem .95rem;font-weight:600;position:relative;line-height:1.35}.tg-q summary::-webkit-details-marker{display:none}.tg-q summary:after{content:"+";position:absolute;right:.95rem;top:50%;transform:translateY(-54%);font-size:1.25rem;opacity:.65;transition:transform .18s}.tg-q[open] summary:after{transform:translateY(-54%) rotate(45deg)}.tg-q>div{padding:0 .95rem .85rem}.tg-q p{margin:.2rem 0 0}</style></head>', 1)
    return out

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
deep = noidx = skipped = 0
# 1) deepen TOTG thin non-directory pages
for dp, dn, fn in os.walk(TOTG):
    dn[:] = [d for d in dn if d not in ('booking-logs', 'node_modules', '.git')]
    for f in fn:
        if f != 'index.html':
            continue
        p = os.path.join(dp, f)
        rel = p[len(TOTG):]
        if '/directory' in rel or rel == '/index.html':
            continue
        h = open(p, encoding='utf-8', errors='replace').read()
        if 'noindex' in h[:3000] or 'tgkids1229' in h or words(h) >= 250:
            continue
        out = enrich(p, rel, h)
        if out and out != h:
            deep += 1
            if APPLY:
                logfh.write(json.dumps({'p': p, 'o': h}) + '\n'); logfh.flush()
                open(p, 'w', encoding='utf-8').write(out)
        else:
            skipped += 1
# 2) noindex,follow tiny directory pages on both sites
for root in (TOTG, RX):
    for f in os.listdir(root):
        if not (f.startswith('directory') and f.endswith('.html')):
            continue
        p = os.path.join(root, f)
        h = open(p, encoding='utf-8', errors='replace').read()
        if 'noindex' in h[:3000] or words(h) >= 100:
            continue
        if '</head>' not in h:
            continue
        out = h.replace('</head>', '<meta name="robots" content="noindex,follow"></head>', 1)
        noidx += 1
        if APPLY:
            logfh.write(json.dumps({'p': p, 'o': h}) + '\n'); logfh.flush()
            open(p, 'w', encoding='utf-8').write(out)

print('%s: %d pages deepened, %d directories noindexed, %d skipped'
      % ('APPLIED' if APPLY else 'DRY RUN', deep, noidx, skipped))
if logfh:
    logfh.close()
