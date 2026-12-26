#!/usr/bin/env python3
# tools-boxup1226.py - replace the shared "boast1225" USP box (any generation) and the
# ATH "ax-facts" chips with a DIFFERENT photo-rich, highly interactive design per site.
# Photos come from each site's own image folders (scanned at runtime, no hotlinking).
# Claims keep their existing wording (typography gets bigger/bolder, no invented facts).
# Dry run by default; --apply writes. Backups: /root/px/boxup1226/<site>/.
# Idempotent via marker <!--boxup1226-->.
import re, sys, os, glob, shutil, hashlib, html

APPLY = '--apply' in sys.argv
ONLY = None
for a in sys.argv[1:]:
    if a.startswith('--site='): ONLY = a.split('=', 1)[1]
BK = '/root/px/boxup1226'
MARK = '<!--boxup1226-->'
SEC = re.compile(r'<section id="boast1225".*?</section>', re.S)

SITES = {
 'rx':   dict(root='/var/www/rushxo.co.uk', accent='#F5C518', ink='#0b1026', design='slider'),
 'glt':  dict(root='/docker/getlondontransfer/html', accent='#fbbf24', ink='#101828', design='theatre'),
 'hlt':  dict(root='/docker/heathrowlicensedtaxis/html', accent='#e0b15c', ink='#14100a', design='flip'),
 'lt247':dict(root='/docker/lutontaxi247/html', accent='#f0c040', ink='#111827', design='ticket'),
 'ltt':  dict(root='/docker/lutontaxitransfers/html', accent='#e8b830', ink='#0f172a', design='split'),
 'gat':  dict(root='/docker/gatwick-airporttaxis/site', accent='#f59e0b', ink='#7f1d1d', design='tiles'),
 'wfc':  dict(root='/var/www/woodfordchauffeurcars.co.uk', accent='#c9a84c', ink='#101010', design='kenburns'),
 'ath':  dict(root='/docker/airporttaxihire/site', accent='#e67e22', ink='#1a1a2e', design='dash'),
 'don':  dict(root='/docker/taxidoncaster/site', accent='#22c55e', ink='#052e16', design='flip'),
 'banb': dict(root='/docker/banburytaxis/site', accent='#60a5fa', ink='#0c1a2e', design='ticket'),
}

def photos(root):
    out = []
    for d in ('', 'img', 'images', 'assets', 'assets/img', 'media', 'photos', 'image'):
        p = os.path.join(root, d)
        if not os.path.isdir(p): continue
        for f in sorted(os.listdir(p)):
            if re.search(r'\.(webp|jpe?g)$', f, re.I):
                fp = os.path.join(p, f)
                try: sz = os.path.getsize(fp)
                except OSError: continue
                if 15000 < sz < 900000 and not re.search(r'logo|icon|favicon|badge', f, re.I):
                    out.append('/' + os.path.relpath(fp, root).replace(os.sep, '/'))
    return out

# ---------- claim extraction from any previous boast generation ----------
PATS = [
    re.compile(r'<div class="bt"><b>(.*?)</b><span>(.*?)</span></div>', re.S),
    re.compile(r'<div class="gsl"><span class="gnum">[^<]*</span><b>(.*?)</b><p>(.*?)</p></div>', re.S),
    re.compile(r'<div class="rpn[^"]*"[^>]*><b>(.*?)</b>\s*&mdash;\s*(.*?)</div>', re.S),
    re.compile(r'<div class="gtp[^"]*"[^>]*><strong>(.*?)</strong><p>(.*?)</p></div>', re.S),
    re.compile(r'<b>(.*?)</b><i>[^<]*</i></button><div class="dbd"><p>(.*?)</p>', re.S),
    re.compile(r'<div class="wt">(.*?)</div><div class="wd">(.*?)</div>', re.S),
]
def strip_tags(s): return re.sub(r'<[^>]+>', '', s or '').strip()

def parse(sec):
    k = re.search(r'class="bk"[^>]*>(.*?)</p>', sec, re.S)
    h = re.search(r'class="bh"[^>]*>(.*?)</div>', sec, re.S) or re.search(r'class="bh"[^>]*>(.*?)</(h\d|p)>', sec, re.S)
    c = re.search(r'<a class="bc" href="([^"]*)"[^>]*>(.*?)</a>', sec, re.S)
    cards = []
    for p in PATS:
        m = p.findall(sec)
        if len(m) >= 2: cards = m; break
    if not cards:  # generic fallback: pair bold with following text
        body = sec.split('class="bh"')[-1]
        m = re.findall(r'<(?:b|strong)[^>]*>(.{3,80}?)</(?:b|strong)>\s*(?:&mdash;|[-–—:])?\s*<?(?:p|span)?[^>]*>?([^<]{10,220})', body)
        cards = m[:5]
    cards = [(strip_tags(a), strip_tags(b)) for a, b in cards if strip_tags(a) and strip_tags(b)][:5]
    return (strip_tags(k[1]) if k else 'Why book with us',
            strip_tags(h[1]) if h else '',
            cards,
            c[1] if c else '/booking/', strip_tags(c[2]) if c else 'Book now')

def hval(s): return int(hashlib.md5(s.encode()).hexdigest(), 16)
def num_of(t, s, i):
    m = re.search(r'\b(\d{1,4})\b', t) or re.search(r'\b(\d{1,4})\b', s)
    return m[1] if m else '%02d' % (i + 1)
def esc(s): return html.escape(s, quote=True).replace('&amp;amp;', '&amp;')
def pick(pool, slug, n):
    if not pool: return []
    h = hval(slug)
    return [pool[(h + i * 7) % len(pool)] for i in range(n)]

RM = '@media(prefers-reduced-motion:reduce){#boast1225 *{animation:none!important;transition:none!important}}'

