#!/usr/bin/env python3
"""Deterministically reorder list items in the destination/origin fact blocks on
lutontaxitransfers.co.uk (LTT), and the FAQ blocks after the first two, so the
blocks no longer align word-for-word with lutontaxi247.com. No text changes:
every <li> and every FAQ keeps its exact wording - only order changes, which is
safe because these are unordered lists of pickup spots, tips and independent
Q&As. Seeded per heading so the result is stable across re-runs (idempotent).
Undo log: /root/px/lttshuf1229.jsonl (path + original section html)."""
import os, re, json, sys, hashlib

ROOT = '/docker/lutontaxitransfers/html'
UNDO = '/root/px/lttshuf1229.jsonl'
APPLY = '--apply' in sys.argv

H3S = ('Pickup points in ', 'Popular places in ', 'Local tips for ',
       'Luggage and vehicles for ', 'Where we can set you down at ',
       'Common collection spots in ', 'Good to know in ')

def shuffled(items, key):
    # keyed order by content hash: deterministic AND idempotent (re-running
    # on an already-reordered list yields the identical order again)
    new = sorted(items, key=lambda it: hashlib.md5(
        ('ltt|' + key + '|' + re.sub(r'\s+', ' ', it)).encode()).hexdigest())
    return new, new != items

def do_uls(s, path, log):
    changed = False
    for h in H3S:
        for m in re.finditer(r'<h[23]>(' + re.escape(h) + r'[^<]*)</h[23]>', s):
            head = m.group(1)
            # the first <ul>..</ul> after this h3, before the next heading
            tail = s[m.end():]
            stop = re.search(r'<h[23][ >]', tail)
            seg = tail[:stop.start()] if stop else tail
            um = re.search(r'<ul[^>]*>(.*?)</ul>', seg, re.S)
            if not um:
                continue
            lis = re.findall(r'<li>.*?</li>', um.group(1), re.S)
            if len(lis) < 3:
                continue
            new, moved = shuffled(lis, head)
            if not moved or new == lis:
                continue
            old_ul = um.group(0)
            new_ul = old_ul.replace(um.group(1), ''.join(new), 1)
            abs_start = m.end() + um.start()
            abs_end = m.end() + um.end()
            if APPLY:
                log.append({'path': path, 'h3': head, 'ul': old_ul})
            s = s[:abs_start] + new_ul + s[abs_end:]
            changed = True
    return s, changed

def do_faq(s, path, log):
    fm = re.search(r'<h2>(?:Questions about [^<]*|Your questions answered)</h2>', s)
    if not fm:
        return s, False
    tail = s[fm.end():]
    stop = re.search(r'<h2[ >]|<footer', tail)
    seg = tail[:stop.start()] if stop else tail
    blocks = re.findall(r'<h3>.*?(?=<h3>|$)', seg, re.S)
    if len(blocks) < 4 or ''.join(blocks) != seg[seg.find('<h3>'):]:
        return s, False
    headf, rest = blocks[:2], blocks[2:]
    new, moved = shuffled(rest, s[fm.start():fm.end()])
    if not moved or new == rest:
        return s, False
    pre = seg[:seg.find('<h3>')]
    if APPLY:
        log.append({'path': path, 'h3': 'FAQ-order', 'ul': seg})
    s = s[:fm.end()] + pre + ''.join(headf + new) + (tail[stop.start():] if stop else '')
    return s, True

pages = 0
secs = 0
log = []
for dp, dn, fn in os.walk(ROOT):
    if 'booking-logs' in dp:
        continue
    for f in fn:
        if not f.endswith('.html'):
            continue
        p = os.path.join(dp, f)
        try:
            s = open(p, encoding='utf-8').read()
        except Exception:
            continue
        before = len(log)
        s2, c1 = do_uls(s, p, log)
        s2, c2 = do_faq(s2, p, log)
        if (c1 or c2) and s2 != s:
            pages += 1
            secs += len(log) - before if APPLY else 1
            if APPLY:
                open(p, 'w', encoding='utf-8').write(s2)
if APPLY:
    with open(UNDO, 'w') as u:
        for e in log:
            u.write(json.dumps(e, ensure_ascii=False) + '\n')
print(('APPLIED' if APPLY else 'DRY RUN') + f': {pages} pages, {len(log) if APPLY else secs} sections reordered')
