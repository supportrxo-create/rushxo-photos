#!/usr/bin/env python3
"""orig10: same 10x sections for ORIGINAL (non-generated) route pages.
Was deep10: add the 10x place-profile sections (DeepSeek, /root/px/place-profiles.json)
into the existing rx1226 route block on HLT, LT247, LTT and GAT, using plain h2/p/ul/details
so each site's own rx1226 styling applies. Adds no prices, no phone numbers.
Usage: python3 deep10.py --site=hlt|lt247|ltt|gat [--only=path1,path2] [--apply]
Backups: /root/px/deep10/<site>/
"""
import os, re, sys, json, shutil, html as H

SITES = {'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html', 'lt247': '/docker/lutontaxi247/html',
         'ltt': '/docker/lutontaxitransfers/html', 'gat': '/docker/gatwick-airporttaxis/site'}
ARGS = dict(a[2:].split('=', 1) if '=' in a else (a[2:], '1') for a in sys.argv[1:] if a.startswith('--'))
SITE = ARGS.get('site'); APPLY = 'apply' in ARGS
ONLY = set(ARGS['only'].split(',')) if 'only' in ARGS else None
ROOT = SITES[SITE]; BAK = '/root/px/orig10/' + SITE
MARK = '<!--orig10-->'
PROF = json.load(open('/root/px/place-profiles.json', encoding='utf-8'))
ALIAS = {'heathrow': 'heathrow-airport', 'gatwick': 'gatwick-airport', 'luton': 'luton', 'stansted': 'stansted-airport',
         'london-city': 'london-city-airport', 'the-o2': 'the-o2-arena', 'o2-arena': 'the-o2-arena', 'excel': 'excel-london',
         'kings-cross': 'kings-cross-station', 'st-pancras': 'st-pancras-international', 'southampton-cruise-terminal': 'southampton-cruise-port',
         'dover': 'dover-cruise-port', 'tilbury': 'tilbury-cruise-terminal', 'wembley': 'wembley-stadium', 'twickenham-rugby-stadium': 'twickenham-stadium',
         'kingston': 'kingston-upon-thames', 'staines': 'staines-upon-thames', 'sunbury': 'sunbury-on-thames', 'walton': 'walton-on-thames',
         'southend': 'southend-airport', 'harwich': 'harwich-port', 'portsmouth-international-port': 'portsmouth-port', 'gillingham': 'gillingham-kent',
         'ashford': 'ashford-kent', 'victoria': 'victoria-station', 'paddington': 'paddington-station', 'waterloo': 'waterloo-station',
         'euston': 'euston-station', 'liverpool-street': 'liverpool-street-station',
         'london-bridge': 'london-bridge-station', 'marylebone': 'marylebone-station', 'fenchurch-street': 'fenchurch-street-station',
         'charing-cross': 'charing-cross-station', 'cannon-street': 'cannon-street-station', 'angel': 'angel-islington',
         'elephant-castle': 'elephant-and-castle', 'hammersmith-and-fulham': 'hammersmith', 'kensington': 'kensington-and-chelsea',
         'chelsea': 'kensington-and-chelsea', 'portsmouth-cruise-terminal': 'portsmouth-cruise-port', 'bst-hyde-park': 'hyde-park',
         'paris-orly': 'paris-orly-airport', 'orly': 'paris-orly-airport', 'stoke-on-trent': 'stoke-on-trent',
         'london': 'central-london', 'warner-bros-studio-tour-london': 'warner-bros-studio-tour', 'thorpe-park-resort': 'thorpe-park',
         'legoland-windsor-resort': 'legoland-windsor', 'gtech-community-stadium': 'gtech-brentford', 'crystal-palace-park-and-national-sports-centre': 'crystal-palace',
         'sandown-park-racecourse': 'sandown-park', 'highclere-castle': 'highclere', 'silverstone-circuit': 'silverstone', 'cheltenham-racecourse': 'cheltenham',
         'harrods-and-knightsbridge': 'knightsbridge', 'the-valley': 'the-valley-charlton', 'paris-cdg': 'paris-cdg-airport', 'cdg': 'paris-cdg-airport',
         'tunbridge-wells-kent': 'tunbridge-wells', 'camden-market': 'camden-town', 'kempton-park': 'kempton-park-racecourse',
         'allianz-stadium-twickenham': 'twickenham-stadium', 'the-shard-and-london-bridge': 'london-bridge-station', 'luton-town-centre-and-luton-station': 'luton',
         'harwich-cruise': 'harwich-cruise-terminal', 'harwich-cruise-port': 'harwich-cruise-terminal', 'dover-cruise': 'dover-cruise-port',
         'portsmouth-cruise': 'portsmouth-cruise-port', 'southampton-cruise': 'southampton-cruise-port', 'liverpool-st': 'liverpool-street-station',
         'stratford-int': 'stratford-international', 'heathrow-terminal-5': 'heathrow-airport', 'tottenham-stadium': 'tottenham-hotspur-stadium',
         'windsor-castle': 'windsor', 'all-england-tennis': 'wimbledon-championships', 'city-centre': 'central-london',
         'westminster-abbey-and-big-ben': 'westminster-abbey', 'newmarket-racecourses': 'newmarket-racecourse', 'lse': 'london-school-of-economics',
         'royal-holloway-university-of-london': 'royal-holloway', 'looe-cornwall': 'looe', 'lord': 'lords-cricket-ground', 'st-paul': 'st-pauls-cathedral',
         'windsor-and-windsor-castle': 'windsor', 'schiphol': 'amsterdam-schiphol-airport', 'mxp': 'milan-malpensa-airport', 'muc': 'munich-airport',
         'fra': 'frankfurt-airport', 'dub': 'dublin-airport', 'the-london-stadium': 'london-stadium', 'west-end-theatres': 'west-end-theatres',
         'the-british-museum': 'british-museum', 'stansted-airport-from-epping': 'stansted-airport', 'cdg-executive': 'paris-cdg-airport',
         'amsterdam': 'amsterdam-schiphol-airport', 'munich': 'munich-airport', 'frankfurt': 'frankfurt-airport', 'dublin': 'dublin-airport',
         'milan': 'milan-malpensa-airport', 'madrid': 'madrid-barajas-airport', 'mad': 'madrid-barajas-airport'}

