#!/usr/bin/env python3
# wfcrw1226: rewrite the 61 WFC not-indexed route pages.
# - Removes the thin/contradictory plain sections (your route, Train vs car, Picking up in,
#   What time to leave) and the old ds1226 block that sat after the footer.
# - Adds one route guide section (route, pickup, train vs car, timing) before Common questions.
# - Adds 3 route FAQs to the visible list and to the FAQPage JSON-LD.
# - Moves the route map (rmap1226) and More routes (relhub1226) blocks inside <main>.
# Dry by default; --apply writes. Backups /root/px/wfcrw1226/bak/.
import re, os, sys, json, html as H, shutil
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wfcrw1226'))
from data import R
SITE = '/var/www/woodfordchauffeurcars.co.uk'
BAK = '/root/px/wfcrw1226/bak'
MARK = '<!--wfcrw1226-->'
APPLY = '--apply' in sys.argv
os.makedirs(BAK, exist_ok=True)
esc = lambda s: H.escape(s, quote=False)
txt = lambda s: re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
ONC = "this.setAttribute('aria-expanded',this.getAttribute('aria-expanded')=='true'?'false':'true');this.nextElementSibling.classList.toggle('o')"

def take_block(h, marker):
    """Remove marker + the next element (balanced by tag name). Return (h, block or '')."""
    i = h.find(marker)
    if i < 0: return h, ''
    m = re.compile(r'<([a-z]+)[\s>]').search(h, i + len(marker))
    if not m: return h, ''
    tag = m.group(1); depth = 0; pos = m.start()
    pat = re.compile(r'<(/?)' + tag + r'[\s>]')
    for t in pat.finditer(h, pos):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            e = h.find('>', t.start()) + 1
            return h[:i] + h[e:], h[i:e]
    return h, ''

def clock(mins):
    mins %= 1440; hh, mm = divmod(mins, 60)
    ap = 'am' if hh < 12 else 'pm'; h12 = hh % 12 or 12
    return f'{h12}:{mm:02d}{ap}'

def names(slug, h):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    t = txt(m.group(1)) if m else ''
    t = re.sub(r'\s+(Airport\s+)?(Transfers?|Taxis?|Chauffeur.*)$', r' \1', t).strip()
    a, b = (t.split(' to ', 1) + [''])[:2] if ' to ' in t else ('', '')
    if not a:
        x, y = slug.rsplit('-', 1)[0].split('-to-', 1)
        a, b = x.replace('-', ' ').title(), y.replace('-', ' ').title()
    return a.strip(), b.strip()

def build(slug, d, a, b):
    rev = slug.startswith('heathrow-to-')
    P = '<p>'
    parts = [f'<p class="ey">Route guide</p><h2>{esc(a)} to {esc(b)} — <em>the drive</em></h2>',
             f'{P}{esc(d["route"])}</p>',
             f'{P}The distance is about {d["miles"]} miles. Allow {d["lo"]}–{d["hi"]} minutes; the longer figure covers weekday rush hours and Friday afternoons. Your driver checks live traffic before setting off and takes the quickest road on the day.</p>',
             f'<h3>{"Drop-off" if rev else "Pickup"} in {esc(b if rev else a)}</h3>{P}{esc(d["pickup"])}</p>',
             f'<h3>Train or car?</h3>{P}{esc(d["train"])}</p>']
    if rev:
        parts.append(f'<h3>After you land</h3>{P}We track your flight and the driver waits in the arrivals hall with a name board. Allow 30–60 minutes from landing to leaving the terminal for passport control and bags, then about {d["lo"]}–{d["hi"]} minutes on the road.</p>')
    else:
        lis = ''.join(f'<li><strong>{f} flight:</strong> leave by {clock(fm - 120 - d["hi"] - 15)}</li>'
                      for f, fm in (('7am', 420), ('10am', 600), ('2pm', 840)))
        parts.append(f'<h3>When to leave</h3>{P}These times allow for the drive at its slowest, 15 minutes spare, and two hours at the airport for a short-haul flight. Add an hour for long-haul.</p><ul>{lis}</ul>')
    return f'{MARK}<section class="sc"><div class="w">' + ''.join(parts) + '</div></section>'

