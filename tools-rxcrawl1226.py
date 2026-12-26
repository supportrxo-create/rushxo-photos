#!/usr/bin/env python3
# Read-only structure + SEO crawl of rushxo.co.uk via the local origin (traefik on 443,
# --resolve to 127.0.0.1) so Cloudflare cache never skews results.
# BFS from "/" following internal <a href> links; also seeds every sitemap URL so
# orphans (in sitemap, never linked) are found. Writes /root/px/rxcrawl1226/crawl.json
# and prints a compact report.
import json, os, re, sys, ssl, time, threading, queue, urllib.request, urllib.parse, collections, glob, html
HOST = 'rushxo.co.uk'; BASE = 'https://' + HOST
OUT = '/root/px/rxcrawl1226'; os.makedirs(OUT, exist_ok=True)
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
import http.client
def fetch(path):
    try:
        c = http.client.HTTPSConnection('127.0.0.1', 443, context=CTX, timeout=20)
        c.request('GET', path, headers={'Host': HOST, 'User-Agent': 'Mozilla/5.0 RushxoAudit'})
        r = c.getresponse(); body = r.read() if r.status == 200 else b''
        loc = r.getheader('Location') or ''
        ct = r.getheader('Content-Type') or ''
        c.close()
        return r.status, loc, ct, body.decode('utf-8', 'replace')
    except Exception as e:
        return 0, str(e)[:60], '', ''
def norm(href, cur):
    if not href or href.startswith(('#', 'mailto:', 'tel:', 'javascript:', 'whatsapp:', 'sms:')): return None
    u = urllib.parse.urljoin(BASE + cur, html.unescape(href))
    p = urllib.parse.urlparse(u)
    if p.netloc not in (HOST, 'www.' + HOST): return None
    path = p.path or '/'
    if re.search(r'\.(css|js|png|jpe?g|gif|svg|webp|avif|ico|pdf|xml|txt|json|woff2?|mp4|webmanifest)$', path, re.I): return None
    return path
A = re.compile(r'<a\b[^>]*?href\s*=\s*["\']([^"\']+)["\']', re.I)
def parse(h):
    d = {}
    m = re.search(r'<title[^>]*>(.*?)</title>', h, re.S | re.I); d['t'] = html.unescape(re.sub(r'\s+', ' ', m[1]).strip()) if m else ''
    m = re.search(r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']*)', h, re.I); d['d'] = html.unescape(m[1]) if m else ''
    m = re.search(r'<link\s+rel=["\']canonical["\']\s+href=["\']([^"\']*)', h, re.I); d['c'] = m[1] if m else ''
    d['h1'] = len(re.findall(r'<h1\b', h, re.I))
    d['ni'] = 1 if re.search(r'<meta[^>]+name=["\']robots["\'][^>]+noindex', h, re.I) else 0
    body = re.sub(r'(?is)<(script|style|noscript|svg|header|footer|nav)\b.*?</\1>', ' ', h)
    m = re.search(r'(?is)<main\b.*?</main>', body); body = m[0] if m else body
    d['w'] = len(re.sub(r'<[^>]+>', ' ', body).split())
    d['ld'] = len(re.findall(r'application/ld\+json', h))
    return d
pages = {}; inl = collections.defaultdict(set); lock = threading.Lock()
q = queue.Queue(); seen = set(); depth = {}
def add(path, d, src=None):
    with lock:
        if src: inl[path].add(src)
        if path in seen: return
        seen.add(path); depth[path] = d; q.put(path)
def worker():
    while True:
        try: path = q.get(timeout=8)
        except queue.Empty: return
        st, loc, ct, h = fetch(path)
        rec = {'s': st, 'l': loc[:200], 'dep': depth.get(path)}
        links = []
        if st == 200 and 'html' in ct:
            rec.update(parse(h))
            for href in A.findall(h):
                n = norm(href, path)
                if n: links.append(n)
            links = sorted(set(links))
            rec['out'] = len(links)
            for n in links: add(n, (depth[path] + 1) if depth.get(path) is not None else None, path)
        with lock: pages[path] = rec; pages[path]['links'] = links
        q.task_done()
# seed homepage (depth 0) then sitemap URLs (depth None = not yet reached by links)
add('/', 0)
smurls = set()
for sm in ['/sitemap.xml', '/sitemap-index.xml', '/sitemap-1226.xml']:
    st, loc, ct, h = fetch(sm)
    for loc2 in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', h):
        p = urllib.parse.urlparse(loc2).path
        if p.endswith('.xml'):
            st2, _, _, h2 = fetch(p)
            for l3 in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', h2): smurls.add(urllib.parse.urlparse(l3).path)
        else: smurls.add(p)
