"""One medicine, as lists, search and Get a medicine answer it."""

from __future__ import annotations

from typing import Literal, TypedDict

from .manufacturer import MedicineManufacturer
from .monograph import Monograph
from .prices import Prices, UnitPrice

MedicineType = Literal["allopathic", "homoeopathic", "herbal", "ayurvedic", "unani"]


class MedicineCard(TypedDict):
    """A medicine as lists and name search give it. ``get_medicine()`` gives the rest."""

    id: str
    uuid: str
    product_name: str
    brand: str
    strength: str | None
    dosage_form: str | None
    generic_name: str | None
    manufacturer: MedicineManufacturer | None
    price: float | None  # MRP in BDT of what ``price_per`` names. Both are ``None`` with a price for each size.
    price_per: str | None
    product_image: str | None
    last_updated: str


class Medicine(MedicineCard):
    display_brand: str
    category: str | None
    images: list[str]
    unit: str | None
    size: str | None
    price_source: str | None
    unit_prices: list[UnitPrice]
    prices: Prices
    description_en: str | None
    description_bn: str | None
    dgda_listed: bool
    medicine_type: MedicineType | None


class MedicineDetail(Medicine):
    monograph: Monograph | None
