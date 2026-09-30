# SellX CMS: product fields and MCP calls

The `sellx-cms` connector exposes Payload CMS collections as tools named
`find<Collection>` / `create<Collection>` / `update<Collection>` plus the custom
`uploadMedia`. `find*` takes `where` as a **JSON string**, `limit`, `depth`, `sort`.
`update*` takes `id` and the fields to change, flattened at the top level.

## Product fields you write

| Field | Shape | Notes |
|---|---|---|
| `images` | `[{ "image": <mediaId>, "alt": "…" }]` | Full ordered list; the first is the card photo. Include kept old entries. |
| `shortDescription` | string ≤ 300 chars | Plain text, one paragraph. |
| `specs` | `[{ "key": "Processor", "value": "Intel Core Ultra 7 155H" }]` | 8–15 rows, shopper order. |
| `attributes` | `{ ram, storage, storageType, processor, graphics, screen, os }` | Drives shop filters. Match the values other products already use (check a similar product first) — a new spelling splits the filter. |
| `seo` | `{ "metaTitle", "metaDescription", "keywords" }` | keywords comma-separated. |
| `brand` | brand id (number) | From `findBrands` `{"name":{"like":"ASUS"}}`. |
| `categories` | `[categoryId, …]` | From `findCategories`; keep existing ids. |
| `warranty` | string | e.g. `1 year manufacturer warranty` — only if the record is empty. |

Do not touch `price`, `stockStatus`, `stockQty`, `sku`, `slug` or `name`; those are
the shop's own data.

### Attribute short forms

| attribute | examples |
|---|---|
| `ram` | `8GB`, `16GB`, `32GB` |
| `storage` | `256GB`, `512GB`, `1TB`, `2TB` |
| `storageType` | `SSD`, `HDD`, `SSD + HDD`, `eMMC` |
| `processor` | family only, as the shop uses today: `Intel Core i5`, `Intel Core Ultra 7`, `AMD Ryzen 7`, `Apple M4` (the exact CPU goes in `specs`) |
| `graphics` | `Integrated`, `NVIDIA RTX 3050`, `NVIDIA RTX 4050` (no memory size) |
| `screen` | `14"`, `15.6"`, `16"`, `17.3"` |
| `os` | `Windows 11 Home`, `DOS`, `macOS`, `No OS` |

## Snippet conventions (what ranks for SellX)

The product page uses `seo.metaTitle` verbatim as the browser/search title, so it
must carry the `| SellX.lk` suffix itself. Without a metaTitle the site falls back
to `<name> Price in Sri Lanka | SellX.lk`, which is the pattern to keep.

- **metaTitle** ≤ 60 chars: `ASUS Vivobook S 14 S5406 Ultra 7 Price in Sri Lanka | SellX.lk` is 63 —
  too long; drop the least defining token: `ASUS Vivobook S 14 Ultra 7 Price in Sri Lanka | SellX.lk` (56).
- **metaDescription** 140–160 chars, no price, no "best" claims you can't back:
  `ASUS Vivobook S 14 with Intel Core Ultra 7, 32GB RAM, 1TB SSD and a 14" OLED display. Genuine unit, 2-year ASUS warranty, islandwide delivery from SellX.lk.` (158)
- **keywords**: `ASUS Vivobook S 14 price in Sri Lanka, Vivobook S5406, Core Ultra 7 laptop, 32GB RAM laptop Sri Lanka, ASUS laptops Sri Lanka, OLED laptop, thin and light laptop`

Sri Lanka shoppers search `<model> price in sri lanka` more than anything else;
that phrase belongs in the title and keywords, once, naturally.

## Example calls

Find the product:
```json
findProducts { "where": "{\"name\":{\"like\":\"Vivobook S 14\"}}", "limit": 5, "depth": 1 }
```

Upload a branded photo (base64 from the `.b64` sidecar):
```json
uploadMedia { "base64": "<contents of asus-vivobook-s-14-1.b64>", "filename": "asus-vivobook-s-14-1.jpg", "alt": "ASUS Vivobook S 14 S5406 front view, cool silver" }
```
→ returns `{ "id": 1712, … }`.

Save everything:
```json
updateProducts {
  "id": 165,
  "images": [ { "image": 1712, "alt": "ASUS Vivobook S 14 S5406 front view, cool silver" },
              { "image": 1713, "alt": "ASUS Vivobook S 14 keyboard and touchpad" },
              { "image": 1307, "alt": "ASUS Vivobook S 14 (SellX studio photo)" } ],
  "shortDescription": "…",
  "specs": [ { "key": "Processor", "value": "Intel Core Ultra 7 155H" }, … ],
  "attributes": { "ram": "32GB", "storage": "1TB", "storageType": "SSD", "processor": "Intel Core Ultra 7 155H", "graphics": "Integrated", "screen": "14\"", "os": "Windows 11 Home" },
  "seo": { "metaTitle": "…", "metaDescription": "…", "keywords": "…" },
  "brand": 2,
  "categories": [1]
}
```

Verify: `https://sellx.lk/product/<slug>` (server cache refreshes within ~5 minutes).
