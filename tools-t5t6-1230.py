#!/usr/bin/env python3
"""Tools 5+6 for LTT: route finders built from the live filesystem, so every
destination offered is a real page (no invented coverage).
T5 (/hubs/london/): search-and-jump box over every route page and area hub.
T6 (/counties/east-sussex/): the same engine filtered to East Sussex towns.
Fares are deliberately NOT shown (they live on the route pages / engine).
Markers lttt5-1230 / lttt6-1230. Log: /root/px/t5t6-1230.jsonl"""
import os, re, json, sys

APPLY = '--apply' in sys.argv
L = '/docker/lutontaxitransfers/html'
log = open('/root/px/t5t6-1230.jsonl', 'a') if APPLY else None

def pretty(slug):
    s = re.sub(r'-taxi$', '', slug)
    s = s.replace('-to-', ' \u2192 ')
    words = s.split('-')
    small = {'of', 'and', 'on', 'the', 'upon'}
    return ' '.join(w if w in small else w.capitalize() for w in words)

routes = []
for d in sorted(os.listdir(L)):
    if re.match(r'^[a-z0-9-]+-to-[a-z0-9-]+$', d) and 'luton' in d             and os.path.isfile(os.path.join(L, d, 'index.html')):
        routes.append(('/' + d + '/', pretty(d)))
for d in sorted(os.listdir(os.path.join(L, 'routes'))):
    if d != 'index.html' and os.path.isfile(os.path.join(L, 'routes', d, 'index.html')):
        routes.append(('/routes/' + d + '/', pretty(d) + ' \u2014 area routes'))

ES = ('brighton', 'eastbourne', 'hastings', 'lewes', 'bexhill', 'seaford', 'uckfield',
      'hailsham', 'rye', 'crowborough', 'heathfield', 'newhaven', 'peacehaven',
      'east-sussex', 'sussex')
es_routes = [r for r in routes if any(t in r[0] for t in ES)]

def widget(marker, heading, sub, data):
    opts = ','.join('["%s","%s"]' % (u, n.replace('"', '')) for u, n in data)
    return ('<section id="' + marker + '" aria-label="Route finder" style="margin:26px 0">'
'<style>'
'#' + marker + ' .rf{background:#0e1b2e;border:1px solid #27405f;border-radius:14px;padding:20px 18px;color:#e6eefb}'
'#' + marker + ' h2{margin:0 0 4px;font-size:1.25rem;color:#fff}'
'#' + marker + ' .rf-sub{margin:0 0 12px;color:#9fb4d4;font-size:.93rem}'
'#' + marker + ' .rf-row{display:flex;flex-wrap:wrap;gap:10px}'
'#' + marker + ' input{flex:1 1 260px;padding:11px 13px;border-radius:9px;border:1px solid #27405f;background:#091423;color:#fff;font-size:1rem}'
'#' + marker + ' button{background:#5aa2ff;color:#06101e;border:none;border-radius:9px;padding:11px 20px;font-weight:800;font-size:1rem;cursor:pointer}'
'#' + marker + ' .rf-hits{margin-top:10px}'
'#' + marker + ' .rf-hit{display:block;padding:9px 12px;border:1px solid #27405f;border-radius:8px;margin-bottom:7px;color:#cfe0f7;text-decoration:none;font-size:.95rem}'
'#' + marker + ' .rf-hit:hover{border-color:#5aa2ff}'
'#' + marker + ' .rf-none{color:#9fb4d4;font-size:.92rem;margin-top:10px}'
'</style>'
'<div class="rf"><h2>' + heading + '</h2><p class="rf-sub">' + sub + '</p>'
'<div class="rf-row"><input id="' + marker + 'q" type="search" placeholder="Type a town, area or station&hellip;" autocomplete="off">'
'<button type="button" id="' + marker + 'go">Find my route</button></div>'
'<div class="rf-hits" id="' + marker + 'h"></div></div>'
'<script>(function(){var D=[' + opts + '];'
'var q=document.getElementById("' + marker + 'q"),h=document.getElementById("' + marker + 'h");'
'function run(){var v=q.value.trim().toLowerCase();h.innerHTML="";if(v.length<2)return;'
'var hits=D.filter(function(r){return r[1].toLowerCase().indexOf(v)>-1}).slice(0,8);'
'if(!hits.length){h.innerHTML="<p class=\\"rf-none\\">Nothing matching &ndash; try a nearby larger town, or call us: if it has a road, we go there.</p>";return;}'
'hits.forEach(function(r){var a=document.createElement("a");a.className="rf-hit";a.href=r[0];a.textContent=r[1];h.appendChild(a);});}'
'q.addEventListener("input",run);document.getElementById("' + marker + 'go").addEventListener("click",run);'
'q.addEventListener("keydown",function(e){if(e.key==="Enter"){e.preventDefault();run();var f=h.querySelector("a");if(f&&q.value.length>2)f.focus();}});'
'})();</script></section>')

JOBS = [
 ('lttt5-1230', L + '/hubs/london/index.html',
  'Find your route from anywhere we cover',
  'Every result is a live page with its own fixed-price details &mdash; ' + str(len(routes)) + ' routes and area hubs, searched as you type.',
  routes),
 ('lttt6-1230', L + '/counties/east-sussex/index.html',
  'Find your East Sussex route',
  'Type your town &mdash; Brighton, Eastbourne, Hastings, Lewes and the coast &mdash; and jump straight to its route page.',
  es_routes),
]

for marker, path, headg, sub, data in JOBS:
    s = open(path, encoding='utf-8').read()
    if marker in s:  # strip any previous install, then reinsert fresh
        s = re.sub(r'<section id="' + marker + r'".*?</section>', '', s, flags=re.S)
    w = widget(marker, headg, sub, data)
    if '</main>' in s:
        s2 = s.replace('</main>', w + '</main>', 1)
    elif '<footer' in s:
        k = s.find('<footer')
        s2 = s[:k] + w + s[k:]
    else:
        print(marker, 'no anchor'); continue
    print(marker, 'ready |', len(data), 'entries | page', len(s2), 'bytes')
    if APPLY:
        open(path, 'w', encoding='utf-8').write(s2)
        log.write(json.dumps({'widget': marker, 'path': path, 'entries': len(data)}) + '\n')

print('APPLIED' if APPLY else 'DRY RUN')
