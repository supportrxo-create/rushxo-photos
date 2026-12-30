#!/usr/bin/env python3
# hltfares1230: fetch real fares from the HLT booking engine (hlt-booking container, /api/quote)
# for the 27 gap destinations x both directions. Saloon/cheapest vehicle = "from" fare.
# No invented prices: every figure comes from the engine itself. Output: /root/px/hltfares1230.json
import json, subprocess, sys, time

LHR = {"id": "lhr", "label": "Heathrow Airport (LHR)", "lat": 51.47, "lng": -0.4543}
# slug -> (label, lat, lng) ; county slugs carry candidate anchor points, min is taken
D = {
 "the-o2": ("The O2 Arena, Peninsula Square, London", 51.5030, 0.0032),
 "excel-london": ("ExCeL London, Royal Victoria Dock", 51.5081, 0.0294),
 "royal-albert-hall": ("Royal Albert Hall, Kensington Gore, London", 51.5009, -0.1774),
 "alexandra-palace": ("Alexandra Palace, London", 51.5942, -0.1309),
 "kia-oval": ("Kia Oval, Kennington, London", 51.4839, -0.1150),
 "olympia": ("Olympia London, Hammersmith Road", 51.4963, -0.2103),
 "ascot": ("Ascot Racecourse, Ascot", 51.4120, -0.6730),
 "tower-of-london": ("Tower of London, London", 51.5081, -0.0759),
 "british-museum": ("British Museum, Great Russell Street, London", 51.5194, -0.1270),
 "madame-tussauds": ("Madame Tussauds, Marylebone Road, London", 51.5226, -0.1557),
 "natural-history-museum": ("Natural History Museum, Cromwell Road, London", 51.4967, -0.1764),
 "st-pauls": ("St Paul's Cathedral, London", 51.5138, -0.0984),
 "thorpe-park": ("Thorpe Park, Chertsey", 51.4063, -0.5117),
 "chessington": ("Chessington World of Adventures", 51.3480, -0.3150),
 "kew-gardens": ("Kew Gardens, Richmond", 51.4787, -0.2956),
 "stonehenge": ("Stonehenge, near Salisbury", 51.1789, -1.8262),
 "harwich": ("Harwich International Port", 51.9475, 1.2545),
 "crawley": ("Crawley, West Sussex", 51.1124, -0.1830),
 "eastbourne": ("Eastbourne, East Sussex", 50.7687, 0.2845),
 "hastings": ("Hastings, East Sussex", 50.8552, 0.5729),
 "waterloo": ("London Waterloo Station", 51.5031, -0.1132),
 "charing-cross": ("London Charing Cross Station", 51.5074, -0.1247),
 "marylebone": ("London Marylebone Station", 51.5226, -0.1631),
 "southend-airport": ("London Southend Airport", 51.5714, 0.6954),
 "biggin-hill": ("London Biggin Hill Airport", 51.3307, 0.0325),
}
# county pages: "from" = cheapest of the candidate towns (nearest edge of the county)
COUNTY = {
 "west-sussex": [("Crawley, West Sussex", 51.1124, -0.1830), ("Horsham, West Sussex", 51.0630, -0.3250)],
 "east-sussex": [("Crowborough, East Sussex", 51.0603, 0.1636), ("Lewes, East Sussex", 50.8738, 0.0097)],
}

JS = ("let d='';process.stdin.on('data',c=>d+=c);process.stdin.on('end',()=>{"
      "fetch('http://127.0.0.1:3000/api/quote',{method:'POST',"
      "headers:{'content-type':'application/json'},body:d})"
      ".then(r=>r.text()).then(t=>console.log(t)).catch(e=>console.log(JSON.stringify({error:String(e)})));});")

def quote(pickup, dropoff):
    body = json.dumps({"journeys": [{"pickup": pickup, "dropoff": dropoff,
            "date": "2027-01-13", "time": "10:00"}],
            "return": False, "adults": 1, "children": 0, "bags": 1, "childSeats": 0})
    r = subprocess.run(["docker", "exec", "-i", "hlt-booking", "node", "-e", JS],
                       input=body.encode(), capture_output=True, timeout=60)
    try:
        return json.loads(r.stdout.decode().strip() or "{}")
    except Exception:
        return {"error": "parse", "raw": r.stdout.decode()[:300], "err": r.stderr.decode()[:200]}

def pl(label, lat, lng):
    return {"id": "gseed", "label": label, "lat": lat, "lng": lng}

def minprice(resp):
    # expect vehicles list with prices somewhere; be liberal
    best = None; veh = None
    def walk(o):
        nonlocal best, veh
        if isinstance(o, dict):
            p = o.get("fare", o.get("price"))
            if isinstance(p, (int, float)) and p > 0 and o.get("fits", True):
                nm = o.get("name") or o.get("key") or o.get("id") or ""
                if best is None or p < best: best, veh = p, nm
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(resp)
    return best, veh

def main():
    out = {}
    jobs = []
    for slug, (label, lat, lng) in D.items():
        jobs.append((slug, [(label, lat, lng)]))
    for slug, cands in COUNTY.items():
        jobs.append((slug, cands))
    for slug, cands in jobs:
        rec = {"h2x": None, "x2h": None, "anchor": None, "raw_sample": None}
        for (label, lat, lng) in cands:
            q1 = quote(LHR, pl(label, lat, lng))
            p1, v1 = minprice(q1)
            q2 = quote(pl(label, lat, lng), LHR)
            p2, v2 = minprice(q2)
            if p1 and (rec["h2x"] is None or p1 < rec["h2x"]):
                rec["h2x"], rec["x2h"], rec["anchor"] = p1, p2, label
                rec["veh"] = v1
                try: rec["miles"] = q1["legs"][0]["miles"]
                except Exception: pass
                if rec["raw_sample"] is None: rec["raw_sample"] = {"vehicles": q1.get("vehicles")}
            time.sleep(0.3)
        out[slug] = rec
        print(slug, rec["h2x"], rec["x2h"], rec.get("veh"), rec["anchor"], flush=True)
    with open("/root/px/hltfares1230.json", "w") as f:
        json.dump(out, f, indent=1)
    print("WROTE /root/px/hltfares1230.json")

if __name__ == "__main__":
    main()