# ---------- the designs: every one photo-backed and interactive ----------
def d_slider(S, k, h, cards, ch, ct, pics):
    A, I = S['accent'], S['ink']
    sl = ''.join(
        '<div class="xsl%s" style="background-image:linear-gradient(100deg,rgba(5,8,20,.88) 30%%,rgba(5,8,20,.45)),url(\'%s\')">'
        '<span class="xno">%s</span><h3>%s</h3><p>%s</p></div>'
        % (' on' if i == 0 else '', pics[i % len(pics)] if pics else '', num_of(t, s, i), esc(t), esc(s))
        for i, (t, s) in enumerate(cards))
    dots = ''.join('<button class="xd%s" data-i="%d" type="button" aria-label="Claim %d"></button>' % (' on' if i == 0 else '', i, i + 1) for i in range(len(cards)))
    return '''<section id="boast1225" aria-label="Why book">%s<style>
#boast1225{background:%s;color:#fff;padding:34px 18px;font-family:Georgia,'Times New Roman',serif}
#boast1225 .bi{max-width:1100px;margin:0 auto}
#boast1225 .bk{font-family:system-ui,Arial,sans-serif;font-size:12px;font-weight:900;letter-spacing:.22em;text-transform:uppercase;color:%s;margin:0 0 6px}
#boast1225 .bh{font-size:clamp(1.6rem,4.4vw,2.8rem);font-weight:900;line-height:1.08;margin:0 0 18px;text-transform:uppercase;letter-spacing:.01em}
#boast1225 .xwrap{position:relative;border-radius:18px;overflow:hidden;border:1px solid rgba(245,197,24,.4)}
#boast1225 .xsl{display:none;min-height:300px;background-size:cover;background-position:center;padding:34px 30px;box-sizing:border-box}
#boast1225 .xsl.on{display:flex;flex-direction:column;justify-content:flex-end;animation:xin .6s ease}
#boast1225 .xno{font-family:system-ui,Arial,sans-serif;font-size:clamp(3.4rem,9vw,6rem);font-weight:900;line-height:1;color:%s;opacity:.95}
#boast1225 .xsl h3{font-size:clamp(1.5rem,4vw,2.6rem);font-weight:900;margin:4px 0 8px;text-transform:uppercase;line-height:1.05;max-width:17ch}
#boast1225 .xsl p{font-family:system-ui,Arial,sans-serif;margin:0;font-size:1.06rem;max-width:52ch;opacity:.96}
@keyframes xin{from{opacity:.2;transform:scale(1.02)}to{opacity:1;transform:none}}
#boast1225 .xnav{display:flex;align-items:center;gap:10px;margin-top:12px;font-family:system-ui,Arial,sans-serif}
#boast1225 .xa{width:40px;height:40px;border-radius:50%%;border:2px solid %s;background:transparent;color:%s;font-size:1.1rem;cursor:pointer}
#boast1225 .xa:hover{background:%s;color:%s}
#boast1225 .xd{width:11px;height:11px;border-radius:50%%;border:0;background:rgba(255,255,255,.35);cursor:pointer;padding:0}
#boast1225 .xd.on{background:%s;transform:scale(1.3)}
#boast1225 .bc{display:inline-block;margin:16px 0 0;background:%s;color:%s;font-family:system-ui,Arial,sans-serif;font-weight:900;text-decoration:none;padding:14px 30px;border-radius:999px;font-size:1.02rem}
#boast1225 .bc:hover{background:#fff}
%s</style><div class="bi"><p class="bk">%s</p><div class="bh">%s</div>
<div class="xwrap">%s</div>
<div class="xnav"><button class="xa" data-d="-1" type="button" aria-label="Previous">&#8592;</button>%s<button class="xa" data-d="1" type="button" aria-label="Next">&#8594;</button></div>
<a class="bc" href="%s">%s</a></div>
<script>(function(){var s=document.getElementById('boast1225');if(!s)return;var sl=s.querySelectorAll('.xsl'),dd=s.querySelectorAll('.xd'),i=0,t;
function go(n){i=(n+sl.length)%%sl.length;sl.forEach(function(e,j){e.classList.toggle('on',j==i)});dd.forEach(function(e,j){e.classList.toggle('on',j==i)})}
s.querySelectorAll('.xa').forEach(function(b){b.addEventListener('click',function(){clearInterval(t);go(i+ +b.dataset.d)})});
dd.forEach(function(d){d.addEventListener('click',function(){clearInterval(t);go(+d.dataset.i)})});
if(!matchMedia('(prefers-reduced-motion: reduce)').matches){t=setInterval(function(){go(i+1)},4500);s.addEventListener('mouseenter',function(){clearInterval(t)})}})();</script></section>''' % (
        MARK, I, A, A, A, A, A, I, A, A, I, RM, esc(k), esc(h), sl, dots, ch, esc(ct))

