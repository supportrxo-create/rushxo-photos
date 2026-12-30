#!/usr/bin/env python3
# gltlowimp1230: DeepSeek-reviewed title/meta retargeting for GLT pages with <5
# impressions/week (GSC export 2026-12-30). Replaces <title>, meta description,
# og:title and og:description where present. Usage: python3 gltlowimp1230.py [--apply]
import os, sys, re, json

ROOT = "/docker/getlondontransfer/html"
APPLY = "--apply" in sys.argv
LOG = "/root/px/gltlowimp1230.jsonl"

# slug: (title, meta)
R = {
 "ilford-to-luton-taxi.html": ("Ilford to Luton Airport Taxi | Fixed Fare from £126",
  "Pre-book a fixed-fare Ilford to Luton Airport taxi with meet & greet, 24/7 booking and card payment. No surge pricing on the day."),
 "south-east-london-to-heathrow-taxi.html": ("SE London to Heathrow Taxi | Pre-Booked Fixed Fares",
  "Fixed-fare SE London to Heathrow transfers, pre-booked 24/7 with meet & greet and card payment. Ideal for early flights from LHR."),
 "kentish-town-to-london-city-taxi.html": ("Kentish Town to London City Airport Taxi from £83",
  "Book a Kentish Town to London City Airport taxi at a fixed fare from £83. Pre-booked 24/7, meet & greet available, card payment accepted."),
 "palmers-green-to-heathrow-taxi.html": ("Palmers Green to Heathrow Taxi from £98 | Fixed Fare",
  "Pre-book a Palmers Green to Heathrow Airport taxi from £98 fixed. 24/7 booking, meet & greet on arrival and card payment."),
 "liverpool-street-to-heathrow-taxi.html": ("Liverpool Street to Heathrow Taxi from £144 Fixed",
  "Fixed-fare Liverpool Street to Heathrow Airport taxi from £144. Pre-book 24/7 with meet & greet and card payment, no meter surprises."),
 "london-to-birmingham-transfers.html": ("London to Birmingham Taxi | Fixed-Fare Transfers",
  "Pre-book a fixed-fare London to Birmingham taxi with door-to-door pickup, 24/7 booking, meet & greet and card payment."),
 "london-to-liverpool.html": ("London to Liverpool Taxi | Pre-Booked Fixed Fares",
  "Fixed-fare London to Liverpool taxi transfers, pre-booked 24/7 with door-to-door pickup, meet & greet and card payment."),
 "hounslow-to-kingston-upon-thames-taxi.html": ("Hounslow to Kingston upon Thames Taxi from £76",
  "Pre-book a Hounslow to Kingston upon Thames taxi at a fixed fare from £76. 24/7 booking, meet & greet and card payment accepted."),
 "richmond-to-bristol-taxi.html": ("Richmond to Bristol Taxi | Fixed Fares from £269",
  "Pre-book a fixed-fare Richmond to Bristol taxi from £269. Door-to-door pickup, 24/7 booking, meet & greet and card payment."),
 "leytonstone-to-gatwick-taxi.html": ("Leytonstone to Gatwick Airport Taxi from £147",
  "Fixed-fare Leytonstone to Gatwick Airport taxi from £147, pre-booked 24/7 with meet & greet and card payment. No surge on the day."),
 "reading-to-fulham-taxi.html": ("Reading to Fulham Taxi | Fixed Fares from £107",
  "Pre-book a Reading to Fulham taxi at a fixed fare from £107. Door-to-door service, 24/7 booking, meet & greet and card payment."),
 "south-kensington-to-gatwick-taxi.html": ("South Kensington to Gatwick Taxi from £146",
  "Book a South Kensington to Gatwick Airport taxi from £146 fixed. Pre-booked 24/7, meet & greet available, card payment accepted."),
 "bexley-to-southampton-cruise-port-taxi.html": ("Bexley to Southampton Cruise Port Taxi from £230",
  "Pre-book a Bexley to Southampton Cruise Port taxi from £230 fixed. 24/7 booking, meet & greet and card payment for cruise days."),
 "kings-cross-station-to-kingston-upon-thames-taxi.html": ("Kings Cross to Kingston upon Thames Taxi from £105",
  "Pre-book a Kings Cross Station to Kingston upon Thames taxi from £105 fixed. 24/7 booking, meet & greet and card payment."),
 "brentford-to-euston-station-taxi.html": ("Brentford to Euston Taxi | Pre-Booked Fixed Fares from £85",
  "Book a fixed-fare Brentford to Euston Station taxi in advance. Door-to-door private hire, meet & greet, 24/7 booking, card payment accepted."),
 "portsmouth-to-harwich-cruise.html": ("Portsmouth to Harwich Cruise Transfer | Fixed Fare Private Hire",
  "Pre-book a fixed-fare private hire transfer between Portsmouth and Harwich Cruise Terminal. Door-to-door, meet & greet, 24/7, card payment."),
 "twickenham-to-paddington-station-taxi.html": ("Twickenham to Paddington Taxi | Fixed Fares from £103",
  "Pre-book a fixed-fare Twickenham to Paddington Station taxi. Private hire door to door, meet & greet on arrival, 24/7 booking, card payment."),
 "bexley-to-heathrow-taxi.html": ("Bexley to Heathrow Airport Taxi from £160 | Fixed Fare 24/7",
  "Pre-book a fixed-fare Bexley to Heathrow Airport (LHR) taxi. Door-to-door private hire, meet & greet, 24/7 booking, card payment accepted."),
 "luton-airport-to-barnes-taxi.html": ("Luton Airport to Barnes Taxi | Fixed Fares from £95",
  "Book a fixed-fare Luton Airport to Barnes taxi in advance. Private hire door to door, meet & greet at arrivals, 24/7 booking, card payment."),
 "hastings-to-london-city.html": ("Hastings to London City Airport Taxi | Pre-Booked Fixed Fare",
  "Pre-book a fixed-fare private hire taxi from Hastings to London City Airport (LCY). Door-to-door pickup, 24/7 booking, card payment accepted."),
 "kent-private-transfers.html": ("Kent to Heathrow Airport Transfer | Pre-Booked Private Hire",
  "Fixed-fare private hire transfers from Kent to Heathrow Airport and across London. Door-to-door pickup, meet & greet, 24/7, card payment."),
 "tottenham-to-stansted-taxi.html": ("Tottenham to Stansted Airport Taxi from £104 | Fixed Fare",
  "Pre-book a fixed-fare Tottenham to Stansted Airport (STN) taxi. Door-to-door private hire, meet & greet, 24/7 booking, card payment accepted."),
 "victoria-to-portsmouth-taxi.html": ("London Victoria to Portsmouth Taxi | Fixed Fare Private Hire",
  "Pre-book a fixed-fare private hire taxi from London Victoria to Portsmouth. Door-to-door service, 24/7 booking, card payment accepted."),
 "angel-to-heathrow-taxi.html": ("Angel to Heathrow Airport Taxi from £144 | Fixed Fare 24/7",
  "Pre-book a fixed-fare Angel to Heathrow Airport (LHR) taxi. Door-to-door private hire, meet & greet, 24/7 booking, card payment accepted."),
 "wandsworth-to-surrey-taxi.html": ("Wandsworth to Gatwick & Surrey Taxi | Pre-Booked Fixed Fares",
  "Pre-book a fixed-fare Wandsworth taxi to Gatwick Airport and across Surrey. Door-to-door private hire, meet & greet, 24/7, card payment."),
 "luton-to-london-bridge.html": ("Luton Airport to London Bridge Taxi | Pre-Booked Fixed Fare",
  "Book a fixed-fare Luton Airport to London Bridge taxi in advance. Private hire door to door, meet & greet at arrivals, 24/7, card payment."),
 "paddington-station-to-greenwich-taxi.html": ("Paddington to Greenwich Taxi | Fixed Fares from £76",
  "Pre-book a fixed-fare Paddington Station to Greenwich taxi. Private hire door to door, meet & greet, 24/7 booking, card payment accepted."),
 "richmond-upon-thames-taxi-transfers.html": ("Richmond to Heathrow Airport Taxi | Pre-Booked Private Hire",
  "Fixed-fare private hire taxis from Richmond upon Thames to Heathrow Airport. Door-to-door pickup, meet & greet, 24/7 booking, card payment."),
 "kingston-upon-thames-to-portsmouth-port.html": ("Portsmouth Cruise Terminal Transfers from Kingston | Fixed Fare",
  "Pre-book a fixed-fare private hire transfer from Kingston upon Thames to Portsmouth cruise terminal. Meet & greet, 24/7 booking, card payment."),
 "winchester-to-ascot-racecourse-taxi.html": ("Ascot Racecourse Taxi Transfers | Pre-Booked Fixed Fares",
  "Book a private hire taxi to Ascot Racecourse from Winchester and nearby. Fixed fares agreed in advance, meet & greet, 24/7, card payment."),
 "bexley-to-london-city-taxi.html": ("London City Airport Taxi from Bexley from £83 | Fixed Fare",
  "Pre-book a fixed-fare private hire taxi from Bexley to London City Airport (LCY). Meet & greet available, 24/7 booking, card payment accepted."),
 "bromley-to-warner-bros-studio-tour-taxi.html": ("Warner Bros Studio Tour Taxi from Bromley from £149",
  "Fixed-fare private hire from Bromley to Warner Bros Studio Tour. Pre-book online, meet & greet, 24/7 support, card payment accepted."),
 "cities/tunbridge-wells/index.html": ("Tunbridge Wells to London Taxi Transfers | Fixed Fares",
  "Pre-book a fixed-fare private hire transfer from Tunbridge Wells to London, airports and stations. Meet & greet, 24/7 booking, card payment."),
 "folkestone-to-central-london-taxi.html": ("Folkestone to London Taxi from £180 | Fixed Fare Private Hire",
  "Pre-book a fixed-fare private hire taxi from Folkestone to central London. Meet & greet, 24/7 booking, card payment accepted."),
 "london-to-gloucester-taxi.html": ("London to Gloucester Taxi Transfer | Pre-Booked Fixed Fare",
  "Fixed-fare private hire transfer from London to Gloucester. Pre-book online, meet & greet, 24/7 booking, card payment accepted."),
 "london-to-worthing-taxi.html": ("London to Worthing Taxi | Fixed Fare Private Hire Transfer",
  "Pre-book a fixed-fare private hire taxi from London to Worthing. Meet & greet, 24/7 booking, card payment accepted."),
 "putney-to-waterloo-station-taxi.html": ("Putney to Waterloo Taxi from £103 | Fixed Fare Transfer",
  "Pre-book a fixed-fare private hire taxi from Putney to Waterloo station. Meet & greet, 24/7 booking, card payment accepted."),
 "sutton-to-portsmouth-port-taxi.html": ("Portsmouth Cruise Terminal Taxi from Sutton from £167",
  "Fixed-fare private hire from Sutton to Portsmouth International Port. Pre-book online, meet & greet, 24/7 booking, card payment accepted."),
 "winchester-to-kings-cross-station.html": ("Winchester to London Taxi | Kings Cross & City Transfers",
  "Pre-book a fixed-fare private hire transfer from Winchester to London Kings Cross and central London. Meet & greet, 24/7, card payment."),
 "stansted-to-o2-arena.html": ("Stansted Airport to O2 Arena Taxi | Fixed Fare Transfer",
  "Pre-book a fixed-fare private hire transfer from Stansted Airport to the O2 Arena. Meet & greet, 24/7 booking, card payment accepted."),
 "dover-cruise-to-winchester-taxi.html": ("Dover Cruise Terminal Transfers | Fixed Fare Private Hire",
  "Pre-book a fixed-fare private hire transfer from Dover Cruise Terminal to Winchester and the south. Meet & greet, 24/7, card payment."),
 "kent-to-camden-taxi.html": ("Kent to London Taxi from £112 | Fixed Fare Private Hire",
  "Pre-book a fixed-fare private hire taxi from Kent to Camden and central London. Meet & greet, 24/7 booking, card payment accepted."),
}

