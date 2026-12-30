#!/usr/bin/env python3
# gltctr1230: GLT zero-click informational pages -> transactional CTA + internal route links + title/meta CTR rewrite.
# Pages from GSC "Search Generative AI Features" export 2026-12-30 (high impressions, zero clicks).
# Rules: no third-party prices, no invented figures, GLT-internal links only, honest service claims
# (fixed fare agreed when you book, 60-min free airport wait, free cancel/change up to 24h, meet and greet).
import io, os, re, sys, json

ROOT = "/docker/getlondontransfer/html"
APPLY = "--apply" in sys.argv
LOG = "/root/px/gltctr1230.jsonl"
MARK = "gltctr1230"

TEL = "+442088889988"
TELTXT = "020 8888 9988"
BOOK = "/getlondontransfer-booking/"

# Per-page: (file, new_title, new_meta, cta_heading, cta_line, [(href,anchor),...])
PAGES = [
 ("london-taxi-for-us-visitors.html",
  "London Taxi Guide for US Visitors | Book a Fixed-Fare Transfer",
  "Visiting London from the US? Skip the taxi-rank guesswork: pre-book a fixed-fare car with meet and greet at Heathrow or Gatwick and pay by card. Free cancellation up to 24h.",
  "Land with your car already booked",
  "Your driver tracks the flight, meets you in arrivals with a name board and the fare is fixed when you book &mdash; no meter, no surge pricing.",
  [("/heathrow-to-central-london.html","Heathrow to central London transfers"),
   ("/gatwick-to-central-london.html","Gatwick to central London transfers"),
   ("/step-free-airport-transfers.html","Step-free airport transfers")]),
 ("is-2-hours-before-flight-enough.html",
  "Is 2 Hours Before a Flight Enough? | Plan Your Pickup Time",
  "Whether 2 hours is enough depends on airport, terminal and bags. Work backwards from check-in and pre-book a fixed-fare pickup timed to your flight.",
  "Take the guesswork out of the pickup time",
  "Tell us the flight and we time the pickup around check-in &mdash; one fixed fare agreed when you book, free changes up to 24 hours before.",
  [("/what-time-to-leave-for-airport.html","What time to leave for the airport"),
   ("/how-early-arrive-heathrow.html","How early to arrive at Heathrow"),
   ("/how-early-arrive-gatwick.html","How early to arrive at Gatwick")]),
 ("blog/heathrow-terminal-walking-times.html",
  "Heathrow Terminal Walking Times | Gates, Arrivals &amp; Pickup",
  "How long the walk really takes at each Heathrow terminal, from gate to arrivals. Pre-book a fixed-fare pickup and your driver waits with a name board.",
  "Your driver is already waiting",
  "We track the flight and include 60 minutes of free waiting at the airport, so a long walk from the gate costs you nothing.",
  [("/heathrow-to-central-london.html","Heathrow to central London transfers"),
   ("/heathrow-airport-transfers.html","Heathrow airport transfers"),
   ("/is-2-hours-before-flight-enough.html","Is 2 hours before a flight enough?")]),
 ("how-early-arrive-gatwick.html",
  "How Early to Arrive at Gatwick | Timed Fixed-Fare Pickups",
  "How early to be at Gatwick for short-haul and long-haul, and when to leave. Pre-book a fixed-fare car timed to check-in, with free changes up to 24h.",
  "Leave at the right time, not the safe-side time",
  "Give us the flight and pickup postcode and the car arrives timed to check-in &mdash; one fixed fare for the whole car, agreed when you book.",
  [("/gatwick-to-central-london.html","Gatwick to central London transfers"),
   ("/gatwick-airport-transfers.html","Gatwick airport transfers"),
   ("/what-time-to-leave-for-airport.html","What time to leave for the airport")]),
 ("what-time-to-leave-for-airport.html",
  "What Time to Leave for the Airport? | Pickup Timed to Your Flight",
  "Work out when to leave for Heathrow, Gatwick, Stansted or Luton &mdash; and pre-book a fixed-fare pickup timed to your check-in rather than guessing traffic.",
  "We do the working-out for you",
  "Booked cars are timed to the flight, not the clock on the wall: fixed fare, flight tracking and a driver who plans the route before you wake up.",
  [("/is-2-hours-before-flight-enough.html","Is 2 hours before a flight enough?"),
   ("/how-early-arrive-heathrow.html","How early to arrive at Heathrow"),
   ("/how-early-arrive-stansted.html","How early to arrive at Stansted")]),
 ("closest-airport-to-o2-arena.html",
  "Closest Airport to the O2 Arena | Fixed-Fare Transfers to the O2",
  "London City is closest to the O2, with Heathrow, Gatwick and Stansted compared. Pre-book a fixed-fare car to the O2 and arrive before doors open.",
  "Going to a show at the O2?",
  "Pre-book the car to the O2 and back: one fixed fare each way for the whole car, with the return waiting when the encore ends.",
  [("/routes-to-o2-arena.html","Transfers to the O2 Arena"),
   ("/london-city-airport-taxi.html","London City Airport taxi"),
   ("/blog/black-cab-app-or-prebooked.html","Black cab, app or pre-booked?")]),
 ("how-early-arrive-stansted.html",
  "How Early to Arrive at Stansted | Timed Fixed-Fare Pickups",
  "How early to be at Stansted for Ryanair and other flights, and when to set off. Pre-book a fixed-fare pickup timed to check-in, free changes up to 24h.",
  "Stansted without the 3am panic",
  "Early flight? The car is booked, the fare is fixed and the driver plans the night-road route &mdash; you just set one alarm.",
  [("/stansted-to-central-london.html","Stansted to central London transfers"),
   ("/stansted-airport-transfers.html","Stansted airport transfers"),
   ("/what-time-to-leave-for-airport.html","What time to leave for the airport")]),
 ("blog/best-time-to-travel-to-heathrow.html",
  "Best Time to Travel to Heathrow | Beat the M4 &amp; M25 Peaks",
  "When Heathrow roads are quietest, when they jam, and how a pre-booked fixed-fare car plans around both. Flight-timed pickups, 24/7.",
  "Whatever time you fly, the fare is fixed",
  "Peak traffic changes the journey time, not your price: one fixed fare agreed when you book, and the pickup time planned around the roads.",
  [("/heathrow-to-central-london.html","Heathrow to central London transfers"),
   ("/heathrow-airport-transfers.html","Heathrow airport transfers"),
   ("/blog/heathrow-terminal-walking-times.html","Heathrow terminal walking times")]),
 ("blog/thameslink-vs-luton-airport-express-and-coaches.html",
  "Thameslink vs Coaches to Luton | And the Door-to-Door Option",
  "Thameslink, the DART and coaches to Luton Airport compared honestly &mdash; and when a pre-booked fixed-fare car door-to-door wins on time or luggage.",
  "Luggage, kids or a 4am start?",
  "That is when door-to-door wins: one fixed fare for the whole car to Luton Airport, no platform changes, no dragging cases up steps.",
  [("/luton-to-central-london.html","Luton to central London transfers"),
   ("/luton-airport-taxi.html","Luton Airport taxi"),
   ("/step-free-airport-transfers.html","Step-free airport transfers")]),
 ("consolidated-vat-invoice-taxi-trips.html",
  "Consolidated VAT Invoices for Taxi Trips | Corporate Account",
  "One consolidated VAT invoice for all your company's taxi trips instead of a shoebox of receipts. Set up a corporate account with fixed fares and card payment.",
  "One invoice, every trip, VAT shown",
  "Open a corporate account and finance gets a single consolidated VAT invoice &mdash; every journey listed, nothing to chase.",
  [("/corporate-taxi-account.html","Corporate taxi accounts"),
   ("/corporate-taxi-account-vs-expense-claims.html","Account vs expense claims"),
   ("/duty-of-care-corporate-taxi-accounts.html","Duty of care for corporate travel")]),
 ("corporate-taxi-account-vs-expense-claims.html",
  "Corporate Taxi Account vs Expense Claims | Which Works Better?",
  "Expense claims scatter receipts across the team; a corporate account puts every trip on one VAT invoice at fixed fares. Compare both, then set up in a day.",
  "Stop processing taxi receipts one by one",
  "A corporate account replaces the claim pile with one consolidated VAT invoice and fixed fares the team cannot inflate.",
  [("/corporate-taxi-account.html","Corporate taxi accounts"),
   ("/consolidated-vat-invoice-taxi-trips.html","Consolidated VAT invoices"),
   ("/duty-of-care-corporate-taxi-accounts.html","Duty of care for corporate travel")]),
 ("how-early-arrive-luton.html",
  "How Early to Arrive at Luton Airport | Timed Fixed-Fare Pickups",
  "How early to be at Luton for easyJet, Wizz and Ryanair flights, and when to leave. Pre-book a fixed-fare pickup timed to check-in, free changes up to 24h.",
  "Luton at dawn, without the stress",
  "The car is booked, the fare fixed and the driver tracks the clock so you do not have to &mdash; door to terminal in one hop.",
  [("/luton-to-central-london.html","Luton to central London transfers"),
   ("/luton-airport-taxi.html","Luton Airport taxi"),
   ("/blog/thameslink-vs-luton-airport-express-and-coaches.html","Thameslink vs coaches to Luton")]),
 ("corporate-taxi-account.html",
  "Corporate Taxi Account | Fixed Fares &amp; One Monthly VAT Invoice",
  "A corporate taxi account for London and airport travel: fixed fares, priority bookings, duty-of-care reporting and one consolidated monthly VAT invoice.",
  "Set up your company account this week",
  "Fixed fares for every booking, one monthly VAT invoice and a direct line for your team &mdash; tell us your typical routes and we set it up.",
  [("/corporate-taxi-account-vs-expense-claims.html","Account vs expense claims"),
   ("/consolidated-vat-invoice-taxi-trips.html","Consolidated VAT invoices"),
   ("/heathrow-to-central-london.html","Heathrow to central London transfers")]),
 ("duty-of-care-corporate-taxi-accounts.html",
  "Duty of Care &amp; Corporate Taxi Accounts | Safer Staff Travel",
  "Duty of care means knowing who drove your staff, when and where. A corporate account gives licensed drivers, tracked bookings and a full journey record.",
  "Show your duty of care in one report",
  "Every account journey is pre-booked with a licensed operator and recorded &mdash; who travelled, with which driver, on which route.",
  [("/corporate-taxi-account.html","Corporate taxi accounts"),
   ("/corporate-taxi-account-vs-expense-claims.html","Account vs expense claims"),
   ("/consolidated-vat-invoice-taxi-trips.html","Consolidated VAT invoices")]),
 ("how-early-arrive-heathrow.html",
  "How Early to Arrive at Heathrow | Timed Fixed-Fare Pickups",
  "How early to be at Heathrow by terminal and flight type, and when to leave. Pre-book a fixed-fare pickup timed to check-in, with free changes up to 24h.",
  "Heathrow check-in, minus the guesswork",
  "Give us the flight and we time the pickup to the terminal and the traffic &mdash; one fixed fare for the whole car, agreed when you book.",
  [("/heathrow-to-central-london.html","Heathrow to central London transfers"),
   ("/heathrow-airport-transfers.html","Heathrow airport transfers"),
   ("/blog/best-time-to-travel-to-heathrow.html","Best time to travel to Heathrow")]),
 ("blog/free-london-viewpoints-sky-garden-alternatives.html",
  None, None,
  "Seeing London in one day?",
  "Pre-book the car between viewpoints and the driver waits while you take the photos &mdash; one fixed fare for the whole route.",
  [("/st-pauls-cathedral-taxi.html","St Paul's Cathedral viewpoint taxi"),
   ("/blog/extreme-day-trips-from-london.html","Extreme day trips from London"),
   ("/hyde-park-taxi.html","Hyde Park taxi")]),
 ("blog/london-museum-smithfield-visitor-guide.html",
  None, None,
  "Museum day without the Tube stairs",
  "Door to door from your hotel to Smithfield and back, step-free if you need it &mdash; one fixed fare, booked in two minutes.",
  [("/step-free-airport-transfers.html","Step-free transfers"),
   ("/tower-of-london-taxi.html","Tower of London taxi"),
   ("/st-pauls-cathedral-taxi.html","St Paul's Cathedral taxi")]),
 ("blog/gatwick-express-vs-southern-thameslink.html",
  None, None,
  "Trains compared &mdash; now the third option",
  "With bags or a group, a pre-booked car door-to-door often beats both trains on real journey time: one fixed fare for the whole car.",
  [("/gatwick-to-central-london.html","Gatwick to central London transfers"),
   ("/gatwick-airport-transfers.html","Gatwick airport transfers"),
   ("/how-early-arrive-gatwick.html","How early to arrive at Gatwick")]),
 ("closest-airport-to-tottenham-hotspur-stadium.html",
  None, None,
  "Match day at the Tottenham Hotspur Stadium?",
  "Pre-book the car to the ground and the pickup for full time &mdash; fixed fares both ways, no post-match surge.",
  [("/tottenham-hotspur-stadium-taxi.html","Tottenham Hotspur Stadium taxi"),
   ("/stansted-to-central-london.html","Stansted to central London transfers"),
   ("/luton-airport-taxi.html","Luton Airport taxi")]),
]

