"""places1227: type + county (+ London sub-area) for every route endpoint slug used on the sites.
type: airport (london_airport flag), cruise, station, venue, hotel, london, place, county, foreign, junk"""
def _m(s): return [x for x in s.split() if x]
P = {}
LA = {'heathrow': 'Heathrow', 'heathrow-airport': 'Heathrow', 'heathrow-terminal-5': 'Heathrow', 'gatwick': 'Gatwick', 'gatwick-airport': 'Gatwick',
      'stansted': 'Stansted', 'stansted-airport': 'Stansted', 'luton': 'Luton', 'luton-airport': 'Luton', 'london-city': 'London City',
      'london-city-airport': 'London City', 'southend': 'Southend', 'southend-airport': 'Southend'}
for k, v in LA.items(): P[k] = ('airport', 'London airports', v)
for k, c, n in [('birmingham-airport', 'West Midlands', 'Birmingham Airport'), ('bristol-airport', 'Bristol', 'Bristol Airport'), ('cardiff-airport', 'Wales', 'Cardiff Airport'),
                ('east-midlands', 'Leicestershire', 'East Midlands Airport'), ('east-midlands-airport', 'Leicestershire', 'East Midlands Airport'),
                ('manchester-airport', 'Greater Manchester', 'Manchester Airport'), ('southampton-airport', 'Hampshire', 'Southampton Airport')]:
    P[k] = ('airport', c, n)
for k, n in [('portmiami', 'PortMiami'), ('port-everglades', 'Port Everglades'), ('miami-airport', 'Miami Airport'), ('fort-lauderdale-airport', 'Fort Lauderdale Airport'), ('miami-hotels', 'Miami hotels')]:
    P[k] = ('foreign', 'USA', n)
for k, n in [('paris-cdg', 'Paris CDG'), ('cdg', 'Paris CDG'), ('orly', 'Paris Orly'), ('paris-orly', 'Paris Orly'), ('disneyland', 'Disneyland Paris'),
             ('disneyland-family', 'Disneyland Paris'), ('champs-elysees', 'Champs-Elysees'), ('la-defense', 'La Defense')]:
    P[k] = ('foreign', 'France', n)
SC = {'city-cruise-terminal-southampton': 'City Cruise Terminal', 'horizon-terminal-southampton': 'Horizon Cruise Terminal',
      'ocean-terminal-southampton': 'Ocean Cruise Terminal', 'qe2-terminal-southampton': 'QEII Cruise Terminal',
      'southampton-cruise': 'Southampton Cruise Port', 'southampton-cruise-port': 'Southampton Cruise Port', 'southampton-cruise-terminal': 'Southampton Cruise Port'}
for k, v in SC.items(): P[k] = ('cruise', 'Hampshire', v)
for k, c, n in [('dover-cruise', 'Kent', 'Dover Cruise Port'), ('dover-cruise-port', 'Kent', 'Dover Cruise Port'), ('dover-cruise-terminal', 'Kent', 'Dover Cruise Port'),
                ('harwich-cruise', 'Essex', 'Harwich Cruise Port'), ('harwich-cruise-port', 'Essex', 'Harwich Cruise Port'), ('harwich-cruise-terminal', 'Essex', 'Harwich Cruise Port'),
                ('harwich-port', 'Essex', 'Harwich Cruise Port'), ('portsmouth-cruise', 'Hampshire', 'Portsmouth Port'), ('portsmouth-cruise-port', 'Hampshire', 'Portsmouth Port'),
                ('portsmouth-cruise-terminal', 'Hampshire', 'Portsmouth Port'), ('portsmouth-ferry-port', 'Hampshire', 'Portsmouth Port'), ('portsmouth-port', 'Hampshire', 'Portsmouth Port'),
                ('tilbury-cruise', 'Essex', 'Tilbury Cruise Terminal'), ('tilbury-cruise-port', 'Essex', 'Tilbury Cruise Terminal'), ('tilbury-cruise-terminal', 'Essex', 'Tilbury Cruise Terminal'),
                ('liverpool-cruise-port', 'Merseyside', 'Liverpool Cruise Port'), ('falmouth-cruise-port', 'Cornwall', 'Falmouth Cruise Port'), ('newhaven-ferry-port', 'East Sussex', 'Newhaven Ferry Port')]:
    P[k] = ('cruise', c, n)
