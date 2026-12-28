#!/usr/bin/env python3
"""rushxo + GLT: reduce brand-confusion risk on hotel-named pages, and noindex admin pages.

Findings this is based on (measured, not assumed):
  - 0 hotel logos/images used anywhere
  - 0 affiliation/endorsement claims (only 'TfL-approved' = Rushxo's own licence)
  - route-style titles ("Gatwick Airport to The Ritz London Taxi") = descriptive, LEFT ALONE
  - brand-style titles ("Claridges Taxi Transfers") = read as a branded service, RETITLED

Changes, both reversible via --undo:
  1. admin*.html without a noindex robots meta -> add one
  2. brand-style hotel titles/H1 -> "Taxi Transfers to <Hotel>" (destination, not brand)
  3. all hotel-named pages -> one-line independence note in the footer
"""
import os, re, sys, json

SITES = {
    'rushxo': '/var/www/rushxo.co.uk',
    'glt': '/docker/getlondontransfer/html',
}
LOG = '/root/px/rxhotel1228.json'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv

HOTELS = r'(claridge|corinthia|savoy|ritz|dorchester|shangri|mandarin oriental|langham|connaught|waldorf|rosewood|bulgari|peninsula|nobu|intercontinental|doubletree|hilton|marriott|hyatt|sheraton)'
FOOT = '<p class="co">Rushxo is a TfL-approved private hire operator.</p>'
NOTE = ('<p class="co" style="opacity:.75;font-size:.9em">Independent private hire operator. '
        'Hotel and venue names are used only to describe destinations we drive to; '
        'we are not affiliated with, endorsed by or acting for them.</p>')
ROBOTS = '<meta name="robots" content="noindex,nofollow">'

# "<Hotel> Taxi Transfers"/"<Hotel> Transfers"/"<Hotel> Airport Transfers" -> "Taxi Transfers to <Hotel>"
BRAND = re.compile(r'^(?P<h>[A-Z][A-Za-z0-9\'’&\-. ]{2,60}?)\s+(?P<k>Taxi Transfers|Airport Transfers|Transfers)\b', re.U)

def htmls(root):
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in ('booking-logs', '_backup_promo', 'node_modules', '.git')]
        for f in fn:
            if f.endswith('.html'):
                yield os.path.join(dp, f)

if UNDO:
    if not os.path.exists(LOG):
        print('no log'); sys.exit(1)
    for path, orig in json.load(open(LOG)).items():
        if os.path.exists(path):
            open(path, 'w', encoding='utf-8').write(orig)
    print('reverted')
    sys.exit(0)

orig_map, n_robots, n_title, n_note = {}, 0, 0, 0
for site, root in SITES.items():
    if not os.path.isdir(root):
        print('skip (missing): %s' % root); continue
    for path in htmls(root):
        base = os.path.basename(path)
        try:
            h = open(path, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        before = h

        # 1. admin pages -> noindex
        if base.startswith('admin') and 'noindex' not in h.lower():
            if '</head>' in h:
                h = h.replace('</head>', '  ' + ROBOTS + '\n</head>', 1)
                n_robots += 1

        # 2 + 3. hotel-named pages only
        elif re.search(HOTELS, base, re.I):
            m = re.search(r'<title>([^<]*)</title>', h)
            if m:
                t = m.group(1)
                head = t.split('|')[0].strip()
                bm = BRAND.match(head)
                # only retitle brand-style; a route title starts with an airport/station name
                if bm and not re.match(r'^(Gatwick|Heathrow|Stansted|Luton|London City|Southend|The .+ to )', head):
                    hotel = bm.group('h').strip()
                    new_head = 'Taxi Transfers to %s' % hotel
                    h = h.replace('<title>%s</title>' % t,
                                  '<title>%s</title>' % t.replace(head, new_head, 1), 1)
                    h = re.sub(r'(<h1[^>]*>)\s*' + re.escape(head),
                               lambda mm: mm.group(1) + new_head, h, count=1)
                    n_title += 1
            if FOOT in h and 'not affiliated with' not in h:
                h = h.replace(FOOT, FOOT + '\n' + NOTE, 1)
                n_note += 1

        if h != before:
            orig_map[path] = before
            if APPLY:
                open(path, 'w', encoding='utf-8').write(h)

print('%s' % ('APPLIED' if APPLY else 'DRY RUN'))
print('  admin pages noindexed      : %d' % n_robots)
print('  brand-style titles rewritten: %d' % n_title)
print('  independence notes added    : %d' % n_note)
print('  files touched               : %d' % len(orig_map))
if APPLY:
    os.makedirs('/root/px', exist_ok=True)
    json.dump(orig_map, open(LOG, 'w'))
    print('  undo log: %s' % LOG)
