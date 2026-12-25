#!/usr/bin/env python3
# boast5.py - give the shared "boast1225" USP block a unique interactive design per site.
# Dry run by default; pass --apply to write. Backups go to /root/px/boast/.
import re, sys, os, shutil, html

FILES = [l.strip() for l in open('/root/px/who2.txt') if l.strip()]
EXTRA = [l.strip() for l in open('/root/px/who-boxes.txt') if l.strip()]
for f in EXTRA:
    if f not in FILES:
        FILES.append(f)

SEC = re.compile(r'<section id="boast1225".*?</section>', re.S)
KICK = re.compile(r'<p class="bk">(.*?)</p>', re.S)
HEAD = re.compile(r'<div class="bh">(.*?)</div>', re.S)
CARD = re.compile(r'<div class="bt"><b>(.*?)</b><span>(.*?)</span></div>', re.S)
CTA = re.compile(r'<a class="bc" href="([^"]*)">(.*?)</a>', re.S)

def site_of(path):
    if '/getlondontransfer/' in path: return 'glt'
    if '/gatwick-airporttaxis/' in path: return 'gat'
    if '/rushxo.co.uk/' in path: return 'rx'
    if '/taxidoncaster/' in path: return 'don'
    if '/woodfordchauffeurcars.co.uk/' in path: return 'wf'
    return None

MARK = '<!--boast-redesign-20261225-->'

def esc(s): return s.strip()

# ---------- design builders: each takes (kicker, headline, cards, ctahref, ctatext) ----------

def d_glt(k, h, cards, ch, ct):
    tabs = ''.join(f'<button class="gtb{" on" if i==0 else ""}" data-i="{i}" type="button">{t}</button>' for i, (t, s) in enumerate(cards))
    panes = ''.join(f'<div class="gtp{" on" if i==0 else ""}" data-i="{i}"><strong>{t}</strong><p>{s}</p></div>' for i, (t, s) in enumerate(cards))
    return f'''<section id="boast1225" aria-label="What you get">{MARK}<style>
#boast1225{{background:linear-gradient(120deg,#101828,#2563eb);color:#fff;padding:30px 18px;font-family:system-ui,"Segoe UI",Arial,sans-serif}}
#boast1225 .bi{{max-width:1100px;margin:0 auto}}
#boast1225 .bk{{font-size:13px;font-weight:900;letter-spacing:.14em;text-transform:uppercase;opacity:.92;margin:0 0 8px}}
#boast1225 .bh{{font-size:clamp(1.3rem,3.6vw,2.1rem);font-weight:900;line-height:1.12;margin:0 0 18px}}
#boast1225 .gtw{{display:grid;grid-template-columns:250px 1fr;gap:14px}}
#boast1225 .gtl{{display:flex;flex-direction:column;gap:8px}}
#boast1225 .gtb{{text-align:left;font:inherit;font-weight:800;color:#fff;background:rgba(255,255,255,.1);border:0;border-left:4px solid transparent;border-radius:10px;padding:12px 14px;cursor:pointer;transition:background .2s,border-color .2s}}
#boast1225 .gtb.on{{background:rgba(255,255,255,.24);border-left-color:#fbbf24}}
#boast1225 .gtr{{position:relative;background:rgba(2,6,23,.35);border:1px solid rgba(255,255,255,.25);border-radius:14px;padding:18px;min-height:120px}}
#boast1225 .gtp{{display:none}}
#boast1225 .gtp.on{{display:block;animation:gfade .35s ease}}
#boast1225 .gtp strong{{display:block;font-size:1.35rem;font-weight:900;margin-bottom:6px}}
#boast1225 .gtp p{{margin:0;font-size:1.02rem;opacity:.95}}
#boast1225 .gbar{{position:absolute;left:0;bottom:0;height:4px;background:#fbbf24;border-radius:0 0 0 14px;width:0}}
#boast1225 .bc{{display:inline-block;margin-top:16px;background:#fff;color:#101828;font-weight:900;text-decoration:none;padding:12px 26px;border-radius:999px}}
#boast1225 .bc:hover{{background:#fbbf24}}
@keyframes gfade{{from{{opacity:0;transform:translateY(5px)}}to{{opacity:1;transform:none}}}}
@media(max-width:700px){{#boast1225 .gtw{{grid-template-columns:1fr}}#boast1225 .gtl{{flex-direction:row;overflow-x:auto;padding-bottom:4px}}#boast1225 .gtb{{white-space:nowrap;border-left:0;border-bottom:4px solid transparent}}#boast1225 .gtb.on{{border-bottom-color:#fbbf24}}}}
</style><div class="bi"><p class="bk">{k}</p><div class="bh">{h}</div>
<div class="gtw"><div class="gtl">{tabs}</div><div class="gtr">{panes}<div class="gbar"></div></div></div>
<a class="bc" href="{ch}">{ct}</a></div>
<script>(function(){{var s=document.getElementById('boast1225');if(!s)return;var bs=s.querySelectorAll('.gtb'),ps=s.querySelectorAll('.gtp'),bar=s.querySelector('.gbar'),i=0,t;function go(n){{i=n;bs.forEach(function(b,j){{b.classList.toggle('on',j==n)}});ps.forEach(function(p,j){{p.classList.toggle('on',j==n)}});if(bar&&anim){{bar.style.transition='none';bar.style.width='0';void bar.offsetWidth;bar.style.transition='width 4s linear';bar.style.width='100%'}}}}
var anim=!matchMedia('(prefers-reduced-motion: reduce)').matches;bs.forEach(function(b){{b.addEventListener('click',function(){{clearInterval(t);go(+b.dataset.i)}})}});if(anim){{t=setInterval(function(){{go((i+1)%bs.length)}},4000);s.addEventListener('mouseenter',function(){{clearInterval(t)}});go(0)}}}})();</script></section>'''

