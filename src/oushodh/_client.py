from __future__ import annotations

import asyncio
import os
import time
from collections.abc import AsyncIterator, Iterator
from types import TracebackType
from typing import Any, Literal, cast, overload
from urllib.parse import quote

import httpx

from ._errors import OushodhError
from ._http import Since, api_error, connection_error, drop_none, list_params, manufacturer_params, retry_delay
from ._models import (
    FullManufacturerPage,
    FullPage,
    FullSearchResult,
    LookupResult,
    Manufacturer,
    ManufacturerCard,
    ManufacturerPage,
    Medicine,
    MedicineCard,
    MedicineDetail,
    MedicineType,
    Meta,
    Page,
    SearchResult,
)
from ._version import __version__

DEFAULT_BASE_URL = "https://api.oushodh.dev"
DEFAULT_TIMEOUT = 30.0
DEFAULT_MAX_RETRIES = 2

Expand = Literal["manufacturer"]
View = Literal["card", "full"]


class _BaseClient:
    def __init__(self, api_key: str | None, base_url: str, timeout: float, max_retries: int) -> None:
        key = api_key or os.environ.get("OUSHODH_API_KEY")

        if not key:
            raise OushodhError("No API key: pass api_key or set the OUSHODH_API_KEY environment variable")

        self._api_key = key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries

    def __repr__(self) -> str:
        return f"{type(self).__name__}(base_url={self.base_url!r})"

    def image_url(self, file: str) -> str:
        """The address of a picture, as ``product_image`` gives it. It needs no key."""

        return f"{self.base_url}/v1/images/{quote(file, safe='')}"

    def _url(self, path: str) -> str:
        return f"{self.base_url}{path}"

    def _headers(self, auth: bool) -> dict[str, str]:
        headers = {"User-Agent": f"oushodh-python/{__version__}"}

        if auth:
            headers["Authorization"] = f"Bearer {self._api_key}"
            headers["Accept"] = "application/json"

        return headers


