#!/usr/bin/env python3
# intent1230: re-aim GLT route pages at the queries Google actually shows them for.
# Changes title / description / og tags / H1, inserts a direct-answer block + FAQ (with FAQPage
# schema) immediately after the H1. Nothing deleted. Fares from the GLT booking engine; if the
# engine gives nothing, wording falls back to "confirmed at booking".
# Usage: python3 tools-intent1230.py intent1230.json [--apply] [--container glt-booking]
import io, json, re, shutil, subprocess, sys, html

APPLY = "--apply" in sys.argv
CONT = sys.argv[sys.argv.index("--container") + 1] if "--container" in sys.argv else "glt-booking"
D = "/docker/getlondontransfer/html/"
B = "/root/backups/intent1230/"
LOG = "/root/px/intent1230.jsonl"
JS = ("let d='';process.stdin.on('data',c=>d+=c);process.stdin.on('end',()=>{"
      "fetch('http://127.0.0.1:3000/api/quote',{method:'POST',"
      "headers:{'content-type':'application/json'},body:d})"
      ".then(r=>r.text()).then(t=>console.log(t)).catch(e=>console.log(JSON.stringify({error:String(e)})));});")

def fare(p):
    body = json.dumps({"journeys": [{"pickup": {"id": "p", **p["from"]}, "dropoff": {"id": "d", **p["to"]},
                        "date": "2027-01-13", "time": "10:00"}], "return": False, "adults": 2,
                       "children": 0, "bags": 2, "childSeats": 0})
    try:
        r = subprocess.run(["docker", "exec", "-i", CONT, "node", "-e", JS], input=body.encode(),
                           capture_output=True, timeout=60)
        q = json.loads(r.stdout.decode().strip() or "{}")
        v = {x.get("key"): x.get("fare") for x in q.get("vehicles", []) if x.get("fare")}
        f = v.get("saloon")
        return ("from \u00a3%d" % round(float(f))) if f else None
    except Exception as e:
        return None

def esc(s): return html.escape(s, quote=True)

def block(p, fare_txt):
    sub = lambda s: s.replace("{FARE}", fare_txt)
    faqs = [(q, sub(a)) for q, a in p["faqs"]]
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    h = ['<section class="gl-intent" id="quick-answer" style="margin:18px 0 26px;padding:18px 20px;border:1px solid #e3e3e3;border-radius:10px;background:#fafafa">',
         '<p style="margin:0 0 14px;font-size:1.05rem;line-height:1.55"><strong>Quick answer:</strong> ' + esc(sub(p["answer"])) + '</p>',
         '<div class="gl-intent-faq">']
    for q, a in faqs:
        h.append('<details style="margin:6px 0"><summary style="cursor:pointer;font-weight:600">' + esc(q) + '</summary><p style="margin:8px 0 2px;line-height:1.5">' + esc(a) + '</p></details>')
    h.append('</div></section>')
    h.append('<script type="application/ld+json" data-gl-intent="1">' + json.dumps(ld, ensure_ascii=False) + '</script>')
    return "\n".join(h)

def main():
    pages = json.load(open(sys.argv[1]))
    import os; os.makedirs(B, exist_ok=True)
    out = []
    for p in pages:
        f = D + p["slug"] + ".html"
        try: s = io.open(f, encoding="utf-8", errors="surrogateescape").read()
        except Exception as e: out.append({"slug": p["slug"], "error": str(e)}); print(out[-1]); continue
        if 'id="quick-answer"' in s:
            out.append({"slug": p["slug"], "skip": "already has quick-answer"}); print(out[-1]); continue
        ft = fare(p) or "a fixed fare confirmed at booking"
        n, c = s, {}
        for k in ("title","description","h1"): p[k] = p[k].replace("{FARE}", ft)
        n, c["title"] = re.subn(r"<title>[^<]*</title>", "<title>" + esc(p["title"]) + "</title>", n, 1)
        n, c["desc"] = re.subn(r'(<meta\s+name="description"\s+content=")[^"]*', lambda m: m.group(1) + esc(p["description"]), n, 1)
        n, c["ogt"] = re.subn(r'(<meta\s+property="og:title"\s+content=")[^"]*', lambda m: m.group(1) + esc(p["title"]), n, 1)
        n, c["ogd"] = re.subn(r'(<meta\s+property="og:description"\s+content=")[^"]*', lambda m: m.group(1) + esc(p["description"]), n, 1)
        n, c["h1"] = re.subn(r"(<h1[^>]*>)(.*?)(</h1>)", lambda m: m.group(1) + esc(p["h1"]) + m.group(3), n, 1, flags=re.S)
        m = re.search(r"</h1>", n)
        if not m: out.append({"slug": p["slug"], "error": "no h1"}); print(out[-1]); continue
        n = n[:m.end()] + "\n" + block(p, ft) + "\n" + n[m.end():]
        rec = {"slug": p["slug"], "fare": ft, "counts": c, "applied": APPLY}
        if APPLY:
            shutil.copy2(f, B + p["slug"] + ".html")
            io.open(f, "w", encoding="utf-8", errors="surrogateescape").write(n)
        out.append(rec); print(rec, flush=True)
    with io.open(LOG, "a", encoding="utf-8") as lg:
        for o in out: lg.write(json.dumps(o) + "\n")

if __name__ == "__main__":
    main()