def d_gat(k, h, cards, ch, ct):
    slides = ''.join(f'<div class="gsl"><span class="gnum">{i+1:02d}</span><b>{t}</b><p>{s}</p></div>' for i, (t, s) in enumerate(cards))
    dots = ''.join(f'<button class="gdot{" on" if i==0 else ""}" data-i="{i}" type="button" aria-label="Card {i+1}"></button>' for i in range(len(cards)))
    return f'''<section id="boast1225" aria-label="What you get">{MARK}<style>
#boast1225{{background:#7f1d1d;background:linear-gradient(135deg,#7f1d1d,#b91c1c 60%,#f59e0b);color:#fff;padding:30px 18px;font-family:system-ui,"Segoe UI",Arial,sans-serif}}
#boast1225 .bi{{max-width:1100px;margin:0 auto}}
#boast1225 .bk{{font-size:13px;font-weight:900;letter-spacing:.14em;text-transform:uppercase;opacity:.9;margin:0 0 8px}}
#boast1225 .bh{{font-size:clamp(1.3rem,3.6vw,2.1rem);font-weight:900;line-height:1.12;margin:0 0 16px}}
#boast1225 .gtrk{{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:8px;scrollbar-width:none}}
#boast1225 .gtrk::-webkit-scrollbar{{display:none}}
#boast1225 .gsl{{flex:0 0 min(78%,320px);scroll-snap-align:start;background:rgba(0,0,0,.28);border:1px solid rgba(255,255,255,.35);border-radius:16px;padding:16px;transition:transform .2s}}
#boast1225 .gsl:hover{{transform:translateY(-4px)}}
#boast1225 .gnum{{font-size:2rem;font-weight:900;color:#fde68a;display:block;line-height:1}}
#boast1225 .gsl b{{display:block;font-size:1.15rem;font-weight:900;margin:6px 0 4px;text-transform:uppercase}}
#boast1225 .gsl p{{margin:0;font-size:.95rem;opacity:.95}}
#boast1225 .gnav{{display:flex;align-items:center;gap:10px;margin-top:10px}}
#boast1225 .gdot{{width:10px;height:10px;border-radius:50%;border:0;background:rgba(255,255,255,.4);cursor:pointer;padding:0}}
#boast1225 .gdot.on{{background:#fde68a;transform:scale(1.25)}}
#boast1225 .garr{{background:rgba(0,0,0,.3);color:#fff;border:1px solid rgba(255,255,255,.4);border-radius:50%;width:34px;height:34px;font-size:1rem;cursor:pointer}}
#boast1225 .bc{{display:inline-block;margin-top:14px;background:#fff;color:#7f1d1d;font-weight:900;text-decoration:none;padding:12px 26px;border-radius:999px}}
#boast1225 .bc:hover{{background:#fde68a}}
</style><div class="bi"><p class="bk">{k}</p><div class="bh">{h}</div>
<div class="gtrk">{slides}</div>
<div class="gnav"><button class="garr" data-d="-1" type="button" aria-label="Previous">&#8592;</button>{dots}<button class="garr" data-d="1" type="button" aria-label="Next">&#8594;</button></div>
<a class="bc" href="{ch}">{ct}</a></div>
<script>(function(){{var s=document.getElementById('boast1225');if(!s)return;var tr=s.querySelector('.gtrk'),sl=s.querySelectorAll('.gsl'),dots=s.querySelectorAll('.gdot');function upd(){{var i=Math.round(tr.scrollLeft/(sl[0].offsetWidth+12));dots.forEach(function(d,j){{d.classList.toggle('on',j==Math.min(i,dots.length-1))}})}}
tr.addEventListener('scroll',function(){{requestAnimationFrame(upd)}});dots.forEach(function(d){{d.addEventListener('click',function(){{sl[+d.dataset.i].scrollIntoView({{behavior:'smooth',block:'nearest',inline:'start'}})}})}});s.querySelectorAll('.garr').forEach(function(a){{a.addEventListener('click',function(){{tr.scrollBy({{left:(+a.dataset.d)*(sl[0].offsetWidth+12),behavior:'smooth'}})}})}})}})();</script></section>'''

