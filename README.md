# Oushodh Python SDK

The official Python client for the Oushodh API.

[![CI](https://github.com/oushodh/oushodh-python/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/oushodh/oushodh-python/actions/workflows/ci.yml)
[![Licence: MIT](https://img.shields.io/github/license/oushodh/oushodh-python)](LICENSE)
[![PyPI](https://img.shields.io/pypi/v/oushodh)](https://pypi.org/project/oushodh/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776ab)](https://www.python.org/)

## What Oushodh is

Oushodh serves Bangladesh medicine data over a REST API: brands, generics, prices and manufacturers. Make a key in the
member portal at [app.oushodh.dev](https://app.oushodh.dev), and read the docs at
[oushodh.dev/docs](https://oushodh.dev/docs).

The SDK needs Python 3.10 or newer. Its one dependency is [httpx](https://www.python-httpx.org/). It has a sync
client, `Oushodh`, and an async client, `AsyncOushodh`, and it is fully typed.

## Install

Install it from PyPI:

```sh
pip install oushodh
# or
uv add oushodh
```

## Quickstart

Sign up at [app.oushodh.dev/sign-up](https://app.oushodh.dev/sign-up) with your email or Google. A new account starts
free: one key on a test app, 300 requests a month and 10 a minute. On the API keys page, add a test app, then make a
key for it. A key starts with `oush_` and is shown once. Keep it on your server: never put it in a web page or an app.
A production app needs a plan; plans start at $5 a month ([pricing](https://oushodh.dev/pricing)).

```sh
export OUSHODH_API_KEY=oush_...
```

```python
from oushodh import Oushodh

client = Oushodh()  # reads OUSHODH_API_KEY

result = client.search("paracetamol", limit=5)

for medicine in result["items"]:
    print(medicine["id"], medicine["product_name"])

medicine = client.get_medicine("MED-012933")
unit = medicine["prices"]["unit"]

print(medicine["product_name"], unit and unit["amount"], "BDT a unit")
```

`Oushodh("oush_...")` takes the key directly. With no key and no `OUSHODH_API_KEY`, it raises an `OushodhError`.

Close the client when you are done, or use it in a `with` block. `AsyncOushodh` has the same methods: await them, and
use `async for` to page.

```python
from oushodh import AsyncOushodh

async with AsyncOushodh() as client:
    async for medicine in client.medicines(q="paracetamol"):
        print(medicine["id"])
```

| Method                                                                                                                     | Route                              | Returns                           |
| -------------------------------------------------------------------------------------------------------------------------- | ---------------------------------- | --------------------------------- |
| `meta()`                                                                                                                   | `GET /v1/meta`                     | `Meta`                            |
| `list_medicines(limit=, cursor=, updated_since=, q=, generic=, form=, manufacturer=, type=, dgda_listed=, view=, expand=)` | `GET /v1/medicines`                | `Page`                            |
| `medicines(limit=, updated_since=, q=, generic=, form=, manufacturer=, type=, dgda_listed=, view=, expand=)`               | `GET /v1/medicines`, each page     | an iterator of `MedicineCard`     |
| `search(q, limit=, offset=, form=, manufacturer=, type=, dgda_listed=, view=, expand=)`                                    | `GET /v1/medicines/search`         | `SearchResult`                    |
| `search_by_barcode(code, limit=, offset=, expand=)`                                                                        | `GET /v1/medicines/barcode`        | `FullSearchResult`                |
| `get_medicine(ref, expand=)`                                                                                               | `GET /v1/medicines/{ref}`          | `MedicineDetail`                  |
| `lookup_medicines(refs, expand=)`                                                                                          | `POST /v1/medicines/lookup`        | `LookupResult`                    |
| `list_manufacturers(limit=, cursor=, updated_since=, view=)`                                                               | `GET /v1/manufacturers`            | `ManufacturerPage`                |
| `manufacturers(limit=, updated_since=, view=)`                                                                             | `GET /v1/manufacturers`, each page | an iterator of `ManufacturerCard` |
| `get_manufacturer(id)`                                                                                                     | `GET /v1/manufacturers/{id}`       | `Manufacturer`                    |
| `image_url(file)`                                                                                                          | none                               | the picture's address             |
| `get_image(file)`                                                                                                          | `GET /v1/images/{file}`            | the picture's bytes               |

`meta()` names your account and counts the medicines your plan reads. Call it to check that a key works.

`get_medicine()` takes an ID in any profile, an old ID or a UUID. The answer always carries the medicine's current
ID, and its `monograph`.

Every model is a typed dict, so it is a plain `dict` at run time, with the API's field names. A value no source gives
is `None`. Fields the API adds later are kept in the dict.

## Short and whole records

Lists and name search give a short record for each medicine, a `MedicineCard`: `id`, `uuid`, `product_name`, `brand`,
`strength`, `dosage_form`, `generic_name`, `manufacturer`, `price`, `price_per`, `product_image` and `last_updated`.
Manufacturer lists give a `ManufacturerCard`: `id`, `name`, `medicine_type`, `medicines` and `updated_at`.

`get_medicine()`, `lookup_medicines()`, `search_by_barcode()` and `get_manufacturer()` give the whole record. On a paid
plan, `view="full"` gives whole records on lists and search too, typed as `Medicine` or `Manufacturer`:

```python
page = client.list_medicines(view="full")

for medicine in page["items"]:
    print(medicine["product_name"], medicine["prices"]["packs"])
```

A medicine's `manufacturer` holds its `id` and `name`, or is `None` when the medicine has none on record. On a paid
plan, `expand="manufacturer"` puts the whole manufacturer there. Without it, the other keys are missing: read them with
`.get()`.

## Filters

`list_medicines()` and `medicines()` take five filters besides `q`. Each is sent only when you set it, and they
combine with each other and with `q`.

- `generic`: medicines with that generic name, such as `"Paracetamol"`.
- `form`: medicines in that dosage form, such as `"Tablet"`.
- `manufacturer`: medicines of one manufacturer, by the integer ID, the `id` of a medicine's `manufacturer`.
- `type`: one of `"allopathic"`, `"homoeopathic"`, `"herbal"`, `"ayurvedic"` or `"unani"`.
- `dgda_listed`: `True` for medicines on a DGDA register, `False` for the rest.

```python
for medicine in client.medicines(generic="Paracetamol", form="Tablet", manufacturer=7):
    print(medicine["id"], medicine["product_name"])
```

`search()` takes `form`, `manufacturer`, `type` and `dgda_listed` too, with the same meaning, and `offset` to page
through the matches. `limit` is 1 to 10 (default 10) and `offset` starts at 0.

```python
page_two = client.search("napa", limit=10, offset=10, type="allopathic", dgda_listed=True)
```

A whole record has `display_brand`, the brand to show people. It is `brand` with the dosage form and strength
removed, when its own fields already state them. It is the same as `brand` when nothing needed a change.

## Looking up many medicines

`lookup_medicines()` takes 1 to 10 refs (IDs in any profile, old IDs or UUIDs) and answers one item per ref, in the
order sent. The answer leaves out the monograph: use `get_medicine()` for that. The API answers `400` for an empty
list or more than 10 refs.

```python
result = client.lookup_medicines(["MED-012933", "MED-999999"])

for item in result["items"]:
    if item["medicine"] is None:
        print(item["ref"], item["error"]["code"])  # "not_found" or "ambiguous"
    else:
        print(item["ref"], item["medicine"]["product_name"])
```

Each ref counts as one request against your minute and your month, so a batch of 10 uses 10 requests. A batch
that does not fit in what is left is refused whole.

## Manufacturers

`list_manufacturers()` returns one page (`items`, `next`, `total`) of manufacturers that have at least one medicine, in
ID order. It pages like `list_medicines()`, and `manufacturers()` follows `next` to the end. `updated_since` works as
it does for medicines. `get_manufacturer(id)` returns one, and raises a `NotFoundError` for an unknown ID.

```python
for manufacturer in client.manufacturers(limit=10):
    print(manufacturer["id"], manufacturer["name"], manufacturer["medicines"])

medicine = client.get_medicine("MED-012933")

manufacturer = medicine["manufacturer"]  # its id and name, or None

if manufacturer is not None:
    print(manufacturer["id"], manufacturer["name"])
```

`name` is the name as the DGDA register spells it. `names` lists linked divisions and other spellings, each with a
`role` of `division` or `name`. `about` is a short profile, or `None`; while its `reviewed` is `False`, no person has
checked the text.

## Search by barcode

Use `search_by_barcode` for exact GTIN lookup. Pass the digits as a string to preserve leading zeroes. The API validates the check digit and returns reviewed package matches only. `limit` is 1 to 10 (default 10), `offset` defaults to 0, and `expand` may be `manufacturer`. `expand` needs a paid plan: a free key gets `403 plan_required`.

```python
result = client.search_by_barcode("036000291452")
```

The result uses the same `items` and `total` shape as medicine search. A match identifies a product/package; it does not verify a particular pack's authenticity, batch, or expiry.

## Paging

`list_medicines()` returns one page: `items`, `next` and `total`. Pass `next` back as `cursor` for the next page.
`next` is `None` on the last page. `limit` is 1 to 10, and 10 when you leave it out. A larger number returns 10.

```python
page = client.list_medicines(limit=10)

while True:
    for medicine in page["items"]:
        ...

    if page["next"] is None:
        break

    page = client.list_medicines(limit=10, cursor=page["next"])
```

`medicines()` does the same for you. It yields every medicine and follows `next` to the end:

```python
for medicine in client.medicines(limit=10):
    print(medicine["id"], medicine["product_name"])
```

Search has no cursor. To page through every match, use `medicines(q=...)`.

## Keeping a copy in sync

Copy every medicine once, then fetch only what changed.

1. The first sync pages through every medicine and keeps the newest `last_updated`.
2. Each later sync passes that time as `updated_since` and pages to the end. It gets the medicines changed at or after
   that time, oldest change first.

```python
since = load_last_sync()  # None on the first sync

for medicine in client.medicines(limit=10, updated_since=since):
    save_medicine(medicine["uuid"], medicine)

    if since is None or medicine["last_updated"] > since:
        since = medicine["last_updated"]

save_last_sync(since)
```

- `updated_since` takes a string such as `2026-11-08T09:30:00Z`, or a `datetime` with a timezone. The client sends a
  `datetime` in UTC, to the whole second. A `datetime` with no timezone raises a `ValueError`.
- The loop saves short records. To keep whole ones, add `view="full"` on a paid plan.
- "At or after" means a change in the same second is never missed. The medicine that set the time comes back once
  more, so save by `uuid`.
- Store `uuid` as the key: it never changes. Show `id` to people.
- Medicines are never deleted and IDs are never reused, so a sync never has to remove one.

## Images

`product_image` is the address of the medicine's picture, or `None`. On a whole record, `images` lists every
picture, `product_image` first. An address under `/v1/images/` is a copy Oushodh keeps. It needs no key, so an `<img>`
tag can show it, and it never changes. Any other address belongs to the source, and it can move or be removed.

`get_image()` takes the file name, not the whole address, and sends no key:

```python
url = medicine["product_image"]

if url and url.startswith(client.image_url("")):
    jpeg = client.get_image(url.rsplit("/", 1)[-1])
```

`image_url(file)` builds the address of a file, such as
`50d858e0985ecc7f60418aaf0cc5ab587f42c2570a884095a9e8ccacd0f6545c.jpg`.

## Errors

Every error is an `OushodhError`. It has `status` (the HTTP status), `code` (the API's error code) and `message`.
Match on the class or on `code`, never on `message`: the message is for people and may change.

| Class                   | Status | `code`                                                                                                      |
| ----------------------- | ------ | ----------------------------------------------------------------------------------------------------------- |
| `BadRequestError`       | 400    | `bad_request` or `invalid_cursor`                                                                           |
| `AuthenticationError`   | 401    | `unauthorized`                                                                                              |
| `PermissionDeniedError` | 403    | `plan_expired` or `plan_required`                                                                           |
| `NotFoundError`         | 404    | `not_found`                                                                                                 |
| `OushodhError`          | 413    | `body_too_large`                                                                                            |
| `RateLimitError`        | 429    | `rate_limited`, `quota_exceeded`, `daily_page_limit`, `daily_search_limit`, `sweep_paused` or `daily_limit` |
| `InternalServerError`   | 5xx    | `internal` or `busy` (503)                                                                                  |
| `APIConnectionError`    | none   | none: the network failed                                                                                    |
| `APITimeoutError`       | none   | none: the request timed out                                                                                 |

`APITimeoutError` is an `APIConnectionError`. Both have `status` and `code` set to `None`. When an error body is not
JSON, `code` is `None` and the message is `HTTP <status>`. The key never appears in an error message.

```python
from oushodh import NotFoundError, PermissionDeniedError

try:
    medicine = client.get_medicine("MED-999999")
except NotFoundError:
    medicine = None  # No medicine has that ID.
except PermissionDeniedError as error:
    if error.code != "plan_expired":
        raise

    medicine = None  # The account has no active plan.
```

## Retries and rate limits

Your plan sets how many requests each key may make in a minute (60 a minute on Developer). It also sets how many
requests your account may make in a month. See [Rate limits](https://oushodh.dev/docs/rate-limits).

An account with no plan is on the free tier: test apps only, one key, 10 requests a minute and 300 a month for the
whole account. On a plan, a test app's keys run at 10 a minute and share the plan's monthly requests.

- Over the minute's limit, the API answers `429 rate_limited`. The `Retry-After` header says how many seconds to wait.
  The client waits that long and tries again, up to `max_retries` times. After that it raises a `RateLimitError` with
  the seconds in `retry_after`.
- The client retries only `rate_limited`. It raises a `RateLimitError` at once for `quota_exceeded`, `daily_page_limit`,
  `daily_search_limit`, `sweep_paused` and `daily_limit`, and never sleeps on them. Their `Retry-After` runs to midnight
  in Bangladesh (Asia/Dhaka) or to the end of the month, and `retry_after` holds those seconds. Stop the job and start
  again then.
- After a `5xx`, a network error or a timeout, the client backs off and tries again, up to `max_retries` times. Each
  wait is about twice the last, with a random part, and at most 8 seconds.
- The client never retries a `400`, `401`, `403`, `404` or `413`: the same request gets the same answer.

Every route only reads, so a retry is always safe. `lookup_medicines()` is a `POST`, and the client retries it like a `GET`.

## Plans

Every plan reads every medicine: lists, search, lookups by ID, images and `updated_since` sync. Plans differ in
requests a month, requests a minute per key, the number of API keys, and how many production apps the licence allows
(Developer 1, Team up to 5, Custom as agreed in writing). The portal enforces the production-app limit: an app
over it gets `403 app_limit`.

A `403 plan_expired` means the account's plan has ended, or a production app's key has no plan: the free tier runs test
apps only. The client raises a `PermissionDeniedError` with `code` `plan_expired`.

A `403 plan_required` means a free account asked for the manufacturer endpoints, `view="full"` or
`expand="manufacturer"`.

## Configuration

Pass options to the client as keyword arguments:

```python
client = Oushodh("oush_...", timeout=10.0, max_retries=3)
```

| Option        | Default                   | What it does                                                      |
| ------------- | ------------------------- | ----------------------------------------------------------------- |
| `api_key`     | `OUSHODH_API_KEY`         | Your API key.                                                     |
| `base_url`    | `https://api.oushodh.dev` | Where the API is.                                                 |
| `timeout`     | `30.0`                    | Seconds to wait for each request.                                 |
| `max_retries` | `2`                       | Retries after a `429 rate_limited`, a `5xx` or a network error.   |
| `http_client` | a new `httpx.Client`      | Your own `httpx.Client` (`httpx.AsyncClient` for `AsyncOushodh`). |

In your own tests, pass an `httpx.Client` with a mock transport, so no request leaves your machine:

```python
import httpx

transport = httpx.MockTransport(
    lambda request: httpx.Response(
        200, json={"client": "acme", "id_profile": "default", "medicines": 1, "last_import": None}
    )
)
client = Oushodh("oush_test_123", http_client=httpx.Client(transport=transport))
```

## Development

```sh
uv sync
uv run ruff check
uv run ruff format --check
uv run mypy
uv run pytest
```

The tests use `httpx.MockTransport`. They never call the API.

## Licence

MIT. Copyright Oushodh. See [LICENSE](LICENSE).
