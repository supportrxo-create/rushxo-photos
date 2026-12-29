#!/usr/bin/env python3
"""LTT pass 2: paraphrase the recurring stock sentences in the body copy.

Same approved claims (fixed fare at booking, flight/ship tracking, meet and
greet, luggage help, per-car pricing), different wording, so LTT stops sharing
LT247's exact sentences. Facts (miles, minutes, fares, places) are untouched.
"""
import os, re, sys, json

ROOT = '/docker/lutontaxitransfers/html'
LOG = '/root/px/lttdiff2-1229.jsonl'
APPLY = '--apply' in sys.argv
UNDO = '--undo' in sys.argv
SKIP = {'booking-logs', 'node_modules', '.git'}
DASH = r'(?:\u2014|&mdash;|&#8212;)'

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

RULES = [
    (re.compile(r'quote one fixed fare per car before you book %s no meter, no surge and nothing added on the day\.' % DASH),
     'give you a single all-in price for the whole car when you book \u2014 nothing on a meter, no surge, and no surprises on the day.'),
    (re.compile(r'we collect from your exact address, help with luggage, and for airport and port pickups we track your flight or ship and wait with a name board\.'),
     'your driver comes to the door, lends a hand with the bags, and on airport and port pickups watches your flight or ship and stands in arrivals with a name board.'),
    (re.compile(r' for guidance; your driver follows live traffic on the day\.'),
     ' as a guide; on the day your driver takes the best route for live traffic.'),
    (re.compile(r', sports teams, conference transfers %s everyone travels together\.' % DASH),
     ', sports squads and conference groups \u2014 one vehicle, everybody in it.'),
    (re.compile(r' luggage space for families and longer stays\.'),
     ' boot room for family trips and longer stays away.'),
    (re.compile(r' for families with children or groups sharing a ride to the airport\.'),
     ' when children, child seats or a shared airport run are involved.'),
    (re.compile(r' for solo travellers, couples and business trips\.'),
     ' for one or two travellers and business journeys.'),
    (re.compile(r' train to catch %s the car is there before you are\.' % DASH),
     ' train to make \u2014 your car is waiting before you walk out.'),
    (re.compile(r' fare is per car, not per person\.'),
     ' price covers the whole car, not each seat.'),
    (re.compile(r'A family of four pays the same as a solo traveller\.'),
     'Four people pay exactly what one person would.'),
    (re.compile(r' your fare is locked in when you book\.'),
     ' the amount you book at is the amount you pay.'),
    (re.compile(r' it lands late, your driver waits %s no rebooking, no extra charge\.' % DASH),
     ' a late landing simply means your driver keeps waiting \u2014 no fee and no rebooking.'),
    (re.compile(r'-mile run in normal traffic; allow extra at peak times\.'),
     '-mile journey in typical traffic; build in a margin at busy times.'),
    (re.compile(r' fares are fixed and include all charges\.'),
     ' fares are set in advance with every charge included.'),
    (re.compile(r' and times are estimates for planning; your exact fixed fare and timings are confirmed when'),
     ' and times shown are planning estimates; the exact fixed fare and timing are confirmed when'),
    (re.compile(r'What is the journey time from '),
     'How long is the drive from '),
    (re.compile(r'How do I get from '),
     'What is the best way from '),
]

logfh = open(LOG, 'w', encoding='utf-8') if APPLY else None
done = untouched = subs_total = 0
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP]
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        h = open(p, encoding='utf-8', errors='replace').read()
        out = h
        n = 0
        for rx, rep in RULES:
            out, k = rx.subn(rep, out)
            n += k
        if n and out != h:
            done += 1; subs_total += n
            if APPLY:
                logfh.write(json.dumps({'p': p, 'o': h}) + '\n'); logfh.flush()
                open(p, 'w', encoding='utf-8').write(out)
        else:
            untouched += 1

print('%s: %d pages, %d replacements, %d untouched'
      % ('APPLIED' if APPLY else 'DRY RUN', done, subs_total, untouched))
if logfh:
    logfh.close()
