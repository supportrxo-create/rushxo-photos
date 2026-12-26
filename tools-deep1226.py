#!/usr/bin/env python3
"""Inject DeepSeek corridor route-knowledge blocks into reskinned route pages.

Corridor = area (richmond/luton/gatwick) x destination category. The block holds a
~120-word drive guide and one corridor FAQ, inserted before the enrich1225 section
(or before </body>). Pages whose route doesn't touch a known area origin or a
classified destination are skipped. Marker deep1226 guards reruns.
--apply writes; default dry.
"""
import sys, os, re, glob, json, html as H

APPLY = '--apply' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
DEEP = json.load(open(os.path.join(HERE, 'data-deep1226.json'), encoding='utf-8'))
RSK = '<!--reskin1225-->'
MARK = '<!--deep1226-->'

AIRPORTS = {'heathrow-airport','gatwick-airport','luton-airport','stansted-airport','london-city-airport','southend-airport','heathrow','gatwick','stansted','london-city','southend'}
PORTS = {'southampton-cruise-port','dover-cruise-port','portsmouth-port','tilbury-cruise-terminal','harwich-port'}
STATIONS = {'kings-cross-station','st-pancras-international','paddington-station','waterloo-station','victoria-station','euston-station','liverpool-street-station','clapham-junction'}
VENUES = {'wembley-stadium','twickenham-stadium','the-o2-arena','excel-london','olympia-london','wimbledon-tennis','ascot-racecourse','sandown-park','hampton-court-palace'}
KENT = {'dartford','gravesend','maidstone','folkestone','ashford-kent','tonbridge','tunbridge-wells','sevenoaks','rochester','chatham','gillingham-kent','margate','ramsgate','deal','whitstable','faversham','sittingbourne','swanley','orpington'}
SE = {'woolwich','eltham','blackheath','catford','deptford','peckham','camberwell','bermondsey','new-cross','brockley','forest-hill','sydenham','crystal-palace','beckenham','chislehurst','thamesmead','abbey-wood','plumstead'}
BOROUGHS = {'westminster','city-of-london','camden','islington','hackney','tower-hamlets','greenwich','lewisham','southwark','lambeth','kensington-and-chelsea','merton','sutton','croydon','bromley','bexley','newham','redbridge','waltham-forest','haringey','enfield','barnet','harrow','brent','hillingdon','havering','barking-and-dagenham'}
COUNTIES = {'surrey','kent','essex','hampshire','berkshire','buckinghamshire','hertfordshire','oxfordshire','west-sussex','east-sussex','oxford','cambridge','brighton','bath','bristol','birmingham','reading','guildford','winchester','canterbury','southampton','portsmouth','bournemouth','milton-keynes','windsor','st-albans'}

def cat_of(slug):
    if slug in AIRPORTS: return 'airports'
    if slug in PORTS: return 'cruise-ports'
    if slug in STATIONS: return 'stations'
    if slug in VENUES: return 'venues'
    if slug in KENT: return 'kent'
    if slug in SE: return 'se-london'
    if slug in BOROUGHS: return 'boroughs'
    if slug in COUNTIES: return 'counties'
    return None

RICHMOND_O = {'richmond','twickenham','teddington','kingston-upon-thames','hampton','hampton-court','surbiton','new-malden','wimbledon','putney','barnes','east-sheen','kew','mortlake','brentford','isleworth','hounslow','feltham','chiswick','ealing','acton','hammersmith','fulham','wandsworth','sunbury-on-thames','walton-on-thames','weybridge','esher','staines-upon-thames'}
LUTON_O = {'luton','dunstable','harpenden','hitchin','letchworth','stevenage','welwyn-garden-city','hemel-hempstead','leighton-buzzard','ampthill','flitwick','berkhamsted','hatfield','potters-bar','watford','bushey','bedford','st-albans'}
GATWICK_O = {'crawley','horley','redhill','reigate','east-grinstead','haywards-heath','horsham','dorking','oxted','caterham','godstone','lingfield','burgess-hill','copthorne'}

SITES = [
 ('glt', '/docker/getlondontransfer/html', True, 'richmond', '#d4a259'),
 ('hlt', '/docker/heathrowlicensedtaxis/html', False, 'richmond', '#e0b15c'),
 ('lt247', '/docker/lutontaxi247/html', False, 'luton', '#f0c040'),
 ('ltt', '/docker/lutontaxitransfers/html', False, 'luton', '#e8b830'),
 ('gat', '/docker/gatwick-airporttaxis/site', False, 'gatwick', '#4da6ff'),
]
AREA_O = {'richmond': RICHMOND_O, 'luton': LUTON_O, 'gatwick': GATWICK_O}

total = 0
for site, root, flat, area, accent in SITES:
    origins = AREA_O[area]
    files = glob.glob(root + ('/*-to-*.html' if flat else '/*-to-*/index.html'))
    done = 0; skip = 0
    for f in files:
        txt = open(f, encoding='utf-8', errors='replace').read()
        if RSK not in txt or MARK in txt:
            skip += 1; continue
        sl = os.path.basename(f)[:-5] if flat else os.path.basename(os.path.dirname(f))
        m = re.match(r'(.+?)-to-(.+?)(?:-taxi|-transfer)?$', sl)
        if not m: continue
        a, b = m.group(1), m.group(2)
        # The non-origin side decides the category; either side may be the area origin.
        if a in origins: other = b
        elif b in origins: other = a
        else:
            skip += 1; continue
        cat = cat_of(other)
        if not cat:
            skip += 1; continue
        key = '%s-%s' % (area, cat)
        d = DEEP.get(key)
        if not d:
            skip += 1; continue
        block = ('%s<section style="max-width:900px;margin:1.3rem auto;padding:0 1.3rem;line-height:1.6">'
                 '<h2 style="color:%s;font-size:1.12rem">Route knowledge from your driver</h2>'
                 '<p>%s</p>'
                 '<details style="background:rgba(127,127,127,.12);border-radius:10px;margin:.45rem 0;padding:.55rem .9rem">'
                 '<summary style="cursor:pointer;font-weight:700">%s</summary><p>%s</p></details>'
                 '</section>') % (MARK, accent, H.escape(d['guide']), H.escape(d['faq_q']), H.escape(d['faq_a']))
        if '<!--enrich1225-->' in txt:
            txt = txt.replace('<!--enrich1225-->', block + '<!--enrich1225-->', 1)
        elif '</body>' in txt:
            txt = txt.replace('</body>', block + '</body>', 1)
        else:
            skip += 1; continue
        if APPLY:
            open(f, 'w', encoding='utf-8').write(txt)
        done += 1
    total += done
    print('%s: injected=%d skipped=%d of %d' % (site, done, skip, len(files)))
print('DEEP1226 %s total=%d' % ('APPLIED' if APPLY else 'DRY', total))
