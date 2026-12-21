#!/usr/bin/env python3
"""Regroup rushxo city-to-city hub by county, with area photos from /photos/."""
import re, os, shutil, time

HUB = '/var/www/rushxo.co.uk/city-to-city-transfers.html'
PHOTOS = '/var/www/rushxo.co.uk/photos'

LONDON = set('''acton aldgate angel balham barbican barking barnet battersea bayswater beckenham bermondsey
bethnal-green bexley bexleyheath blackfriars blackheath bloomsbury brentford brixton bromley camden canary-wharf
catford charing-cross chelsea chingford chiswick city-of-london clapham covent-garden cricklewood croydon
crystal-palace dagenham dalston deptford dulwich ealing earls-court east-ham edgware edmonton elephant eltham
enfield euston finchley finsbury finsbury-park forest-gate fulham greenwich hackney hammersmith hampstead
haringey harrow havering hayes hendon highbury highgate holborn holloway hornchurch hounslow ilford islington
kennington kensington kentish-town kilburn kings-cross kingston lambeth lewisham leyton leytonstone limehouse
london-bridge maida-vale marylebone mayfair merton mile-end mill-hill millwall mitcham morden muswell-hill
new-cross newham nine-elms notting-hill orpington paddington peckham pimlico plaistow poplar purley putney
redbridge richmond romford rotherhithe shadwell shepherds-bush shoreditch sidcup silvertown soho southall
southgate southwark st-johns-wood stepney stockwell stoke-newington stratford streatham surbiton sutton
sydenham teddington tooting tottenham tower-hamlets twickenham upminster uxbridge vauxhall victoria walthamstow
wandsworth wanstead wapping waterloo wembley west-ham westminster whitechapel willesden wimbledon wood-green
woodford woolwich alexandra-palace south-norwood hyde-park barking-and-dagenham hammersmith-and-fulham
kensington-and-chelsea kingston-upon-thames richmond-upon-thames waltham-forest tower hillingdon'''.split())

COUNTIES = {
 'Bedfordshire': 'bedford luton dunstable leighton-buzzard biggleswade',
 'Berkshire': 'reading slough windsor maidenhead bracknell newbury wokingham ascot eton',
 'Buckinghamshire': 'milton-keynes aylesbury high-wycombe wycombe amersham beaconsfield marlow buckingham adams-park',
 'Cambridgeshire': 'cambridge peterborough ely huntingdon st-neots',
 'Essex': 'chelmsford colchester southend basildon brentwood harlow grays wickford braintree loughton epping billericay witham clacton maldon saffron-walden tilbury rayleigh chigwell buckhurst-hill waltham-abbey ongar stansted thurrock canvey wivenhoe frinton harwich',
 'Hertfordshire': 'watford st-albans hemel stevenage hertford welwyn hatfield hitchin letchworth bishops-stortford borehamwood cheshunt hoddesdon ware rickmansworth royston potters-bar berkhamsted tring harpenden bushey radlett elstree broxbourne waltham-cross',
 'Kent': 'maidstone canterbury dover folkestone ashford dartford gravesend rochester chatham gillingham sittingbourne faversham margate ramsgate broadstairs whitstable herne-bay tunbridge-wells tonbridge sevenoaks swanley brands-hatch deal sandwich hythe west-malling kings-hill snodland aylesford edenbridge westerham ebbsfleet greenhithe swanscombe',
 'Surrey': 'guildford woking epsom staines esher weybridge walton cobham leatherhead dorking reigate redhill camberley farnham godalming haslemere caterham oxted banstead chertsey addlestone virginia-water egham ashtead horley sunbury shepperton',
 'East Sussex': 'brighton hove eastbourne hastings lewes bexhill seaford crowborough uckfield',
 'West Sussex': 'crawley horsham worthing chichester bognor east-grinstead haywards-heath burgess-hill littlehampton shoreham gatwick',
 'Hampshire': 'southampton portsmouth winchester basingstoke farnborough aldershot fleet eastleigh fareham gosport andover petersfield',
 'Oxfordshire': 'oxford banbury bicester abingdon didcot witney thame henley',
 'Northamptonshire': 'northampton kettering corby wellingborough daventry silverstone',
 'Suffolk': 'ipswich bury-st-edmunds felixstowe lowestoft portman-road',
 'Norfolk': 'norwich kings-lynn great-yarmouth',
 'Wiltshire': 'swindon salisbury chippenham marlborough',
 'Gloucestershire': 'cheltenham gloucester cirencester',
 'Somerset & Bristol': 'bath bristol taunton weston',
 'Dorset': 'bournemouth poole dorchester weymouth',
 'Devon': 'exeter plymouth torquay',
 'Leicestershire': 'leicester loughborough',
 'Nottinghamshire': 'nottingham',
 'Derbyshire': 'derby',
 'West Midlands': 'birmingham coventry wolverhampton solihull',
 'Greater Manchester': 'manchester',
 'Merseyside': 'liverpool',
 'West Yorkshire': 'leeds bradford wakefield huddersfield',
 'South Yorkshire': 'sheffield doncaster rotherham barnsley',
 'North Yorkshire': 'york harrogate',
 'Tyne and Wear': 'newcastle sunderland',
 'Lincolnshire': 'lincoln grantham',
 'Staffordshire': 'stoke',
 'Cheshire': 'chester warrington',
 'Lancashire': 'preston blackpool',
 'East Riding of Yorkshire': 'hull',
 'Scotland': 'edinburgh glasgow',
 'Wales': 'cardiff swansea newport',
}
CMAP = {}
for county, towns in COUNTIES.items():
    for t in towns.split():
        CMAP[t] = county