LS = {'kings-cross': "King's Cross", 'kings-cross-station': "King's Cross", 'kings-cross-st-pancras': "King's Cross St Pancras", 'st-pancras': 'St Pancras International',
      'st-pancras-international': 'St Pancras International', 'euston': 'Euston', 'euston-station': 'Euston', 'london-euston': 'Euston', 'paddington': 'Paddington',
      'paddington-station': 'Paddington', 'victoria': 'Victoria', 'victoria-station': 'Victoria', 'waterloo': 'Waterloo', 'waterloo-station': 'Waterloo',
      'liverpool-st': 'Liverpool Street', 'liverpool-street': 'Liverpool Street', 'liverpool-street-station': 'Liverpool Street', 'london-bridge': 'London Bridge',
      'london-bridge-station': 'London Bridge', 'marylebone-station': 'Marylebone', 'london-marylebone': 'Marylebone', 'charing-cross': 'Charing Cross',
      'charing-cross-station': 'Charing Cross', 'fenchurch-street': 'Fenchurch Street', 'fenchurch-street-station': 'Fenchurch Street', 'cannon-street': 'Cannon Street',
      'cannon-street-station': 'Cannon Street', 'stratford-int': 'Stratford International', 'stratford-international': 'Stratford International',
      'clapham-junction': 'Clapham Junction', 'blackfriars': 'Blackfriars'}
for k, v in LS.items(): P[k] = ('station', 'London', v)
for k, c, n in [('ashford-international', 'Kent', 'Ashford International'), ('ebbsfleet-international', 'Kent', 'Ebbsfleet International'),
                ('bicester-north-station', 'Oxfordshire', 'Bicester North'), ('kingham-station', 'Oxfordshire', 'Kingham Station'), ('oxford-station', 'Oxfordshire', 'Oxford Station'),
                ('kings-sutton-station', 'Northamptonshire', "King's Sutton Station"), ('warwick-parkway-station', 'Warwickshire', 'Warwick Parkway'),
                ('leamington-spa-station', 'Warwickshire', 'Leamington Spa Station'), ('milton-keynes-central-station', 'Buckinghamshire', 'Milton Keynes Central')]:
    P[k] = ('station', c, n)
