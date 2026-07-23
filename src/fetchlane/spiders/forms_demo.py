"""Form field extraction against fixture form page."""

from __future__ import annotations

from urllib.request import Request, urlopen

from fetchlane.config import DEFAULT_USER_AGENT
from fetchlane.parse import parse_form_fields, parse_title


def crawl_forms(base_url: str) -> list[dict]:
    base = base_url if base_url.endswith("/") else base_url + "/"
    url = base + "form.html"
    req = Request(url, headers={"User-Agent": DEFAULT_USER_AGENT})
    with urlopen(req, timeout=5) as resp:  # noqa: S310
        html = resp.read().decode("utf-8", errors="replace")
    fields = parse_form_fields(html)
    return [
        {
            "id": f["name"],
            "title": f"{parse_title(html)} field:{f['name']}",
            "price": f.get("type", ""),
            "source": "forms",
            "url": url,
        }
        for f in fields
    ]