def d_theatre(S, k, h, cards, ch, ct, pics):
    A, I = S['accent'], S['ink']
    tabs = ''.join('<button class="ttb%s" data-i="%d" type="button">%s</button>' % (' on' if i == 0 else '', i, esc(t)) for i, (t, s) in enumerate(cards))
    panes = ''.join('<div class="ttp%s" data-i="%d" style="background-image:linear-gradient(80deg,rgba(16,24,40,.92) 36%%,rgba(16,24,40,.35)),url(\'%s\')"><span class="tno">%s</span><strong>%s</strong><p>%s</p></div>'
                    % (' on' if i == 0 else '', i, pics[i % len(pics)] if pics else '', num_of(t, s, i), esc(t), esc(s)) for i, (t, s) in enumerate(cards))
    return '''<section id="boast1225" aria-label="Why book">%s<style>
#boast1225{background:linear-gradient(120deg,%s,#2563eb);color:#fff;padding:32px 18px;font-family:system-ui,"Segoe UI",Arial,sans-serif}
#boast1225 .bi{max-width:1120px;margin:0 auto}
#boast1225 .bk{font-size:12px;font-weight:900;letter-spacing:.2em;text-transform:uppercase;color:%s;margin:0 0 6px}
#boast1225 .bh{font-size:clamp(1.6rem,4.2vw,2.7rem);font-weight:900;line-height:1.08;margin:0 0 18px;text-transform:uppercase}
#boast1225 .tw{display:grid;grid-template-columns:260px 1fr;gap:14px}
#boast1225 .tl{display:flex;flex-direction:column;gap:8px}
#boast1225 .ttb{text-align:left;font:inherit;font-weight:900;font-size:1.02rem;text-transform:uppercase;color:#fff;background:rgba(255,255,255,.08);border:0;border-left:5px solid transparent;border-radius:10px;padding:14px;cursor:pointer;transition:all .2s}
#boast1225 .ttb.on,#boast1225 .ttb:hover{background:rgba(255,255,255,.22);border-left-color:%s;transform:translateX(4px)}
#boast1225 .tr{position:relative;border-radius:16px;overflow:hidden;min-height:320px}
#boast1225 .ttp{display:none;position:absolute;inset:0;background-size:cover;background-position:center;padding:26px;box-sizing:border-box;flex-direction:column;justify-content:flex-end}
#boast1225 .ttp.on{display:flex;animation:tfd .45s ease}
#boast1225 .tno{position:absolute;top:6px;right:18px;font-size:clamp(4rem,10vw,7rem);font-weight:900;color:%s;opacity:.6;line-height:1}
#boast1225 .ttp strong{font-size:clamp(1.5rem,3.6vw,2.4rem);font-weight:900;text-transform:uppercase;line-height:1.05;max-width:18ch}
#boast1225 .ttp p{margin:8px 0 0;font-size:1.08rem;max-width:54ch;opacity:.97}
@keyframes tfd{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
#boast1225 .tbar{position:absolute;left:0;bottom:0;height:5px;background:%s;width:0}
#boast1225 .bc{display:inline-block;margin-top:16px;background:#fff;color:%s;font-weight:900;text-decoration:none;padding:13px 28px;border-radius:999px}
#boast1225 .bc:hover{background:%s;color:%s}
@media(max-width:720px){#boast1225 .tw{grid-template-columns:1fr}#boast1225 .tl{flex-direction:row;overflow-x:auto;padding-bottom:4px}#boast1225 .ttb{white-space:nowrap;border-left:0;border-bottom:4px solid transparent}#boast1225 .ttb.on{border-bottom-color:%s}#boast1225 .tr{min-height:300px}}
%s</style><div class="bi"><p class="bk">%s</p><div class="bh">%s</div>
<div class="tw"><div class="tl">%s</div><div class="tr">%s<div class="tbar"></div></div></div>
<a class="bc" href="%s">%s</a></div>
<script>(function(){var s=document.getElementById('boast1225');if(!s)return;var bs=s.querySelectorAll('.ttb'),ps=s.querySelectorAll('.ttp'),bar=s.querySelector('.tbar'),i=0,t,anim=!matchMedia('(prefers-reduced-motion: reduce)').matches;
function go(n){i=n%%bs.length;bs.forEach(function(b,j){b.classList.toggle('on',j==i)});ps.forEach(function(p,j){p.classList.toggle('on',j==i)});
if(bar&&anim){bar.style.transition='none';bar.style.width='0';void bar.offsetWidth;bar.style.transition='width 5s linear';bar.style.width='100%%'}}
bs.forEach(function(b){b.addEventListener('click',function(){clearInterval(t);go(+b.dataset.i)})});
if(anim){go(0);t=setInterval(function(){go(i+1)},5000);s.addEventListener('mouseenter',function(){clearInterval(t)})}})();</script></section>''' % (
        MARK, I, A, A, A, A, I, A, I, A, RM, esc(k), esc(h), tabs, panes, ch, esc(ct))

def d_flip(S, k, h, cards, ch, ct, pics):
    A, I = S['accent'], S['ink']
    cs = ''.join('''<div class="fc" tabindex="0" role="button" aria-label="%s"><div class="fi">
<div class="ff" style="background-image:linear-gradient(rgba(10,8,4,.45),rgba(10,8,4,.72)),url('%s')"><span class="fno">%s</span><b>%s</b><i>TAP TO REVEAL</i></div>
<div class="fb"><b>%s</b><p>%s</p></div></div></div>''' % (esc(t), pics[i % len(pics)] if pics else '', num_of(t, s, i), esc(t), esc(t), esc(s)) for i, (t, s) in enumerate(cards))
    return '''<section id="boast1225" aria-label="Why book">%s<style>
#boast1225{background:%s;color:#fff;padding:32px 18px;font-family:system-ui,"Segoe UI",Arial,sans-serif}
#boast1225 .bi{max-width:1120px;margin:0 auto}
#boast1225 .bk{font-size:12px;font-weight:900;letter-spacing:.2em;text-transform:uppercase;color:%s;margin:0 0 6px}
#boast1225 .bh{font-size:clamp(1.6rem,4.2vw,2.7rem);font-weight:900;line-height:1.08;margin:0 0 18px;text-transform:uppercase}
#boast1225 .fg{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}
#boast1225 .fc{perspective:1100px;cursor:pointer;outline-color:%s}
#boast1225 .fi{position:relative;width:100%%;min-height:250px;transition:transform .6s;transform-style:preserve-3d}
#boast1225 .fc.on .fi,#boast1225 .fc:hover .fi{transform:rotateY(180deg)}
#boast1225 .ff,#boast1225 .fb{position:absolute;inset:0;backface-visibility:hidden;border-radius:16px;padding:18px;box-sizing:border-box;display:flex;flex-direction:column;justify-content:flex-end}
#boast1225 .ff{background-size:cover;background-position:center;border:1px solid rgba(255,255,255,.25)}
#boast1225 .fno{font-size:3.2rem;font-weight:900;color:%s;line-height:1}
#boast1225 .ff b{font-size:1.45rem;font-weight:900;text-transform:uppercase;line-height:1.1}
#boast1225 .ff i{font-style:normal;font-size:.7rem;letter-spacing:.18em;opacity:.8;margin-top:8px}
#boast1225 .fb{background:%s;color:%s;transform:rotateY(180deg);justify-content:center}
#boast1225 .fb b{font-size:1.2rem;text-transform:uppercase}
#boast1225 .fb p{margin:8px 0 0;font-weight:600;font-size:1.02rem}
#boast1225 .bc{display:inline-block;margin-top:18px;background:%s;color:%s;font-weight:900;text-decoration:none;padding:13px 28px;border-radius:10px}
#boast1225 .bc:hover{background:#fff}
%s</style><div class="bi"><p class="bk">%s</p><div class="bh">%s</div>
<div class="fg">%s</div><a class="bc" href="%s">%s</a></div>
<script>(function(){var s=document.getElementById('boast1225');if(!s)return;s.querySelectorAll('.fc').forEach(function(c){function f(){c.classList.toggle('on')}c.addEventListener('click',f);c.addEventListener('keydown',function(e){if(e.key=='Enter'||e.key==' '){e.preventDefault();f()}})})})();</script></section>''' % (
        MARK, I, A, A, A, A, I, A, I, RM, esc(k), esc(h), cs, ch, esc(ct))