def faqs(slug, d, a, b):
    out = list(d['faqs'])
    if not slug.startswith('heathrow-to-'):
        out.append((f'What time should I leave {a} for {b}?',
                    f'Allow {d["hi"]} minutes for the drive at busy times, plus 15 minutes spare and two hours at the airport for a short-haul flight. For a 10am flight that means leaving by {clock(600 - 120 - d["hi"] - 15)}.'))
    else:
        out.append((f'Will the driver wait if my flight to Heathrow is delayed?',
                    'Yes. We track your flight and set the pickup to the actual landing time, with 60 minutes of free waiting from landing.'))
    return out

OLD = re.compile(r'<section><h2>[^<]*(?:your route|Train vs car|Picking up in|What time to leave)[^<]*</h2>.*?</section>\s*', re.S)
n = 0
for slug, d in R.items():
    p = f'{SITE}/{slug}.html'
    if not os.path.exists(p): print('NOFILE', slug); continue
    h = open(p, encoding='utf-8').read()
    if MARK in h: print('already', slug); continue
    a, b = names(slug, h)
    h2, ds = take_block(h, '<!--ds1226-->')
    h2, rm = take_block(h2, '<!--rmap1226-->')
    h2, rh = take_block(h2, '<!--relhub1226-->')
    h2, nold = OLD.subn('', h2)
    ci = h2.find('<h2>Common questions</h2>')
    if ci < 0: ci = h2.find('<h2>Useful links')
    si = h2.rfind('<section', 0, ci) if ci > 0 else -1
    if si < 0: print('NOANCHOR', slug); continue
    fq = faqs(slug, d, a, b)
    sec = build(slug, d, a, b)
    if '<ul class="fq">' not in h2:
        extra = '<h3>Questions about this route</h3>' + ''.join(f'<p><strong>{esc(q)}</strong> {esc(ans)}</p>' for q, ans in fq)
        sec = sec.replace('</div></section>', extra + '</div></section>')
        fq = []
    h2 = h2[:si] + sec + h2[si:]
    ui = h2.find('<ul class="fq">'); ue = h2.find('</ul>', ui) if ui >= 0 else -1
    if ui < 0: ui = ue = 0
    have = set() if not fq else {txt(x).lower() for x in re.findall(r'<div class="fq"[^>]*>(.*?)</div>', h2[ui:ue], re.S)}
    add = [(q, ans) for q, ans in fq if q.lower() not in have]
    if add: h2 = h2[:ue] + ''.join(f'<li><div class="fq" onclick="{ONC}">{esc(q)}</div><div class="fa">{esc(ans)}</div></li>' for q, ans in add) + h2[ue:]
    def addld(mo):
        try: o = json.loads(mo.group(2))
        except Exception: return mo.group(0)
        hit = False
        for ob in (o if isinstance(o, list) else [o]):
            for c in ([ob] + ob.get('@graph', [])) if isinstance(ob, dict) else []:
                if isinstance(c, dict) and c.get('@type') == 'FAQPage':
                    c.setdefault('mainEntity', []).extend({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in add)
                    hit = True
        return mo.group(1) + json.dumps(o, ensure_ascii=False) + '</script>' if hit else mo.group(0)
    if add: h2 = re.sub(r'(<script type="application/ld\+json">)(.*?)</script>', addld, h2, flags=re.S)
    mi = h2.rfind('</main>')
    if mi > 0 and (rm or rh): h2 = h2[:mi] + rm + rh + h2[mi:]
    w0 = len(txt(re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h, flags=re.S)).split())
    w1 = len(txt(re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h2, flags=re.S)).split())
    print(f'{slug:42s} {a!r}->{b!r} old={nold} ds={bool(ds)} rm={bool(rm)} rh={bool(rh)} faq+{len(add)} words {w0}->{w1}')
    if APPLY:
        shutil.copy2(p, f'{BAK}/{slug}.html'); open(p, 'w', encoding='utf-8').write(h2)
    n += 1
print('pages', n, 'APPLIED' if APPLY else 'DRY')