P['southampton-central-station'] = ('station', 'Hampshire', 'Southampton Central')
P['biggin-hill-airport'] = ('airport', 'London', 'Biggin Hill Airport')
# event venues / attractions: slug county sub(for London) name
V = """adams-park|Buckinghamshire||Adams Park
ageas-bowl|Hampshire||Utilita Bowl (Ageas Bowl)
alexandra-palace|London|North London|Alexandra Palace
all-england-tennis|London|South West London|All England Club, Wimbledon
alton-towers|Staffordshire||Alton Towers
amex-stadium-brighton|East Sussex||Amex Stadium
ascot|Berkshire||Ascot
ascot-racecourse|Berkshire||Ascot Racecourse
bicester-village|Oxfordshire||Bicester Village
blenheim-palace|Oxfordshire||Blenheim Palace
bluewater|Kent||Bluewater
brands-hatch|Kent||Brands Hatch
british-museum|London|Central London|British Museum
bst-hyde-park|London|Central London|BST Hyde Park
buckingham-palace|London|Central London|Buckingham Palace
cheltenham-racecourse|Gloucestershire||Cheltenham Racecourse
chessington|London|South West London|Chessington
chessington-world-of-adventures|London|South West London|Chessington World of Adventures
coventry-building-society-arena|West Midlands||Coventry Building Society Arena
craven-cottage|London|South West London|Craven Cottage
drumsheds|London|North London|Drumsheds
emirates-stadium|London|North London|Emirates Stadium
epsom-downs|Surrey||Epsom Downs
epsom-downs-racecourse|Surrey||Epsom Downs Racecourse
eventim-apollo|London|West London|Eventim Apollo
excel-centre|London|East London|ExCeL London
excel-london|London|East London|ExCeL London
glyndebourne|East Sussex||Glyndebourne
goodwood|West Sussex||Goodwood
gtech-brentford|London|West London|Gtech Community Stadium
hampton-court|London|South West London|Hampton Court
hampton-court-palace|London|South West London|Hampton Court Palace
harry-potter-studios|Hertfordshire||Warner Bros. Studio Tour
warner-bros-studio-tour|Hertfordshire||Warner Bros. Studio Tour
highclere|Hampshire||Highclere Castle
kempton-park|Surrey||Kempton Park
kempton-park-racecourse|Surrey||Kempton Park Racecourse
kenilworth-road|Bedfordshire||Kenilworth Road
kew-gardens|London|South West London|Kew Gardens
legoland|Berkshire||LEGOLAND Windsor
legoland-windsor|Berkshire||LEGOLAND Windsor
london-designer-outlet|London|North West London|London Designer Outlet
london-stadium|London|East London|London Stadium
lords-cricket-ground|London|North West London|Lord's Cricket Ground
millwall|London|South East London|The Den, Millwall
nec-birmingham|West Midlands||NEC Birmingham
newmarket-racecourse|Suffolk||Newmarket Racecourse
o2-arena|London|South East London|The O2 Arena
the-o2|London|South East London|The O2 Arena
the-o2-arena|London|South East London|The O2 Arena
olympia|London|West London|Olympia London
olympia-london|London|West London|Olympia London
ovo-arena-wembley|London|North West London|OVO Arena Wembley
royal-albert-hall|London|Central London|Royal Albert Hall
sandown-park|Surrey||Sandown Park
selhurst-park|London|South London|Selhurst Park
silverstone|Northamptonshire||Silverstone
silverstone-circuit|Northamptonshire||Silverstone Circuit
stadium-mk|Buckinghamshire||Stadium MK
stamford-bridge|London|South West London|Stamford Bridge
st-marys-stadium|Hampshire||St Mary's Stadium
stonehenge|Wiltshire||Stonehenge
stockwood-wardown-luton-hoo|Bedfordshire||Luton Hoo and Stockwood
the-oval|London|South London|The Oval
the-valley-charlton|London|South East London|The Valley, Charlton
thorpe-park|Surrey||Thorpe Park
tottenham-hotspur-stadium|London|North London|Tottenham Hotspur Stadium
tottenham-stadium|London|North London|Tottenham Hotspur Stadium
twickenham-stadium|London|South West London|Twickenham Stadium
wembley-stadium|London|North West London|Wembley Stadium
whipsnade-zoo|Bedfordshire||Whipsnade Zoo
wimbledon-championships|London|South West London|Wimbledon Championships
wimbledon-tennis|London|South West London|Wimbledon Championships
windsor-castle|Berkshire||Windsor Castle
woburn-abbey|Bedfordshire||Woburn Abbey
warwick-castle|Warwickshire||Warwick Castle
tower-bridge|London|Central London|Tower Bridge
university-of-warwick|Warwickshire||University of Warwick
oxford-university|Oxfordshire||University of Oxford
cambridge-university|Cambridgeshire||University of Cambridge
john-radcliffe-hospital|Oxfordshire||John Radcliffe Hospital
luton-dunstable-hospital|Bedfordshire||Luton and Dunstable Hospital
daylesford|Gloucestershire||Daylesford"""
for line in V.split('\n'):
    k, c, sub, n = line.split('|'); P[k] = ('venue', c, sub or None, n)
