from __future__ import annotations

from fetchlane.items import normalize_item


def clean_items(items: list[dict]) -> list[dict]:
    cleaned = [normalize_item(i) for i in items]
    # drop empties
    return [i for i in cleaned if i.get("title") or i.get("id")]
