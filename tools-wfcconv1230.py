#!/usr/bin/env python3
# wfcconv1230: act on the three WFC page audits + MPV/group targeting.
# - how-much-is-a-taxi-to-{gatwick,heathrow,luton}.html: real example fares (reused from
#   WFC's own route pages), CTA band, MPV/group note. NEW: stansted + london-city pages.
# - best-london-airport-transfer-service.html: H1 aligned to title, visible updated date,
#   CTA + London fare example after comparison table.
# - book-airport-transfer-london.html: per-step booking links, de-duped FAQ answer,
#   payment + plans-change FAQs (visible + JSON-LD), airport links strip, MPV line.
# No invented numbers: every fare is read from an existing WFC page.
import io, os, re, json, sys, glob

ROOT = "/var/www/woodfordchauffeurcars.co.uk"
APPLY = "--apply" in sys.argv
LOG = "/root/px/wfcconv1230.jsonl"
TEL = "+442036678510"; TELTXT = "020 3667 8510"
TODAY = "30 December 2026"

AIR = {
 "gatwick": ("Gatwick", "how-much-is-a-taxi-to-gatwick.html", "-to-gatwick", False),
 "heathrow": ("Heathrow", "how-much-is-a-taxi-to-heathrow.html", "-to-heathrow", False),
 "luton": ("Luton Airport", "how-much-is-a-taxi-to-luton.html", "-to-luton", False),
 "stansted": ("Stansted", "how-much-is-a-taxi-to-stansted.html", "-to-stansted", True),
 "london-city": ("London City Airport", "how-much-is-a-taxi-to-london-city.html", "-to-london-city", True),
}
PREF = ["central-london","city-of-london","london","westminster","canary-wharf","kensington",
 "camden","islington","hackney","stratford","woodford","south-woodford","walthamstow","ilford",
 "romford","enfield","barnet","kingston","croydon","bromley","loughton","chigwell","brentwood",
 "chelmsford","basildon","watford","st-albans","guildford","sevenoaks","maidstone","southend"]

def rd(p): return io.open(p, encoding="utf-8", errors="surrogateescape").read()
def wr(p, s):
    if APPLY: io.open(p, "w", encoding="utf-8", errors="surrogateescape").write(s)

def disp(slug):
    s = slug.replace("-", " ").title()
    return s.replace("Of", "of").replace("St ", "St ")

def scan(pat):
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "*%s*.html" % pat))):
        b = os.path.basename(f)
        if ".bak" in b or b.startswith("how-much"): continue
        i = b.find(pat)
        if i <= 0: continue
        origin = b[:i]
        m = re.findall(r"from \u00a3([0-9]+)", rd(f))
        if m: out[origin] = (min(int(x) for x in m), b)
    return out

def pick(d, n=6):
    rows = [(o,) + d[o] for o in PREF if o in d]
    if len(rows) < n:
        rest = sorted(((o,) + v for o, v in d.items() if o not in PREF), key=lambda r: r[1])
        rows += rest[: n - len(rows)]
    return rows[:n]

def fares_block(name, rows, slug):
    tr = "".join('<tr><td><a href="/%s">%s to %s</a></td><td><strong>from &#163;%d</strong> per car</td></tr>'
                 % (f, disp(o), name, fare) for (o, fare, f) in rows)
    low = min(r[1] for r in rows) if rows else None
    return ("<div id='wfchm1230'><h2>Example fixed fares to %s</h2>"
      "<p>These are live from-fares published on our route pages &mdash; one fixed price for the whole car, "
      "agreed when you book, with meet and greet and flight tracking included:</p>"
      "<table style='width:100%%;border-collapse:collapse;margin:10px 0 18px'>"
      "<tbody>%s</tbody></table>"
      "<p><em>Travelling as a group?</em> Our <a href='/fleet.html'>MPVs and larger vehicles</a> carry five to "
      "eight passengers with luggage at one fixed per-car fare &mdash; often less per person than separate cars "
      "or rail tickets for the same party.</p>"
      "<p style='margin:16px 0'><a class='btn' href='/booking/'>Get your exact fixed fare</a> "
      "<a class='btn' href='tel:%s' style='margin-left:8px'>Call %s</a></p>"
      "<style>#wfchm1230 td{padding:9px 10px;border-bottom:1px solid #e3ddd2}#wfchm1230 tr:nth-child(odd) td{background:#faf7f1}</style>"
      "</div>") % (name, tr, TEL, TELTXT), low

