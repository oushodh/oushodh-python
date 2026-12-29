"""The answers of List medicines and Search."""

from __future__ import annotations

from typing import TypedDict

from .medicine import Medicine, MedicineCard


class Page(TypedDict):
    items: list[MedicineCard]
    next: str | None
    total: int


class FullPage(TypedDict):
    """The answer with ``view="full"``."""

    items: list[Medicine]
    next: str | None
    total: int


class SearchResult(TypedDict):
    items: list[MedicineCard]
    total: int


class FullSearchResult(TypedDict):
    """The answer of a barcode search, or with ``view="full"``."""

    items: list[Medicine]
    total: int
