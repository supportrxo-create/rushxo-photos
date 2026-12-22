# London Transfer Site — Content & SEO Pack

This repo contains page content, meta data, JSON-LD schema, redirects,
sitemap and audit templates for getlondontransfer.co.uk.

## Rules
- One primary keyword per URL. One search intent per page.
- Internal links follow the funnel: info → vehicle → location → booking.
- Every commercial page has Service schema; every page with Q&As has FAQPage schema.
- LocalBusiness schema is output once sitewide.
- Sitemap contains keeper URLs only.

## Page count
89 URLs: 8 hubs, 6 vehicles, 5 airports, 10 pairs, 4 booking, 10 info,
1 family, 6 ports, 6 events, 4 rail, 3 private jet, 2 other, 24 city-to-city.

## Content file format
Each page is a JSON file in /content/<type>/ with fields:
url, page_type, primary_keyword, meta_title, meta_description, h1,
h2s (array), body_markdown (string), faqs (array of {q,a}),
internal_links (array of {anchor, url}), schema (array of strings),
redirect_from (array of strings).