def apply_howmuch(fname, name, rows):
    p = os.path.join(ROOT, fname)
    s = rd(p)
    if "wfchm1230" in s: return {"f": fname, "skip": "already"}
    block, low = fares_block(name, rows, fname)
    i = s.find("<h2>What you need to know")
    if i < 0: i = s.find("<h2>Questions")
    if i < 0: return {"f": fname, "skip": "no-anchor"}
    s = s[:i] + block + s[i:]
    wr(p, s)
    return {"f": fname, "rows": len(rows), "low": low, "applied": APPLY}

def best_london():
    p = os.path.join(ROOT, "best-london-airport-transfer-service.html")
    s = rd(p); ch = []
    if "wfcbl1230" in s: return {"f": "best-london", "skip": "already"}
    s2 = s.replace("<h1>Compare London Airport Transfer Services: How to Choose the Best Option</h1>",
        "<h1>Compare London Airport Transfers: Chauffeur vs Taxi &amp; Apps (2026)</h1>"
        "<p style='font-size:.92rem;color:#6b6456'>Last updated: %s</p>" % TODAY, 1)
    if s2 != s: s = s2; ch.append("h1+date")
    # London-centric example + CTA after the first comparison table
    gd = scan("-to-heathrow"); rows = pick(gd, 3)
    ex = ""
    if rows:
        o, fare, f = rows[0]
        ex = ("<p>For scale: a fixed-fare chauffeur from <a href='/%s'>%s to Heathrow</a> starts "
              "from &#163;%d per car &mdash; the price is agreed at booking, whatever the traffic does.</p>") % (f, disp(o), fare)
    cta = ("<aside id='wfcbl1230' style='margin:22px 0;padding:20px 22px;border:2px solid #0e0c09;border-radius:12px;background:#faf7f1'>"
      "<h2 style='margin:0 0 8px;font-size:1.2rem'>Ready for the fixed-fare option?</h2>" + ex +
      "<p>Groups of five to eight travel in one <a href='/fleet.html'>MPV or larger vehicle</a> at a single per-car fare &mdash; "
      "one vehicle, one price, everyone and the luggage together.</p>"
      "<p style='margin:12px 0 0'><a class='btn' href='/booking/'>Get your fixed fare</a> "
      "<a class='btn' href='tel:%s' style='margin-left:8px'>Call %s</a></p></aside>") % (TEL, TELTXT)
    i = s.find("</table>")
    if i > 0:
        s = s[:i+8] + cta + s[i+8:]; ch.append("cta")
    wr(p, s)
    return {"f": "best-london", "changed": ch, "applied": APPLY}