def d_ticket(S, k, h, cards, ch, ct, pics):
    A, I = S['accent'], S['ink']
    ts = ''.join('''<div class="tk"><div class="tkp" style="background-image:url('%s')"></div><div class="tkb"><span class="tkn">%s</span><b>%s</b><p>%s</p></div></div>''' % (
        pics[i % len(pics)] if pics else '', num_of(t, s, i), esc(t), esc(s)) for i, (t, s) in enumerate(cards))
    return '''<section id="boast1225" aria-label="Why book">%s<style>
#boast1225{background:%s;color:#fff;padding:32px 18px;font-family:system-ui,"Segoe UI",Arial,sans-serif}
#boast1225 .bi{max-width:1120px;margin:0 auto}
#boast1225 .bk{font-size:12px;font-weight:900;letter-spacing:.2em;text-transform:uppercase;color:%s;margin:0 0 6px}
#boast1225 .bh{font-size:clamp(1.6rem,4.2vw,2.7rem);font-weight:900;line-height:1.08;margin:0 0 16px;text-transform:uppercase}
#boast1225 .trk{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;padding:6px 2px 12px;scrollbar-width:none}
#boast1225 .trk::-webkit-scrollbar{display:none}
#boast1225 .tk{flex:0 0 min(84%%,330px);scroll-snap-align:start;background:#fff;color:%s;border-radius:16px;overflow:hidden;display:flex;flex-direction:column;position:relative;transition:transform .25s}
#boast1225 .tk:hover{transform:translateY(-6px) rotate(-.5deg)}
#boast1225 .tk:after{content:'';position:absolute;left:0;right:0;top:118px;border-top:3px dashed %s;opacity:.5}
#boast1225 .tkp{height:120px;background-size:cover;background-position:center}
#boast1225 .tkb{padding:16px}
#boast1225 .tkn{font-size:2.6rem;font-weight:900;color:%s;line-height:1;display:block}
#boast1225 .tkb b{font-size:1.3rem;font-weight:900;text-transform:uppercase;line-height:1.1;display:block;margin:2px 0 6px}
#boast1225 .tkb p{margin:0;font-size:.98rem;color:#374151}
#boast1225 .tnav{display:flex;gap:10px;margin-top:4px}
#boast1225 .ta{width:40px;height:40px;border-radius:50%%;border:2px solid %s;background:transparent;color:%s;font-size:1.1rem;cursor:pointer}
#boast1225 .ta:hover{background:%s;color:%s}
#boast1225 .bc{display:inline-block;margin-top:14px;background:%s;color:%s;font-weight:900;text-decoration:none;padding:13px 28px;border-radius:999px}
#boast1225 .bc:hover{background:#fff}
%s</style><div class="bi"><p class="bk">%s</p><div class="bh">%s</div>
<div class="trk">%s</div>
<div class="tnav"><button class="ta" data-d="-1" type="button" aria-label="Previous">&#8592;</button><button class="ta" data-d="1" type="button" aria-label="Next">&#8594;</button></div>
<a class="bc" href="%s">%s</a></div>
<script>(function(){var s=document.getElementById('boast1225');if(!s)return;var tr=s.querySelector('.trk');s.querySelectorAll('.ta').forEach(function(b){b.addEventListener('click',function(){tr.scrollBy({left:(+b.dataset.d)*320,behavior:'smooth'})})})})();</script></section>''' % (
        MARK, I, A, I, A, A, A, A, A, I, A, I, RM, esc(k), esc(h), ts, ch, esc(ct))

def d_split(S, k, h, cards, ch, ct, pics):
    A, I = S['accent'], S['ink']
    rows = ''.join('<button class="sr%s" data-i="%d" type="button"><span class="sn">%s</span><span class="st"><b>%s</b><em>%s</em></span></button>' % (
        ' on' if i == 0 else '', i, num_of(t, s, i), esc(t), esc(s)) for i, (t, s) in enumerate(cards))
    imgs = ''.join('<div class="sim%s" data-i="%d" style="background-image:url(\'%s\')"><span>%s</span></div>' % (
        ' on' if i == 0 else '', i, pics[i % len(pics)] if pics else '', esc(t)) for i, (t, s) in enumerate(cards))
    return '''<section id="boast1225" aria-label="Why book">%s<style>
#boast1225{background:%s;color:#fff;padding:32px 18px;font-family:system-ui,"Segoe UI",Arial,sans-serif}
#boast1225 .bi{max-width:1120px;margin:0 auto}
#boast1225 .bk{font-size:12px;font-weight:900;letter-spacing:.2em;text-transform:uppercase;color:%s;margin:0 0 6px}
#boast1225 .bh{font-size:clamp(1.6rem,4.2vw,2.7rem);font-weight:900;line-height:1.08;margin:0 0 18px;text-transform:uppercase}
#boast1225 .sg{display:grid;grid-template-columns:1.1fr .9fr;gap:16px;align-items:stretch}
#boast1225 .sr{display:flex;gap:14px;align-items:flex-start;width:100%%;text-align:left;font:inherit;color:#fff;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:12px;padding:14px;margin:0 0 8px;cursor:pointer;transition:all .2s}
#boast1225 .sr.on,#boast1225 .sr:hover{background:rgba(255,255,255,.16);border-color:%s;transform:translateX(5px)}
#boast1225 .sn{font-size:1.9rem;font-weight:900;color:%s;line-height:1;min-width:48px}
#boast1225 .st b{display:block;font-size:1.18rem;font-weight:900;text-transform:uppercase}
#boast1225 .st em{font-style:normal;font-size:.95rem;opacity:.9}
#boast1225 .sv{position:relative;border-radius:16px;overflow:hidden;min-height:300px}
#boast1225 .sim{position:absolute;inset:0;background-size:cover;background-position:center;opacity:0;transition:opacity .5s ease;display:flex;align-items:flex-end}
#boast1225 .sim.on{opacity:1}
#boast1225 .sim span{background:linear-gradient(transparent,rgba(0,0,0,.85));width:100%%;padding:40px 16px 14px;font-weight:900;font-size:1.3rem;text-transform:uppercase}
#boast1225 .bc{display:inline-block;margin-top:16px;background:%s;color:%s;font-weight:900;text-decoration:none;padding:13px 28px;border-radius:999px}
#boast1225 .bc:hover{background:#fff}
@media(max-width:720px){#boast1225 .sg{grid-template-columns:1fr}#boast1225 .sv{min-height:220px}}
%s</style><div class="bi"><p class="bk">%s</p><div class="bh">%s</div>
<div class="sg"><div class="sl">%s</div><div class="sv">%s</div></div>
<a class="bc" href="%s">%s</a></div>
<script>(function(){var s=document.getElementById('boast1225');if(!s)return;var rs=s.querySelectorAll('.sr'),im=s.querySelectorAll('.sim');
rs.forEach(function(r){r.addEventListener('click',function(){rs.forEach(function(x,j){x.classList.toggle('on',x==r)});im.forEach(function(x){x.classList.toggle('on',x.dataset.i==r.dataset.i)})})})})();</script></section>''' % (
        MARK, I, A, A, A, A, I, RM, esc(k), esc(h), rows, imgs, ch, esc(ct))

