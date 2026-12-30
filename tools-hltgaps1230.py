#!/usr/bin/env python3
# hltgaps1230: report which target destinations lack a heathrow-to-X route on HLT.
import sys

existing = set(x.strip() for x in open('/root/px/hlt_h2x.txt') if x.strip())

CANDS = {
'boroughs': ['barking-and-dagenham','barnet','bexley','brent','bromley','camden','croydon','ealing','enfield','greenwich','hackney','hammersmith-and-fulham','haringey','harrow','havering','hillingdon','hounslow','islington','kensington-and-chelsea','kingston-upon-thames','lambeth','lewisham','merton','newham','redbridge','richmond-upon-thames','southwark','sutton','tower-hamlets','waltham-forest','wandsworth','westminster','city-of-london'],
'venues': ['the-o2','wembley-stadium','excel-london','royal-albert-hall','alexandra-palace','tottenham-hotspur-stadium','emirates-stadium','london-stadium','twickenham','lords-cricket-ground','kia-oval','olympia','ascot','wimbledon','silverstone','epsom'],
'attractions': ['tower-of-london','london-eye','british-museum','madame-tussauds','natural-history-museum','westminster-abbey','st-pauls','legoland','windsor-castle','windsor','thorpe-park','chessington','warner-bros-studio-tour','kew-gardens','hampton-court','bicester-village','stonehenge'],
'counties': ['kent','surrey','essex','hertfordshire','bedfordshire','buckinghamshire','berkshire','hampshire','oxfordshire','cambridgeshire','suffolk','norfolk','dorset','wiltshire','west-sussex','east-sussex'],
'ports': ['dover','southampton','portsmouth','tilbury','harwich','folkestone'],
'cities': ['central-london','oxford','cambridge','brighton','bristol','bath','birmingham','manchester','leeds','liverpool','nottingham','leicester','sheffield','york','cardiff','coventry','milton-keynes','reading','luton','st-albans','watford','guildford','winchester','canterbury','bournemouth','southend','norwich','ipswich','exeter','swindon','northampton','peterborough','gloucester','cheltenham','colchester','chelmsford','basingstoke','slough','maidenhead','high-wycombe','bracknell','woking','crawley','eastbourne','hastings'],
'stations': ['kings-cross','st-pancras','paddington','euston','victoria','waterloo','liverpool-street','london-bridge','charing-cross','marylebone'],
'airports': ['gatwick','stansted','luton-airport','london-city-airport','southend-airport','birmingham-airport','bristol-airport','farnborough','biggin-hill'],
}

def covered(c):
    if c in existing:
        return c
    for e in existing:
        if e == c or e.startswith(c + '-') or c.startswith(e + '-') or ('-' + c) in e or (c in e and len(c) > 5):
            return e
    return None

total_gap = 0
for grp, cands in CANDS.items():
    gaps = []
    for c in cands:
        hit = covered(c)
        if not hit:
            gaps.append(c)
    total_gap += len(gaps)
    print(grp.upper(), 'gaps(%d):' % len(gaps), ' '.join(gaps))
print('TOTAL GAPS:', total_gap, '| existing routes:', len(existing))
