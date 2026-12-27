#!/usr/bin/env python3
"""blogprobe1227 (read-only): blog layout per site."""
import os, re, glob
S = {'glt': '/docker/getlondontransfer/html', 'gat': '/docker/gatwick-airporttaxis/site', 'wfc': '/var/www/woodfordchauffeurcars.co.uk', 'ban': '/docker/banburytaxis/site',
     'totg': '/var/www/taxionthego.co.uk', 'totgd': '/docker/taxionthego/html'}
for k, r in S.items():
    b = os.path.join(r, 'blog')
    if not os.path.isdir(b): print(k, 'NO BLOG DIR'); continue
    posts = [p for p in glob.glob(b + '/*.html') + glob.glob(b + '/*/index.html') if not p.endswith('blog/index.html') and '.bak' not in p]
    posts.sort(key=os.path.getmtime)
    print(k, 'posts', len(posts), 'newest', [os.path.relpath(p, r) for p in posts[-2:]])
    if posts:
        t = open(posts[-1], encoding='utf-8', errors='replace').read()
        print('  post: article=%d main=%d ld=%s h1=%s time=%s' % (t.count('<article'), t.count('<main'), re.findall(r'"@type"\s*:\s*"(\w+)"', t)[:6],
              re.sub(r'<[^>]+>', '', (re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S) or [None, ''])[1])[:60], re.findall(r'<time[^>]*>', t)[:1]))
        m = re.search(r'<(article|main)[^>]*>', t); print('  open tag:', m.group(0)[:120] if m else None)
    ix = os.path.join(b, 'index.html')
    if os.path.exists(ix):
        t = open(ix, encoding='utf-8', errors='replace').read()
        m = re.search(r'href="(?:https?://[^"/]+)?/blog/(?!index)[^"#]+"', t)
        if m:
            s = t[max(0, m.start() - 350): m.end() + 450]
            print('  index snippet:', re.sub(r'\s+', ' ', s)[:800])
