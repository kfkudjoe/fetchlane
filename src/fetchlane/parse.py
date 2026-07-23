"""Pure HTML parse helpers (unit-testable without a network)."""

from __future__ import annotations

from urllib.parse import urljoin

from bs4 import BeautifulSoup


def parse_title(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    if soup.title and soup.title.string:
        return soup.title.string.strip()
    h1 = soup.find("h1")
    return h1.get_text(strip=True) if h1 else ""


def parse_links(html: str, base_url: str = "") -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    out: list[str] = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith("#") or href.lower().startswith("javascript:"):
            continue
        out.append(urljoin(base_url, href))
    return out


def parse_items(html: str) -> list[dict]:
    """Extract card-like items with class 'item' and data-id/title."""
    soup = BeautifulSoup(html, "lxml")
    items: list[dict] = []
    for node in soup.select(".item"):
        item_id = node.get("data-id") or node.get("id") or ""
        title_el = node.select_one(".title") or node.find(["h2", "h3", "a"])
        title = title_el.get_text(strip=True) if title_el else ""
        price_el = node.select_one(".price")
        price = price_el.get_text(strip=True) if price_el else ""
        items.append({"id": item_id, "title": title, "price": price})
    return items


def parse_form_fields(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    fields: list[dict] = []
    for inp in soup.find_all(["input", "textarea", "select"]):
        name = inp.get("name")
        if not name:
            continue
        fields.append(
            {
                "name": name,
                "type": inp.get("type", inp.name),
                "value": inp.get("value", ""),
            }
        )
    return fields


def clean_text(value: str) -> str:
    return " ".join((value or "").split())
