"""Item models as plain dicts with normalize helpers."""

from __future__ import annotations

from fetchlane.parse import clean_text


def normalize_item(raw: dict) -> dict:
    return {
        "id": clean_text(str(raw.get("id", ""))),
        "title": clean_text(str(raw.get("title", ""))),
        "price": clean_text(str(raw.get("price", ""))),
        "source": clean_text(str(raw.get("source", ""))),
        "url": clean_text(str(raw.get("url", ""))),
    }