def slugify(name):
    s = name.lower()
    s = re.sub(r'\s+[a-z]{1,2}\d{1,2}[a-z]?$', '', s)  # strip trailing postcode
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s

def county_of(slug):
    if slug in LONDON: return 'Greater London'
    if slug in CMAP: return CMAP[slug]
    for t, c in CMAP.items():
        if slug.startswith(t) or t.startswith(slug): return c
    for t in LONDON:
        if slug.startswith(t): return 'Greater London'
    return 'More Areas'

s = open(HUB, encoding='utf-8', errors='ignore').read()
shutil.copy(HUB, HUB + '.bak-county-' + time.strftime('%Y%m%d'))

GRP = re.compile(r'<h3 class="grp">From (.+?) <span class="cnt">\((\d+)\)</span></h3><ul class="rl">(.*?)</ul>', re.S)
items = GRP.findall(s)
spans = [(m.start(), m.end()) for m in GRP.finditer(s)]
if not spans:
    print('NO GROUPS'); raise SystemExit(1)

bycounty = {}
used_photos = 0
for origin, cnt, body in items:
    slug = slugify(origin)
    c = county_of(slug)
    img = ''
    for ext in ('.jpg', '.jpeg', '.webp', '.png'):
        if os.path.isfile(os.path.join(PHOTOS, slug + ext)):
            img = (f'<img src="/photos/{slug}{ext}" alt="{origin} taxi transfers" loading="lazy" '
                   f'style="width:100%;max-width:360px;height:150px;object-fit:cover;border-radius:10px;margin:4px 0 8px">')
            used_photos += 1
            break
    n = body.count('<li')
    blk = f'<h3 class="grp">From {origin} <span class="cnt">({n})</span></h3>{img}<ul class="rl">{body}</ul>'
    bycounty.setdefault(c, []).append((origin, blk))

order = ['Greater London'] + sorted([c for c in bycounty if c not in ('Greater London', 'More Areas')]) + \
        (['More Areas'] if 'More Areas' in bycounty else [])
out = []
for c in order:
    cid = re.sub(r'[^a-z0-9]+', '-', c.lower()).strip('-')
    groups = sorted(bycounty[c], key=lambda x: x[0].lower())
    total = sum(b.count('<li') for _, b in groups)
    out.append(f'<h2 class="cty" id="{cid}" style="margin-top:2.2rem;border-bottom:2px solid #d4a94a;'
               f'padding-bottom:.3rem">{c} <span class="cnt">({total} routes)</span></h2>')
    out.extend(b for _, b in groups)

s = s[:spans[0][0]] + ''.join(out) + s[spans[-1][1]:]
open(HUB, 'w', encoding='utf-8').write(s)
print('counties:', len(order), '| groups:', len(items), '| photos used:', used_photos)
print('order:', ', '.join(order[:12]), '...')
