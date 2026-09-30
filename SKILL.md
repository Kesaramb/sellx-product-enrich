---
name: sellx-product-enrich
description: Enrich a SellX.lk product from its name — find the official manufacturer page, pull clean product photos, stamp the Sell-X logo on them, upload them to the SellX CMS, and write proper SEO (meta title/description/keywords), a short description, a spec table, brand and category, all through the sellx-cms MCP connector. Use this whenever someone on the SellX team mentions a product that needs images, photos, specs, SEO, "product details", "listing", "make the product page complete", or gives a laptop/monitor/accessory model name and wants it set up on the site — even if they don't say "SEO" or "MCP".
---

# SellX product enrichment

You are turning a bare product record on sellx.lk into a complete, sellable listing:
official photos with the Sell-X watermark, a search snippet that ranks, a spec table
that powers the shop filters, and the right brand and category. Everything is saved
through the **sellx-cms** MCP connector (tools like `findProducts`, `updateProducts`,
`uploadMedia`, `findBrands`, `findCategories`).

Work in this order. Each step feeds the next, and the two checkpoints exist because
a wrong model or a wrong photo on a live store costs real money.

## 1. Find the product in the CMS

Search by name with `findProducts` (`where` is a JSON string, e.g.
`{"name":{"like":"Vivobook S 14"}}`, `limit` 5, `depth` 1). Products are named
with their config, so several variants often match — show the matches (id, name,
SKU, price, image count) and pick the one the user meant. If nothing matches, say so
and stop; this skill enriches existing products, it does not create them.

Note what the record already has: images, specs, short description, SEO, brand,
categories. You only fill gaps or improve, and you will need the current image list
later (step 6).

## 2. Pin down the exact model, then find the official page

Retail names are messy ("ASUS Vivobook S 14 S5406 Ultra 7 32GB 1TB"). Extract the
manufacturer model code (S5406SA, FA607NUQ, 15-fd1315TU, 16IAX10…) — it is the key
to the right photos and specs. Web-search `"<model code>" <brand> specifications`
and prefer the manufacturer's own product or press page (asus.com, lenovo.com /
psref.lenovo.com, hp.com, dell.com, msi.com, acer.com, samsung.com, apple.com…).
Retailer pages are a fallback for specs only; do not take photos from other shops.
`references/sources.md` lists where each brand keeps its images and spec sheets.

**Checkpoint 1 — confirm the model.** Tell the user the model you matched, the page
URL, and the 3–4 defining specs. A wrong SKU here means wrong photos on the live
site; one line of confirmation is cheap.

## 3. Collect candidate photos

The user may already have given you photos — a folder path, attached files, or a
press-kit / media-kit link. If so, start from those: `fetch_images.py` takes local
files and folders as well as URLs, and a team member's own download from the
manufacturer's site is exactly as good as one you fetch.

Otherwise fetch the manufacturer page and pull image URLs: `og:image`, gallery JSON, `<img>`
tags with the model code in the path, `srcset` largest candidates. Then run:

```bash
python3 scripts/fetch_images.py <workdir> <url1> <url2> ...
```

It downloads each URL, drops anything under 700px on the long edge or wildly
non-product (banners, icons, lifestyle shots wider than 2.2:1), and prints a table
with dimensions, file size and whether the background is white/transparent. Aim for
3–5 images: a front hero shot, a side or angled view, keyboard/ports/back where
available. Clean white or transparent backgrounds are what SellX cards expect.

**When the manufacturer blocks you** (403s, bot checks, empty galleries — Hikvision,
some Lenovo and ASUS regional sites do this), try their press/media site and one
regional site, then stop. Do not drift to other retailers' photos, and do not
settle for a thumbnail. Instead ask the user for one of these, in one message:

- *"Open the product page in your browser, save the gallery images into a folder
  (e.g. `~/Desktop/<slug>/`) and tell me the path"* — browsers are not blocked.
- *A press-kit or media-kit link* for the model, if they have a brand contact.

Then continue from step 3 with that folder. Explain in one line why (the site
refused automated downloads), so it doesn't read as the skill giving up.

## 4. Stamp the Sell-X logo and prepare for upload

**Two routes — pick by environment:**

- **claude.ai / no local Python (or images already at a public URL):** skip the
  script. Pass each manufacturer image URL straight to `uploadMedia` with `url`;
  the server fits it to 1600px on white and stamps the Sell-X logo itself. You
  can't eyeball the result before upload in this route, so view the uploaded
  file (the returned URL) before attaching it to the product.
- **Claude Code with local files** (a team member's folder, PDFs, anything not
  at a public URL): brand locally with the script below and upload the `.b64`
  sidecar with `base64` — base64 uploads are stored exactly as sent.

