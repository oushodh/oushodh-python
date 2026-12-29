"""The query of each request."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

Since = str | datetime


def drop_none(params: dict[str, Any]) -> dict[str, Any]:
    return {name: value for name, value in params.items() if value is not None}


def manufacturer_params(
    limit: int | None, cursor: str | None, updated_since: Since | None, view: str | None = None
) -> dict[str, Any]:
    since = format_since(updated_since) if updated_since is not None else None

    return drop_none({"limit": limit, "cursor": cursor, "updated_since": since, "view": view})


def list_params(
    limit: int | None,
    cursor: str | None,
    updated_since: Since | None,
    q: str | None,
    generic: str | None = None,
    form: str | None = None,
    manufacturer: int | None = None,
    type: str | None = None,
    dgda_listed: bool | None = None,
    view: str | None = None,
    expand: str | None = None,
) -> dict[str, Any]:
    filters = {
        "q": q,
        "generic": generic,
        "form": form,
        "manufacturer": manufacturer,
        "type": type,
        "dgda_listed": dgda_listed,
        "expand": expand,
    }

    return {**manufacturer_params(limit, cursor, updated_since, view), **drop_none(filters)}


def format_since(value: Since) -> str:
    if isinstance(value, str):
        return value

    if value.tzinfo is None:
        raise ValueError("updated_since needs a timezone, such as datetime.now(timezone.utc)")

    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