CTA_CSS = ("<style id='gltctr1230css'>.gctr{margin:26px 0;padding:22px 24px;border-radius:14px;"
 "background:linear-gradient(135deg,#0c1b33,#14305c);color:#f2f6ff;box-shadow:0 10px 26px rgba(10,25,55,.25)}"
 ".gctr h2{margin:0 0 8px;font-size:1.25rem;color:#ffd166}.gctr p{margin:0 0 14px;line-height:1.55;color:#dbe6fa}"
 ".gctr .gb{display:flex;flex-wrap:wrap;gap:10px}.gctr a.gbtn{display:inline-block;padding:11px 20px;border-radius:999px;"
 "font-weight:700;text-decoration:none;background:#ffd166;color:#0c1b33}.gctr a.gcall{display:inline-block;padding:11px 20px;"
 "border-radius:999px;font-weight:700;text-decoration:none;border:2px solid #9db8e8;color:#f2f6ff}"
 ".gctr .grel{margin:14px 0 0;padding:0;list-style:none;display:flex;flex-wrap:wrap;gap:8px}"
 ".gctr .grel a{display:inline-block;padding:7px 14px;border-radius:999px;background:rgba(255,255,255,.1);"
 "color:#cfe0ff;text-decoration:none;font-size:.88rem;border:1px solid rgba(157,184,232,.4)}"
 "@media(max-width:560px){.gctr{padding:18px 16px}}</style>")

