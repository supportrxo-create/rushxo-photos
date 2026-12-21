GLT PAGE GENERATION PACKAGE  (5,867 slugs, all 118 batches)
===========================================================

Files:
  data-parts/routes-part-01.json ... routes-part-12.json  (enrichment data, ~125KB each)
  photo-index.json       (152 location photos -> filenames from rushxo-photos repo)
  generate_pages.php     (run on the VPS)

Steps on the VPS:
  1. Upload this folder (each file is small; upload parts one by one if needed).
  2. Upload the photos from the rushxo-photos GitHub repo to /images/locations/
     (plus a default.jpg fallback).
  3. Edit generate_pages.php: set DB name/user/password and the $priceQuery
     to match your prices table (it looks prices up by slug).
  4. Run:  php generate_pages.php ./data-parts /var/www/getlondontransfer.co.uk/pages
  5. Point nginx/your router at the generated folders (one folder per slug
     with index.html inside), then submit the sitemap to GSC.

Notes:
  - Prices come ONLY from your database; pages without a DB match show no price.
  - route_note / distance / time are unique per page (no shared boilerplate).
  - QA done: 5,867/5,867 slugs covered, no duplicates, speeds sanity-checked.
