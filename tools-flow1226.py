#!/usr/bin/env python3
# flow1226: tidy route pages on all transfer sites.
# 1) Footer last: content blocks (section/nav/div/aside/p with a heading or links) that sit after the
#    site footer are moved to just before the footer, in the same order. Fixed bars, cookie dialogs,
#    scripts and styles stay where they are.
# 2) No repeats: within a page, a sentence (10+ words) that already appeared higher up is removed from
#    later paragraphs/list items; a paragraph or item left empty is removed. Duplicate FAQ questions
#    (same question text) are dropped after the first.
# Usage: python3 flow1226.py --only=gat,ltt [--apply] [--limit=N]; backups /root/px/flow1226/<key>.tgz
import os, re, sys, tarfile, html as H, collections
SITES = {'ath': '/docker/airporttaxihire/site', 'banb': '/docker/banburytaxis/site', 'gat': '/docker/gatwick-airporttaxis/site',
         'glt': '/docker/getlondontransfer/html', 'hlt': '/docker/heathrowlicensedtaxis/html', 'lt247': '/docker/lutontaxi247/html',
         'ltt': '/docker/lutontaxitransfers/html', 'totg': '/docker/taxionthego/html', 'wfc': '/var/www/woodfordchauffeurcars.co.uk', 'don': '/docker/taxidoncaster/site'}
APPLY = '--apply' in sys.argv
only = next((a.split('=', 1)[1].split(',') for a in sys.argv if a.startswith('--only=')), list(SITES))
LIMIT = int(next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--limit=')), 0))
norm = lambda s: re.sub(r'[^a-z0-9£ ]', '', re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', s))).strip().lower())
VOID = {'br', 'img', 'hr', 'input', 'meta', 'link', 'source', 'wbr'}

def elem_end(h, start):
    m = re.match(r'<([a-zA-Z][a-zA-Z0-9]*)', h[start:])
    if not m: return -1
    tag = m.group(1).lower()
    if tag in VOID: return h.find('>', start) + 1
    depth = 0
    for t in re.finditer(r'<(/?)' + tag + r'(?=[\s>/])[^>]*>', h[start:], re.I):
        if t.group(0).endswith('/>'): continue
        depth += -1 if t.group(1) else 1
        if depth == 0: return start + t.end()
    return -1

KEEP_AFTER = re.compile(r'position\s*:\s*fixed|cookie|role="dialog"|class="(bk1224|wfc-mbar|rxconv-bar|mbar)|aria-label="Book or contact"', re.I)
def footer_last(h):
    fe = h.rfind('</footer>')
    if fe < 0: return h, 0
    fs = h.rfind('<footer', 0, fe)
    be = h.rfind('</body>')
    if fs < 0 or be < fe: return h, 0
    i = fe + len('</footer>'); moved = []; rest = []; pend = ''
    while i < be:
        m = re.compile(r'\s+|<!--.*?-->|<', re.S).match(h, i)
        if not m: rest.append(h[i:be]); break
        if m.group(0).startswith('<!--'):
            pend += m.group(0); i = m.end(); continue
        if m.group(0).strip() == '':
            pend += m.group(0); i = m.end(); continue
        e = elem_end(h, i)
        if e <= i: rest.append(pend + h[i:be]); pend = ''; break
        el = h[i:e]; tag = re.match(r'<([a-zA-Z0-9]+)', el).group(1).lower(); open_tag = el[:el.find('>') + 1]
        content = tag in ('section', 'nav', 'div', 'aside', 'p', 'ul') and re.search(r'<h[1-4]|<a\s', el) and not KEEP_AFTER.search(open_tag) and 'cookie' not in el[:400].lower()
        (moved if content else rest).append(pend + el); pend = ''; i = e
    if not moved: return h, 0
    new = h[:fs] + ''.join(moved) + '\n' + h[fs:fe + len('</footer>')] + ''.join(rest) + pend + h[be:]
    return new, len(moved)

BLOCK = re.compile(r'(<(p|li|dd)\b[^>]*>)(.*?)(</\2>)', re.S | re.I)
def dedupe(h):
    bi = h.find('<body'); seen = set(); qseen = set(); cut = 0
    head, body = h[:bi], h[bi:]
    # duplicate FAQ questions (details/summary)
    def fq(m):
        nonlocal cut
        q = norm(m.group(2))
        if q and q in qseen: cut += 1; return ''
        qseen.add(q); return m.group(0)
    body = re.sub(r'(<details\b[^>]*>\s*<summary[^>]*>(.*?)</summary>.*?</details>)', fq, body, flags=re.S | re.I)
    def blk(m):
        nonlocal cut
        inner = m.group(3)
        if re.search(r'<(p|li|ul|ol|div|table|section|h[1-6])\b', inner, re.I): return m.group(0)
        parts = re.split(r'(?<=[.!?])(\s+)(?=[A-Z<"“])', inner)
        out = []; changed = False
        for idx in range(0, len(parts), 2):
            s = parts[idx]; sep = parts[idx + 1] if idx + 1 < len(parts) else ''
            n = norm(s)
            if len(n.split()) >= 10:
                if n in seen: changed = True; cut += 1; continue
                seen.add(n)
            out.append(s + sep)
        if not changed: return m.group(0)
        txt = ''.join(out).strip()
        if len(norm(txt).split()) < 3: return ''
        return m.group(1) + txt + m.group(4)
    body = BLOCK.sub(blk, body)
    return head + body, cut

def pages(root):
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(('.', 'assets', 'img', 'images', 'css', 'js', '_retired', 'wp-', 'amp'))]
        for f in fn:
            if f.endswith('.html') and '.bak' not in f: yield os.path.join(dp, f)

for k in only:
    root = SITES[k]; st = collections.Counter(); changed = []
    for p in pages(root):
        try: h = open(p, encoding='utf-8').read()
        except Exception: continue
        if '</body>' not in h: continue
        h1, mv = footer_last(h)
        h2, ct = dedupe(h1) if '-to-' in p else (h1, 0)
        st['pages'] += 1
        if mv: st['moved_pages'] += 1; st['moved_blocks'] += mv
        if ct: st['dedup_pages'] += 1; st['cut'] += ct
        if h2 != h:
            changed.append(p)
            if APPLY:
                if len(changed) == 1: tf = tarfile.open(f'/root/px/flow1226/{k}.tgz', 'w:gz')
                tf.add(p); open(p, 'w', encoding='utf-8').write(h2)
            elif len(changed) <= 2: st['ex:' + p[-50:]] = 1
        if LIMIT and st['pages'] >= LIMIT: break
    if APPLY and changed: tf.close()
    print(k, dict(st), 'changed', len(changed), 'APPLIED' if APPLY else 'DRY')
