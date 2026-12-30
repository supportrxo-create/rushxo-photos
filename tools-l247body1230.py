#!/usr/bin/env python3
# l247body1230: refresh per-vehicle fares on LT247 route pages from the live l247-booking engine.
# Pages had drifted from what the booking form quotes (dynamic fixed pricing) - policy: show the
# lowest (off-peak weekday) figure with "from" in front. Coords come from the original generator's
# table in /root/px/mega1225.py. Also re-bases the group strip on the prices page to the same quotes.
import io, json, os, re, subprocess, sys, time

APPLY = "--apply" in sys.argv
ROOT = "/docker/lutontaxi247/html"
LOG = "/root/px/l247body1230.jsonl"
LTN = {"id": "ltn", "label": "Luton Airport (LU2 9LY)", "lat": 51.8763, "lng": -0.3717}
JS = ("let d='';process.stdin.on('data',c=>d+=c);process.stdin.on('end',()=>{"
      "fetch('http://127.0.0.1:3000/api/quote',{method:'POST',"
      "headers:{'content-type':'application/json'},body:d})"
      ".then(r=>r.text()).then(t=>console.log(t)).catch(e=>console.log(JSON.stringify({error:String(e)})));});")

VMAP = [("Saloon", "saloon"), ("Estate", "estate"), ("Executive", "executive"),
        ("MPV", "mpv"), ("V-Class", "vclass"), ("9-Seater", "nine"),
        ("9 Seater", "nine"), ("16-Seater", "sixteen"), ("16 Seater", "sixteen")]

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

def refresh_page(path, v):
    s = io.open(path, encoding="utf-8", errors="surrogateescape").read()
    orig = s
    oldv = {}
    for label, key in VMAP:
        m = re.search(r"<td>%s</td><td>\d+</td><td>\d+</td><td><b>from \u00a3(\d+)</b>" % re.escape(label), s)
        if m and v.get(key):
            oldv.setdefault(key, int(m.group(1)))
            s = re.sub(r"(<td>%s</td><td>\d+</td><td>\d+</td><td><b>from \u00a3)\d+(</b>)" % re.escape(label),
                       lambda mm: mm.group(1) + str(v[key]) + mm.group(2), s)
    sal_old, sal_new = oldv.get("saloon"), v.get("saloon")
    nine_old, nine_new = oldv.get("nine"), v.get("nine")
    if sal_old and sal_new:
        s = s.replace("Fixed Price from \u00a3%d" % sal_old, "Fixed Price from \u00a3%d" % sal_new)
        s = s.replace("from \u00a3%d in a saloon" % sal_old, "from \u00a3%d in a saloon" % sal_new)
    if nine_old and nine_new:
        s = s.replace("(from \u00a3%d 9-seater)" % nine_old, "(from \u00a3%d 9-seater)" % nine_new)
    # remaining prose references to the old saloon figure
    if sal_old and sal_new and sal_old != sal_new:
        s = s.replace("from \u00a3%d" % sal_old, "from \u00a3%d" % sal_new)
    leftovers = 0
    for key, ov in oldv.items():
        nv = v.get(key)
        if nv and ov != nv:
            leftovers += s.count("\u00a3%d" % ov)
    if APPLY and s != orig:
        io.open(path, "w", encoding="utf-8", errors="surrogateescape").write(s)
    return {"f": os.path.basename(os.path.dirname(path)), "old": oldv,
            "new": {k: v.get(k) for k in oldv}, "leftover_hits": leftovers,
            "changed": s != orig, "applied": APPLY}

def fix_strip(cache):
    p = os.path.join(ROOT, "luton-airport-taxi-prices", "index.html")
    s = io.open(p, encoding="utf-8", errors="surrogateescape").read()
    orig = s
    for lbl, slug in [("Victoria (central London)", "victoria-station"), ("King&#8217;s Cross St Pancras", "kings-cross"),
                      ("Canary Wharf", "canary-wharf"), ("Wembley Stadium", "wembley-stadium"), ("The O2", "the-o2")]:
        v = cache.get(slug)
        if not v or not v.get("mpv"): continue
        s = re.sub(r"(<tr><td>%s</td><td>&#163;)\d+(</td><td>&#163;)\d+(</td><td>&#163;)\d+(</td></tr>)" % re.escape(lbl),
                   lambda m: m.group(1) + str(v["saloon"]) + m.group(2) + str(v["mpv"]) + m.group(3) + str(v["nine"]) + m.group(4), s)
    vic = cache.get("victoria-station")
    if vic and vic.get("nine"):
        import math
        s = re.sub(r"works out at about &#163;\d+ each",
                   "works out at about &#163;%d each" % int(math.ceil(vic["nine"] / 8.0)), s)
    if APPLY and s != orig:
        io.open(p, "w", encoding="utf-8", errors="surrogateescape").write(s)
    return {"f": "prices-strip", "changed": s != orig, "applied": APPLY}

def main():
    C = coords()
    # extra anchors not guaranteed in mega table
    C.setdefault("victoria-station", ("Victoria, Central London", 51.4952, -0.1441))
    C.setdefault("kings-cross", ("King's Cross St Pancras, London", 51.5308, -0.1238))
    C.setdefault("canary-wharf", ("Canary Wharf, London", 51.5054, -0.0235))
    C.setdefault("wembley-stadium", ("Wembley Stadium, London", 51.5560, -0.2795))
    C.setdefault("the-o2", ("The O2 Arena, London", 51.5030, 0.0032))
    out = []; cache = {}
    dirs = sorted(os.listdir(ROOT))
    jobs = []
    for d in dirs:
        p = os.path.join(ROOT, d, "index.html")
        if not os.path.isfile(p): continue
        m1 = re.match(r"luton-airport-to-([a-z0-9-]+)-taxi$", d)
        m2 = re.match(r"([a-z0-9-]+)-to-luton-airport-taxi$", d)
        if m1: jobs.append((p, m1.group(1), True))
        elif m2: jobs.append((p, m2.group(1), False))
    print("jobs", len(jobs), flush=True)
    # strip quotes first
    for slug in ["victoria-station", "kings-cross", "canary-wharf", "wembley-stadium", "the-o2"]:
        lbl, la, ln = C[slug]
        cache[slug] = quote(LTN, {"id": "g1", "label": lbl, "lat": la, "lng": ln})
        time.sleep(2.5)
    out.append(fix_strip(cache))
    for p, slug, outbound in jobs:
        key = (slug, outbound)
        c = C.get(slug) or C.get(slug + "-station")
        if not c:
            out.append({"f": slug, "skip": "no-coords"}); continue
        lbl, la, ln = c
        dest = {"id": "g1", "label": lbl, "lat": la, "lng": ln}
        v = quote(LTN, dest) if outbound else quote(dest, LTN)
        time.sleep(2.5)
        if not v.get("saloon"):
            out.append({"f": slug, "skip": "no-quote"}); continue
        out.append(refresh_page(p, v))
        print(out[-1], flush=True)
    with io.open(LOG, "a", encoding="utf-8") as lg:
        for o in out: lg.write(json.dumps(o) + "\n")
    ch = sum(1 for o in out if o.get("changed"))
    print("DONE changed", ch, "of", len(out), "APPLY", APPLY)

if __name__ == "__main__":
    main()
