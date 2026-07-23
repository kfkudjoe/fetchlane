"""API scrape against fixture JSON."""

from __future__ import annotations

import json
from urllib.request import Request, urlopen

from fetchlane.config import DEFAULT_USER_AGENT


def crawl_api(base_url: str) -> list[dict]:
    base = base_url if base_url.endswith("/") else base_url + "/"
    url = base + "api/items.json"
    req = Request(url, headers={"User-Agent": DEFAULT_USER_AGENT})
    with urlopen(req, timeout=5) as resp:  # noqa: S310
        data = json.loads(resp.read().decode("utf-8"))
    out = []
    for row in data:
        out.append(
            {
                "id": str(row.get("id", "")),
                "title": str(row.get("title", "")),
                "price": str(row.get("price", "")),
                "source": "api",
                "url": url,
            }
        )
    return out
