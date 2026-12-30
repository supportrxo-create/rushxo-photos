#!/usr/bin/env python3
# mapchain1230: flatten redirect chains in an nginx redirect map ("/old /new;" lines).
# For every target, follow the live site (curl, up to 6 hops) to its final page; if that final
# page is 200, rewrite the map entry to point straight at it. Entries whose final is not 200
# are reported (not changed). Optional extra entries via --add "/from=/to" (repeatable).
# Dry run by default; --apply backs up and writes. Caller runs nginx -t and reload.
import re, subprocess, sys, shutil, collections

mp, host = sys.argv[1], sys.argv[2]
APPLY = "--apply" in sys.argv
adds = [a.split("=", 1) for i, a in enumerate(sys.argv) if i and sys.argv[i - 1] == "--add"]
lines = open(mp).read().split("\n")
ent = re.compile(r'^(\s*)("?)(\S+?)\2(\s+)("?)(\S+?)\5\s*;\s*$')
cache = {}

def final(path):
    if path in cache: return cache[path]
    u = path if path.startswith("http") else "https://" + host + path
    hops = 0
    while hops < 6:
        r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code} %{redirect_url}", "-A", "Mozilla/5.0", u],
                           capture_output=True, text=True, timeout=20).stdout.split(" ", 1)
        code, loc = r[0], (r[1].strip() if len(r) > 1 else "")
        if code in ("301", "302", "307", "308") and loc:
            u = loc; hops += 1; continue
        break
    res = (code, re.sub(r"^https?://(www\.)?" + re.escape(host), "", u) or "/", hops)
    cache[path] = res
    return res

targets = collections.Counter()
for l in lines:
    m = ent.match(l)
    if m and not m.group(3).startswith("~"): targets[m.group(6)] += 1
print(mp, "entries", sum(targets.values()), "distinct targets", len(targets))
fix = {}; dead = collections.Counter()
for t in targets:
    if "$" in t: continue
    code, f, hops = final(t)
    if code == "200" and hops and f != t: fix[t] = f
    elif code != "200": dead[(code, t)] += targets[t]
print("targets that chain -> fixed:", len(fix), "entries:", sum(targets[t] for t in fix))
for a, b in list(fix.items())[:10]: print("  ", a, "->", b)
print("targets not ending 200:", sum(dead.values()))
for (c, t), n in dead.most_common(12): print("  DEAD", c, t, n)
out = []
for l in lines:
    m = ent.match(l)
    if m and m.group(6) in fix:
        l = m.group(1) + m.group(2) + m.group(3) + m.group(2) + m.group(4) + m.group(5) + fix[m.group(6)] + m.group(5) + ";"
    out.append(l)
have = {ent.match(l).group(3) for l in out if ent.match(l)}
for a, b in adds:
    if a not in have:
        out.append("%s %s;" % (a, b)); print("ADD", a, "->", b)
if APPLY:
    shutil.copy2(mp, mp + ".bak-chain1230")
    open(mp, "w").write("\n".join(out))
    print("written; backup", mp + ".bak-chain1230")
