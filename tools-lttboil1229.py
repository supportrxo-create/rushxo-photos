#!/usr/bin/env python3
"""Reword sitewide template boilerplate on lutontaxitransfers.co.uk (LTT) so the
same lines no longer appear word-for-word on lutontaxi247.com. Facts, capacities
and approved service claims are kept identical; only the wording changes.
Undo log: /root/px/lttboil1229.jsonl (path + original text per replacement)."""
import os, json, sys

ROOT = '/docker/lutontaxitransfers/html'
UNDO = '/root/px/lttboil1229.jsonl'
APPLY = '--apply' in sys.argv

# exact text-node strings as they appear in LTT HTML -> reworded equivalents
MAP = [
 ("Fixed fare confirmed at booking \u2014 no meters, no surge pricing, no surprises on the day",
  "The fare you confirm when booking is the fare you pay \u2014 no meter, no surge rates, nothing added on the day"),
 ("Free waiting time: 60 minutes at airports, 30 minutes at other pickups",
  "Waiting time comes included: a free 60 minutes on airport pickups and 30 minutes everywhere else"),
 ("Flight and ship tracking \u2014 your driver adjusts for delays automatically",
  "We monitor your flight or sailing, and your driver adjusts around delays without you doing a thing"),
 ("Door-to-door meet and greet with help loading luggage",
  "Meet and greet right at the door, with a hand loading your luggage"),
 ("Card payment, company invoicing, and VAT receipts available",
  "Pay by card, arrange company invoicing or ask for a VAT receipt"),
 ("3 passengers, 2 suitcases. Mercedes E-Class or similar. Best for one or two travellers and business journeys.",
  "Seats 3 with 2 suitcases in a Mercedes E-Class or similar \u2014 the sensible pick for one or two travellers and business trips."),
 ("3 passengers, 4 suitcases. Extra boot room for family trips and longer stays away. Same comfort, more room.",
  "Seats 3 with 4 suitcases. A larger boot suits family holidays and longer stays away \u2014 comfort unchanged, with extra space."),
 ("5-6 passengers, 5 suitcases. Ideal when children, child seats or a shared airport run are involved.",
  "Room for 5-6 passengers and 5 suitcases \u2014 the right choice where children, child seats or a shared airport run are part of the plan."),
 ("3 passengers, 2 suitcases. Mercedes S-Class or BMW 7 Series. Leather interior, premium finish \u2014 corporate and VIP.",
  "Carries 3 passengers and 2 suitcases in a Mercedes S-Class or BMW 7 Series \u2014 leather cabin and a premium finish for corporate and VIP travel."),
 ("8 passengers, 8 suitcases. Groups, sports squads and conference groups \u2014 one vehicle, everybody in it.",
  "Takes 8 passengers with 8 suitcases, so groups, sports squads and conference parties all travel in a single vehicle."),
 ("We track your flight or ship. If a late landing simply means your driver keeps waiting \u2014 no fee and no rebooking.",
  "Your flight or ship is tracked for you: land late and the driver simply waits on, with no charge and nothing to rebook."),
 ("The price covers the whole car, not each seat. Four people pay exactly what one person would.",
  "You pay for the car, never per seat \u2014 four travellers pay the same total as one."),
 ("Cruise port at 5 AM, red-eye at Heathrow, train to make \u2014 your car is waiting before you walk out.",
  "A 5 AM cruise departure, a red-eye into Heathrow or a train you must catch \u2014 the car is already outside when you walk out."),
 ("Early morning, rush hour, rainy Friday \u2014 same price.",
  "Rush hour, a rainy Friday or a dawn start \u2014 the price never moves."),
]

pages = 0
repl = {o: 0 for o, n in MAP}
undo = open(UNDO, 'w') if APPLY else None
for dp, dn, fn in os.walk(ROOT):
    if 'booking-logs' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        try:
            s = open(p, encoding='utf-8').read()
        except Exception:
            continue
        s2 = s
        hits = []
        for o, n in MAP:
            if o in s2:
                hits.append(o)
                repl[o] += s2.count(o)
                s2 = s2.replace(o, n)
        if hits and s2 != s:
            pages += 1
            if APPLY:
                undo.write(json.dumps({'path': p, 'strings': hits}, ensure_ascii=False) + '\n')
                open(p, 'w', encoding='utf-8').write(s2)
if undo:
    undo.close()
print(('APPLIED' if APPLY else 'DRY RUN') + f': {pages} pages changed')
for o, n in MAP:
    print(repl[o], '|', o[:60])
