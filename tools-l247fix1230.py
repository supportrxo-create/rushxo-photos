#!/usr/bin/env python3
# l247fix1230: pass 2 of the LT247 route-page fare refresh.
# Pass 1 (l247body1230) updated the vehicle panel + saloon prose. This pass:
#  - sets the Estate row to the MPV fare (engine returns no estate; original pages used estate=mpv)
#  - updates the "(from £N 9-seater)" meta/prose from the engine's nine fare
#  - updates the facts band "<b>£N</b><span>Saloon, one way</span>"
#  - replaces remaining prose occurrences of each page's OLD fares (from pass 1's log) with the new ones
import io, json, os, re, subprocess, sys, time

APPLY = "--apply" in sys.argv
ROOT = "/docker/lutontaxi247/html"
LOG1 = "/root/px/l247body1230.jsonl"
LOG = "/root/px/l247fix1230.jsonl"
LTN = {"id": "ltn", "label": "Luton Airport (LU2 9LY)", "lat": 51.8763, "lng": -0.3717}
JS = ("let d='';process.stdin.on('data',c=>d+=c);process.stdin.on('end',()=>{"
      "fetch('http://127.0.0.1:3000/api/quote',{method:'POST',"
      "headers:{'content-type':'application/json'},body:d})"
      ".then(r=>r.text()).then(t=>console.log(t)).catch(e=>console.log(JSON.stringify({error:String(e)})));});")

def coords():
    out = {}
    src = io.open("/root/px/mega1225.py", encoding="utf-8", errors="surrogateescape").read()
    for m in re.finditer(r"'([a-z0-9-]+)','([^']+)',(-?\d+\.?\d*),(-?\d+\.?\d*)", src):
        out[m.group(1)] = (m.group(2), float(m.group(3)), float(m.group(4)))
    return out

def quote(pickup, dropoff):
    body = json.dumps({"journeys": [{"pickup": pickup, "dropoff": dropoff,
            "date": "2027-01-13", "time": "10:00"}],
            "return": False, "adults": 1, "children": 0, "bags": 1, "childSeats": 0})
    r = subprocess.run(["docker", "exec", "-i", "l247-booking", "node", "-e", JS],
                       input=body.encode(), capture_output=True, timeout=60)
    try:
        q = json.loads(r.stdout.decode().strip() or "{}")
        return {x.get("key"): x.get("fare") for x in q.get("vehicles", []) if x.get("fare")}
    except Exception:
        return {}

def sub_val(s, old, new):
    if old == new: return s, 0
    pat = re.compile(r"\u00a3%d(?![0-9])" % old)
    n = len(pat.findall(s))
    return pat.sub("\u00a3%d" % new, s), n

def main():
    C = coords()
    olds = {}
    if os.path.exists(LOG1):
        for line in io.open(LOG1, encoding="utf-8"):
            try:
                o = json.loads(line)
                if o.get("old"): olds[o["f"]] = o
            except Exception: pass
    out = []
    for d in sorted(os.listdir(ROOT)):
        p = os.path.join(ROOT, d, "index.html")
        if not os.path.isfile(p): continue
        m1 = re.match(r"luton-airport-to-([a-z0-9-]+)-taxi$", d)
        m2 = re.match(r"([a-z0-9-]+)-to-luton-airport-taxi$", d)
        if not (m1 or m2): continue
        slug = (m1 or m2).group(1)
        c = C.get(slug)
        if not c: out.append({"f": d, "skip": "no-coords"}); continue
        lbl, la, ln = c
        dest = {"id": "g1", "label": lbl, "lat": la, "lng": ln}
        v = quote(LTN, dest) if m1 else quote(dest, LTN)
        time.sleep(2.2)
        if not v.get("saloon"): out.append({"f": d, "skip": "no-quote"}); continue
        s = io.open(p, encoding="utf-8", errors="surrogateescape").read()
        orig = s; reps = 0
        # Estate row = MPV fare
        if v.get("mpv"):
            s = re.sub(r"(<td>Estate</td><td>\d+</td><td>\d+</td><td><b>from \u00a3)\d+(</b>)",
                       lambda m: m.group(1) + str(v["mpv"]) + m.group(2), s)
        # 9-seater old value from meta, then replace globally
        nm = re.search(r"\(from \u00a3(\d+) 9-seater\)", s)
        if nm and v.get("nine"):
            s, n = sub_val(s, int(nm.group(1)), v["nine"]); reps += n
        # facts band saloon
        s = re.sub(r"(<b>)\u00a3\d+(</b><span>Saloon, one way</span>)",
                   lambda m: m.group(1) + "\u00a3" + str(v["saloon"]) + m.group(2), s)
        # remaining old values from pass-1 log
        rec = olds.get(d)
        if rec:
            for key in ("mpv", "vclass", "executive", "sixteen", "saloon"):
                ov, nv = rec["old"].get(key), v.get(key)
                if ov and nv:
                    s, n = sub_val(s, ov, nv); reps += n
        if APPLY and s != orig:
            io.open(p, "w", encoding="utf-8", errors="surrogateescape").write(s)
        out.append({"f": d, "reps": reps, "changed": s != orig, "applied": APPLY})
        print(out[-1], flush=True)
    with io.open(LOG, "a", encoding="utf-8") as lg:
        for o in out: lg.write(json.dumps(o) + "\n")
    print("DONE changed", sum(1 for o in out if o.get("changed")), "of", len(out))

if __name__ == "__main__":
    main()