ths = [threading.Thread(target=worker, daemon=True) for _ in range(12)]
for t in ths: t.start()
time.sleep(2)
for p in sorted(smurls): add(p, None)
for t in ths: t.join()
# depth via BFS on link graph from '/'
g = {p: r.get('links', []) for p, r in pages.items()}
dist = {'/': 0}; dq = collections.deque(['/'])
while dq:
    p = dq.popleft()
    for n in g.get(p, []):
        if n not in dist: dist[n] = dist[p] + 1; dq.append(n)
disk = {'/' + os.path.relpath(f, '/var/www/rushxo.co.uk') for f in glob.glob('/var/www/rushxo.co.uk/*.html')}
ok = {p for p, r in pages.items() if r['s'] == 200}
rep = {}
rep['crawled'] = len(pages); rep['ok200'] = len(ok)
rep['status'] = dict(collections.Counter(r['s'] for r in pages.values()))
rep['sitemap_urls'] = len(smurls)
rep['sitemap_non200'] = sorted(p for p in smurls if pages.get(p, {}).get('s') != 200)[:40]
rep['sitemap_non200_n'] = sum(1 for p in smurls if pages.get(p, {}).get('s') != 200)
reach = {p for p in ok if p in dist}
rep['reachable_by_links'] = len(reach)
orph = sorted(p for p in ok if p not in dist)
rep['orphans_n'] = len(orph); rep['orphans'] = orph[:40]
deep = sorted((dist[p], p) for p in reach if dist[p] > 3)
rep['depth_hist'] = dict(collections.Counter(min(dist[p], 9) for p in reach))
rep['deep_gt3_n'] = len(deep)
# links pointing at non-200
bad = collections.Counter(); badsrc = collections.defaultdict(set)
for p, r in pages.items():
    if r['s'] == 200:
        for n in r.get('links', []):
            s = pages.get(n, {}).get('s')
            if s and s != 200: bad[(n, s)] += 1; badsrc[n].add(p)
rep['broken_or_redirect_link_targets_n'] = len(bad)
rep['broken_or_redirect_link_instances'] = sum(bad.values())
rep['top_bad_targets'] = [[n, s, c, pages[n].get('l', '')] for (n, s), c in bad.most_common(40)]
# meta issues (200 html only, not noindex)
idx = [p for p in ok if not pages[p].get('ni') and pages[p].get('t') is not None]
def cnt(f): return [p for p in idx if f(pages[p])]
iss = {
 'no_title': cnt(lambda r: not r.get('t')),
 'title_long_gt65': cnt(lambda r: len(r.get('t', '')) > 65),
 'title_short_lt25': cnt(lambda r: 0 < len(r.get('t', '')) < 25),
 'no_desc': cnt(lambda r: not r.get('d')),
 'desc_long_gt165': cnt(lambda r: len(r.get('d', '')) > 165),
 'desc_short_lt90': cnt(lambda r: 0 < len(r.get('d', '')) < 90),
 'h1_missing': cnt(lambda r: r.get('h1', 0) == 0),
 'h1_multi': cnt(lambda r: r.get('h1', 0) > 1),
 'canon_missing': cnt(lambda r: not r.get('c')),
 'canon_other': [p for p in idx if pages[p].get('c') and urllib.parse.urlparse(pages[p]['c']).path != p and not (p == '/' and urllib.parse.urlparse(pages[p]['c']).path in ('', '/'))],
 'thin_lt300w': cnt(lambda r: r.get('w', 0) < 300),
 'no_schema': cnt(lambda r: r.get('ld', 0) == 0),
}
dupt = collections.defaultdict(list)
for p in idx: dupt[pages[p].get('t', '')].append(p)
iss['dup_title_groups'] = [v for k, v in dupt.items() if k and len(v) > 1]
rep['issues_n'] = {k: len(v) for k, v in iss.items()}
rep['issues_sample'] = {k: v[:12] for k, v in iss.items()}
rep['noindex_n'] = sum(1 for p in ok if pages[p].get('ni'))
rep['disk_not_crawled_n'] = len(disk - set(pages))
# hubs: pages with most outlinks
hubs = sorted(((len(r.get('links', [])), p) for p, r in pages.items() if r['s'] == 200), reverse=True)[:25]
rep['top_hubs'] = [[p, n, dist.get(p)] for n, p in hubs]
json.dump({'pages': {p: {k: v for k, v in r.items() if k != 'links'} | {'links': r.get('links', [])} for p, r in pages.items()}, 'dist': dist, 'issues': iss, 'report': rep, 'sitemap': sorted(smurls)}, open(OUT + '/crawl.json', 'w'))
json.dump(rep, open(OUT + '/report.json', 'w'), indent=1)
print(json.dumps({k: rep[k] for k in ('crawled', 'ok200', 'status', 'sitemap_urls', 'sitemap_non200_n', 'reachable_by_links', 'orphans_n', 'depth_hist', 'deep_gt3_n', 'broken_or_redirect_link_targets_n', 'broken_or_redirect_link_instances', 'noindex_n', 'disk_not_crawled_n', 'issues_n')}, indent=0))
