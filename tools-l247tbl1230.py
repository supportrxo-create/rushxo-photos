#!/usr/bin/env python3
# l247tbl1230: refresh the LT247 /luton-airport-taxi-prices/ table from the live l247-booking
# engine (the static table had drifted from what the booking form actually quotes).
# Quotes are for a weekday daytime pickup (2027-01-13 10:00), matching the table's stated basis.
import io, json, re, subprocess, sys, time

APPLY = "--apply" in sys.argv
PAGE = "/docker/lutontaxi247/html/luton-airport-taxi-prices/index.html"
LTN = {"id": "ltn", "label": "Luton Airport (LU2 9LY)", "lat": 51.8763, "lng": -0.3717}
JS = ("let d='';process.stdin.on('data',c=>d+=c);process.stdin.on('end',()=>{"
      "fetch('http://127.0.0.1:3000/api/quote',{method:'POST',"
      "headers:{'content-type':'application/json'},body:d})"
      ".then(r=>r.text()).then(t=>console.log(t)).catch(e=>console.log(JSON.stringify({error:String(e)})));});")

# slug (from row href /luton-airport-to-<slug>-taxi/) -> (label, lat, lng)
D = {
 "luton-town-centre": ("Luton Town Centre", 51.8787, -0.4200),
 "harpenden": ("Harpenden", 51.8175, -0.3524),
 "hitchin": ("Hitchin", 51.9492, -0.2786),
 "st-albans": ("St Albans", 51.7527, -0.3394),
 "dunstable": ("Dunstable", 51.8860, -0.5208),
 "stevenage": ("Stevenage", 51.9038, -0.2015),
 "hemel-hempstead": ("Hemel Hempstead", 51.7530, -0.4486),
 "watford": ("Watford", 51.6565, -0.3903),
 "bedford": ("Bedford", 52.1364, -0.4668),
 "milton-keynes": ("Milton Keynes", 52.0406, -0.7594),
 "wembley": ("Wembley Stadium", 51.5560, -0.2795),
 "paddington": ("Paddington Station, London", 51.5154, -0.1755),
 "islington": ("Islington, London", 51.5362, -0.1030),
 "euston": ("London Euston Station", 51.5282, -0.1337),
 "central-london": ("Charing Cross, Central London", 51.5074, -0.1278),
 "kings-cross": ("King's Cross St Pancras, London", 51.5308, -0.1238),
 "heathrow": ("Heathrow Airport", 51.4700, -0.4543),
 "stansted": ("Stansted Airport", 51.8860, 0.2389),
 "windsor": ("Windsor", 51.4817, -0.6045),
 "twickenham": ("Twickenham Stadium", 51.4559, -0.3415),
 "legoland": ("Legoland Windsor Resort", 51.4627, -0.6490),
 "excel-london": ("ExCeL London", 51.5081, 0.0294),
 "london-city-airport": ("London City Airport", 51.5048, 0.0495),
 "canary-wharf": ("Canary Wharf, London", 51.5054, -0.0235),
 "reading": ("Reading", 51.4543, -0.9781),
 "southend-airport": ("London Southend Airport", 51.5714, 0.6954),
 "gatwick": ("Gatwick Airport", 51.1537, -0.1821),
 "birmingham": ("Birmingham", 52.4862, -1.8904),
 "brighton": ("Brighton", 50.8225, -0.1372),
 "nottingham": ("Nottingham", 52.9548, -1.1581),
}

def quote(label, lat, lng):
    body = json.dumps({"journeys": [{"pickup": LTN,
            "dropoff": {"id": "g1", "label": label, "lat": lat, "lng": lng},
            "date": "2027-01-13", "time": "10:00"}],
            "return": False, "adults": 1, "children": 0, "bags": 1, "childSeats": 0})
    r = subprocess.run(["docker", "exec", "-i", "l247-booking", "node", "-e", JS],
                       input=body.encode(), capture_output=True, timeout=60)
    try:
        q = json.loads(r.stdout.decode().strip() or "{}")
        v = {x.get("key"): x.get("fare") for x in q.get("vehicles", []) if x.get("fare")}
        return v.get("saloon"), v.get("mpv"), v.get("nine")
    except Exception:
        return None, None, None

def main():
    s = io.open(PAGE, encoding="utf-8", errors="surrogateescape").read()
    changed = 0; missing = []
    for slug, (label, lat, lng) in D.items():
        # find this row
        pat = re.compile(r'(<tr><td><a href="/luton-airport-to-%s-taxi/">[^<]*</a></td><td>[^<]*</td><td><b>from \u00a3)(\d+)(</b></td><td>from \u00a3)(\d+)(</td><td>from \u00a3)(\d+)(</td></tr>)' % re.escape(slug))
        m = pat.search(s)
        if not m:
            names = {"central-london": "Central London", "heathrow": "Heathrow",
                     "stansted": "Stansted", "gatwick": "Gatwick",
                     "london-city-airport": "London City Airport",
                     "kings-cross": "King's Cross and St Pancras"}
            nm = names.get(slug)
            if nm:
                pat = re.compile(r'(<tr><td>%s</td><td>[^<]*</td><td><b>from \u00a3)(\d+)(</b></td><td>from \u00a3)(\d+)(</td><td>from \u00a3)(\d+)(</td></tr>)' % re.escape(nm))
                m = pat.search(s)
        if not m:
            missing.append(slug); continue
        sa, mp, ni = quote(label, lat, lng)
        time.sleep(2.5)
        if not (sa and mp and ni):
            missing.append(slug + ":noquote"); continue
        old = (m.group(2), m.group(4), m.group(6))
        new = (str(sa), str(mp), str(ni))
        if old != new:
            s = s[:m.start()] + m.group(1) + new[0] + m.group(3) + new[1] + m.group(5) + new[2] + m.group(7) + s[m.end():]
            changed += 1
        print(slug, "old", "/".join(old), "->", "/".join(new), flush=True)
    if APPLY and changed:
        io.open(PAGE, "w", encoding="utf-8", errors="surrogateescape").write(s)
    print("CHANGED", changed, "MISSING", missing, "APPLY", APPLY)

if __name__ == "__main__":
    main()
