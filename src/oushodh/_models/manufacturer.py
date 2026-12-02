"""Manufacturers."""

from __future__ import annotations

from typing import Literal, TypedDict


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