def slugify(n):
    n = re.sub(r'\s*\([^)]*\)', '', H.unescape(n))
    s = re.sub(r'[^a-z0-9]+', '-', n.lower().replace("'", '').replace('&', 'and')).strip('-')
    if s in PROF: return s
    for k in (s, re.sub(r'-(airport|station|taxi|town|centre|city)$', '', s), s.replace('-airport', '')):
        if k in ALIAS: return ALIAS[k]
        if k in PROF: return k
    return None


BADRX = re.compile(r'\+44\s?\d|£|\b0\d{3} ?\d{3} ?\d{4}')
def clean(v):
    if isinstance(v, dict): return {k: clean(x) for k, x in v.items()}
    if isinstance(v, list):
        out = [clean(x) for x in v]
        return [x for x in out if x not in ('', [], None) and not (isinstance(x, list) and len(x) < 2 and v and isinstance(v[0], list))]
    if isinstance(v, str) and BADRX.search(v):
        return ' '.join(x for x in re.split(r'(?<=[.!?])\s+', v) if not BADRX.search(x))
    return v


AIRWORDS = ('airport', 'terminal')
def design_sections(o, dd, po, pd, oslug='', h='h2', wrap=lambda s: s):
    e = H.escape
    out = []
    def sec(title, body): out.append(wrap('<%s>%s</%s>%s' % (h, title, h, body)))
    def ul(xs): return '<ul>%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in xs if isinstance(x, str))
    def place(n, p_, side, slug):
        if p_.get('overview'): sec('About %s' % e(n), ''.join('<p>%s</p>' % e(p_[k]) for k in ('overview', 'history', 'character') if p_.get(k)))
        if p_.get('transport'): sec('Getting around %s' % e(n), '<p>%s</p>' % e(p_['transport']))
        if side == 'o' and p_.get('pickups'):
            pk = [x for x in p_['pickups'] if isinstance(x, str) and ('airport' in slug or not any(w in x.lower() for w in AIRWORDS))]
            if pk: sec('Pickup points in %s' % e(n), ul(pk))
        if side == 'd' and p_.get('dropoffs'): sec('Drop-off points at %s' % e(n), ul(p_['dropoffs']))
        if side == 'd' and p_.get('landmarks'): sec('Popular places in %s' % e(n), ul(p_['landmarks']))
        for k, t in (('hotels', 'Hotels in %s we serve'), ('healthcare', 'Hospitals and clinics near %s'), ('education', 'Schools and universities in %s'), ('shopping', 'Shopping in %s')):
            if p_.get(k): sec(t % e(n), ul(p_[k]))
        if p_.get('events'): sec('Events and busy days in %s' % e(n), '<p>%s</p>' % e(p_['events']))
        if p_.get('airport_notes'): sec('Airport runs from %s' % e(n), '<p>%s</p>' % e(p_['airport_notes']))
        if p_.get('parking'): sec('Parking and waiting in %s' % e(n), '<p>%s</p>' % e(p_['parking']))
        if p_.get('local_tips'): sec('Local tips for %s' % e(n), ul(p_['local_tips']))
    place(o, po, 'o', oslug); place(dd, pd, 'd', '')
    tm = ''.join('<p><strong>%s:</strong> %s</p>' % (e(n), e(p_['timing'])) for n, p_ in ((o, po), (dd, pd)) if p_.get('timing'))
    if tm: sec('Best times to travel', tm)
    ac = ''.join('<p><strong>%s:</strong> %s</p>' % (e(n), e(p_['access'])) for n, p_ in ((o, po), (dd, pd)) if p_.get('access'))
    if ac: sec('Accessibility and stopping rules', ac)
    if po.get('luggage'): sec('Luggage and vehicle advice', '<p>%s</p>' % e(po['luggage']))
    faqs = [qa for p_ in (po, pd) for qa in p_.get('faqs', []) if len(qa) == 2]
    if faqs: sec('Frequently asked questions', ''.join('<h3>%s</h3><p>%s</p>' % (e(q), e(a)) for q, a in faqs))
    return out, faqs