def set_meta(s, title, meta):
    o = s
    s = re.sub(r"<title>[^<]*</title>", "<title>" + title.replace("&", "&amp;") + "</title>", s, count=1)
    def attr(x):
        return x.replace("&", "&amp;").replace('"', "&quot;")
    s = re.sub(r'(<meta\s+name="description"\s+content=")[^"]*(")', r"\g<1>" + attr(meta) + r"\g<2>", s, count=1)
    s = re.sub(r'(<meta\s+content=")[^"]*("\s+name="description")', r"\g<1>" + attr(meta) + r"\g<2>", s, count=1)
    s = re.sub(r'(<meta\s+property="og:title"\s+content=")[^"]*(")', r"\g<1>" + attr(title) + r"\g<2>", s, count=1)
    s = re.sub(r'(<meta\s+content=")[^"]*("\s+property="og:title")', r"\g<1>" + attr(title) + r"\g<2>", s, count=1)
    s = re.sub(r'(<meta\s+property="og:description"\s+content=")[^"]*(")', r"\g<1>" + attr(meta) + r"\g<2>", s, count=1)
    return s, s != o

done = miss = 0
rows = []
for slug, (t, m) in R.items():
    p = os.path.join(ROOT, slug)
    if not os.path.isfile(p):
        print("MISSING", slug); miss += 1; continue
    s = open(p, encoding="utf-8", errors="surrogateescape").read()
    if "Redirecting" in s[:600]:
        print("SKIP redirect", slug); continue
    old_t = (re.search(r"<title>([^<]*)</title>", s) or [None, ""])[1]
    s2, ch = set_meta(s, t, m)
    if ch:
        if APPLY:
            open(p, "w", encoding="utf-8", errors="surrogateescape").write(s2)
        done += 1
        rows.append({"f": slug, "old": old_t, "new": t})
if APPLY:
    with open(LOG, "a") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
print("APPLY" if APPLY else "DRY", "changed", done, "missing", miss, "of", len(R))
