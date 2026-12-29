"""The API's JSON objects, as typed dicts.

Each one is a plain ``dict`` at run time, so fields the API adds later stay in it.
"""

from .lookup import LookupItem, LookupItemError, LookupResult
from .manufacturer import (
    FullManufacturerPage,
    Manufacturer,
    ManufacturerAbout,
    ManufacturerCard,
    ManufacturerName,
    ManufacturerPage,
    MedicineManufacturer,
)
from .medicine import Medicine, MedicineCard, MedicineDetail, MedicineType
from .meta import Meta
from .monograph import Monograph
from .page import FullPage, FullSearchResult, Page, SearchResult
from .prices import PackAmount, Prices, SizeAmount, StripAmount, UnitAmount, UnitPrice

__all__ = [
    "FullManufacturerPage",
    "FullPage",
    "FullSearchResult",
    "LookupItem",
    "LookupItemError",
    "LookupResult",
    "Manufacturer",
    "ManufacturerAbout",
    "ManufacturerCard",
    "ManufacturerName",
    "ManufacturerPage",
    "Medicine",
    "MedicineCard",
    "MedicineDetail",
    "MedicineManufacturer",
    "MedicineType",
    "Meta",
    "Monograph",
    "PackAmount",
    "Page",
    "Prices",
    "SearchResult",
    "SizeAmount",
    "StripAmount",
    "UnitAmount",
    "UnitPrice",
]
