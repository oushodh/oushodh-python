"""Manufacturers."""

from __future__ import annotations

from typing import Literal, TypedDict


class ManufacturerName(TypedDict):
    name: str
    role: Literal["division", "name"]


class ManufacturerAbout(TypedDict):
    paragraphs: list[str]
    reviewed: bool


class ManufacturerCard(TypedDict):
    """A manufacturer as lists give it. ``get_manufacturer()`` gives the rest."""

    id: int
    name: str
    medicine_type: str | None
    medicines: int
    updated_at: str


class Manufacturer(ManufacturerCard):
    names: list[ManufacturerName]
    dgda_listed: bool
    address: str | None
    licence: str | None
    licence_bio: str | None
    licence_non_bio: str | None
    licence_valid_until: str | None
    dgda_status: str | None
    website: str | None
    about: ManufacturerAbout | None


class _MedicineManufacturerRequired(TypedDict):
    id: int
    name: str


class MedicineManufacturer(_MedicineManufacturerRequired, total=False):
    """A medicine's manufacturer: ``id`` and ``name``, and the other keys only with ``expand="manufacturer"``."""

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
    items: list[ManufacturerCard]
    next: str | None
    total: int


class FullManufacturerPage(TypedDict):
    """The answer with ``view="full"``."""

    items: list[Manufacturer]
    next: str | None
    total: int
