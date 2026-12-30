#!/usr/bin/env python3
# mpvfix1230: (1) Gatwick MPV page: add engine fares (gatwick-booking quote API), "from" wording;
# (2) WFC MPV page: chauffeur wording on route links + consistent waiting/tolls wording;
# (3) HLT: report how the homepage nav is built (no edit here).
# Dry run by default; --apply writes, with backups in /root/backups/mpvfix1230/.
import io, json, os, re, shutil, subprocess, sys, html

APPLY = "--apply" in sys.argv
BAK = "/root/backups/mpvfix1230"
GAT = "/docker/gatwick-airporttaxis/site/mpv-8-seater-taxi-kent-sussex-surrey.html"
WFC = "/var/www/woodfordchauffeurcars.co.uk/mpv-chauffeur-essex-east-anglia.html"
HLT = "/docker/heathrowlicensedtaxis/html/index.html"

LGW = {"id": "lgw", "label": "Gatwick Airport (RH6 0NP)", "lat": 51.1537, "lng": -0.1821}
TOWNS = [("Maidstone, Kent", 51.2720, 0.5292), ("Tunbridge Wells, Kent", 51.1324, 0.2637),
         ("Brighton, East Sussex", 50.8225, -0.1372), ("Guildford, Surrey", 51.2362, -0.5704),
         ("Canterbury, Kent", 51.2802, 1.0789)]
JS = ("let d='';process.stdin.on('data',c=>d+=c);process.stdin.on('end',()=>{"
      "fetch('http://127.0.0.1:3000/api/quote',{method:'POST',headers:{'content-type':'application/json'},body:d})"
      ".then(r=>r.text()).then(t=>console.log(t)).catch(e=>console.log(JSON.stringify({error:String(e)})));});")

def rd(p): return io.open(p, encoding="utf-8", errors="surrogateescape").read()
def wv(p, s):
    os.makedirs(BAK, exist_ok=True)
    shutil.copy2(p, os.path.join(BAK, p.strip("/").replace("/", "__")))
    io.open(p, "w", encoding="utf-8", errors="surrogateescape").write(s)

def quote(dropoff):
    body = json.dumps({"from": {"text": "Gatwick Airport (LGW), Horley RH6 0NP"}, "to": {"text": dropoff["label"] + ", UK"},
                       "date": "2027-01-13", "time": "10:00", "pax": 6})
    r = subprocess.run(["docker", "exec", "-i", "gatwick-booking", "node", "-e", JS],
                       input=body.encode(), capture_output=True, timeout=60)
    try: return json.loads(r.stdout.decode().strip() or "{}")
    except Exception: return {"error": r.stdout.decode()[:200] + r.stderr.decode()[:200]}

def gat():
    rows = []
    for label, lat, lng in TOWNS:
        q = quote({"id": "d", "label": label, "lat": lat, "lng": lng})
        vs = [x for x in q.get("vehicles", []) if x.get("price") and x.get("fits", True)]
        mpv = next((x["price"] for x in vs if x.get("id") == "mpv"), None)
        big = min([x["price"] for x in vs if (x.get("seats") or 0) >= 7 and (x.get("seats") or 0) <= 8] or [0]) or None
        print("GAT", label, q.get("miles"), [(x.get("id"), x.get("seats"), x.get("price")) for x in vs], q.get("error", ""))
        if mpv:
            rows.append((label, mpv, big))
    s = rd(GAT)
    if 'id="mpv-fares"' in s or not rows:
        print("GAT skip", "already" if rows else "no fares"); return
    tr = "".join("<tr><td>Gatwick &harr; %s</td><td>from &pound;%d</td><td>%s</td></tr>" % (
        html.escape(l), round(m), ("from &pound;%d" % round(n)) if n else "on request") for l, m, n in rows)
    block = ('<section id="mpv-fares"><h2>Fixed MPV and 8-seater fares from Gatwick</h2>'
             '<p>Fares from our booking system for one vehicle, one way, weekday daytime. Your exact fixed fare is '
             'confirmed when you book.</p><table><thead><tr><th>Journey</th><th>MPV (up to 6)</th>'
             '<th>8-seater (up to 8)</th></tr></thead><tbody>%s</tbody></table>'
             '<p><a href="/booking/">Get your exact fare</a></p></section>' % tr)
    i = s.find("</h1>")
    j = s.find("</section>", i)
    if i < 0 or j < 0: print("GAT no anchor"); return
    s2 = s[:j + 10] + block + s[j + 10:]
    print("GAT insert", len(rows), "rows")
    if APPLY: wv(GAT, s2)

def wfc():
    s = rd(WFC); o = s
    s = re.sub(r'(<a href="/[a-z0-9-]+-to-gatwick-taxi\.html">[^<]*?) Taxi</a>', r'\1 Chauffeur</a>', s)
    s = s.replace("It includes meet and greet, waiting time and tolls.",
                  "It includes meet and greet; waiting time and any tolls are handled as your quote sets out.")
    print("WFC link-text changes", len(re.findall(r'to Gatwick Taxi</a>', o)) - len(re.findall(r'to Gatwick Taxi</a>', s)),
          "terms", o.count("waiting time and tolls.") - s.count("waiting time and tolls."))
    site = [f for f in os.listdir(os.path.dirname(WFC)) if f.endswith(".html")]
    n = sum(1 for f in site if re.search(r'to Gatwick Taxi</a>', rd(os.path.join(os.path.dirname(WFC), f))))
    print("WFC pages site-wide with 'to Gatwick Taxi' link text:", n, "of", len(site))
    if APPLY and s != o: wv(WFC, s)

def hlt():
    s = rd(HLT)
    i = s.find('<nav class="m"'); j = s.find("</nav>", i)
    nav = s[i:j]
    print("HLT nav links:", re.findall(r'href="([^"]+)"', nav)[:20])
    print("HLT mpv link anywhere on home:", "heathrow-mpv-taxi" in s)

if __name__ == "__main__":
    gat(); wfc(); hlt()
