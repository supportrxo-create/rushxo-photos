#!/usr/bin/env python3
"""Replace the boast1225 rotating-tabs hero on GLT with a clean, modern hero."""
import re, sys, shutil, os

FILE = '/docker/getlondontransfer/html/index.html'
BAK  = '/root/px/glt-index-bak-hero1226.html'

NEW_HERO = '''<section id="glt-hero-2026" aria-label="London airport transfers">
<style>
#glt-hero-2026{
  position:relative;overflow:hidden;
  background:linear-gradient(135deg,#0c1829 0%,#162544 40%,#1a3a6e 100%);
  color:#fff;padding:0;
}
#glt-hero-2026 .h26-wrap{
  max-width:1180px;margin:0 auto;padding:52px 24px 44px;
  display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:center;
  position:relative;z-index:2;
}
#glt-hero-2026 .h26-left{}
#glt-hero-2026 .h26-badge{
  display:inline-flex;align-items:center;gap:8px;
  background:rgba(251,191,36,.12);border:1px solid rgba(251,191,36,.35);
  border-radius:999px;padding:6px 16px;font-size:.78rem;font-weight:700;
  color:#fbbf24;letter-spacing:.08em;text-transform:uppercase;margin-bottom:20px;
}
#glt-hero-2026 .h26-badge svg{width:16px;height:16px;fill:#fbbf24}
#glt-hero-2026 h2{
  font-family:var(--serif,Georgia,serif);font-size:clamp(2rem,4.2vw,3.2rem);
  font-weight:800;line-height:1.1;margin:0 0 16px;
}
#glt-hero-2026 h2 span{color:#fbbf24}
#glt-hero-2026 .h26-sub{
  font-size:1.05rem;line-height:1.6;color:#c5cfdf;max-width:48ch;margin:0 0 28px;
}
#glt-hero-2026 .h26-pills{
  display:flex;flex-wrap:wrap;gap:10px;margin-bottom:32px;
}
#glt-hero-2026 .h26-pill{
  display:inline-flex;align-items:center;gap:6px;
  background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12);
  border-radius:10px;padding:10px 16px;font-size:.88rem;font-weight:600;
  transition:background .2s,border-color .2s;
}
#glt-hero-2026 .h26-pill:hover{background:rgba(255,255,255,.14);border-color:rgba(251,191,36,.4)}
#glt-hero-2026 .h26-pill svg{width:20px;height:20px;flex-shrink:0;opacity:.85}
#glt-hero-2026 .h26-ctas{display:flex;gap:12px;flex-wrap:wrap}
#glt-hero-2026 .h26-cta{
  display:inline-flex;align-items:center;gap:8px;
  font-weight:700;font-size:.95rem;padding:14px 28px;border-radius:999px;
  text-decoration:none;transition:transform .15s,box-shadow .2s;border:0;cursor:pointer;
}
#glt-hero-2026 .h26-cta:hover{transform:translateY(-2px)}
#glt-hero-2026 .h26-cta-book{background:#fbbf24;color:#0c1829;box-shadow:0 8px 24px rgba(251,191,36,.3)}
#glt-hero-2026 .h26-cta-book:hover{background:#f5a623}
#glt-hero-2026 .h26-cta-wa{background:#22c55e;color:#fff;box-shadow:0 8px 24px rgba(34,197,94,.25)}
#glt-hero-2026 .h26-cta-call{background:transparent;border:1.5px solid rgba(255,255,255,.35);color:#fff}
#glt-hero-2026 .h26-cta-call:hover{border-color:#fff;background:rgba(255,255,255,.08)}
/* right side: stats cards */
#glt-hero-2026 .h26-right{display:flex;flex-direction:column;gap:14px}
#glt-hero-2026 .h26-card{
  background:rgba(255,255,255,.06);backdrop-filter:blur(8px);
  border:1px solid rgba(255,255,255,.1);border-radius:16px;
  padding:22px 24px;display:flex;align-items:flex-start;gap:16px;
  transition:background .2s,transform .2s;
}
#glt-hero-2026 .h26-card:hover{background:rgba(255,255,255,.1);transform:translateY(-2px)}
#glt-hero-2026 .h26-card-icon{
  width:44px;height:44px;border-radius:12px;display:flex;align-items:center;justify-content:center;
  flex-shrink:0;
}
#glt-hero-2026 .h26-card-icon svg{width:22px;height:22px}
#glt-hero-2026 .h26-card b{font-size:1rem;display:block;margin-bottom:4px}
#glt-hero-2026 .h26-card span{font-size:.88rem;color:#94a8c8;line-height:1.45}
/* bg decorations */
#glt-hero-2026::before{
  content:"";position:absolute;top:-40%;right:-15%;width:60%;height:140%;
  background:radial-gradient(circle,rgba(37,99,235,.2) 0%,transparent 70%);
  pointer-events:none;
}
#glt-hero-2026::after{
  content:"";position:absolute;bottom:-30%;left:-10%;width:50%;height:100%;
  background:radial-gradient(circle,rgba(251,191,36,.08) 0%,transparent 70%);
  pointer-events:none;
}
@media(max-width:860px){
  #glt-hero-2026 .h26-wrap{grid-template-columns:1fr;gap:32px;padding:36px 20px 32px}
  #glt-hero-2026 h2{font-size:clamp(1.8rem,5vw,2.6rem)}
  #glt-hero-2026 .h26-right{flex-direction:row;flex-wrap:wrap}
  #glt-hero-2026 .h26-card{flex:1 1 240px}
}
@media(max-width:500px){
  #glt-hero-2026 .h26-ctas{flex-direction:column}
  #glt-hero-2026 .h26-cta{justify-content:center;width:100%}
  #glt-hero-2026 .h26-right{flex-direction:column}
}
</style>
<div class="h26-wrap">
<div class="h26-left">
  <div class="h26-badge"><svg viewBox="0 0 24 24"><path d="M12 2l2.4 7.4H22l-6 4.4 2.3 7.2L12 16.6 5.7 21l2.3-7.2-6-4.4h7.6z"/></svg> TfL Licensed · Operator 11588</div>
  <h2>Your London airport transfer, <span>sorted</span></h2>
  <p class="h26-sub">Fixed fares to Heathrow, Gatwick, Stansted, Luton &amp; City. Flight-tracked meet&nbsp;&amp;&nbsp;greet, licensed drivers, no surge pricing — ever.</p>
  <div class="h26-pills">
    <div class="h26-pill"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 8v4l3 3"/><circle cx="12" cy="12" r="10"/></svg>24/7 service</div>
    <div class="h26-pill"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 6L9 17l-5-5"/></svg>Fare locked at booking</div>
    <div class="h26-pill"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 00-3-3.87M16 3.13a4 4 0 010 7.75"/></svg>Meet &amp; greet</div>
    <div class="h26-pill"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>Flight tracking</div>
  </div>
  <div class="h26-ctas">
    <a class="h26-cta h26-cta-book" href="/booking.html">Get your fixed fare →</a>
    <a class="h26-cta h26-cta-wa" href="https://wa.me/442088889988" rel="nofollow noopener" target="_blank">WhatsApp us</a>
    <a class="h26-cta h26-cta-call" href="tel:+442088889988">Call 020 8888 9988</a>
  </div>
</div>
<div class="h26-right">
  <div class="h26-card">
    <div class="h26-card-icon" style="background:rgba(251,191,36,.15)"><svg viewBox="0 0 24 24" fill="#fbbf24"><path d="M11.99 2C6.47 2 2 6.48 2 12s4.47 10 9.99 10C17.52 22 22 17.52 22 12S17.52 2 11.99 2zM12 20c-4.42 0-8-3.58-8-8s3.58-8 8-8 8 3.58 8 8-3.58 8-8 8zm.5-13H11v6l5.25 3.15.75-1.23-4.5-2.67z"/></svg></div>
    <div><b>60 mins free airport waiting</b><span>We track your flight and wait after landing — no extra cost</span></div>
  </div>
  <div class="h26-card">
    <div class="h26-card-icon" style="background:rgba(34,197,94,.15)"><svg viewBox="0 0 24 24" fill="#22c55e"><path d="M12 1L3 5v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V5l-9-4zm-2 16l-4-4 1.41-1.41L10 14.17l6.59-6.59L18 9l-8 8z"/></svg></div>
    <div><b>£10m passenger liability</b><span>Fully insured, TfL-licensed, UK GDPR compliant</span></div>
  </div>
  <div class="h26-card">
    <div class="h26-card-icon" style="background:rgba(99,102,241,.15)"><svg viewBox="0 0 24 24" fill="#6366f1"><path d="M21 16v-2l-8-5V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z"/></svg></div>
    <div><b>All 5 London airports</b><span>Heathrow · Gatwick · Stansted · Luton · London City</span></div>
  </div>
  <div class="h26-card">
    <div class="h26-card-icon" style="background:rgba(236,72,153,.15)"><svg viewBox="0 0 24 24" fill="#ec4899"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg></div>
    <div><b>4.9★ from 3,400+ reviews</b><span>Rated by real passengers on Google &amp; Trustpilot</span></div>
  </div>
</div>
</div>
</section>'''

