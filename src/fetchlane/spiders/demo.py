"""Demo list+detail crawl against fixture site."""

from __future__ import annotations

from urllib.request import Request, urlopen

from fetchlane.config import DEFAULT_USER_AGENT
from fetchlane.parse import parse_items, parse_links, parse_title


def _get(url: str) -> str:
    req = Request(url, headers={"User-Agent": DEFAULT_USER_AGENT})
    with urlopen(req, timeout=5) as resp:  # noqa: S310 local fixtures only
        return resp.read().decode("utf-8", errors="replace")


def crawl_demo(base_url: str) -> list[dict]:
    base = base_url if base_url.endswith("/") else base_url + "/"
    index_html = _get(base + "index.html")
    items = parse_items(index_html)
    for it in items:
        it["source"] = "demo-list"
        it["url"] = base + "index.html"

    # follow detail pages
    links = [u for u in parse_links(index_html, base) if u.endswith("page1.html") or u.endswith("page2.html")]
    for link in links:
        html = _get(link)
        detail = parse_items(html)
        if not detail:
            detail = [{"id": "", "title": parse_title(html), "price": ""}]
        for d in detail:
            d["source"] = "demo-detail"
            d["url"] = link
            items.append(d)
    return items
