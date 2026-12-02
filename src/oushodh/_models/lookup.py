"""The answer of Look up medicines."""

from __future__ import annotations

from typing import Literal, TypedDict

from .medicine import Medicine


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