def d_rx(k, h, cards, ch, ct):
    chips = ''.join(f'<button class="rch{" on" if i==0 else ""}" data-i="{i}" type="button">{t}<i>+</i></button>' for i, (t, s) in enumerate(cards))
    panes = ''.join(f'<div class="rpn{" on" if i==0 else ""}" data-i="{i}"><b>{t}</b> &mdash; {s}</div>' for i, (t, s) in enumerate(cards))
    return f'''<section id="boast1225" aria-label="What you get">{MARK}<style>
#boast1225{{background:#0a0a0a;color:#fff;padding:30px 18px;font-family:system-ui,"Segoe UI",Arial,sans-serif;border-top:4px solid #F5C518;border-bottom:4px solid #F5C518}}
#boast1225 .bi{{max-width:1100px;margin:0 auto}}
#boast1225 .bk{{font-size:13px;font-weight:900;letter-spacing:.14em;text-transform:uppercase;color:#F5C518;margin:0 0 8px}}
#boast1225 .bh{{font-size:clamp(1.3rem,3.6vw,2.1rem);font-weight:900;line-height:1.12;margin:0 0 16px}}
#boast1225 .rrow{{display:flex;flex-wrap:wrap;gap:10px}}
#boast1225 .rch{{font:inherit;font-weight:800;color:#fff;background:#1c1c1c;border:2px solid #3a3a3a;border-radius:999px;padding:10px 18px;cursor:pointer;transition:border-color .2s,color .2s}}
#boast1225 .rch i{{font-style:normal;margin-left:8px;color:#F5C518;transition:transform .25s;display:inline-block}}
#boast1225 .rch.on{{border-color:#F5C518;color:#F5C518}}
#boast1225 .rch.on i{{transform:rotate(45deg)}}
#boast1225 .rpns{{margin-top:14px;background:#161616;border-left:4px solid #F5C518;border-radius:0 12px 12px 0;padding:16px 18px;min-height:56px}}
#boast1225 .rpn{{display:none;font-size:1.05rem;line-height:1.5}}
#boast1225 .rpn.on{{display:block;animation:rfade .3s ease}}
#boast1225 .rpn b{{color:#F5C518}}
@keyframes rfade{{from{{opacity:0}}to{{opacity:1}}}}
#boast1225 .bc{{display:inline-block;margin-top:16px;background:#F5C518;color:#0a0a0a;font-weight:900;text-decoration:none;padding:12px 26px;border-radius:8px}}
#boast1225 .bc:hover{{background:#fff}}
</style><div class="bi"><p class="bk">{k}</p><div class="bh">{h}</div>
<div class="rrow">{chips}</div><div class="rpns">{panes}</div>
<a class="bc" href="{ch}">{ct}</a></div>
<script>(function(){{var s=document.getElementById('boast1225');if(!s)return;var cs=s.querySelectorAll('.rch'),ps=s.querySelectorAll('.rpn');cs.forEach(function(c){{c.addEventListener('click',function(){{var n=+c.dataset.i;cs.forEach(function(x,j){{x.classList.toggle('on',j==n)}});ps.forEach(function(p,j){{p.classList.toggle('on',j==n)}})}})}})}})();</script></section>'''