HOT = """claridges|Claridge's
corinthia-london|Corinthia London
four-seasons-hotel-london-park-lane|Four Seasons Park Lane
hilton-london-park-lane|Hilton Park Lane
hilton-london-tower-bridge|Hilton Tower Bridge
hotel-cafe-royal|Hotel Cafe Royal
kimpton-fitzroy-london|Kimpton Fitzroy
london-marriott-hotel-county-hall|Marriott County Hall
mandarin-oriental-hyde-park|Mandarin Oriental Hyde Park
park-plaza-westminster-bridge|Park Plaza Westminster Bridge
raffles-london-at-the-owo|Raffles London at The OWO
royal-garden-hotel|Royal Garden Hotel
shangri-la-the-shard|Shangri-La The Shard
the-berkeley|The Berkeley
the-connaught|The Connaught
the-dorchester|The Dorchester
the-goring|The Goring
the-hoxton-shoreditch|The Hoxton Shoreditch
the-lanesborough|The Lanesborough
the-langham-london|The Langham
the-ned|The Ned
the-ritz-london|The Ritz
the-savoy|The Savoy
waldorf-hilton-london|The Waldorf Hilton"""
for line in HOT.split('\n'):
    k, n = line.split('|'); P[k] = ('hotel', 'London', 'Central London', n)
for k, c, n in [('cliveden-house', 'Buckinghamshire', 'Cliveden House'), ('beaverbrook', 'Surrey', 'Beaverbrook'), ('estelle-manor', 'Oxfordshire', 'Estelle Manor'),
                ('soho-farmhouse', 'Oxfordshire', 'Soho Farmhouse'), ('le-manoir', 'Oxfordshire', "Le Manoir aux Quat'Saisons"), ('lainston-house', 'Hampshire', 'Lainston House'),
                ('south-lodge-hotel', 'West Sussex', 'South Lodge'), ('the-newt', 'Somerset', 'The Newt in Somerset')]:
    P[k] = ('hotel', c, None, n)
LON = {'Central London': 'farringdon aldgate bank barbican belgravia bloomsbury city-of-london covent-garden clerkenwell fitzrovia green-park holborn hyde-park knightsbridge london central-london marylebone mayfair monument moorgate piccadilly pimlico soho st-james strand westminster',
       'North London': 'north-london stamford-hill angel angel-islington archway barnet canonbury cockfosters crouch-end east-finchley edmonton enfield finchley finsbury-park haringey high-barnet highbury highgate holloway islington muswell-hill new-barnet north-finchley palmers-green seven-sisters south-tottenham southgate stoke-newington tottenham whetstone winchmore-hill wood-green camden camden-town kentish-town',
       'North West London': 'belsize-park brent burnt-oak colindale cricklewood edgware golders-green hampstead hampstead-garden-suburb harrow hendon kilburn mill-hill neasden pinner primrose-hill st-johns-wood stanmore swiss-cottage temple-fortune wembley west-hampstead willesden maida-vale',
       'West London': 'west-london acton bayswater brentford chiswick ealing earls-court feltham hammersmith hammersmith-and-fulham hammersmith-fulham harlington hayes hillingdon hounslow isleworth kensington kensington-and-chelsea kensington-chelsea northolt notting-hill ruislip shepherds-bush south-kensington southall uxbridge west-drayton',
       'South West London': 'balham barnes battersea chelsea clapham east-sheen fulham hampton kew kingston kingston-upon-thames merton mortlake new-malden nine-elms putney richmond richmond-upon-thames south-west-london surbiton teddington tooting twickenham wandsworth wimbledon',
       'South London': 'south-london brixton croydon kennington lambeth purley stockwell streatham sutton vauxhall west-norwood',
       'South East London': 'abbey-wood beckenham bermondsey bexley bexleyheath biggin-hill blackheath borough brockley bromley camberwell catford charlton chislehurst crayford crystal-palace deptford dulwich elephant-castle eltham erith forest-hill greenwich lewisham new-cross orpington peckham petts-wood plumstead rotherhithe sidcup south-east-london south-norwood southwark sydenham thamesmead west-wickham woolwich',
       'East London': 'wanstead south-woodford woodford-green docklands east-london barking-and-dagenham barking-dagenham bethnal-green bow canary-wharf chingford clapton dalston east-ham forest-gate hackney havering hornchurch hoxton ilford isle-of-dogs leyton leytonstone limehouse mile-end newham old-street plaistow poplar redbridge romford shadwell shoreditch silvertown spitalfields stepney stratford tower-hamlets upminster upton-park walthamstow waltham-forest wapping west-ham whitechapel woodford'}