class Oushodh(_BaseClient):
    """The Oushodh API client.

    ``api_key`` defaults to the ``OUSHODH_API_KEY`` environment variable. Pass ``http_client`` to use your own
    ``httpx.Client``, for example one with a mock transport in tests.
    """

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        http_client: httpx.Client | None = None,
    ) -> None:
        super().__init__(api_key, base_url, timeout, max_retries)
        self._owns_http = http_client is None
        self._http = http_client or httpx.Client()

    def __enter__(self) -> Oushodh:
        return self

    def __exit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        self.close()

    def close(self) -> None:
        if self._owns_http:
            self._http.close()

    def meta(self) -> Meta:
        return cast(Meta, self._get("/v1/meta").json())

    @overload
    def list_medicines(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        updated_since: Since | None = None,
        q: str | None = None,
        generic: str | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: Literal["card"] | None = None,
        expand: Expand | None = None,
    ) -> Page: ...

    @overload
    def list_medicines(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        updated_since: Since | None = None,
        q: str | None = None,
        generic: str | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: Literal["full"],
        expand: Expand | None = None,
    ) -> FullPage: ...

    def list_medicines(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        updated_since: Since | None = None,
        q: str | None = None,
        generic: str | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: View | None = None,
        expand: Expand | None = None,
    ) -> Page | FullPage:
        """One page of medicines: short records, or whole ones with ``view="full"`` on a paid plan."""

        params = list_params(
            limit, cursor, updated_since, q, generic, form, manufacturer, type, dgda_listed, view, expand
        )

        return cast(Page, self._get("/v1/medicines", params).json())

    @overload
    def medicines(
        self,
        *,
        limit: int | None = None,
        updated_since: Since | None = None,
        q: str | None = None,
        generic: str | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: Literal["card"] | None = None,
        expand: Expand | None = None,
    ) -> Iterator[MedicineCard]: ...

    @overload
    def medicines(
        self,
        *,
        limit: int | None = None,
        updated_since: Since | None = None,
        q: str | None = None,
        generic: str | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: Literal["full"],
        expand: Expand | None = None,
    ) -> Iterator[Medicine]: ...

    def medicines(
        self,
        *,
        limit: int | None = None,
        updated_since: Since | None = None,
        q: str | None = None,
        generic: str | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: View | None = None,
        expand: Expand | None = None,
    ) -> Iterator[MedicineCard]:
        """Every medicine, page after page to the end: short records, or whole ones with ``view="full"``."""

        cursor: str | None = None

        while True:
            params = list_params(
                limit, cursor, updated_since, q, generic, form, manufacturer, type, dgda_listed, view, expand
            )
            page = cast(Page, self._get("/v1/medicines", params).json())

            yield from page["items"]
            cursor = page["next"]

            if cursor is None:
                return

    @overload
    def search(
        self,
        q: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: Literal["card"] | None = None,
        expand: Expand | None = None,
    ) -> SearchResult: ...

    @overload
    def search(
        self,
        q: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: Literal["full"],
        expand: Expand | None = None,
    ) -> FullSearchResult: ...

    def search(
        self,
        q: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: View | None = None,
        expand: Expand | None = None,
    ) -> SearchResult | FullSearchResult:
        """The best matches first: short records, or whole ones with ``view="full"`` on a paid plan."""

        params = drop_none(
            {
                "q": q,
                "limit": limit,
                "offset": offset,
                "form": form,
                "manufacturer": manufacturer,
                "type": type,
                "dgda_listed": dgda_listed,
                "view": view,
                "expand": expand,
            }
        )

        return cast(SearchResult, self._get("/v1/medicines/search", params).json())

    def search_by_barcode(
        self,
        code: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        expand: Expand | None = None,
    ) -> FullSearchResult:
        """Find exact GTIN matches; the API validates the check digit and gives reviewed package matches only."""
        params = drop_none({"code": code, "limit": limit, "offset": offset, "expand": expand})

        return cast(FullSearchResult, self._get("/v1/medicines/barcode", params).json())

    def get_medicine(self, ref: str, *, expand: Expand | None = None) -> MedicineDetail:
        return cast(
            MedicineDetail, self._get(f"/v1/medicines/{quote(ref, safe='')}", drop_none({"expand": expand})).json()
        )

    def lookup_medicines(self, refs: list[str], *, expand: Expand | None = None) -> LookupResult:
        """Up to 10 medicines by ID, UUID or old ID, in the order sent. Each ref counts as one request."""

        params = drop_none({"expand": expand})
        response = self._request("POST", "/v1/medicines/lookup", params, json={"refs": refs})

        return cast(LookupResult, response.json())

    @overload
    def list_manufacturers(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        updated_since: Since | None = None,
        view: Literal["card"] | None = None,
    ) -> ManufacturerPage: ...

    @overload
    def list_manufacturers(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        updated_since: Since | None = None,
        view: Literal["full"],
    ) -> FullManufacturerPage: ...

    def list_manufacturers(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        updated_since: Since | None = None,
        view: View | None = None,
    ) -> ManufacturerPage | FullManufacturerPage:
        """One page of manufacturers: short records, or whole ones with ``view="full"`` on a paid plan."""

        params = manufacturer_params(limit, cursor, updated_since, view)

        return cast(ManufacturerPage, self._get("/v1/manufacturers", params).json())

    @overload
    def manufacturers(
        self,
        *,
        limit: int | None = None,
        updated_since: Since | None = None,
        view: Literal["card"] | None = None,
    ) -> Iterator[ManufacturerCard]: ...

    @overload
    def manufacturers(
        self,
        *,
        limit: int | None = None,
        updated_since: Since | None = None,
        view: Literal["full"],
    ) -> Iterator[Manufacturer]: ...

    def manufacturers(
        self,
        *,
        limit: int | None = None,
        updated_since: Since | None = None,
        view: View | None = None,
    ) -> Iterator[ManufacturerCard]:
        """Every manufacturer, page after page to the end: short records, or whole ones with ``view="full"``."""

        cursor: str | None = None

        while True:
            params = manufacturer_params(limit, cursor, updated_since, view)
            page = cast(ManufacturerPage, self._get("/v1/manufacturers", params).json())

            yield from page["items"]
            cursor = page["next"]

            if cursor is None:
                return

    def get_manufacturer(self, id: int) -> Manufacturer:
        return cast(Manufacturer, self._get(f"/v1/manufacturers/{id}").json())

    def get_image(self, file: str) -> bytes:
        return self._get(f"/v1/images/{quote(file, safe='')}", auth=False).content

    def _get(self, path: str, params: dict[str, Any] | None = None, *, auth: bool = True) -> httpx.Response:
        return self._request("GET", path, params, auth=auth)

    # Lookup is a POST that only reads, so it retries like a GET.
    def _request(
        self, method: str, path: str, params: dict[str, Any] | None = None, *, auth: bool = True, json: Any = None
    ) -> httpx.Response:
        attempt = 0

        while True:
            try:
                response = self._http.request(
                    method, self._url(path), params=params, json=json, headers=self._headers(auth), timeout=self.timeout
                )
            except httpx.TransportError as exc:
                error: OushodhError = connection_error(exc)
            else:
                if response.is_success:
                    return response

                error = api_error(response)

            delay = retry_delay(error, attempt, self.max_retries)

            if delay is None:
                raise error

            time.sleep(delay)
            attempt += 1


