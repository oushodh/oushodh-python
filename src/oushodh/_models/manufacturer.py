"""Manufacturers, and the answer of Look up medicines."""

from __future__ import annotations

from typing import Literal, TypedDict

from .medicine import Medicine


class ManufacturerName(TypedDict):
    name: str
    role: Literal["division", "name"]


class ManufacturerAbout(TypedDict):
    paragraphs: list[str]
    reviewed: bool


class Manufacturer(TypedDict):
    id: int
    name: str
    names: list[ManufacturerName]
    dgda_listed: bool
    address: str | None
    licence: str | None
    licence_bio: str | None
    licence_non_bio: str | None
    licence_valid_until: str | None
    dgda_status: str | None
    medicine_type: str | None
    website: str | None
    about: ManufacturerAbout | None
    medicines: int
    updated_at: str


class ManufacturerPage(TypedDict):
    items: list[Manufacturer]
    next: str | None
    total: int


class LookupItemError(TypedDict):
    code: Literal["not_found", "ambiguous"]
    message: str


class _LookupItemRequired(TypedDict):
    ref: str
    medicine: Medicine | None


class LookupItem(_LookupItemRequired, total=False):
    error: LookupItemError  # Only when ``medicine`` is ``None``.


class LookupResult(TypedDict):
    items: list[LookupItem]
