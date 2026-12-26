#!/usr/bin/env python3
"""Contrast fix for reskinned (rx1226) pages on light-background sites:
lt247, ltt, gat got the generic dark-theme text colors (white h1 etc.)
on light native backgrounds. Appends a per-site <style id="rxfix1226">
override before </body>. Also fixes HLT's leftover exemplar eyebrow date.
Idempotent: skips files already containing rxfix1226."""
import os, re, sys

SITES = {
    'lt247': {'root': '/docker/lutontaxi247/html', 'accent': '#0f7a40'},
    'ltt':   {'root': '/docker/lutontaxitransfers/html', 'accent': '#0b4fa8'},
    'gat':   {'root': '/docker/gatwick-airporttaxis/site', 'accent': '#b7791f'},
}

CSS = '''<style id="rxfix1226">
.rx1226{color:#334155}
.rx1226 h1,.rx1226 h2,.rx1226 h3,.rx1226 h4,.rx1226 strong,.rx1226 b,.rx1226 summary{color:#101828}
.rx1226 p,.rx1226 li,.rx1226 td,.rx1226 th{color:#334155}
.rx1226 .meta{color:#475569}
.rx1226 .sm,.rx1226 .sm a{color:ACCENT}
.rx1226 .chips span{color:#1f2937;border:1px solid #cbd5e1;background:#fff}
.rx1226 .card{background:#fff;border:1px solid #e2e8f0}
.rx1226 .card *{color:#334155}
.rx1226 .card h3,.rx1226 .card strong,.rx1226 .card b{color:#101828}
.rx1226 a:not(.cta):not(.b2){color:ACCENT}
.rx1226 .b2{color:#1f2937;border-color:#64748b}
.rx1226 details{color:#334155;border-color:#e2e8f0}
.rx1226 .rel,.rx1226 .rel a{color:ACCENT}
</style>'''

def fix_site(key, cfg, apply=False):
    root, accent = cfg['root'], cfg['accent']
    css = CSS.replace('ACCENT', accent)
    done = skipped = nofix = 0
    for dirpath, dirs, files in os.walk(root):
        for fn in files:
            if fn != 'index.html' and not fn.endswith('.html'):
                continue
            p = os.path.join(dirpath, fn)
            try:
                with open(p, 'r', encoding='utf-8', errors='ignore') as f:
                    h = f.read()
            except Exception:
                continue
            if 'rx1226' not in h or 'class="rx1226"' not in h:
                continue
            if 'rxfix1226' in h:
                skipped += 1
                continue
            if '</body>' not in h:
                nofix += 1
                continue
            h2 = h.replace('</body>', css + '</body>', 1)
            if apply:
                with open(p, 'w', encoding='utf-8') as f:
                    f.write(h2)
            done += 1
    print(f"{key}: fixed={done} already={skipped} nobody={nofix}")

def fix_hlt_eyebrow(apply=False):
    """HLT reskinned pages carry the exemplar's 'Guide · Updated <date>' eyebrow."""
    root = '/docker/heathrowlicensedtaxis/html'
    rx = re.compile(r'>(\s*)Guide(\s*[·•|-]\s*)Updated[^<]*<', re.I)
    done = 0
    for dirpath, dirs, files in os.walk(root):
        for fn in files:
            if fn != 'index.html' and not fn.endswith('.html'):
                continue
            p = os.path.join(dirpath, fn)
            try:
                with open(p, 'r', encoding='utf-8', errors='ignore') as f:
                    h = f.read()
            except Exception:
                continue
            if 'rx1226' not in h:
                continue
            if not rx.search(h):
                continue
            h2 = rx.sub(r'>\1Route guide\2Fixed fares, 24/7<', h, count=1)
            if apply:
                with open(p, 'w', encoding='utf-8') as f:
                    f.write(h2)
            done += 1
    print(f"hlt-eyebrow: fixed={done}")

if __name__ == '__main__':
    apply = '--apply' in sys.argv
    print("APPLY" if apply else "DRY RUN")
    for k, cfg in SITES.items():
        fix_site(k, cfg, apply)
    fix_hlt_eyebrow(apply)
    print("ALLDONE")