def link_ok(u):
    p = u.lstrip("/")
    if p.endswith("/"): p += "index.html"
    return os.path.exists(os.path.join(ROOT, p))

def cta_html(h, line, links):
    lis = "".join("<li><a href='%s'>%s</a></li>" % (u, a) for u, a in links)
    return ("<aside class='gctr' id='%s' aria-label='Book a transfer'><h2>%s</h2><p>%s</p>"
            "<div class='gb'><a class='gbtn' href='%s'>Get a fixed fare &amp; book</a>"
            "<a class='gcall' href='tel:%s'>Call %s</a></div>"
            "<ul class='grel'>%s</ul></aside>") % (MARK, h, line, BOOK, TEL, TELTXT, lis)

def main():
    out = []
    for row in PAGES:
        f, title, meta, h, line, links = row
        path = os.path.join(ROOT, f)
        if not os.path.exists(path):
            out.append({"f": f, "skip": "missing"}); continue
        s = io.open(path, encoding="utf-8", errors="surrogateescape").read()
        orig = s
        changed = []
        dropped = [u for u, a in links if not link_ok(u)]
        links = [(u, a) for u, a in links if link_ok(u)]
        if MARK in s:
            out.append({"f": f, "skip": "already"}); continue
        # title/meta
        if title:
            s2 = re.sub(r"<title>.*?</title>", "<title>%s</title>" % title, s, count=1, flags=re.S)
            if s2 != s: s = s2; changed.append("title")
        if meta:
            s2 = re.sub(r'(<meta name="description" content=")[^"]*(")',
                        lambda m: m.group(1) + meta.replace("&amp;", "&").replace('"', "&quot;") + m.group(2), s, count=1)
            if s2 == s:
                s2 = re.sub(r"(<meta name='description' content=')[^']*(')",
                            lambda m: m.group(1) + meta.replace("&amp;", "&") + m.group(2), s, count=1)
            if s2 == s:
                s2 = re.sub(r'(<meta content=")[^"]*(" name="description")',
                            lambda m: m.group(1) + meta.replace("&amp;", "&").replace('"', "&quot;") + m.group(2), s, count=1)
            if s2 != s: s = s2; changed.append("meta")
        # CTA: insert after first </p> following <h1 (keeps intro), else after <h1..</h1>
        block = CTA_CSS + cta_html(h, line, links)
        m = re.search(r"<h1[^>]*>.*?</h1>", s, re.S)
        if m:
            pend = s.find("</p>", m.end())
            pos = (pend + 4) if (pend != -1 and pend - m.end() < 2500) else m.end()
            s = s[:pos] + "\n" + block + "\n" + s[pos:]
            changed.append("cta")
        else:
            out.append({"f": f, "skip": "no-h1"}); continue
        if APPLY and s != orig:
            io.open(path, "w", encoding="utf-8", errors="surrogateescape").write(s)
        o = {"f": f, "changed": changed, "applied": APPLY}
        if dropped: o["dropped_links"] = dropped
        out.append(o)
    with io.open(LOG, "a", encoding="utf-8") as lg:
        for o in out: lg.write(json.dumps(o) + "\n")
    print(json.dumps(out, indent=0))

if __name__ == "__main__":
    main()