def apply():
    if not os.path.exists(FILE):
        print(f"ERR: {FILE} not found"); return
    shutil.copy2(FILE, BAK)
    print(f"Backup: {BAK}")

    with open(FILE, 'r') as f:
        html = f.read()

    # Find the boast1225 section: from <section id="boast1225" to </section><!-- /GLT STD HEADER -->
    pattern = r'<section id="boast1225"[^>]*>.*?</section><!-- /GLT STD HEADER -->'
    m = re.search(pattern, html, re.DOTALL)
    if not m:
        print("ERR: boast1225 section not found"); return

    old = m.group(0)
    print(f"Found boast1225 section: {len(old)} chars, from pos {m.start()}")

    # Replace
    html_new = html[:m.start()] + NEW_HERO + html[m.end():]

    with open(FILE, 'w') as f:
        f.write(html_new)

    print(f"Replaced hero section. Old: {len(old)} chars → New: {len(NEW_HERO)} chars")
    print(f"File size: {os.path.getsize(FILE)} bytes")
    print("DONE")

if __name__ == '__main__':
    if '--apply' in sys.argv:
        apply()
    else:
        print("Dry run. Use --apply to write changes.")
        with open(FILE, 'r') as f:
            html = f.read()
        pattern = r'<section id="boast1225"[^>]*>.*?</section><!-- /GLT STD HEADER -->'
        m = re.search(pattern, html, re.DOTALL)
        if m:
            print(f"Found boast1225: {len(m.group(0))} chars at pos {m.start()}")
        else:
            print("NOT FOUND")