for sub, s in LON.items():
    for k in _m(s): P[k] = ('london', 'London', sub)
C = {'Oxfordshire': 'thame didcot abingdon banbury bicester burford dorchester-on-thames henley-on-thames kidlington oxford wallingford wantage witney woodstock',
     'Hertfordshire': 'welwyn cheshunt aldbury baldock berkhamsted bishops-stortford borehamwood braughing buntingford bushey harpenden hatfield hemel-hempstead hertford hitchin letchworth much-hadham potters-bar redbourn rickmansworth royston st-albans standon stevenage tring watford welwyn-garden-city wheathampstead',
     'Surrey': 'alfold ashford-surrey camberley caterham chiddingfold chobham cobham cranleigh dorking dunsfold egham epsom esher ewhurst farnham godstone guildford horley leatherhead lingfield oxted redhill reigate shamley-green shere staines staines-upon-thames sunbury sunbury-on-thames walton-on-thames weybridge woking',
     'Kent': 'ashford ashford-kent benenden biddenden canterbury chatham chiddingstone cranbrook dartford deal dover ebbsfleet elham faversham folkestone gillingham gillingham-kent goudhurst gravesend greenhithe hawkhurst hythe lamberhurst longfield maidstone margate penshurst ramsgate rochester rolvenden royal-tunbridge-wells sevenoaks sissinghurst sittingbourne smarden swanley tenterden tonbridge tunbridge-wells whitstable wingham',
     'East Sussex': 'bexhill uckfield crowborough alfriston battle brighton burwash ditchling eastbourne hailsham hastings heathfield lewes northiam rye',
     'West Sussex': 'bognor-regis arundel burgess-hill chichester copthorne crawley east-grinstead fernhurst haywards-heath horsham lurgashall midhurst petworth steyning worthing',
     'Hampshire': 'fareham alton andover eastleigh alresford basingstoke chawton farnborough fleet hayling-island kingsclere odiham portsmouth southampton stockbridge winchester',
     'Berkshire': 'sandhurst bracknell lambourn maidenhead newbury reading slough sonning windsor wokingham yattendon',
     'Buckinghamshire': 'princes-risborough amersham aylesbury beaconsfield bletchley buckingham chesham gerrards-cross hambleden high-wycombe iver long-crendon marlow milton-keynes olney stewkley stokenchurch turville waddesdon',
     'Bedfordshire': 'ampthill bedford biggleswade dunstable flitwick leighton-buzzard luton-town-centre',
     'Essex': 'chigwell buckhurst-hill basildon brentwood chelmsford colchester dedham epping finchingfield grays great-dunmow halstead harlow loughton maldon saffron-walden southend-on-sea thaxted west-mersea',
     'Suffolk': 'bury-st-edmunds clare east-bergholt hadleigh haverhill ipswich lavenham long-melford nayland newmarket sudbury',
     'Cambridgeshire': 'cambridge ely huntingdon linton peterborough st-neots',
     'Northamptonshire': 'brackley corby daventry kettering northampton towcester wellingborough',
     'Gloucestershire': 'bourton-on-the-water cheltenham chipping-campden gloucester moreton-in-marsh stow-on-the-wold cotswolds',
     'Warwickshire': 'kenilworth leamington-spa rugby stratford-upon-avon warwick',
     'West Midlands': 'birmingham coventry solihull west-bromwich wolverhampton',
     'Leicestershire': 'ashby-de-la-zouch coalville leicester', 'Rutland': 'oakham', 'Lincolnshire': 'lincoln', 'Nottinghamshire': 'nottingham',
     'Derbyshire': 'chesterfield derby', 'Staffordshire': 'stafford stoke-on-trent', 'Shropshire': 'shrewsbury telford', 'Worcestershire': 'broadway worcester',
     'Herefordshire': 'hereford', 'Wiltshire': 'salisbury swindon', 'Somerset': 'bath taunton', 'Bristol': 'bristol', 'Dorset': 'bournemouth poole weymouth',
     'Devon': 'exeter plymouth', 'Cornwall': 'truro', 'Isle of Wight': 'newport-iow ryde', 'Norfolk': 'norwich',
     'Greater Manchester': 'bolton manchester salford stockport', 'Merseyside': 'birkenhead liverpool southport', 'Lancashire': 'blackpool preston',
     'Cheshire': 'chester crewe', 'Yorkshire': 'beverley bradford bridlington hull leeds middlesbrough sheffield york',
     'Tyne and Wear': 'gateshead newcastle sunderland', 'Northumberland': 'alnwick hexham morpeth', 'Cumbria': 'carlisle lake-district', 'County Durham': 'durham',
     'Wales': 'cardiff swansea', 'Scotland': 'edinburgh glasgow'}
