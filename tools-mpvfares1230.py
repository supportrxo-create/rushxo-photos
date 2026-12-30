#!/usr/bin/env python3
# mpvfares1230: fetch saloon/MPV/8-9-seater fares Luton Airport -> inbound London points
# from the l247-booking and ltt-booking engines (each site uses its own engine's figures).
# Output: /root/px/lmfares1230.json
import json, subprocess, time

LTN = {"id": "ltn", "label": "Luton Airport (LU2 9LY)", "lat": 51.8763, "lng": -0.3717}
DEST = {
 "victoria": ("Victoria, Central London", 51.4952, -0.1441),
 "kings-cross": ("King's Cross St Pancras, London", 51.5308, -0.1238),
 "canary-wharf": ("Canary Wharf, London", 51.5054, -0.0235),
 "wembley": ("Wembley Stadium, London", 51.5560, -0.2795),
 "the-o2": ("The O2 Arena, London", 51.5030, 0.0032),
}
JS = ("let d='';process.stdin.on('data',c=>d+=c);process.stdin.on('end',()=>{"
      "fetch('http://127.0.0.1:3000/api/quote',{method:'POST',"
      "headers:{'content-type':'application/json'},body:d})"
      ".then(r=>r.text()).then(t=>console.log(t)).catch(e=>console.log(JSON.stringify({error:String(e)})));});")

def quote(container, dropoff):
    body = json.dumps({"journeys": [{"pickup": LTN, "dropoff": dropoff,
            "date": "2027-01-13", "time": "10:00"}],
            "return": False, "adults": 6, "children": 0, "bags": 5, "childSeats": 0})
    r = subprocess.run(["docker", "exec", "-i", container, "node", "-e", JS],
                       input=body.encode(), capture_output=True, timeout=60)
    try: return json.loads(r.stdout.decode().strip() or "{}")
    except Exception: return {"error": "parse"}

def main():
    out = {}
    for eng in ("l247-booking", "ltt-booking"):
        out[eng] = {}
        for slug, (label, lat, lng) in DEST.items():
            q = quote(eng, {"id": "g1", "label": label, "lat": lat, "lng": lng})
            v = {x.get("key"): x.get("fare") for x in q.get("vehicles", []) if x.get("fare")}
            out[eng][slug] = {"label": label, "miles": (q.get("legs") or [{}])[0].get("miles"),
                              "saloon": v.get("saloon"), "mpv": v.get("mpv"),
                              "nine": v.get("nine"), "vclass": v.get("vclass")}
            print(eng, slug, out[eng][slug]["saloon"], out[eng][slug]["mpv"], out[eng][slug]["nine"], flush=True)
            time.sleep(3)
    with open("/root/px/lmfares1230.json", "w") as f:
        json.dump(out, f, indent=1)
    print("WROTE /root/px/lmfares1230.json")

if __name__ == "__main__":
    main()
