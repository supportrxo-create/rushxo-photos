#!/usr/bin/env python3
"""Corporate ground-transport supplier compliance checklist for WFC.
Every requirement cited to TfL / GOV.UK. General information, not legal
advice - stated explicitly on the page. [--apply]"""
import os,re,sys
APPLY='--apply' in sys.argv
R='/var/www/woodfordchauffeurcars.co.uk'
src=open(os.path.join(R,'corporate-chauffeur','index.html'),encoding='utf-8',errors='replace').read()

CSS="""<style>
.cc{max-width:900px}
.cc h2{color:#0d2f4f;margin-top:2rem}
.cc h3{color:#0d2f4f;font-size:1.06rem;margin:.2rem 0 .5rem}
.cc-intro{font-size:1.06rem;line-height:1.65}
.cc-bar{position:sticky;top:0;background:#0d2f4f;color:#fff;padding:.7rem 1rem;border-radius:6px;margin:1.2rem 0;display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap;z-index:5}
.cc-bar strong{font-size:1.1rem}
.cc-bar button{background:#c8a24a;color:#13202b;border:0;border-radius:5px;padding:.5rem 1rem;font-weight:700;cursor:pointer}
.cc-sec{border:1px solid #dce3ea;border-radius:7px;margin:1rem 0;overflow:hidden}
.cc-sec>h3{background:#f4f7fa;margin:0;padding:.8rem 1rem;border-bottom:1px solid #dce3ea}
.cc-item{display:flex;gap:.8rem;padding:.85rem 1rem;border-bottom:1px solid #eef2f6;align-items:flex-start}
.cc-item:last-child{border-bottom:0}
.cc-item input{margin-top:.25rem;width:1.15rem;height:1.15rem;flex:0 0 auto;cursor:pointer}
.cc-item label{cursor:pointer}
.cc-item .q{font-weight:650;display:block;color:#13202b}
.cc-item .w{font-size:.92rem;color:#4a5560;margin-top:.25rem;display:block}
.cc-item.done{background:#f4fbf6}
.cc-law{background:#f4f7fa;border-left:4px solid #0d2f4f;border-radius:5px;padding:.9rem 1.1rem;margin:1rem 0}
.cc-red{background:#fdeceb;border-left:4px solid #c0392b;border-radius:5px;padding:.9rem 1.1rem;margin:1rem 0}
.cc-note{font-size:.9rem;color:#5a6672;border:1px dashed #c3ced8;border-radius:6px;padding:.9rem 1.1rem;margin:1.5rem 0;background:#fcfdfe}
.cc-src{font-size:.86rem;color:#5a6672;border-top:1px solid #e3e9ee;margin-top:1.7rem;padding-top:.8rem}
.cc-cta{display:inline-block;background:#c8a24a;color:#13202b;font-weight:700;padding:.8rem 1.5rem;border-radius:6px;text-decoration:none;margin:.5rem .4rem .5rem 0}
.cc-cta.b{background:#0d2f4f;color:#fff}
@media print{.cc-bar,.cc-cta,nav,header,footer{display:none!important}.cc-sec{break-inside:avoid}}
@media(max-width:600px){.cc-cta{display:block;text-align:center;margin:.5rem 0}}
</style>"""