for c, s in C.items():
    for k in _m(s): P[k] = ('place', c, None)
CNTY = {'bedfordshire': 'Bedfordshire', 'berkshire': 'Berkshire', 'buckinghamshire': 'Buckinghamshire', 'cambridgeshire': 'Cambridgeshire', 'cheshire': 'Cheshire',
        'cornwall': 'Cornwall', 'county-durham': 'County Durham', 'cumbria': 'Cumbria', 'derbyshire': 'Derbyshire', 'devon': 'Devon', 'dorset': 'Dorset',
        'east-riding-of-yorkshire': 'Yorkshire', 'east-sussex': 'East Sussex', 'essex': 'Essex', 'gloucestershire': 'Gloucestershire', 'greater-manchester': 'Greater Manchester',
        'hampshire': 'Hampshire', 'herefordshire': 'Herefordshire', 'hertfordshire': 'Hertfordshire', 'isle-of-wight': 'Isle of Wight', 'kent': 'Kent', 'lancashire': 'Lancashire',
        'leicestershire': 'Leicestershire', 'lincolnshire': 'Lincolnshire', 'merseyside': 'Merseyside', 'norfolk': 'Norfolk', 'northamptonshire': 'Northamptonshire',
        'northumberland': 'Northumberland', 'nottinghamshire': 'Nottinghamshire', 'oxfordshire': 'Oxfordshire', 'rutland': 'Rutland', 'shropshire': 'Shropshire',
        'somerset': 'Somerset', 'staffordshire': 'Staffordshire', 'suffolk': 'Suffolk', 'surrey': 'Surrey', 'sussex': 'East Sussex', 'tyne-and-wear': 'Tyne and Wear',
        'warwickshire': 'Warwickshire', 'west-midlands': 'West Midlands', 'west-sussex': 'West Sussex', 'wiltshire': 'Wiltshire', 'worcestershire': 'Worcestershire',
        'yorkshire': 'Yorkshire'}
for k, c in CNTY.items(): P[k] = ('county', c, None)
for k in _m("""airport airport-transfers-london best-time birmingham-airport-taxi-price closest-airport do-christmas do-in-london-in-winter early-morning-transfer
get-to-luton-airport getting how-long leave-for-airport london-airport-hotels-walk london-airports-train-drive nearest-airport routes taxi taxi-vs-train-london terminal
things travel-to-gatwick travel-to-luton travel-to-stansted visit-london what-time the-north south-west midlands home-counties-west city dunstable-harpenden-st-albans"""):
    P[k] = ('junk', None, None)
