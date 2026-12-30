#!/usr/bin/env python3
# totgfare1230: now that /api/quote.php is repaired, write real "from £" fares (lowest, GBP,
# "from" in front) into the 120 Dartford-area pages at their <!--totgfare1230:slug--> markers.
import io, os, re, json, sys, time, urllib.request

APPLY = "--apply" in sys.argv
ROOT = "/var/www/taxionthego.co.uk"
LOG = "/root/px/totgfare1230.jsonl"
API = "https://taxionthego.co.uk/api/quote.php"

NAMES = {}  # slug -> display name, parsed from page h1

def quote(pick, drop):
    body = json.dumps({"legs": [{"pickup": {"address": pick, "country": "GB"},
                                 "dropoff": {"address": drop, "country": "GB"},
                                 "date": "2027-01-13", "time": "10:00"}],
                       "passengers": 1, "luggage": 1}).encode()
    req = urllib.request.Request(API, data=body, headers={"content-type": "application/json", "user-agent": "Mozilla/5.0 (totg-fare-pass)"})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            d = json.loads(r.read().decode())
    except Exception as e:
        return None
    try:
        import base64
        tok = d["token"].split(".")[0]
        tok += "=" * (-len(tok) % 4)
        payload = json.loads(base64.b64decode(tok))
        pr = payload["legs"][0]["prices"]
        return {k: v.get("gbp") for k, v in pr.items() if isinstance(v, dict)}
    except Exception:
        return None

def main():
    files = []
    for fn in sorted(os.listdir(ROOT)):
        if not fn.endswith("-taxi.html"): continue
        if not (fn.startswith("dartford-to-") or fn.endswith("-to-dartford-taxi.html")): continue
        p = os.path.join(ROOT, fn)
        s = io.open(p, encoding="utf-8", errors="surrogateescape").read()
        m = re.search(r"<!--totgfare1230:([a-z0-9-]+)-->", s)
        if m: files.append((p, fn, m.group(1)))
    print("files", len(files), flush=True)
    out = []
    for p, fn, slug in files:
        s = io.open(p, encoding="utf-8", errors="surrogateescape").read()
        if "totgfare1230done" in s:
            out.append({"f": fn, "skip": "done"}); continue
        hm = re.search(r"<h1>([^<]*?) to ([^<]*?) Taxi", s)
        if not hm: out.append({"f": fn, "skip": "no-h1"}); continue
        a, b = hm.group(1), hm.group(2)
        pick = ("Dartford, Kent, UK" if a == "Dartford" else a + ", UK")
        drop = ("Dartford, Kent, UK" if b == "Dartford" else b + ", UK")
        v = quote(pick, drop)
        time.sleep(1.8)
        if not v or not v.get("saloon"):
            out.append({"f": fn, "skip": "no-quote"}); continue
        sal, mpv = v["saloon"], v.get("mpv")
        line = ("<p><strong>Fares start from &#163;%d</strong> for a saloon" % sal)
        if mpv: line += " and from &#163;%d for a six-seat MPV" % mpv
        line += (" &mdash; one fixed price for the whole car, locked in before you pay. "
                 "Exact fare depends on your postcode, date and time:</p><!--totgfare1230done-->")
        s2 = s.replace("<!--totgfare1230:%s-->\n<p>One fixed price for the whole car, shown in the booking form before you pay" % slug,
                       "<!--totgfare1230:%s-->" % slug + line + "<p>Confirm yours in the booking form", 1)
        if s2 == s:
            s2 = s.replace("<!--totgfare1230:%s-->" % slug,
                           "<!--totgfare1230:%s-->" % slug + line, 1)
        if APPLY and s2 != s:
            io.open(p, "w", encoding="utf-8", errors="surrogateescape").write(s2)
        out.append({"f": fn, "saloon": sal, "mpv": mpv, "applied": APPLY})
        print(out[-1], flush=True)
    with io.open(LOG, "a", encoding="utf-8") as lg:
        for o in out: lg.write(json.dumps(o) + "\n")
    print("DONE", sum(1 for o in out if o.get("saloon")), "of", len(out))

if __name__ == "__main__":
    main()
