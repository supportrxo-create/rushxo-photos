#!/usr/bin/env python3
# mpvword1230: wording pass per the agreed rule + DeepSeek refinements.
#  outbound = taxi + fixed-price modifiers (already in place);
#  arrivals = "meet and greet" lead, "airport chauffeur / executive chauffeur" supporting;
#  MPV bucket adds "people carrier" / small-minibus variants (NOT on WFC - no minibus claims there).
import io, json, sys

APPLY = "--apply" in sys.argv
LOG = "/root/px/mpvword1230.jsonl"

JOBS = [
 ("/docker/lutontaxitransfers/html/mpv-8-seater-taxi-herts-beds-bucks.html", [
   ("Yes. On airport pickups the driver tracks the flight and meets you in arrivals with a name board, and the fare does not change if the flight runs late.",
    "Yes &mdash; every airport pickup is a meet and greet, airport-chauffeur style: the driver tracks the flight, waits in arrivals with a name board, and the fare does not change if the flight runs late."),
   ("See the <a href=\"/fleet/mpv/\">MPV</a> and <a href=\"/fleet/9-seater/\">8&#8211;9 seater</a> in the fleet.",
    "See the <a href=\"/fleet/mpv/\">MPV</a> and <a href=\"/fleet/9-seater/\">8&#8211;9 seater</a> in the fleet &mdash; the same vehicles people search for as a people carrier or small minibus (up to 8 passengers), at the same fixed per-car fares."),
 ]),
 ("/docker/heathrowlicensedtaxis/html/heathrow-mpv-taxi/index.html", [
   ("Yes. The driver tracks the flight, waits in arrivals with a name board and helps load the luggage.",
    "Yes &mdash; every pickup is a meet and greet: the driver tracks the flight, waits in arrivals with a name board and helps load the luggage. Want a boardroom-grade car instead? Ask for an executive chauffeur vehicle when booking."),
   ("Nothing balanced on laps, nothing left to chance at the kerb.",
    "Nothing balanced on laps, nothing left to chance at the kerb. If you searched for a people carrier or an 8-seat minibus into London, these are those vehicles &mdash; one fixed price for the whole car."),
 ]),
 ("/docker/heathrowlicensedtaxis/html/heathrow-mpv-berkshire-hampshire-dorset/index.html", [
   ("<p>The driver tracks the flight and waits in arrivals with a name board",
    "<p>A meet and greet as standard, airport-chauffeur style: the driver tracks the flight and waits in arrivals with a name board"),
 ]),
 ("/docker/gatwick-airporttaxis/site/mpv-8-seater-taxi-kent-sussex-surrey.html", [
   ("<p style=\"margin:0 0 8px\">At the airport the difference is practical. Pre-booked:",
    "<p style=\"margin:0 0 8px\">At the airport the difference is practical. Pre-booked (a meet and greet, airport-chauffeur style):"),
   ("Tell us the headcount and bags and the vehicle is sized to the party &mdash; child seats on request.",
    "Tell us the headcount and bags and the vehicle is sized to the party &mdash; child seats on request. The same cars cover people-carrier and small-minibus searches (up to 8 passengers), always at one fixed fare."),
 ]),
 ("/var/www/woodfordchauffeurcars.co.uk/mpv-chauffeur-essex-east-anglia.html", [
   ("<p>Your chauffeur parks, walks into arrivals and waits with a name board",
    "<p>A full meet and greet on every airport journey: your chauffeur parks, walks into arrivals and waits with a name board"),
 ]),
 ("/var/www/rushxo.co.uk/mpv-8-seater-london-to-uk-cities.html", [
   ("mpv taxi runs, 8 seater airport taxi legs and group airport transfers included.",
    "mpv taxi runs, 8 seater airport taxi legs, people-carrier and small-minibus trips and group airport transfers included."),
   ("Airport legs include flight tracking, and child seats come on request.",
    "Airport legs are met and greeted &mdash; flight tracking and a name board in arrivals &mdash; and child seats come on request."),
 ]),
 ("/docker/banburytaxis/site/mpv-8-seater-taxi-oxfordshire-northamptonshire-warwickshire/index.html", [
   ("<p>Airport pickups include 60 minutes of free waiting after landing",
    "<p>Every airport pickup is a meet and greet: 60 minutes of free waiting are included after landing"),
   ("one vehicle, one price, one receipt.</p>",
    "one vehicle, one price, one receipt. The same cars answer people-carrier and 8-seat minibus searches, priced the same fixed way.</p>"),
 ]),
]

def main():
    out = []
    for path, pairs in JOBS:
        try:
            s = io.open(path, encoding="utf-8", errors="surrogateescape").read()
        except Exception as e:
            out.append({"f": path, "error": str(e)}); continue
        n = 0
        for old, new in pairs:
            if old in s:
                s = s.replace(old, new, 1); n += 1
        if n and APPLY:
            io.open(path, "w", encoding="utf-8", errors="surrogateescape").write(s)
        out.append({"f": path.split("/")[-2] + "/" + path.split("/")[-1], "replaced": n, "of": len(pairs), "applied": APPLY})
        print(out[-1], flush=True)
    with io.open(LOG, "a", encoding="utf-8") as lg:
        for o in out: lg.write(json.dumps(o) + "\n")

if __name__ == "__main__":
    main()