SPECIAL = {'kings-cross': "King's Cross", 'st-albans': 'St Albans', 'st-neots': 'St Neots', 'st-johns-wood': "St John's Wood", 'st-james': "St James's",
           'bishops-stortford': "Bishop's Stortford", 'elephant-castle': 'Elephant and Castle', 'barking-dagenham': 'Barking and Dagenham',
           'hammersmith-fulham': 'Hammersmith and Fulham', 'kensington-chelsea': 'Kensington and Chelsea', 'newport-iow': 'Newport (Isle of Wight)',
           'ashford-kent': 'Ashford (Kent)', 'ashford-surrey': 'Ashford (Surrey)', 'gillingham-kent': 'Gillingham', 'luton-town-centre': 'Luton town centre',
           'city-of-london': 'City of London', 'central-london': 'Central London', 'south-east-london': 'South East London', 'south-west-london': 'South West London',
           'royal-tunbridge-wells': 'Royal Tunbridge Wells', 'stoke-on-trent': 'Stoke-on-Trent', 'stratford-upon-avon': 'Stratford-upon-Avon',
           'henley-on-thames': 'Henley-on-Thames', 'walton-on-thames': 'Walton-on-Thames', 'staines-upon-thames': 'Staines-upon-Thames', 'sunbury-on-thames': 'Sunbury-on-Thames',
           'kingston-upon-thames': 'Kingston upon Thames', 'richmond-upon-thames': 'Richmond upon Thames', 'southend-on-sea': 'Southend-on-Sea',
           'bourton-on-the-water': 'Bourton-on-the-Water', 'stow-on-the-wold': 'Stow-on-the-Wold', 'moreton-in-marsh': 'Moreton-in-Marsh', 'ashby-de-la-zouch': 'Ashby-de-la-Zouch',
           'dorchester-on-thames': 'Dorchester-on-Thames', 'hayling-island': 'Hayling Island', 'shepherds-bush': "Shepherd's Bush", 'earls-court': "Earl's Court"}
SMALL = {'and', 'of', 'on', 'upon', 'the', 'in', 'de', 'la'}
def name(slug):
    v = P.get(slug)
    if v and len(v) == 4 and v[3]: return v[3]
    if v and v[0] in ('airport',) and v[1] == 'London airports': return v[2] + ' Airport'
    if v and v[0] in ('airport', 'foreign') and len(v) >= 3 and isinstance(v[2], str) and v[1] != 'London airports': return v[2]
    if v and v[0] in ('cruise', 'station'): return v[2]
    if slug in SPECIAL: return SPECIAL[slug]
    w = slug.split('-'); return ' '.join(x if (i and x in SMALL) else x.capitalize() for i, x in enumerate(w))
import re as _re
JUNKRX = _re.compile(r'(^how|^what|^why|^when|^book$|cost|cheap|price|^pay-|-vs-|-via-|hire$|moving|^eu|^usa|early|^getting|cruise-terminal$|-of-england$|^bristol-bath$|-and-|kings-cross$|strand-soho|london-bridge$|luton-london)')
def info(slug):
    v = P.get(slug)
    if not v and JUNKRX.search(slug): return {'type': 'junk', 'county': None, 'sub': None, 'name': slug}
    if not v: return {'type': 'place', 'county': 'Other', 'sub': None, 'name': name(slug)}
    t, c = v[0], v[1]; sub = v[2] if len(v) > 2 and t in ('london', 'venue', 'hotel') else None
    if t == 'airport': sub = v[2] if c == 'London airports' else None
    return {'type': t, 'county': c, 'sub': sub, 'name': name(slug)}
