#!/usr/bin/env python3
# repaudit1226: measure repetition on route pages per site.
# - exact duplicate paragraphs/list items within a page (normalised text, >=12 words)
# - sentences repeated within a page (>=10 words)
# - FAQ-like sections, route-link blocks, CTA blocks per page
import os, re, sys, random, collections, html as H
SITES = {'ath': '/docker/airporttaxihire/site', 'banb': '/docker/banburytaxis/site', 'gat': '/docker/gatwick-airporttaxis/site',
         'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html', 'lt247': '/docker/lutontaxi247/html',
         'ltt': '/docker/lutontaxitransfers/html', 'totg': '/docker/taxionthego/html', 'wfc': '/var/www/woodfordchauffeurcars.co.uk', 'don': '/docker/taxidoncaster/site'}
norm = lambda s: re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', s))).strip().lower()
def pages(root):
    out = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(('.', 'assets', 'img', 'images', 'css', 'js', '_retired', 'wp-'))]
        for f in fn:
            if f.endswith('.html') and '-to-' in (dp + f) and '.bak' not in f: out.append(os.path.join(dp, f))
    return out
only = sys.argv[1].split(',') if len(sys.argv) > 1 else list(SITES)
random.seed(1)
for k in only:
    ps = pages(SITES[k]); smp = random.sample(ps, min(60, len(ps)))
    agg = collections.Counter(); heads = collections.Counter(); ex = None
    for p in smp:
        h = open(p, encoding='utf-8', errors='ignore').read()
        body = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h, flags=re.S)
        blocks = [norm(b) for b in re.findall(r'<(?:p|li|dd)[^>]*>(.*?)</(?:p|li|dd)>', body, re.S)]
        blocks = [b for b in blocks if len(b.split()) >= 12]
        c = collections.Counter(blocks); dup = sum(v - 1 for v in c.values() if v > 1)
        sents = [s.strip() for b in blocks for s in re.split(r'(?<=[.!?])\s+', b) if len(s.split()) >= 10]
        cs = collections.Counter(sents); dups = sum(v - 1 for v in cs.values() if v > 1)
        h2 = [norm(x) for x in re.findall(r'<h[23][^>]*>(.*?)</h[23]>', body, re.S)]
        faq = sum(1 for x in h2 if re.search(r'question|faq|quick answers|good to know', x))
        rel = sum(1 for x in h2 if re.search(r'(more|other|related|nearby|popular).{0,20}(route|journey|transfer|page)|useful links|browse', x))
        agg['pages'] += 1; agg['dup_blocks'] += dup; agg['dup_sents'] += dups; agg['faq_sections'] += faq; agg['link_sections'] += rel; agg['h2'] += len(h2)
        for x in h2: heads[re.sub(r'\d+|£\S*', '#', x)[:40]] += 1
        if dups and (not ex or dups > ex[1]): ex = (p, dups, [s for s, v in cs.items() if v > 1][:2])
    n = agg['pages'] or 1
    print(f"{k:6s} pages={len(ps)} sample={n} dupBlocks/pg={agg['dup_blocks']/n:.1f} dupSents/pg={agg['dup_sents']/n:.1f} faqSecs/pg={agg['faq_sections']/n:.1f} linkSecs/pg={agg['link_sections']/n:.1f} h2/pg={agg['h2']/n:.0f}")
    if ex: print('   worst', ex[0][-60:], ex[1], [s[:90] for s in ex[2]])
