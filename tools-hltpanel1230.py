#!/usr/bin/env python3
# hltpanel1230: write engine-fetched "from £X" fares onto the 54 HLT gap pages
# (title, meta description, fare panel). Fares come from /root/px/hltfares1230.json
# (hlt-booking engine quotes, saloon). Pages carry the hltgaps1230-page marker.
import io, os, json, re, sys

ROOT = "/docker/heathrowlicensedtaxis/html"
APPLY = "--apply" in sys.argv
LOG = "/root/px/hltpanel1230.jsonl"
FARES = json.load(open("/root/px/hltfares1230.json"))

OLD_PANEL = "Every journey is one fixed price for the whole car, agreed when you book and confirmed in writing, with nothing added on the day."

def upd(path, fare):
    if not os.path.exists(path): return {"f": path, "skip": "missing"}
    s = io.open(path, encoding="utf-8", errors="surrogateescape").read()
    if "hltgaps1230-page" not in s: return {"f": path, "skip": "not-gap-page"}
    tm = re.search(r"<title>(.*?)</title>", s, re.S)
    if not tm: return {"f": path, "skip": "no-title"}
    if "Fixed Fare from \u00a3" in tm.group(1): return {"f": path, "skip": "has-fare"}
    orig = s; ch = []
    newtitle = tm.group(1).replace("| Fixed Fare, 24/7", "| Fixed Fare from \u00a3%d | 24/7" % fare)
    s2 = s.replace("<title>%s</title>" % tm.group(1), "<title>%s</title>" % newtitle, 1)
    if s2 != s: s = s2; ch.append("title")
    dm = re.search(r'<meta name="description" content="([^"]*)"', s)
    newdesc = ("From \u00a3%d: " % fare) + (dm.group(1) if dm else "")
    if dm:
        s2 = s.replace(dm.group(0), '<meta name="description" content="%s"' % newdesc, 1)
        if s2 != s: s = s2; ch.append("meta")
    # stale donor twitter tags carried Cambridge text and the Cambridge fare: replace wholesale
    s2 = re.sub(r'(<meta name="twitter:title" content=")[^"]*(")',
                lambda m: m.group(1) + newtitle + m.group(2), s, count=1)
    if s2 != s: s = s2; ch.append("twtitle")
    s2 = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")',
                lambda m: m.group(1) + newdesc + m.group(2), s, count=1)
    if s2 != s: s = s2; ch.append("twdesc")
    s2 = s.replace(OLD_PANEL,
        "Fares start from \u00a3%d for a saloon on this route &mdash; one fixed price for the whole car, "
        "agreed when you book and confirmed in writing, with nothing added on the day." % fare, 1)
    if s2 != s: s = s2; ch.append("panel")
    if APPLY and s != orig:
        io.open(path, "w", encoding="utf-8", errors="surrogateescape").write(s)
    return {"f": path.replace(ROOT, ""), "fare": fare, "changed": ch, "applied": APPLY}

def main():
    out = []
    for slug, rec in FARES.items():
        f1, f2 = rec.get("h2x"), rec.get("x2h")
        if not f1 and not f2:
            out.append({"slug": slug, "skip": "no-fare"}); continue
        fwd = f1 or f2
        rev = f2 or f1
        out.append(upd(os.path.join(ROOT, "heathrow-to-%s" % slug, "index.html"), int(fwd)))
        out.append(upd(os.path.join(ROOT, "%s-to-heathrow" % slug, "index.html"), int(rev)))
    with io.open(LOG, "a", encoding="utf-8") as lg:
        for o in out: lg.write(json.dumps(o) + "\n")
    done = sum(1 for o in out if o.get("changed"))
    print(json.dumps(out[:6], indent=0))
    print("CHANGED", done, "of", len(out), "APPLY", APPLY)

if __name__ == "__main__":
    main()