def add_faq_ld(page, faqs):
    m = re.search(r'(<script[^>]*ld\+json[^>]*>)(\s*\{[^<]*?"FAQPage".*?)(</script>)', page, re.S)
    if not m:
        ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": []}
        pre, post = None, None
    else:
        try: ld = json.loads(m.group(2))
        except Exception: return page
    ents = ld.setdefault('mainEntity', [])
    have = {x.get('name') for x in ents if isinstance(x, dict)}
    for q, a in faqs:
        if q not in have: ents.append({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}})
    js = json.dumps(ld, ensure_ascii=False)
    if m: return page[:m.start(2)] + js + page[m.end(2):]
    return page.replace('</head>', '<script type="application/ld+json">%s</script></head>' % js, 1)


GEN = ('class="rx1226"', 'native1226', 'hltnative1226', '<!--deep10-->')
CSS = '<style>.o10{max-width:1100px;margin:0 auto;padding:8px 20px}.o10 h2{margin:28px 0 10px}.o10 ul{padding-left:20px}.o10 li{margin:4px 0}.o10 h3{font-size:1.05em;margin:16px 0 4px}</style>'
def hltwrap():
    n = [0]
    def w(s):
        m = re.match(r'<h2>(.*?)</h2>(.*)', s, re.S); n[0] += 1
        return '<section class="px%s"><div class="g"><div class="hd2"><h2>%s</h2></div><div class="ct">%s</div></div></section>' % (' m' if n[0] % 2 else '', m.group(1), m.group(2))
    return w