SECTIONS=[
 ("The three licences &mdash; check all three, not just one",[
  ("Does the operator hold a current private hire <em>operator's</em> licence?",
   "This is the licence to accept bookings. TfL states that anyone who receives payment for taking bookings or supplying drivers for hire without an operator's licence is breaking the law and may be prosecuted. Ask for the licence number and the issuing authority, and check it with that authority rather than taking a copy at face value."),
  ("Are the <em>drivers</em> individually licensed as private hire drivers?",
   "A separate licence from the operator's. Councils issue it only on proof of eligibility including age, driving licence, a criminal records check and a medical assessment."),
  ("Are the <em>vehicles</em> individually licensed as private hire vehicles?",
   "A third separate licence. Vehicle licensing requires the V5C registration document, hire and reward insurance documents, and an MOT certificate issued within the last 14 days."),
  ("Do you know which authority licenses them?",
   "TfL licenses taxi and private hire in London. Outside London it is the local council. A supplier working in London should be able to say which, without hesitating."),
 ]),
 ("Insurance and vetting",[
  ("Is hire or reward insurance in place at all times, not just at licensing?",
   "TfL requires hire or reward insurance at the point of licensing, and for existing licensees it must be in place at all times while the vehicle is in use as a private hire vehicle. Ordinary private motor insurance does not cover carrying passengers for payment."),
  ("Have the operator's licence holders provided a basic DBS check?",
   "Following the Department for Transport's Statutory Taxi and Private Hire Vehicle Standards, new and renewing applicants for a London operator's licence must provide a basic DBS check, on each anniversary of the licence start date and again on renewal."),
  ("Can they evidence right-to-work and driver vetting on request?",
   "Ask what they hold, how often it is refreshed, and who inside their business is responsible for checking it."),
  ("Are they aware licensing requirements changed on 1 July 2024?",
   "TfL changed its licensing requirements on that date. A supplier who cannot speak to what changed is unlikely to be tracking their obligations closely."),
 ]),
 ("Commercial and operational",[
  ("Is the fare agreed before travel, or does it move afterwards?",
   "A fixed fare agreed at booking makes the cost predictable and removes the argument at the end. Ask specifically what happens when a flight is delayed or traffic is bad."),
  ("Is there a named contact for problems, and a route to escalate?",
   "For corporate travel the question is not whether something goes wrong but who answers the phone when it does."),
  ("How are bookings recorded?",
   "Licensed operators have record-keeping obligations. For your side, booking records matter for reconciliation and for demonstrating duty of care."),
  ("Do they carry out the work themselves, or subcontract it?",
   "If work is passed to another operator, every check on this page needs to apply to that operator too. Ask directly, and get the answer in writing."),
  ("Does the vehicle type match what you are actually booking?",
   "Passengers and luggage, not just headcount. A party of four with four large cases is not a saloon booking."),
 ]),
]

def items():
    h=''; n=0
    for title,rows in SECTIONS:
        h+=f'<div class="cc-sec"><h3>{title}</h3>'
        for q,w in rows:
            n+=1
            h+=(f'<div class="cc-item" id="i{n}w"><input type="checkbox" id="i{n}" data-k="cc{n}">'
                f'<label for="i{n}"><span class="q">{q}</span><span class="w">{w}</span></label></div>')
        h+='</div>'
    return h,n

ITEMS,N=items()

