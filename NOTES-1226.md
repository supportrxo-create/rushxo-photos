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

## Hub pass
- tools-rxhubs1226.py: 6 directory hubs so every page is reachable by internal links as well as the sitemap:
  /all-routes.html (master - also fixes the breadcrumb target on all new route pages, was a 410 ghost),
  /routes-a-to-l.html (209), /routes-m-to-z.html (144), /local-taxi-areas.html (103),
  /travel-guides-advice.html (78), /venues-hotels-transfers.html (42).
- Hubs cross-link each other; "Browse the full directory" block injected into site-index.html and routes.html (backups in /root/px/rxhubs1226/).
- Added to restored-pages.map + all legacy map layers cleaned (apache, consol dbm, nginx container). sitemap-1226.xml now 582 URLs; resubmitted in GSC; CF purged.

## Box contrast + WhatsApp pass (tools-boxfix1226.py)
- All boast boxes: explicit white text + shadow (!important) on photo-backed headings/copy so site h2/h3 colour rules can't darken them (the rushxo slider bug), flip-card backs and ticket bodies kept dark-on-light.
- Green "WhatsApp us" button added beside each box's main CTA, matching the design's button shape, using each page's own /whatsapp.html link (200 on all sites; Luton pair 308->wa.me, fine). ATH's 63 ax-facts boxes got a Book + WhatsApp CTA row.
- Applied: rushxo, HLT, LT247, LTT, Gatwick, WFC, ATH, Banbury, Doncaster(file only). GLT skipped - its box was replaced by the parallel "GLT hero redesign". CF purged: rushxo, ATH.
- CORRECTION: the Doncaster site is taxidoncaster.com (live on this VPS, box + WhatsApp confirmed). taxidoncaster.co.uk is a separate site (Heart Internet registrar, Rackspace DNS/hosting/email) with no evidence it is ours - left alone. Temporary .co.uk traefik hosts were added then reverted (compose restored from /root/px/boxfix1226/taxidoncaster-compose.yml.bak).

## Sitewide SEO pass (afternoon)
- tools-rxcrawl1226.py: read-only crawl via local origin. Structure was sound: 5,023 x 200, all reachable from / within <=3 clicks (2 at depth 4), 0 orphans, all 5,020 sitemap URLs 200. Main hubs: /all-journeys.html (1,848 links), /city-to-city-transfers.html, /london-borough-transfers.html, airport + routes-to-* hubs.
- tools-rxseofix1226.py (5,022 files, backups /root/px/rxseofix1226/): 18,848 internal links repointed from 88 redirecting URLs to final targets (nav /booking-app/, /airports/, /blog/, /routes/, /book/ ...); 982 descriptions trimmed; 737 titles shortened (price segments kept); 72 dup titles fixed (origin added); 58 canonicals; 31 missing descriptions; 12 H1 fixes; 273 BreadcrumbList schema; 6 utility pages noindex,follow.
- tools-rxthin1226.py + data-thinfix1226.json: 198 thin pages deepened with 2 DeepSeek sections each (~180 words), no prices/stats invented. Backups /root/px/rxthin1226/.
- tools-rxdesc1226.py: 373 short (<90) descriptions rebuilt from whole sentences of the page's own text.
- Re-crawl after: redirect links 10,448 -> 0; desc >165 979 -> 0; canon/H1/schema issues -> 0; thin 215 -> 12; dup title groups 9 -> 1; long titles 774 -> 50 (kept for prices).
- CF purged; sitemap.xml + sitemap-1226.xml resubmitted in GSC (both Success).