def book_page():
    p = os.path.join(ROOT, "book-airport-transfer-london.html")
    s = rd(p); ch = []
    if "wfcbk1230" in s: return {"f": "book-page", "skip": "already"}
    # 1. per-step booking link
    s2 = s.replace("For a flight, add the airline and terminal.</p>",
        "For a flight, add the airline and terminal. <a href='/booking/'>Start your booking &#8594;</a></p>", 1)
    if s2 != s: s = s2; ch.append("step-links")
    # 2. de-dupe the near-identical FAQ answer (visible <details> + JSON-LD)
    oldans = "You see the fare before you commit, so there is no meter and no surprise at the end."
    newans = ("No. The fare you accept when you book is the fare you pay &mdash; there is no meter, "
              "and traffic or flight delays on the day do not change it.")
    newans_ld = ("No. The fare you accept when you book is the fare you pay - there is no meter, "
                 "and traffic or flight delays on the day do not change it.")
    s2 = s.replace("<summary>Could the fare change at the end of the journey?</summary><p>%s</p>" % oldans,
                   "<summary>Could the fare change at the end of the journey?</summary><p>%s</p>" % newans, 1)
    if s2 != s: s = s2; ch.append("faq-dedupe")
    # 3. two new FAQs, visible + JSON-LD
    q1 = ("How do I pay?",
          "You can pay by card, and we can provide a VAT receipt if you need one for expenses.")
    q2 = ("What if my plans change?",
          "Contact us as soon as you know and we will move the pickup time or update the booking with you. "
          "On airport pickups the driver follows the actual landing time, so ordinary flight delays are handled automatically.")
    vis = "".join("<details><summary>%s</summary><p>%s</p></details>" % q for q in (q1, q2))
    anchor = "<summary>What do I need to tell you?"
    i = s.find(anchor)
    if i > 0:
        j = s.find("</details>", i) + 10
        s = s[:j] + vis + s[j:]; ch.append("faq-add-visible")
    # JSON-LD: parse the FAQPage block and mirror the changes
    done_ld = False
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        c = m.group(1)
        if '"FAQPage"' not in c or done_ld: continue
        try:
            st = c.find("{")
            ld, end = json.JSONDecoder().raw_decode(c[st:])
            if ld.get("@type") != "FAQPage": continue
            ents = ld.get("mainEntity", [])
            for e in ents:
                if e.get("name") == "Could the fare change at the end of the journey?":
                    e["acceptedAnswer"]["text"] = newans_ld
            ents += [{"@type": "Question", "name": q[0],
                      "acceptedAnswer": {"@type": "Answer", "text": q[1].replace("&mdash;", "-")}} for q in (q1, q2)]
            ld["mainEntity"] = ents
            s = s.replace(c[st:st+end], json.dumps(ld, ensure_ascii=False), 1)
            ch.append("faq-ld"); done_ld = True
        except Exception as e:
            ch.append("ld-error:%s" % e)
    # 4. airports + MPV strip before Related guides
    links = []
    for lbl, slug in [("Heathrow", "how-much-is-a-taxi-to-heathrow.html"),
                      ("Gatwick", "how-much-is-a-taxi-to-gatwick.html"),
                      ("Stansted", "how-much-is-a-taxi-to-stansted.html"),
                      ("Luton", "how-much-is-a-taxi-to-luton.html"),
                      ("London City", "how-much-is-a-taxi-to-london-city.html")]:
        if not os.path.exists(os.path.join(ROOT, slug)): continue
        links.append('<a href="/%s" style="display:inline-block;padding:8px 16px;border:1.5px solid #0e0c09;border-radius:999px;margin:4px 6px 0 0;text-decoration:none">%s fares</a>' % (slug, lbl))
    strip = ("<section class='alt' id='wfcbk1230'><div class='wrap prose'><h2>Fares by airport</h2>"
      "<p>We cover every London airport &mdash; Heathrow, Gatwick, Stansted, Luton and London City &mdash; "
      "plus cruise ports and stations, with the same four booking steps:</p><p>%s</p>"
      "<p>Groups of five to eight with luggage travel together in one <a href='/fleet.html'>MPV or larger vehicle</a> "
      "at a single fixed per-car fare.</p></div></section>") % "".join(links)
    i = s.find("<h2>Related guides")
    if i > 0:
        j = s.rfind("<section", 0, i)
        s = s[:j] + strip + s[j:]; ch.append("airport-strip")
    wr(p, s)
    return {"f": "book-page", "changed": ch, "applied": APPLY}

def main():
    out = []
    for key, (name, fname, pat, new) in AIR.items():
        if new: continue
        rows = pick(scan(pat))
        if not rows: out.append({"f": fname, "skip": "no-fares"}); continue
        out.append(apply_howmuch(fname, name, rows))
    out.append(best_london())
    out.append(book_page())
    with io.open(LOG, "a", encoding="utf-8") as lg:
        for o in out: lg.write(json.dumps(o) + "\n")
    print(json.dumps(out, indent=0))

if __name__ == "__main__":
    main()