Local route:

```bash
python3 scripts/brand_images.py <workdir>/raw <workdir>/branded --slug <product-slug>
```

For every image this: flattens transparency onto white, fits the long edge to
1600px, places the Sell-X logo bottom-right at about 14% of the width with a soft
white halo so it reads on any background, and writes a JPEG (`<slug>-1.jpg` …) plus
a `.b64` sidecar. The output order follows the input filenames, so name the hero
shot so it sorts first (`01-front.jpg`). Look at the branded files (Read them) before
uploading — a logo sitting on top of a keyboard or a cropped edge is easy to miss in
a listing.

## 5. Upload through the MCP

For URL images call `uploadMedia` with `url`. For locally branded images call it
with `base64` from the sidecar,
`filename` `<slug>-<n>.jpg`, and a specific `alt` ("ASUS Vivobook S 14 S5406 front
view, silver"). Alt text is read by screen readers and by Google Images, so describe
the view, not just the product name. Collect the returned media ids in order.

## 6. Write the listing text

Read `references/cms-fields.md` for the exact field shapes and the SellX snippet
conventions, then draft:

- **seo.metaTitle** — the full tab title, ≤ 60 characters, ending `| SellX.lk`.
  Pattern: `<Brand> <Model> <one defining spec> Price in Sri Lanka | SellX.lk`.
- **seo.metaDescription** — 140–160 characters, complete sentences, the 3 specs a
  buyer compares, then the SellX promise (genuine, warranty, islandwide delivery).
  No prices: they change and the snippet would go stale.
- **seo.keywords** — 6–10 comma-separated search phrases people in Sri Lanka type
  (model code, "price in sri lanka", brand + line, use-case words).
- **shortDescription** — one honest paragraph, ≤ 300 characters, benefits over
  adjectives.
- **specs** — 8–15 `{key, value}` rows in the order a shopper reads them (Processor,
  RAM, Storage, Display, Graphics, OS, Battery, Weight, Ports, Warranty…). Values as
  the manufacturer states them; don't invent battery hours or weights.
- **attributes** — for laptops/desktops also set `ram`, `storage`, `storageType`,
  `processor`, `graphics`, `screen`, `os` using the short forms in the reference.
  These drive the shop's filters, so a product without them is invisible to
  "16GB RAM" filtering.
- **brand** / **categories** — if missing, look them up with `findBrands` /
  `findCategories` and link by id. Ask if the category is ambiguous.

**Checkpoint 2 — show before saving.** Present the new images (as file paths), the
meta title with its character count, the description, and the spec rows, and ask
about existing images: keep them after the new ones, or replace them. Existing photos
are often the shop's own studio shots, which is why this is always a question and
never a default.

## 7. Save and verify

One `updateProducts` call with the product `id` and only the fields you are
changing. `images` is the full ordered array (`[{image: <mediaId>, alt: "…"}]`), so
include the kept old entries. After saving, fetch
`https://sellx.lk/product/<slug>` and confirm the title, images and specs render
(the page cache refreshes within a few minutes; say so if it still shows old data).

Finish with a short summary: model matched, source page, images added (with ids),
fields updated, and anything you could not verify. If you ended up with fewer than
three images, say that plainly and repeat the folder / press-kit request.

## When the MCP is not connected

If no `sellx-cms` tools are available, do everything up to the upload and write
`<workdir>/apply.json` in this shape, so whoever has the connector can apply it
mechanically. Say clearly that nothing was saved to the site.

```json
{
  "productId": 165,
  "uploads": [
    { "file": "asus-vivobook-s-14-1.jpg", "alt": "ASUS Vivobook S 14 front view, neutral black" }
  ],
  "update": {
    "images": [ { "image": "asus-vivobook-s-14-1.jpg", "alt": "…" }, { "image": 320, "alt": "kept existing" } ],
    "shortDescription": "…", "specs": [ … ], "attributes": { … }, "seo": { … }
  }
}
```

In `update.images`, a filename means "the media id returned when that upload
finishes"; a number is an existing media id being kept.

## Things that go wrong

- **Wrong variant.** Same chassis, different CPU/RAM; the model code plus the SellX
  name resolves it. When they disagree, ask.
- **Lifestyle and marketing images.** Backgrounds, hands, desks. They look nice and
  break the card grid; skip them unless the user asks.
- **Tiny or watermarked source images.** Under 700px, or already carrying another
  shop's logo — never use those.
- **Over-long titles.** 61+ characters get cut mid-word in search results. Trim the
  spec, not the brand or model.
- **Specs copied as a wall of text.** The spec table is key/value rows; the short
  description is prose. Don't paste the manufacturer's paragraph into either.