def d_don(k, h, cards, ch, ct):
    rows = ''.join(f'<li class="drow"><button type="button" class="dhd"><span class="dtick">&#10003;</span><b>{t}</b><i>&#9662;</i></button><div class="dbd"><p>{s}</p></div></li>' for t, s in cards)
    return f'''<section id="boast1225" aria-label="What you get">{MARK}<style>
#boast1225{{background:#052e16;background:linear-gradient(160deg,#052e16,#166534);color:#fff;padding:30px 18px;font-family:system-ui,"Segoe UI",Arial,sans-serif}}
#boast1225 .bi{{max-width:900px;margin:0 auto}}
#boast1225 .bk{{font-size:13px;font-weight:900;letter-spacing:.14em;text-transform:uppercase;color:#86efac;margin:0 0 8px}}
#boast1225 .bh{{font-size:clamp(1.3rem,3.6vw,2.1rem);font-weight:900;line-height:1.12;margin:0 0 16px}}
#boast1225 ul{{list-style:none;margin:0;padding:0}}
#boast1225 .drow{{border-bottom:1px solid rgba(255,255,255,.2);opacity:0;transform:translateX(-14px);transition:opacity .5s ease,transform .5s ease}}
#boast1225 .drow.in{{opacity:1;transform:none}}
#boast1225 .dhd{{display:flex;align-items:center;gap:12px;width:100%;background:none;border:0;color:#fff;font:inherit;font-weight:800;font-size:1.08rem;padding:14px 4px;cursor:pointer;text-align:left}}
#boast1225 .dtick{{flex:0 0 28px;height:28px;border-radius:50%;background:#22c55e;color:#052e16;font-weight:900;display:inline-flex;align-items:center;justify-content:center}}
#boast1225 .dhd i{{margin-left:auto;font-style:normal;color:#86efac;transition:transform .25s}}
#boast1225 .drow.open .dhd i{{transform:rotate(180deg)}}
#boast1225 .dbd{{max-height:0;overflow:hidden;transition:max-height .3s ease}}
#boast1225 .drow.open .dbd{{max-height:120px}}
#boast1225 .dbd p{{margin:0 0 14px 40px;opacity:.95}}
#boast1225 .bc{{display:inline-block;margin-top:18px;background:#22c55e;color:#052e16;font-weight:900;text-decoration:none;padding:12px 26px;border-radius:999px}}
#boast1225 .bc:hover{{background:#fff}}
@media(prefers-reduced-motion:reduce){{#boast1225 .drow{{opacity:1;transform:none;transition:none}}}}
</style><div class="bi"><p class="bk">{k}</p><div class="bh">{h}</div>
<ul>{rows}</ul><a class="bc" href="{ch}">{ct}</a></div>
<script>(function(){{var s=document.getElementById('boast1225');if(!s)return;var rows=s.querySelectorAll('.drow');rows.forEach(function(r){{r.querySelector('.dhd').addEventListener('click',function(){{r.classList.toggle('open')}})}});if('IntersectionObserver'in window){{var o=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{var d=0;rows.forEach(function(r){{setTimeout(function(){{r.classList.add('in')}},d);d+=120}});o.disconnect()}}}})}},{{threshold:.2}});o.observe(s)}}else{{rows.forEach(function(r){{r.classList.add('in')}})}}
rows[0]&&rows[0].classList.add('open')}})();</script></section>'''