SPOT = re.compile(r'<(?:h2|section|div)[^>]*>\s*(?:<[^>]+>\s*)*(?:Frequently|FAQ|Your questions|Common questions|Related (?:routes|pages|journeys)|More routes)', re.I)
def main():
    done = skip = miss = 0
    for dp, dn, fn in os.walk(ROOT):
        if any(x in dp for x in ('/blog', '/assets', '/img', '/images', '/hlt-assets', '/wp-')): continue
        for f in fn:
            if not f.endswith('.html') or '.bak' in f: continue
            p = os.path.join(dp, f); rel = os.path.relpath(p, ROOT)
            if ONLY and rel not in ONLY: continue
            if re.search(r'(taxis-from-|-area-taxis|/areas?/|hub)', rel): continue
            t = open(p, encoding='utf-8', errors='replace').read()
            if any(g in t for g in GEN) or MARK in t: skip += 1; continue
            mh = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
            h1 = re.sub(r'<[^>]+>', ' ', mh.group(1)) if mh else ''
            h1 = re.sub(r'\s+', ' ', H.unescape(h1)).strip()
            if re.match(r'(Taxis?|Cabs?) (from|in) ', h1): continue
            mm = re.match(r'(.+?) to (.+?)(?: Taxi| Transfer| Cab| Minicab| taxi| transfer| Airport Taxi|$)', h1)
            if mm:
                o, dd = mm.group(1).strip(), re.sub(r'\s*[\u2014|:-].*$', '', mm.group(2)).strip()
            else:
                base = os.path.basename(dp) if f == 'index.html' else f[:-5]
                mp = re.match(r'(.+?)-to-(.+?)(?:-(?:airport-)?(?:taxi|taxis|transfer|transfers|cab|minicab))?$', base)
                if not mp: continue
                o, dd = (mp.group(1).replace('-', ' ').title(), mp.group(2).replace('-', ' ').title())
            dd = re.sub(r',?\s+from (?:every pickup point|the Airport)\s*$', '', dd).rstrip('?').strip()
            dd = re.sub(r'^and from\s+', '', dd, flags=re.I); o = re.sub(r'\s+airport transfers?$', '', o, flags=re.I)
            po, pd = clean(PROF.get(slugify(o) or '', {})), clean(PROF.get(slugify(dd) or '', {}))
            if po and slugify(o) == slugify(dd): po = {}
            if not po and not pd: miss += 1; print('NOPROF', rel, o, '|', dd); continue
            hlt = SITE == 'hlt' and 'class="hd2"' in t
            out, faqs = design_sections(o, dd, po, pd, slugify(o) or '', wrap=hltwrap() if hlt else (lambda s: s))
            block = MARK + (''.join(out) if hlt else CSS + '<section class="o10">' + ''.join(out) + '</section>')
            if re.search(r'\+44\s?\d|£\d|\b0\d{3} ?\d{3} ?\d{4}', block): miss += 1; print('UNSAFE', rel); continue
            b0 = mh.end() if mh else 0
            m = SPOT.search(t, b0)
            if m:
                i = m.start()
                # if inside a container, insert plain (container already constrains width)
            else:
                i = -1
                for pat in ('</main>', '<footer', '<div class="footer', '</body>'):
                    i = t.find(pat, b0)
                    if i >= 0: break
                if i < 0: miss += 1; print('NOSPOT', rel); continue
            page = add_faq_ld(t[:i] + block + t[i:], faqs)
            if APPLY:
                bp = os.path.join(BAK, rel); os.makedirs(os.path.dirname(bp), exist_ok=True)
                if not os.path.exists(bp): shutil.copy2(p, bp)
                open(p, 'w', encoding='utf-8').write(page)
            done += 1
            if ONLY: print('BUILT', rel, o, '|', dd, 'o' if po else '-', 'd' if pd else '-', len(t), '->', len(page))
    print('orig10 %s: built=%d skipped=%d miss=%d %s' % (SITE, done, skip, miss, 'APPLIED' if APPLY else 'DRY'))

main()