def d_tiles(S, k, h, cards, ch, ct, pics):
    A, I = S['accent'], S['ink']
    ti = ''.join('''<div class="qt" tabindex="0"><div class="qbg" style="background-image:url('%s')"></div><div class="qsh"></div>
<span class="qn">%s</span><b>%s</b><div class="qd"><p>%s</p></div></div>''' % (pics[i % len(pics)] if pics else '', num_of(t, s, i), esc(t), esc(s)) for i, (t, s) in enumerate(cards))
    return '''<section id="boast1225" aria-label="Why book">%s<style>
#boast1225{background:linear-gradient(135deg,%s,#b91c1c 70%%,%s);color:#fff;padding:32px 18px;font-family:system-ui,"Segoe UI",Arial,sans-serif}
#boast1225 .bi{max-width:1120px;margin:0 auto}
#boast1225 .bk{font-size:12px;font-weight:900;letter-spacing:.2em;text-transform:uppercase;color:#fde68a;margin:0 0 6px}
#boast1225 .bh{font-size:clamp(1.6rem,4.2vw,2.7rem);font-weight:900;line-height:1.08;margin:0 0 16px;text-transform:uppercase}
#boast1225 .qg{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
#boast1225 .qt{position:relative;min-height:240px;border-radius:14px;overflow:hidden;cursor:pointer;outline-color:#fde68a}
#boast1225 .qbg{position:absolute;inset:0;background-size:cover;background-position:center;transition:transform .5s ease}
#boast1225 .qt:hover .qbg,#boast1225 .qt:focus .qbg{transform:scale(1.08)}
#boast1225 .qsh{position:absolute;inset:0;background:linear-gradient(transparent 20%%,rgba(15,5,5,.9))}
#boast1225 .qn{position:absolute;top:10px;left:14px;font-size:2.6rem;font-weight:900;color:#fde68a;text-shadow:0 2px 8px rgba(0,0,0,.6)}
#boast1225 .qt b{position:absolute;left:14px;right:14px;bottom:12px;font-size:1.35rem;font-weight:900;text-transform:uppercase;line-height:1.1;transition:bottom .3s ease}
#boast1225 .qd{position:absolute;left:0;right:0;bottom:0;padding:12px 14px;background:rgba(10,2,2,.92);transform:translateY(100%%);transition:transform .3s ease}
#boast1225 .qt:hover .qd,#boast1225 .qt:focus .qd{transform:none}
#boast1225 .qt:hover b,#boast1225 .qt:focus b{bottom:calc(100%% - 90px)}
#boast1225 .qd p{margin:0;font-size:.96rem}
#boast1225 .bc{display:inline-block;margin-top:16px;background:#fff;color:%s;font-weight:900;text-decoration:none;padding:13px 28px;border-radius:999px}
#boast1225 .bc:hover{background:#fde68a}
%s</style><div class="bi"><p class="bk">%s</p><div class="bh">%s</div>
<div class="qg">%s</div><a class="bc" href="%s">%s</a></div></section>''' % (
        MARK, I, A, I, RM, esc(k), esc(h), ti, ch, esc(ct))

