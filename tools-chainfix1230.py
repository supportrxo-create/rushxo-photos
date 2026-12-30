#!/usr/bin/env python3
# chainfix1230: in an nginx conf, every `return 301 <url>` whose target itself redirects is
# rewritten to the final 200 target (follows up to 6 hops). Targets that end in 4xx are left
# and reported. Dry run by default; --apply writes (backup first) and the caller runs nginx -t.
import re, subprocess, sys, shutil, os, collections

conf, host = sys.argv[1], sys.argv[2]
APPLY = "--apply" in sys.argv
s = open(conf).read()
rx = re.compile(r'(return\s+30[12]\s+)(https?://' + re.escape(host) + r'[^\s;]*|/[^\s;]*)(\s*;)')
targets = collections.Counter(m.group(2) for m in rx.finditer(s))

def final(u):
    if u.startswith("/"): u = "https://" + host + u
    seen = 0
    while seen < 6:
        r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code} %{redirect_url}", "-A", "Mozilla/5.0", u],
                           capture_output=True, text=True, timeout=20).stdout.split(" ", 1)
        code, loc = r[0], (r[1].strip() if len(r) > 1 else "")
        if code in ("301", "302", "308") and loc:
            u = loc; seen += 1; continue
        return code, u, seen
    return "loop", u, seen

fix = {}; dead = []
for t, n in targets.items():
    code, f, hops = final(t)
    if code == "200" and hops > 0:
        fix[t] = f
    elif code != "200":
        dead.append((code, t, n))
print(conf, "distinct targets", len(targets), "chained->fixable", len(fix), "dead", len(dead))
for d in dead[:15]: print("  DEAD", d)
for a, b in list(fix.items())[:8]: print("  ", a, "->", b)
if APPLY and fix:
    shutil.copy2(conf, "/root/backups/chainfix1230-" + os.path.basename(os.path.dirname(os.path.dirname(conf))) + ".conf")
    s2 = rx.sub(lambda m: m.group(1) + fix.get(m.group(2), m.group(2)) + m.group(3), s)
    open(conf, "w").write(s2)
    print("written")
