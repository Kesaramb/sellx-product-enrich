# Where manufacturers keep product photos and specs

Use the manufacturer's own page; press/media kits are ideal (large, white
background, licensed for retail use). Other retailers' photos are off-limits —
they are often their own studio work.

| Brand | Product page pattern | Photos | Specs |
|---|---|---|---|
| ASUS / ROG / TUF | `asus.com/<region>/laptops/…/<model>/` and `rog.asus.com` | Gallery images in the page JSON (`…/websites/global/products/<id>/…`); `og:image` is the hero. Add `?format=png` variants when present. | `techspec` tab on the same page. |
| Lenovo / Legion / LOQ / ThinkPad | `psref.lenovo.com` (search the model code) | `p1-ofp.static.pub` / `p3-ofp.static.pub` CDN URLs in the page; `lenovo.com/p/…` galleries. | PSREF PDF/table is the authoritative spec sheet. |
| HP / Victus / OMEN | `hp.com/<cc-lang>/shop/pdp/<model>` and `support.hp.com` specs | `ssl-product-images.www8-hp.com/digmedialib/prod/img/…` | "Product specifications" on support.hp.com. |
| Dell / Alienware | `dell.com/<cc>/shop/…` | `i.dell.com/is/image/DellContent/…` (add `?fmt=png-alpha&wid=1600` for large transparent renders) | Dell spec PDFs on the same page. |
| MSI | `msi.com/Laptop/<model>` | `storage-asset.msi.com/global/picture/image/…` | "Specification" tab. |
| Acer / Predator / Nitro | `acer.com/<cc>/…/laptops/…` | `static.acer.com/up/Resource/Acer/…` | Specs tab. |
| Apple | `apple.com/<model>/specs/` | `apple.com/v/...` hero images; press images via newsroom | Specs page. |
| Samsung (tablets, monitors) | `samsung.com/<cc>/…` | `images.samsung.com/is/image/samsung/…` (`$650_519_PNG$` → change the preset for larger) | Specs section. |
| Hikvision / Ezviz / Dahua | brand site product page | Product image + spec PDF | Datasheet PDF. |
| Logitech, Razer, Corsair, HyperX | brand site | `resource.logitech.com`, `assets3.razerzone.com` … | Specs tab. |

Tips

- **Blocked sites** (403 to scripts): hikvision.com, lenovo.com storefronts,
  asus.com regional shops, notebookcheck. Lenovo's PSREF spec PDFs still embed
  2000px renders (`pdfimages -png`), and ASUS's `dlcdnwebimgs.asus.com` gallery
  CDN usually works even when the shop page doesn't. When those fail, ask the
  team member to save the images from their browser into a folder.

- The manufacturer's regional site for Sri Lanka/India often has the exact SKU that
  SellX sells (regional configs differ from the US page).
- `srcset` lists several sizes; take the largest. Strip resize parameters
  (`?w=`, `_400x`) to get the original.
- Some CDNs refuse requests without a `Referer`; pass the product page with
  `--referer` to `fetch_images.py`.
- A spec sheet PDF is fine as a source: quote the values, don't paste the layout.
