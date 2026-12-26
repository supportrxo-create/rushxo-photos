#!/usr/bin/env python3
# banbdeep1226: add long local-guide content (DeepSeek drafts, cleaned) to core Banbury pages.
# Input: /root/px/banbdeep/<slug>.json  {"sections":[{"h","p":[...]}],"faqs":[{"q","a"}]}
# Cleans: drops sentences with citation markers, pound figures, self-reference, hedging about sources.
# Adds section#localguide before #faq (or before </main>), appends FAQs (visible + FAQPage JSON-LD).
# Dry by default (prints flagged sentences); --apply writes. Backups /root/px/banbdeep/bak/.
import os, re, sys, json, glob, shutil, html as H
SITE = '/docker/banburytaxis/site'; SRC = '/root/px/banbdeep'; MARK = '<!--banbdeep1226-->'
APPLY = '--apply' in sys.argv; SHOW = '--show' in sys.argv
os.makedirs(f'{SRC}/bak', exist_ok=True)
DROP = re.compile(r'citation|£|\bthis page\b|we do not\b|we don\'t\b|route (planning )?data|other (local )?estimates|local operators|according to|has called|described (it|the)|describes itself|Authorised Vehicle Area|Junction 1A|which is the anti|search results|as of 20\d\d|in general terms', re.I)
esc = lambda s: H.escape(s, quote=False)
txt = lambda s: re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
def clean(p):
    p = re.sub(r'\[citation:\d+\]', '', p)
    ss = re.split(r'(?<=[.!?])\s+', p.strip())
    keep = [s for s in ss if not DROP.search(s)]
    return ' '.join(keep).strip()
def head(h):
    h = re.sub(r'\s+in General Terms\b', '', h, flags=re.I)
    return h.strip()
P = ' style="margin:0 0 1em"'
# Policy: no short local runs (journeys of about 15 miles or more only).
LOCALH = re.compile(r'short run|into banbury|banbury town|local destinations|into banbury and the villages|nights? out|pubs?\b|local events|school runs?|horton', re.I)
LOCALP = re.compile(r'short (drive|run|hop|journey|trip|distance)|town centre|castle quay|banbury gateway|horton|\bpubs?\b|nights? out|school run|into banbury|into town|evening out|quiz night|village hall|local runs?|walking is not practical', re.I)
tot = 0
for f in sorted(glob.glob(f'{SRC}/*.json')):
    slug = os.path.basename(f)[:-5]
    p = f'{SITE}/{slug}/index.html'
    if not os.path.exists(p): print('NOFILE', slug); continue
    d = json.load(open(f)); h = open(p, encoding='utf-8').read()
    if slug == 'banbury-to-gatwick-airport-taxi':
        fx = lambda t: re.sub(r'(?<![-a-z])[Cc]lockwise', lambda m: 'anticlockwise' if m.group(0)[0] == 'c' else 'Anticlockwise', t)
        for sct in d['sections']:
            sct['h'] = fx(sct['h']); sct['p'] = [fx(x) for x in sct['p'] if 'Junction 1A' not in x or True]
        for q in d['faqs']: q['q'] = fx(q['q']); q['a'] = fx(q['a'])
    if MARK in h: print('already', slug); continue
    body = ''; words = 0
    for s in d['sections']:
        if LOCALH.search(s['h']) and not re.search(r'airport|oxford|london|radcliffe', s['h'], re.I): continue
        ps = [clean(x) for x in s.get('p', [])]; ps = [x for x in ps if len(x.split()) >= 12 and not LOCALP.search(x)]
        if not ps: continue
        words += sum(len(x.split()) for x in ps)
        body += f'<h3>{esc(head(s["h"]))}</h3>' + ''.join(f'<p{P}>{esc(x)}</p>' for x in ps)
    faqs = []
    for q in d.get('faqs', []):
        a = clean(q['a'])
        if len(a.split()) >= 6 and not DROP.search(q['q']) and not LOCALP.search(q['q'] + ' ' + a): faqs.append((q['q'].strip(), a))
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    name = re.sub(r'\s*[\u2014|–-].*$', '', txt(m.group(1))) if m else slug.replace('-', ' ').title()
    sec = f'{MARK}<section class="sec sec--white" id="localguide"><div class="wrap"><h2>{esc(name)}: local guide</h2>{body}</div></section>'
    fi = h.find('id="faq"')
    if fi < 0: fi = h.find('id="questions"')
    anchor = h.rfind('<section', 0, fi) if fi > 0 else h.rfind('</main>')
    if anchor <= 0: print('NOANCHOR', slug); continue
    h2 = h[:anchor] + sec + h[anchor:]
    added = 0
    fi = h2.find('id="faq"'); det = False
    if fi < 0:
        fi = h2.find('id="questions"'); det = True
    if fi > 0 and faqs:
        if det:
            se = h2.find('</section>', fi); fe = h2.rfind('</details>', fi, se) + len('</details>')
        else:
            fe = h2.find('</div></section>', fi)
        have = {txt(x).lower() for x in re.findall(r'<(?:h3|summary|dt|button)[^>]*>(.*?)</(?:h3|summary|dt|button)>', h2[fi:fe], re.S)}
        add = [x for x in faqs if x[0].lower() not in have]
        item = (lambda q, a: f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>') if det else (lambda q, a: f'<h3>{esc(q)}</h3><p{P}>{esc(a)}</p>')
        h2 = h2[:fe] + ''.join(item(q, a) for q, a in add) + h2[fe:]
        def addld(mo):
            try: o = json.loads(mo.group(2))
            except Exception: return mo.group(0)
            hit = False
            for ob in (o if isinstance(o, list) else [o]):
                for c in ([ob] + ob.get('@graph', [])) if isinstance(ob, dict) else []:
                    if isinstance(c, dict) and c.get('@type') == 'FAQPage':
                        c.setdefault('mainEntity', []).extend({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in add); hit = True
            return mo.group(1) + json.dumps(o, ensure_ascii=False) + '</script>' if hit else mo.group(0)
        h2 = re.sub(r'(<script type="application/ld\+json">)(.*?)</script>', addld, h2, count=0, flags=re.S)
        added = len(add)
    w0 = len(txt(re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h, flags=re.S)).split())
    w1 = len(txt(re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h2, flags=re.S)).split())
    print(f'{slug:40s} +{words} words guide, faq+{added}, page {w0}->{w1}')
    if SHOW:
        for s in re.findall(r'[^.?!]*\d[^.?!]*[.?!]', txt(body))[:14]: print('   ', s.strip()[:160])
    tot += 1
    if APPLY: shutil.copy2(p, f'{SRC}/bak/{slug}.html'); open(p, 'w', encoding='utf-8').write(h2)
print('pages', tot, 'APPLIED' if APPLY else 'DRY')
