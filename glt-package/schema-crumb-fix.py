#!/usr/bin/env python3
"""Fix trailing-comma JSON-LD and duplicate breadcrumb navs across roots."""
import re, json, glob, sys

ROOTS = ['/var/www/rushxo.co.uk', '/var/www/taxionthego.co.uk', '/docker/taxionthego/html',
         '/docker/getlondontransfer/html', '/docker/intl/html', '/var/www/woodfordchauffeurcars.co.uk']
LD = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
NAV = re.compile(r'<nav class="bc" aria-label="Breadcrumb">.*?</nav>', re.S)

fixed_json = bad_left = fixed_nav = scanned = 0
for root in ROOTS:
    for f in glob.glob(root + '/**/*.html', recursive=True):
        try:
            s = open(f, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        scanned += 1
        orig = s

        # 1) JSON-LD repair
        def repair(m):
            global fixed_json, bad_left
            body = m.group(2)
            try:
                json.loads(body); return m.group(0)
            except Exception:
                pass
            nb = re.sub(r',\s*([}\]])', r'\1', body)
            nb = re.sub(r'([{\[])\s*,', r'\1', nb)
            nb = re.sub(r',\s*,', ',', nb)
            try:
                json.loads(nb); fixed_json += 1
                return m.group(1) + nb + m.group(3)
            except Exception:
                bad_left += 1
                return m.group(0)
        s = LD.sub(repair, s)

        # 2) duplicate breadcrumb: keep first, drop later identical-class navs
        navs = NAV.findall(s)
        if len(navs) > 1:
            first = True
            def dedupe(m):
                global fixed_nav
                nonlocal_first = m
                return m.group(0)
            # remove all but the first occurrence
            out, count = [], 0
            pos = 0
            for m in NAV.finditer(s):
                if count == 0:
                    count += 1
                    continue
                out.append((m.start(), m.end()))
                count += 1
            for a, b in reversed(out):
                s = s[:a] + s[b:]
            if out:
                fixed_nav += 1

        if s != orig:
            open(f, 'w', encoding='utf-8').write(s)

print('scanned', scanned, '| json blocks fixed', fixed_json, '| unfixable', bad_left, '| nav-deduped files', fixed_nav)
