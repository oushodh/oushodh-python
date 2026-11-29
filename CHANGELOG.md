# Changelog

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