def d_kenburns(S, k, h, cards, ch, ct, pics):
    A, I = S['accent'], S['ink']
    ph = ''.join('<div class="kbg%s" data-i="%d" style="background-image:url(\'%s\')"></div>' % (' on' if i == 0 else '', i, pics[i % len(pics)] if pics else '') for i in range(len(cards)))
    cl = ''.join('<div class="kcl%s" data-i="%d"><b>%s</b><p>%s</p></div>' % (' on' if i == 0 else '', i, esc(t), esc(s)) for i, (t, s) in enumerate(cards))
    dots = ''.join('<button class="kd%s" data-i="%d" type="button" aria-label="Claim %d">%s</button>' % (' on' if i == 0 else '', i, i + 1, num_of(t, s, i)) for i, (t, s) in enumerate(cards))
    return '''<section id="boast1225" aria-label="Why book">%s<style>
#boast1225{position:relative;color:#fff;padding:0;font-family:Georgia,'Times New Roman',serif;overflow:hidden;background:%s}
#boast1225 .kstage{position:relative;min-height:420px;display:flex;align-items:center}
#boast1225 .kbg{position:absolute;inset:0;background-size:cover;background-position:center;opacity:0;transition:opacity 1s ease}
#boast1225 .kbg.on{opacity:1;animation:kz 9s ease forwards}
@keyframes kz{from{transform:scale(1)}to{transform:scale(1.12)}}
#boast1225 .ksh{position:absolute;inset:0;background:linear-gradient(100deg,rgba(8,8,8,.88) 25%%,rgba(8,8,8,.3))}
#boast1225 .bi{position:relative;max-width:1100px;margin:0 auto;padding:44px 18px;width:100%%;box-sizing:border-box}
#boast1225 .bk{font-family:system-ui,Arial,sans-serif;font-size:12px;font-weight:900;letter-spacing:.26em;text-transform:uppercase;color:%s;margin:0 0 8px}
#boast1225 .bh{font-size:clamp(1.7rem,4.6vw,3rem);font-weight:900;line-height:1.06;margin:0 0 16px;max-width:22ch}
#boast1225 .kcl{display:none;max-width:60ch}
#boast1225 .kcl.on{display:block;animation:kfd .7s ease}
@keyframes kfd{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
#boast1225 .kcl b{display:block;font-size:clamp(1.5rem,3.8vw,2.4rem);font-weight:900;color:%s;line-height:1.1;border-bottom:3px solid %s;padding-bottom:6px;margin-bottom:8px;text-transform:uppercase}
#boast1225 .kcl p{font-family:system-ui,Arial,sans-serif;margin:0;font-size:1.1rem;opacity:.97}
#boast1225 .knav{display:flex;gap:8px;margin-top:18px;font-family:system-ui,Arial,sans-serif}
#boast1225 .kd{width:42px;height:42px;border-radius:50%%;border:2px solid rgba(255,255,255,.5);background:rgba(0,0,0,.35);color:#fff;font-weight:900;cursor:pointer}
#boast1225 .kd.on{border-color:%s;color:%s;transform:scale(1.12)}
#boast1225 .bc{display:inline-block;margin:18px 0 0;background:%s;color:#111;font-family:system-ui,Arial,sans-serif;font-weight:900;text-decoration:none;padding:14px 30px;border-radius:999px}
#boast1225 .bc:hover{background:#fff}
%s</style><div class="kstage">%s<div class="ksh"></div><div class="bi"><p class="bk">%s</p><div class="bh">%s</div>%s
<div class="knav">%s</div><a class="bc" href="%s">%s</a></div></div>
<script>(function(){var s=document.getElementById('boast1225');if(!s)return;var bg=s.querySelectorAll('.kbg'),cl=s.querySelectorAll('.kcl'),dd=s.querySelectorAll('.kd'),i=0,t;
function go(n){i=n%%cl.length;[bg,cl,dd].forEach(function(g){g.forEach(function(e,j){e.classList.toggle('on',j==i)})})}
dd.forEach(function(d){d.addEventListener('click',function(){clearInterval(t);go(+d.dataset.i)})});
if(!matchMedia('(prefers-reduced-motion: reduce)').matches){t=setInterval(function(){go(i+1)},5200)}})();</script></section>''' % (
        MARK, I, A, A, A, A, A, A, RM, ph, esc(k), esc(h), cl, dots, ch, esc(ct))

def d_dash(S, k, h, cards, ch, ct, pics):
    A, I = S['accent'], S['ink']
    chips = ''.join('<button class="dc%s" data-i="%d" type="button"><span class="dn" data-n="%s">0</span><b>%s</b></button>' % (
        ' on' if i == 0 else '', i, num_of(t, s, i), esc(t)) for i, (t, s) in enumerate(cards))
    det = ''.join('<div class="dp%s" data-i="%d" style="background-image:linear-gradient(90deg,rgba(26,26,46,.94) 40%%,rgba(26,26,46,.4)),url(\'%s\')"><b>%s</b><p>%s</p></div>' % (
        ' on' if i == 0 else '', i, pics[i % len(pics)] if pics else '', esc(t), esc(s)) for i, (t, s) in enumerate(cards))
    return '''<section id="boast1225" aria-label="Why book">%s<style>
#boast1225{background:%s;color:#fff;padding:32px 18px;font-family:'Inter',system-ui,Arial,sans-serif}
#boast1225 .bi{max-width:1100px;margin:0 auto}
#boast1225 .bk{font-size:12px;font-weight:800;letter-spacing:.2em;text-transform:uppercase;color:%s;margin:0 0 6px}
#boast1225 .bh{font-size:clamp(1.6rem,4.2vw,2.7rem);font-weight:800;line-height:1.08;margin:0 0 16px;text-transform:uppercase}
#boast1225 .dg{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:12px}
#boast1225 .dc{font:inherit;color:#fff;background:rgba(255,255,255,.07);border:2px solid transparent;border-radius:14px;padding:14px 10px;cursor:pointer;text-align:center;transition:all .2s}
#boast1225 .dc.on,#boast1225 .dc:hover{border-color:%s;background:rgba(230,126,34,.16);transform:translateY(-3px)}
#boast1225 .dn{display:block;font-size:2.6rem;font-weight:900;color:%s;line-height:1}
#boast1225 .dc b{font-size:.82rem;font-weight:800;text-transform:uppercase;letter-spacing:.04em}
#boast1225 .dv{position:relative;border-radius:16px;overflow:hidden;min-height:210px}
#boast1225 .dp{display:none;position:absolute;inset:0;background-size:cover;background-position:center;padding:22px;box-sizing:border-box;flex-direction:column;justify-content:center}
#boast1225 .dp.on{display:flex;animation:dfd .4s ease}
@keyframes dfd{from{opacity:0}to{opacity:1}}
#boast1225 .dp b{font-size:clamp(1.4rem,3.4vw,2.1rem);font-weight:900;text-transform:uppercase;max-width:20ch;line-height:1.1}
#boast1225 .dp p{margin:8px 0 0;font-size:1.05rem;max-width:52ch}
#boast1225 .bc{display:inline-block;margin-top:14px;background:%s;color:#fff;font-weight:800;text-decoration:none;padding:13px 28px;border-radius:10px}
#boast1225 .bc:hover{background:#fff;color:%s}
%s</style><div class="bi"><p class="bk">%s</p><div class="bh">%s</div>
<div class="dg">%s</div><div class="dv">%s</div><a class="bc" href="%s">%s</a></div>
<script>(function(){var s=document.getElementById('boast1225');if(!s)return;var cs=s.querySelectorAll('.dc'),ps=s.querySelectorAll('.dp');
cs.forEach(function(c){c.addEventListener('click',function(){cs.forEach(function(x){x.classList.toggle('on',x==c)});ps.forEach(function(x){x.classList.toggle('on',x.dataset.i==c.dataset.i)})})});
var ns=s.querySelectorAll('.dn');function run(el){var raw=el.dataset.n;var t=parseInt(raw,10);if(!t){el.textContent=raw;return}var v=0,st=Math.max(1,Math.round(t/28));var iv=setInterval(function(){v+=st;if(v>=t){v=t;clearInterval(iv)}el.textContent=v},34)}
if(matchMedia('(prefers-reduced-motion: reduce)').matches||!('IntersectionObserver'in window)){ns.forEach(function(e){e.textContent=e.dataset.n})}
else{var o=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){ns.forEach(run);o.disconnect()}})},{threshold:.3});o.observe(s)}})();</script></section>''' % (
        MARK, I, A, A, A, A, A, RM, esc(k), esc(h), chips, det, ch, esc(ct))

