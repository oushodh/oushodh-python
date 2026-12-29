# Changelog

## 0.6.0 (29 Dec, 2026)

- **Breaking:** `list_medicines()`, `medicines()` and `search()` give a short record, `MedicineCard`, for each medicine.
  `list_manufacturers()` and `manufacturers()` give a `ManufacturerCard`.
- **Breaking:** a medicine's `manufacturer` is a `MedicineManufacturer`: `id` and `name` are always there, and every
  other key only with `expand="manufacturer"`.
- `view="full"` on those calls gives the whole `Medicine` or `Manufacturer`, on a paid plan. The pages are typed as
  `FullPage`, `FullSearchResult` and `FullManufacturerPage`.
- `expand="manufacturer"` on the medicine lists, `search()`, `get_medicine()` and `lookup_medicines()`, on a paid plan.
- `get_medicine()`, `lookup_medicines()` and `search_by_barcode()` still give whole records on every plan.
- Docs: `daily_search_limit`: a free or test key reached its searches for the day. It is not retried.
- Docs: the barcode call is in the list of methods, and the README says manufacturers.

How to upgrade: `brand`, `strength`, `dosage_form`, `price`, `price_per`, `product_image` and the IDs are on the card.
For more, call `get_medicine(uuid)`, or pass `view="full"` on a paid plan.

## 0.5.0 (21 Dec, 2026)

- `search()` takes `offset` to page through the matches, and the filters `form`, `manufacturer`, `type` and `dgda_listed`.
- `list_medicines()` and `medicines()` take `type` and `dgda_listed`.
- `Medicine["display_brand"]`: the brand to show people. The API always sends it.
- Fix: retry only `429 rate_limited`. `quota_exceeded`, `daily_page_limit`, `sweep_paused` and `daily_limit` raise at once.
- Docs: free plan is 300 requests a month, lists and search return at most 10 items, lookup takes at most 10 refs.
- Add `search_by_barcode` for exact GTIN lookup with paging and manufacturer expansion.

## 0.4.0 (2 Dec, 2026)

- API spec 1.2.0. **Breaking:** `Medicine["manufacturer"]` is now the full `Manufacturer` object, or `None` when a
  medicine has no manufacturer, not a string. Read `medicine["manufacturer"]["name"]` (check for `None` first).
- **Breaking:** `Medicine["manufacturer_id"]` is removed. Read `medicine["manufacturer"]["id"]`.
- The `manufacturer` list filter still takes the integer ID.

## 0.3.0 (2 Dec, 2026)

- API spec 1.1.0. `Medicine` has `manufacturer_id`, the ID for `get_manufacturer()`.
- `list_medicines()` and `medicines()` take `generic`, `form` and `manufacturer` filters. They are sent only when set.
- New `lookup_medicines(refs)`: up to 100 medicines by ID in one `POST /v1/medicines/lookup`, in the order sent. Each
  ref counts as one request. An item whose ref names no medicine has `medicine` `None` and an `error`.
- New `list_manufacturers()`, `manufacturers()` (pages to the end) and `get_manufacturer(id)`, with the models
  `Manufacturer`, `ManufacturerName`, `ManufacturerAbout`, `ManufacturerPage`, `LookupResult`, `LookupItem` and
  `LookupItemError`.
- The API spec no longer lists the error code `plan_limit`.

## 0.2.0 (29 Nov, 2026)

- Removed `Medicine["source_url"]`. The API no longer sends `source_url`, the page a record was read from.
- Every picture in `product_image` and `images` is one Oushodh keeps, at `/v1/images/<sha256>.<jpg|png|webp>`: a picture can now be PNG or WebP as well as JPEG. The address of a picture at its source is never given.
- `price_source` and each price's and monograph's `source` are `dgda` or `other`.

## 0.1.0 (12 Nov, 2026)

- First version of the Python SDK for the Oushodh API `/v1`.
- `Oushodh` and `AsyncOushodh` clients: `meta()`, `list_medicines()`, `medicines()` (pages to the end), `search()`,
  `get_medicine()`, `image_url()` and `get_image()`.
- Typed models for `Medicine`, `MedicineDetail`, `Monograph`, `Page`, `SearchResult` and `Meta`. Unknown fields are kept.
- Errors by family, each with `status`, `code` and `message`.
- Retries on `429 rate_limited` (honours `Retry-After`), `5xx` and network errors.