def d_wf(k, h, cards, ch, ct):
    rows = ''.join(f'<div class="wrow" tabindex="0"><div class="wt">{t}</div><div class="wd">{s}</div></div>' for t, s in cards)
    hl = esc(h)
    if hl.isupper():
        hl = hl.capitalize()
    return f'''<section id="boast1225" aria-label="What you get">{MARK}<style>
#boast1225{{background:#111113;color:#f4efe6;padding:40px 20px;font-family:Georgia,'Times New Roman',serif}}
#boast1225 .bi{{max-width:880px;margin:0 auto}}
#boast1225 .bk{{font-family:system-ui,Arial,sans-serif;font-size:12px;font-weight:700;letter-spacing:.28em;text-transform:uppercase;color:#d7c19a;margin:0 0 10px}}
#boast1225 .bh{{font-size:clamp(1.5rem,3.6vw,2.3rem);font-weight:400;line-height:1.2;margin:0 0 24px;font-style:italic}}
#boast1225 .wrow{{border-top:1px solid rgba(215,193,154,.35);padding:16px 2px;cursor:default;outline:none}}
#boast1225 .wrow:last-of-type{{border-bottom:1px solid rgba(215,193,154,.35)}}
#boast1225 .wt{{font-size:1.12rem;letter-spacing:.02em;color:#f4efe6;display:flex;align-items:center;gap:10px;transition:color .25s}}
#boast1225 .wt::before{{content:"";width:22px;height:1px;background:#d7c19a;transition:width .3s}}
#boast1225 .wrow:hover .wt,#boast1225 .wrow:focus .wt{{color:#d7c19a}}
#boast1225 .wrow:hover .wt::before,#boast1225 .wrow:focus .wt::before{{width:44px}}
#boast1225 .wd{{font-family:system-ui,Arial,sans-serif;font-size:.95rem;color:rgba(244,239,230,.75);max-height:0;overflow:hidden;transition:max-height .35s ease,padding .35s ease;padding:0 0 0 32px}}
#boast1225 .wrow:hover .wd,#boast1225 .wrow:focus .wd{{max-height:80px;padding-top:6px}}
#boast1225 .bc{{display:inline-block;margin-top:24px;font-family:system-ui,Arial,sans-serif;background:transparent;color:#d7c19a;font-weight:700;text-decoration:none;padding:12px 30px;border:1px solid #d7c19a;border-radius:2px;letter-spacing:.08em;text-transform:uppercase;font-size:.85rem;transition:background .25s,color .25s}}
#boast1225 .bc:hover{{background:#d7c19a;color:#111113}}
@media(prefers-reduced-motion:reduce){{#boast1225 .wd,#boast1225 .wt::before{{transition:none}}}}
</style><div class="bi"><p class="bk">{k}</p><div class="bh">{hl}</div>
{rows}<a class="bc" href="{ch}">{ct}</a></div></section>'''

BUILDERS = {'glt': d_glt, 'gat': d_gat, 'rx': d_rx, 'don': d_don, 'wf': d_wf}
APPLY = '--apply' in sys.argv
os.makedirs('/root/px/boast', exist_ok=True)

for path in FILES:
    site = site_of(path)
    if not site or not os.path.isfile(path):
        print('SKIP', path); continue
    s = open(path, encoding='utf-8').read()
    m = SEC.search(s)
    if not m:
        print('NOSECTION', path); continue
    block = m.group(0)
    if MARK in block:
        print('ALREADY', path); continue
    k = KICK.search(block); h = HEAD.search(block)
    cards = CARD.findall(block); c = CTA.search(block)
    if not (k and h and cards and c):
        print('PARSEFAIL', path, bool(k), bool(h), len(cards), bool(c)); continue
    href = c.group(1)
    if href.startswith('http') and site not in href.replace('-', ''):
        pass  # keep as-is, never rewrite
    new = BUILDERS[site](esc(k.group(1)), esc(h.group(1)), [(esc(a), esc(b)) for a, b in cards], href, esc(c.group(2)))
    print(('APPLY ' if APPLY else 'DRY   ') + site, path, '| cards:', len(cards), '| cta:', href)
    if APPLY:
        shutil.copy2(path, '/root/px/boast/' + path.replace('/', '__'))
        open(path, 'w', encoding='utf-8').write(s[:m.start()] + new + s[m.end():])
print('DONE')