class AsyncOushodh(_BaseClient):
    """The async Oushodh API client. It takes the same options as ``Oushodh``, with an ``httpx.AsyncClient``."""

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        super().__init__(api_key, base_url, timeout, max_retries)
        self._owns_http = http_client is None
        self._http = http_client or httpx.AsyncClient()

    async def __aenter__(self) -> AsyncOushodh:
        return self

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        if self._owns_http:
            await self._http.aclose()

    async def meta(self) -> Meta:
        return cast(Meta, (await self._get("/v1/meta")).json())

    @overload
    async def list_medicines(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        updated_since: Since | None = None,
        q: str | None = None,
        generic: str | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: Literal["card"] | None = None,
        expand: Expand | None = None,
    ) -> Page: ...

    @overload
    async def list_medicines(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        updated_since: Since | None = None,
        q: str | None = None,
        generic: str | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: Literal["full"],
        expand: Expand | None = None,
    ) -> FullPage: ...

    async def list_medicines(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        updated_since: Since | None = None,
        q: str | None = None,
        generic: str | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: View | None = None,
        expand: Expand | None = None,
    ) -> Page | FullPage:
        """One page of medicines: short records, or whole ones with ``view="full"`` on a paid plan."""

        params = list_params(
            limit, cursor, updated_since, q, generic, form, manufacturer, type, dgda_listed, view, expand
        )

        return cast(Page, (await self._get("/v1/medicines", params)).json())

    @overload
    def medicines(
        self,
        *,
        limit: int | None = None,
        updated_since: Since | None = None,
        q: str | None = None,
        generic: str | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: Literal["card"] | None = None,
        expand: Expand | None = None,
    ) -> AsyncIterator[MedicineCard]: ...

    @overload
    def medicines(
        self,
        *,
        limit: int | None = None,
        updated_since: Since | None = None,
        q: str | None = None,
        generic: str | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: Literal["full"],
        expand: Expand | None = None,
    ) -> AsyncIterator[Medicine]: ...

    async def medicines(
        self,
        *,
        limit: int | None = None,
        updated_since: Since | None = None,
        q: str | None = None,
        generic: str | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: View | None = None,
        expand: Expand | None = None,
    ) -> AsyncIterator[MedicineCard]:
        """Every medicine, page after page to the end: short records, or whole ones with ``view="full"``."""

        cursor: str | None = None

        while True:
            params = list_params(
                limit, cursor, updated_since, q, generic, form, manufacturer, type, dgda_listed, view, expand
            )
            page = cast(Page, (await self._get("/v1/medicines", params)).json())

            for item in page["items"]:
                yield item

            cursor = page["next"]

            if cursor is None:
                return

    @overload
    async def search(
        self,
        q: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: Literal["card"] | None = None,
        expand: Expand | None = None,
    ) -> SearchResult: ...

    @overload
    async def search(
        self,
        q: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: Literal["full"],
        expand: Expand | None = None,
    ) -> FullSearchResult: ...

    async def search(
        self,
        q: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        form: str | None = None,
        manufacturer: int | None = None,
        type: MedicineType | None = None,
        dgda_listed: bool | None = None,
        view: View | None = None,
        expand: Expand | None = None,
    ) -> SearchResult | FullSearchResult:
        """The best matches first: short records, or whole ones with ``view="full"`` on a paid plan."""

        params = drop_none(
            {
                "q": q,
                "limit": limit,
                "offset": offset,
                "form": form,
                "manufacturer": manufacturer,
                "type": type,
                "dgda_listed": dgda_listed,
                "view": view,
                "expand": expand,
            }
        )

        return cast(SearchResult, (await self._get("/v1/medicines/search", params)).json())

    async def search_by_barcode(
        self,
        code: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        expand: Expand | None = None,
    ) -> FullSearchResult:
        """Find exact GTIN matches; the API validates the check digit and gives reviewed package matches only."""
        params = drop_none({"code": code, "limit": limit, "offset": offset, "expand": expand})

        return cast(FullSearchResult, (await self._get("/v1/medicines/barcode", params)).json())

    async def get_medicine(self, ref: str, *, expand: Expand | None = None) -> MedicineDetail:
        return cast(
            MedicineDetail,
            (await self._get(f"/v1/medicines/{quote(ref, safe='')}", drop_none({"expand": expand}))).json(),
        )

    async def lookup_medicines(self, refs: list[str], *, expand: Expand | None = None) -> LookupResult:
        """Up to 10 medicines by ID, UUID or old ID, in the order sent. Each ref counts as one request."""

        params = drop_none({"expand": expand})
        response = await self._request("POST", "/v1/medicines/lookup", params, json={"refs": refs})

        return cast(LookupResult, response.json())

    @overload
    async def list_manufacturers(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        updated_since: Since | None = None,
        view: Literal["card"] | None = None,
    ) -> ManufacturerPage: ...

    @overload
    async def list_manufacturers(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        updated_since: Since | None = None,
        view: Literal["full"],
    ) -> FullManufacturerPage: ...

    async def list_manufacturers(
        self,
        *,
        limit: int | None = None,
        cursor: str | None = None,
        updated_since: Since | None = None,
        view: View | None = None,
    ) -> ManufacturerPage | FullManufacturerPage:
        """One page of manufacturers: short records, or whole ones with ``view="full"`` on a paid plan."""

        params = manufacturer_params(limit, cursor, updated_since, view)

        return cast(ManufacturerPage, (await self._get("/v1/manufacturers", params)).json())

    @overload
    def manufacturers(
        self,
        *,
        limit: int | None = None,
        updated_since: Since | None = None,
        view: Literal["card"] | None = None,
    ) -> AsyncIterator[ManufacturerCard]: ...

    @overload
    def manufacturers(
        self,
        *,
        limit: int | None = None,
        updated_since: Since | None = None,
        view: Literal["full"],
    ) -> AsyncIterator[Manufacturer]: ...

    async def manufacturers(
        self,
        *,
        limit: int | None = None,
        updated_since: Since | None = None,
        view: View | None = None,
    ) -> AsyncIterator[ManufacturerCard]:
        """Every manufacturer, page after page to the end: short records, or whole ones with ``view="full"``."""

        cursor: str | None = None

        while True:
            params = manufacturer_params(limit, cursor, updated_since, view)
            page = cast(ManufacturerPage, (await self._get("/v1/manufacturers", params)).json())

            for item in page["items"]:
                yield item

            cursor = page["next"]

            if cursor is None:
                return

    async def get_manufacturer(self, id: int) -> Manufacturer:
        return cast(Manufacturer, (await self._get(f"/v1/manufacturers/{id}")).json())

    async def get_image(self, file: str) -> bytes:
        return (await self._get(f"/v1/images/{quote(file, safe='')}", auth=False)).content

    async def _get(self, path: str, params: dict[str, Any] | None = None, *, auth: bool = True) -> httpx.Response:
        return await self._request("GET", path, params, auth=auth)

    # Lookup is a POST that only reads, so it retries like a GET.
    async def _request(
        self, method: str, path: str, params: dict[str, Any] | None = None, *, auth: bool = True, json: Any = None
    ) -> httpx.Response:
        attempt = 0

        while True:
            try:
                response = await self._http.request(
                    method, self._url(path), params=params, json=json, headers=self._headers(auth), timeout=self.timeout
                )
            except httpx.TransportError as exc:
                error: OushodhError = connection_error(exc)
            else:
                if response.is_success:
                    return response

                error = api_error(response)

            delay = retry_delay(error, attempt, self.max_retries)

            if delay is None:
                raise error

            await asyncio.sleep(delay)
            attempt += 1
