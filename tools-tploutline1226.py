#!/usr/bin/env python3
# tploutline1226: real block outline of a page body: each top-level block (children of body/main) with
# tag.class, fixed-position flag, first heading, word count, link count. Visible structure, not raw code.
import re, sys
from html.parser import HTMLParser
VOID = {'br','img','hr','meta','link','input','source','wbr','area','col','embed','param','track'}
class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.st=[]; s.blocks=[]; s.cur=None; s.depth=0; s.skip=0
    def handle_starttag(s, t, a):
        a = dict(a)
        if t in ('script','style','noscript'): s.skip += 1
        if t in VOID:
            if s.cur is not None and t == 'img': s.cur['img'] += 1
            return
        s.st.append(t)
        parent = s.st[-2] if len(s.st) > 1 else ''
        if s.cur is None and parent in ('body','main') and t not in ('script','style','noscript'):
            c = (a.get('class') or '').split()
            sty = a.get('style') or ''
            s.cur = {'tag': t + ('.' + c[0] if c else '') + ('#' + a['id'] if a.get('id') else ''),
                     'fixed': 'fixed' in sty or 'sticky' in sty, 'h': '', 'w': 0, 'a': 0, 'img': 0, 'd': len(s.st),
                     'in_main': parent == 'main', 'aria': a.get('aria-label') or ''}
            if t == 'main': s.cur = None
        if s.cur is not None:
            if t == 'a': s.cur['a'] += 1
            if t == 'iframe': s.cur['h'] = s.cur['h'] or '[iframe]'
            s.inh = t in ('h1','h2','h3')
    def handle_endtag(s, t):
        if t in ('script','style','noscript'): s.skip = max(0, s.skip-1)
        if t in VOID: return
        if s.cur is not None and len(s.st) == s.cur['d'] and s.st and s.st[-1] == t:
            s.blocks.append(s.cur); s.cur = None
        while s.st:
            x = s.st.pop()
            if x == t: break
        s.inh = False
    def handle_data(s, d):
        if s.skip or s.cur is None: return
        w = d.split(); s.cur['w'] += len(w)
        if getattr(s, 'inh', False) and not s.cur['h']: s.cur['h'] = ' '.join(w)[:70]
html = open(sys.argv[1], encoding='utf-8', errors='ignore').read()
html = re.sub(r'<(script|style)\b.*?</\1>', '', html, flags=re.S|re.I)
fixed_css = set(re.findall(r'\.([\w-]+)\{[^}]*position:\s*fixed', open(sys.argv[1], encoding='utf-8', errors='ignore').read()))
p = P(); p.feed(html)
for i, b in enumerate(p.blocks, 1):
    cls = b['tag'].split('.')[1].split('#')[0] if '.' in b['tag'] else ''
    fx = ' FIXED' if b['fixed'] or cls in fixed_css else ''
    print('%d %s%s%s | h:%s | words:%d links:%d img:%d%s' % (i, 'main>' if b['in_main'] else '', b['tag'], fx,
          b['h'] or b['aria'] or '-', b['w'], b['a'], b['img'], ''))