DESIGNS = dict(slider=d_slider, theatre=d_theatre, flip=d_flip, ticket=d_ticket,
               split=d_split, tiles=d_tiles, kenburns=d_kenburns, dash=d_dash)

def site_of(path):
    for key, S in SITES.items():
        if path.startswith(S['root'] + '/') : return key
    return None

def main():
    files = []
    for key, S in SITES.items():
        if ONLY and key != ONLY: continue
        if not os.path.isdir(S['root']): continue
        for p in glob.glob(S['root'] + '/**/*.html', recursive=True):
            if '/px/' in p or '.bak' in p or 'backup' in p: continue
            files.append((key, p))
    pools = {k: photos(S['root']) for k, S in SITES.items() if os.path.isdir(S['root'])}
    nhit = nskip = 0
    for key, p in files:
        try: s = open(p, encoding='utf-8', errors='replace').read()
        except OSError: continue
        if 'boast1225' not in s: continue
        if MARK in s: nskip += 1; continue
        m = SEC.search(s)
        if not m: continue
        S = SITES[key]
        k, h, cards, ch, ct = parse(m[0])
        if len(cards) < 2:
            print('NOCARDS', p); continue
        slug = os.path.relpath(p, S['root'])
        pics = pick(pools.get(key, []), slug, max(3, len(cards)))
        new = DESIGNS[S['design']](S, k, h, cards, ch, ct, pics)
        nhit += 1
        if APPLY:
            d = os.path.join(BK, key); os.makedirs(d, exist_ok=True)
            shutil.copy2(p, os.path.join(d, hashlib.md5(p.encode()).hexdigest()[:10] + '-' + os.path.basename(p)))
            open(p, 'w', encoding='utf-8').write(s[:m.start()] + new + s[m.end():])
        if nhit <= 3 or nhit % 50 == 0:
            print(('APPLY ' if APPLY else 'DRY ') + key, slug, '| cards:%d pics:%d' % (len(cards), len(pics)), '|', k[:40], '|', h[:50])
    print('DONE hit=%d skip=%d pools=%s' % (nhit, nskip, {k: len(v) for k, v in pools.items()}))

if __name__ == '__main__':
    main()

# ================= v2: axchips strip (deep-1224) and ATH ax-facts =================
CHIP_RE = re.compile(r'<div class="axchips">((?:\s*<span>.*?</span>)+)\s*</div>', re.S)
DETAIL = {
 'fixed': 'The price we quote is the price you pay &mdash; locked when you book, whatever the traffic does.',
 'track': 'We watch your flight and live traffic, and move your pickup to the real landing time.',
 '24': 'Pre-book for any hour of any day &mdash; 3am flights and bank holidays included.',
}
def detail_for(t):
    tl = t.lower()
    if 'track' in tl: return DETAIL['track']
    if '24' in tl or 'any time' in tl: return DETAIL['24']
    return DETAIL['fixed']
CHIPSTYLES = ['slant', 'round', 'line']
def chips_html(key, S, titles, pic):
    A, I = S['accent'], S['ink']
    st = CHIPSTYLES[hval(key) % 3]
    items = ''.join('<button type="button" class="ax2c"><b>%s</b><span>%s</span></button>'
                    % (esc(t.upper()), detail_for(t)) for t in titles)
    bg = ("background-image:linear-gradient(100deg,%s 45%%,rgba(0,0,0,.55)),url('%s');background-size:cover;background-position:center" % (I + 'f0' if len(I) == 7 else I, pic)) if pic else ('background:' + I)
    skew = 'transform:skewX(-6deg);' if st == 'slant' else ''
    unskew = 'transform:skewX(6deg);' if st == 'slant' else ''
    radius = '999px' if st == 'round' else '10px'
    line = ('border:0;border-bottom:4px solid %s;border-radius:0;background:transparent' % A) if st == 'line' else ''
    return '''<div class="axchips axchips2" style="%s;border-radius:14px;padding:18px 16px;display:flex;flex-wrap:wrap;gap:12px;align-items:stretch">
<style>.axchips2 .ax2c{font:inherit;color:#fff;text-align:left;cursor:pointer;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.3);border-radius:%s;padding:12px 18px;flex:1 1 200px;min-width:180px;transition:transform .2s,background .2s;%s%s}
.axchips2 .ax2c:hover{transform:translateY(-3px)%s;background:rgba(255,255,255,.22)}
.axchips2 .ax2c>*{display:block;%s}
.axchips2 .ax2c b{font-size:clamp(1.05rem,2.6vw,1.45rem);font-weight:900;letter-spacing:.02em;line-height:1.15}
.axchips2 .ax2c span{font-size:.9rem;opacity:0;max-height:0;overflow:hidden;transition:all .3s ease;margin-top:0}
.axchips2 .ax2c.on span,.axchips2 .ax2c:hover span{opacity:.95;max-height:80px;margin-top:6px}
.axchips2 .ax2c b:after{content:'+';color:%s;margin-left:8px;font-weight:900}
.axchips2 .ax2c.on b:after{content:'\\2212'}
@media(prefers-reduced-motion:reduce){.axchips2 *{transition:none!important}}</style>%s
<script>document.currentScript.closest('.axchips2').querySelectorAll('.ax2c').forEach(function(c){c.addEventListener('click',function(){c.classList.toggle('on')})});</script></div>''' % (
        bg, radius, line, skew, (' skewX(-6deg)' if st == 'slant' else ''), unskew, A, items)