BODY=f"""<main>{CSS}<div class="cc">
<h1>Choosing a Ground Transport Supplier: UK Compliance Checklist</h1>
<p class="cc-intro">If your company books cars for staff or clients in England, the supplier sits inside a licensing regime most buyers have never had to look at. This is the checklist we would want a client to put to us &mdash; and to our competitors.</p>
<p>The single most useful thing to know is that <strong>there are three separate licences</strong>, not one. A supplier can hold one and not the others. Asking "are you licensed?" gets a yes in almost every case; asking which three licences, issued by whom, does not.</p>

<div class="cc-bar"><strong id="cnt">0 of {N} checked</strong><button type="button" id="pr">Print this checklist</button></div>
{ITEMS}

<div class="cc-red"><h3 style="color:#c0392b">Answers that should stop the conversation</h3>
<ul>
<li>They cannot name the authority that licenses them.</li>
<li>They offer a licence copy but resist you checking it with the authority.</li>
<li>They are vague about whether work is subcontracted.</li>
<li>They describe their insurance as "fully comprehensive" without saying hire or reward.</li>
<li>They quote a price that is only firm until the day.</li>
</ul></div>

<h2>Why the three-licence structure matters to you</h2>
<p>Each licence covers something different. The operator licence covers the business accepting your booking. The driver licence covers the person who turns up. The vehicle licence covers the car they turn up in. A gap in any one of them is a gap in the chain between your booking and your passenger.</p>
<div class="cc-law"><p><strong>Compliance is continuous, not a one-off.</strong> TfL is explicit that it is the operator's responsibility to ensure they remain compliant with all applicable legal requirements at all times. A licence number on a website tells you about the day it was issued, not about today.</p></div>

<h2>Where we stand</h2>
<p>We are a pre-booked private hire operator. We would rather you ran this checklist across every supplier you are considering, including us, than took anyone's word for it &mdash; our own included. If anything here is unclear, ask us and we will answer specifically.</p>
<p><a class="cc-cta" href="/contact/">Ask us these questions</a><a class="cc-cta b" href="/corporate-chauffeur/">Corporate chauffeur services</a></p>

<div class="cc-note"><strong>Please read this bit.</strong> This page is general information to help you ask better questions. It is not legal advice, and we are not lawyers. Licensing rules differ between licensing authorities and change over time &mdash; TfL licenses taxi and private hire in London, local councils do so elsewhere in England. Verify current requirements with the relevant licensing authority and take your own professional advice before relying on any of it for a procurement decision.</div>

<div class="cc-src"><strong>Sources.</strong>
Operator licensing and the offence of taking bookings without a licence: <a href="https://tfl.gov.uk/info-for/taxis-and-private-hire/licensing/private-hire-operator-licence" rel="nofollow noopener" target="_blank">Transport for London</a>.
Driver and vehicle licences in England and Wales: <a href="https://www.gov.uk/taxi-driver-licence" rel="nofollow noopener" target="_blank">GOV.UK</a> and <a href="https://www.gov.uk/operator-licence-private-hire-vehicle" rel="nofollow noopener" target="_blank">GOV.UK operator licences</a>.
Hire or reward insurance and vehicle licensing documents: <a href="https://tfl.gov.uk/info-for/taxis-and-private-hire/licensing/private-hire-vehicle-licence" rel="nofollow noopener" target="_blank">TfL vehicle licensing</a>.
DBS requirements under the DfT Statutory Taxi and Private Hire Vehicle Standards: <a href="https://www.gov.uk/government/publications/statutory-taxi-and-private-hire-vehicle-standards" rel="nofollow noopener" target="_blank">GOV.UK</a>.</div>
</div>
<script>
(function(){{
 var boxes=[].slice.call(document.querySelectorAll('.cc-item input')),cnt=document.getElementById('cnt');
 function upd(){{
  var n=0;
  boxes.forEach(function(b){{
   if(b.checked)n++;
   var w=b.closest('.cc-item'); if(w) w.className='cc-item'+(b.checked?' done':'');
  }});
  cnt.textContent=n+' of '+boxes.length+' checked';
  try{{
   var o={{}}; boxes.forEach(function(b){{o[b.dataset.k]=b.checked?1:0;}});
   localStorage.setItem('wfc-cc1228',JSON.stringify(o));
  }}catch(e){{}}
 }}
 try{{
  var saved=JSON.parse(localStorage.getItem('wfc-cc1228')||'{{}}');
  boxes.forEach(function(b){{ if(saved[b.dataset.k]) b.checked=true; }});
 }}catch(e){{}}
 boxes.forEach(function(b){{b.addEventListener('change',upd);}});
 var pr=document.getElementById('pr'); if(pr) pr.addEventListener('click',function(){{window.print();}});
 upd();
}})();
</script></main>"""

path='corporate-chauffeur/supplier-compliance-checklist'
title='Ground Transport Supplier Compliance Checklist (UK) | Woodford Chauffeur Cars'
desc='A checklist for corporate travel buyers choosing a UK ground transport supplier: the three private hire licences, hire and reward insurance, DBS and driver vetting, subcontracting and red flags. Sourced from TfL and GOV.UK.'
h=src
h=re.sub(r'<title>[\s\S]*?</title>',f'<title>{title}</title>',h,count=1)
if re.search(r'<meta name="description" content="[\s\S]*?">',h):
    h=re.sub(r'<meta name="description" content="[\s\S]*?">',f'<meta name="description" content="{desc}">',h,count=1)
h=re.sub(r'<link rel="canonical" href="[^"]*">',f'<link rel="canonical" href="https://www.woodfordchauffeurcars.co.uk/{path}/">',h,count=1)
if '</main>' in h:
    h=re.sub(r'<main[\s\S]*?</main>',BODY,h,count=1)
else:
    i=h.find('<main'); h=h[:i]+BODY
d=os.path.join(R,path)
if APPLY:
    os.makedirs(d,exist_ok=True)
    open(os.path.join(d,'index.html'),'w',encoding='utf-8').write(h)
print(path,'|',N,'checks |',len(re.sub(r'<[^>]+>',' ',BODY).split()),'words |','APPLIED' if APPLY else 'DRY')
