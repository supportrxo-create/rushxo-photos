#!/usr/bin/env python3
# boxfix1226: (1) explicit text colours + shadows for all boxup1226 designs so site
# CSS can never darken text sitting on photos; (2) add a WhatsApp button beside the
# main CTA in every boast box (and a Book+WhatsApp CTA row in ATH ax-facts2 boxes),
# matching each design's button shape and using the page's own WhatsApp link.
# Dry run by default; --apply writes. Backups /root/px/boxfix1226/<site>/.
import re, os, sys, glob, shutil, hashlib
APPLY = '--apply' in sys.argv
BK = '/root/px/boxfix1226'
ROOTS = {
 'rx':'/var/www/rushxo.co.uk','glt':'/docker/getlondontransfer/html','hlt':'/docker/heathrowlicensedtaxis/html',
 'lt247':'/docker/lutontaxi247/html','ltt':'/docker/lutontaxitransfers/html','gat':'/docker/gatwick-airporttaxis/site',
 'wfc':'/var/www/woodfordchauffeurcars.co.uk','ath':'/docker/airporttaxihire/site','don':'/docker/taxidoncaster/site','banb':'/docker/banburytaxis/site'}
WA_RE = re.compile(r'href="((?:https://(?:api\.)?wa\.me/[^"]*|https://api\.whatsapp\.com/[^"]*|/whatsapp\.html|/go/wa[^".]*))"')
SH = 'text-shadow:0 2px 10px rgba(0,0,0,.65)'
FIX = ('<style>'
 '#boast1225 .bh,#boast1225 .bk{color:#fff}#boast1225 .bk{color:inherit}'
 '#boast1225 .xsl h3,#boast1225 .xsl p,#boast1225 .ttp strong,#boast1225 .ttp p,'
 '#boast1225 .ff b,#boast1225 .ff i,#boast1225 .sim span,#boast1225 .qt b,#boast1225 .qd p,'
 '#boast1225 .dp b,#boast1225 .dp p,#boast1225 .kcl p,#boast1225 .st b,#boast1225 .st em,#boast1225 .gsl b,#boast1225 .gsl p'
 '{color:#fff !important;%s}'
 '#boast1225 .bh{color:#fff !important}'
 '#boast1225 .fb b,#boast1225 .fb p,#boast1225 .tkb b{text-shadow:none}'
 '#boast1225 .bcw{display:inline-block;margin:16px 0 0 10px;background:#25d366;color:#fff !important;font-weight:900;text-decoration:none;padding:13px 26px;border-radius:RADPX}'
 '#boast1225 .bcw:hover{background:#128c7e}'
 '</style>') % SH
def wa_of(h):
    m = WA_RE.search(h)
    return m[1] if m else None
def site_of(p):
    for k, r in ROOTS.items():
        if p.startswith(r + '/'): return k
    return None
nb = na = 0
for k, root in ROOTS.items():
    if not os.path.isdir(root): continue
    for p in glob.glob(root + '/**/*.html', recursive=True):
        if '/px/' in p or '.bak' in p or 'backup' in p: continue
        try: s = open(p, encoding='utf-8', errors='replace').read()
        except OSError: continue
        out = s; hit = False
        if '<!--boxup1226-->' in out and 'id="boast1225"' in out and 'bcw' not in out.split('id="boast1225"')[1][:9000]:
            m = re.search(r'<section id="boast1225".*?</section>', out, re.S)
            if m:
                sec = m[0]
                rad = '999px' if 'border-radius:999px' in sec.split('class="bc"')[0][-1200:] or 'border-radius:999px}' in sec else ('10px' if '.bc:hover' in sec and 'border-radius:10px' in sec else '8px')
                if 'padding:12px 26px;border-radius:999px' in sec or 'padding:13px 28px;border-radius:999px' in sec or 'padding:14px 30px;border-radius:999px' in sec: rad = '999px'
                fix = FIX.replace('RADPX', rad)
                wa = wa_of(s)
                sec2 = sec
                mb = re.search(r'(<a class="bc" href="[^"]*"[^>]*>.*?</a>)', sec2, re.S)
                if wa and mb:
                    sec2 = sec2.replace(mb[1], mb[1] + '<a class="bcw" href="%s">WhatsApp us</a>' % wa, 1)
                sec2 = sec2.replace('</section>', fix + '</section>')
                out = out[:m.start()] + sec2 + out[m.end():]
                hit = True; nb += 1
        if k == 'ath' and 'ax-facts2' in out and 'a2cta' not in out:
            m = re.search(r'(<section id="ax2[0-9a-f]{6}" class="ax-facts ax-facts2".*?)(</div>\s*<script)', out, re.S)
            if m:
                wa = wa_of(s) or '/whatsapp.html'
                cta = ('<p class="a2cta" style="margin:16px 0 0"><a href="/booking/" style="display:inline-block;background:#e67e22;color:#fff;font-weight:800;text-decoration:none;padding:12px 24px;border-radius:10px">Book this route</a>'
                       '<a href="%s" style="display:inline-block;margin-left:10px;background:#25d366;color:#fff;font-weight:800;text-decoration:none;padding:12px 24px;border-radius:10px">WhatsApp us</a></p>' % wa)
                out = out[:m.start(2)] + cta + out[m.start(2):]
                hit = True; na += 1
        if hit:
            if APPLY:
                d = os.path.join(BK, k); os.makedirs(d, exist_ok=True)
                b = os.path.join(d, hashlib.md5(p.encode()).hexdigest()[:10] + '-' + os.path.basename(p))
                if not os.path.exists(b): shutil.copy2(p, b)
                open(p, 'w', encoding='utf-8').write(out)
            if nb + na <= 6 or (nb + na) % 30 == 0:
                print(('APPLY ' if APPLY else 'DRY '), k, os.path.basename(p), '| wa:', (wa_of(s) or 'NONE')[:40])
print('DONE boast=%d ax2=%d' % (nb, na))
