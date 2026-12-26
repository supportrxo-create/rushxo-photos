# 2026-12-26 session notes (crawled-not-indexed fixes + box redesign)

## airporttaxihire.com
- sitemap.xml: all 96 locs were https://www. (301s to apex) -> rewritten to apex; resubmitted in GSC (sc-domain, support.rxo account). Backup: /root/px/ni/ath-sitemap.bak-20261226.xml
- tools-athmeta1226.py applied: 39 route pages re-titled/re-described (price from the page's own saloon row). Backups /root/px/athmeta1226/
- 63 ax-facts boxes redesigned (tools-boxup1226.py --v2), /which-london-airport/ deepened (data-wla1226.html)

## Shared USP box (boast1225) redesign - tools-boxup1226.py
- 10 homepages, one distinct photo-backed interactive design per site (slider/theatre/flip/ticket/split/tiles/kenburns/dash)
- 74 axchips strips reskinned per site. Backups /root/px/boxup1226/<site>/
- Cloudflare purged: airporttaxihire.com, rushxo.co.uk (x2), getlondontransfer.co.uk

## rushxo.co.uk 620 not-indexed URLs (GSC export 2026-12-26, data-notindexed1226.json)
- tools-rxbuild1226.py: 382 pages built from live v2 template (bath-to-heathrow shell), 66 existing files kept, 19 twins 301->exact twin, 152 left (article/guide slugs - see /root/px/rxbuild1226/plan.json)
- Copy: data-places1226.json (DeepSeek, 483 places). Geo: Nominatim+postcodes.io (/root/px/rxbuild1226/geo.json). Fares: site quote engine, 134 routes priced (fares.json)
- Serving: appended keeps to restored-pages.map; removed from rescue-301.map; cleaned retired-301/410, rushxo-gone, consol/rushxo.co.uk.txt + cleanup-gone.txt (dbm DELETED then rebuilt with httxt2dbm - httxt2dbm does not remove old keys!); commented getting-home-from-alexandra-palace redirect in venue-consolidation-20261107.conf; 2 slugs via [END] in restored-20261204.conf. Backups /root/px/rxunredir1226/
- Result: all 448 keep URLs serve 200 (origin + via CF)
- sitemap-1226.xml (448 urls) written, added to robots.txt, submitted in GSC (authuser=1 account)

## Follow-ups
- 152 'left' rushxo URLs need written articles/guides (DeepSeek) - list in plan.json
- GSC: rushxo sitemap-1226 showed "Couldn't fetch" immediately after submit - recheck in a day
- GSC ATH: stale www sitemap entry still listed (error row) - cosmetic

## Follow-up pass (same day): 140 article/area pages
- tools-rxguides1226.py + data-guides1226.json: DeepSeek-written content for the 152-left list minus legacy paths, plus the 11 misbuilt "-to-" guide slugs (overwritten with proper articles). 28 area, 15 route-guides, comparisons, venue/hotel/hospital/campus, events, day trips, RU/ES/AR language pages.
- All content rule-bound: no invented statistics/prices/times; clickbait "data" slugs written qualitatively.
- Serving: restored-pages.map +120, rescue/retired/consol maps cleaned (dbm delete+rebuild), 5 slugs via [END] in restored-20261204.conf.
- NEW LAYER FOUND: nginx container rushxo-uk-web (/docker/rushxo-uk/nginx/rxuk/red.map + gone.map) carries its own redirect/gone rules in front of some paths; cleaned 13 entries, nginx -s reload. Remember this layer for future un-redirects.
- sitemap-1226.xml now 576 URLs; resubmitted in GSC. CF purged again.
- Verified: all 140 serve 200 publicly; total 588 of the 620 GSC URLs now resolve to real pages or exact-twin 301s. Remaining: legacy /amp/*, old sitemap xml names, /live/d/, /go/wa.txt, /blog/ dir, 2 junk slugs.