AXSEC = re.compile(r'<section id="ax[0-9a-f]{6}" class="ax-facts">.*?</section>', re.S)
def ax_html(S, sec, pic):
    A, I = S['accent'], S['ink']
    h2 = re.search(r'<h2>(.*?)</h2>', sec)
    chips = re.findall(r'<b data-ax="(\d+)">0</b><span>(.*?)</span>', sec)
    note = re.search(r'<p class="axnote">(.*?)</p>', sec, re.S)
    dets = re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', sec, re.S)
    rel = re.search(r'<h3>More routes like this</h3><div class="ax-rel">(.*?)</div>', sec, re.S)
    sid = 'ax2' + hashlib.md5(sec[:80].encode()).hexdigest()[:6]
    stat = ''.join('<div class="a2s"><b data-n="%s">0</b><span>%s</span></div>' % (n, esc(strip_tags(l))) for n, l in chips)
    stat += '<div class="a2s"><b>24/7</b><span>pre-book any time</span></div>' if 'pre-book' in sec else ''
    faqs = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in dets)
    relh = ('<h3>More routes like this</h3><div class="a2rel">%s</div>' % rel[1]) if rel else ''
    bg = ("background-image:linear-gradient(rgba(26,26,46,.78),rgba(26,26,46,.92)),url('%s');background-size:cover;background-position:center" % pic) if pic else ('background:' + I)
    return '''<section id="%s" class="ax-facts ax-facts2" style="%s;color:#fff;padding:30px 16px;font-family:system-ui,Arial,sans-serif"><!--boxup1226--><style>
#%s .a2w{max-width:960px;margin:0 auto}
#%s h2{font-size:clamp(1.4rem,3.6vw,2.2rem);font-weight:900;text-transform:uppercase;margin:0 0 14px;border-left:6px solid %s;padding-left:12px}
#%s .a2g{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:0 0 14px}
#%s .a2s{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18);border-radius:14px;padding:14px 10px;text-align:center;transition:transform .2s}
#%s .a2s:hover{transform:translateY(-4px);border-color:%s}
#%s .a2s b{display:block;font-size:2.7rem;font-weight:900;color:%s;line-height:1}
#%s .a2s span{font-size:.85rem;opacity:.9}
#%s .a2note{background:rgba(230,126,34,.14);border-left:4px solid %s;border-radius:0 10px 10px 0;padding:12px 14px;margin:0 0 14px;font-size:1rem}
#%s details{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.15);border-radius:10px;margin:0 0 8px}
#%s summary{cursor:pointer;font-weight:800;padding:12px 14px;list-style:none;position:relative}
#%s summary:after{content:'+';position:absolute;right:14px;color:%s;font-weight:900}
#%s details[open] summary:after{content:'\\2212'}
#%s details p{margin:0;padding:0 14px 12px;opacity:.95}
#%s h3{font-size:1.05rem;margin:16px 0 8px;text-transform:uppercase}
#%s .a2rel{display:flex;flex-wrap:wrap;gap:8px}
#%s .a2rel a{background:%s;color:#fff;text-decoration:none;font-size:.88rem;font-weight:700;padding:9px 15px;border-radius:999px;transition:background .2s}
#%s .a2rel a:hover{background:#fff;color:%s}
@media(prefers-reduced-motion:reduce){#%s *{transition:none!important}}
</style><div class="a2w"><h2>%s</h2><div class="a2g">%s</div>
%s%s%s</div>
<script>(function(){var s=document.getElementById('%s');if(!s)return;var ns=s.querySelectorAll('[data-n]');function run(el){var t=+el.dataset.n,v=0,st=Math.max(1,Math.round(t/28));var iv=setInterval(function(){v+=st;if(v>=t){v=t;clearInterval(iv)}el.textContent=v},34)}
if(matchMedia('(prefers-reduced-motion: reduce)').matches||!('IntersectionObserver'in window)){ns.forEach(function(e){e.textContent=e.dataset.n});return}
var o=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){ns.forEach(run);o.disconnect()}})},{threshold:.3});o.observe(s)})();</script></section>''' % (
        sid, bg, sid, sid, A, sid, sid, sid, A, sid, A, sid, sid, A, sid, sid, sid, A, sid, sid, sid, sid, sid, A, sid, I, sid,
        (h2[1] if h2 else 'At a glance'), stat,
        ('<p class="a2note">%s</p>' % note[1]) if note else '', faqs, relh, sid)

def main2():
    pools = {k: photos(S['root']) for k, S in SITES.items() if os.path.isdir(S['root'])}
    nc = na = 0
    for key, S in SITES.items():
        if ONLY and key != ONLY: continue
        if not os.path.isdir(S['root']): continue
        pool = pools.get(key, [])
        for p in glob.glob(S['root'] + '/**/*.html', recursive=True):
            if '/px/' in p or '.bak' in p or 'backup' in p: continue
            try: s = open(p, encoding='utf-8', errors='replace').read()
            except OSError: continue
            out, hit = s, False
            if 'axchips' in out and 'axchips2' not in out:
                m = CHIP_RE.search(out)
                if m and '<b' not in m[1]:
                    titles = [strip_tags(x) for x in re.findall(r'<span>(.*?)</span>', m[1], re.S)]
                    if 1 < len(titles) <= 5:
                        slug = os.path.relpath(p, S['root'])
                        pic = pick(pool, slug, 1)
                        out = out[:m.start()] + chips_html(key, S, titles, pic[0] if pic else '') + out[m.end():]
                        hit = True; nc += 1
            if key == 'ath' and 'ax-facts' in out and 'ax-facts2' not in out:
                m = AXSEC.search(out)
                if m:
                    slug = os.path.relpath(p, S['root'])
                    pic = pick(pool, 'ax' + slug, 1)
                    out = out[:m.start()] + ax_html(S, m[0], pic[0] if pic else '') + out[m.end():]
                    hit = True; na += 1
            if hit and APPLY:
                d = os.path.join(BK, key); os.makedirs(d, exist_ok=True)
                b = os.path.join(d, hashlib.md5(p.encode()).hexdigest()[:10] + '-' + os.path.basename(p))
                if not os.path.exists(b): shutil.copy2(p, b)
                open(p, 'w', encoding='utf-8').write(out)
            if hit and (nc + na) % 500 == 1: print(('APPLY ' if APPLY else 'DRY '), key, p.split('/')[-2:])
    print('DONE2 chips=%d axfacts=%d' % (nc, na))

if '--v2' in sys.argv: main2()
