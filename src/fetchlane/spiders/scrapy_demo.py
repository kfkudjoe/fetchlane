"""Scrapy crawl path — real Spider + CrawlerProcess against fixture base URL.

CrawlerProcess is run in a **fresh subprocess** so the Twisted reactor can start
cleanly on every job (ReactorNotRestartable otherwise).
"""

from __future__ import annotations

import json
import subprocess
import sys
from typing import Any
from urllib.parse import urljoin

import scrapy
from scrapy import signals
from scrapy.crawler import CrawlerProcess
from scrapy.http import Response

from fetchlane.config import DEFAULT_USER_AGENT
from fetchlane.parse import parse_items

SCRAPY_SPIDER_NAME = "fetchlane_demo"
SCRAPY_START_PATH = "index.html"


class FetchlaneItem(scrapy.Item):
    id = scrapy.Field()
    title = scrapy.Field()
    price = scrapy.Field()
    source = scrapy.Field()
    url = scrapy.Field()


class FetchlaneDemoSpider(scrapy.Spider):
    """List + detail crawl over the local fixture catalog."""

    name = SCRAPY_SPIDER_NAME
    custom_settings = {
        "ROBOTSTXT_OBEY": True,
        "USER_AGENT": DEFAULT_USER_AGENT,
        "DOWNLOAD_DELAY": 0,
        "LOG_ENABLED": False,
        "TELNETCONSOLE_ENABLED": False,
        "COOKIES_ENABLED": False,
        "REQUEST_FINGERPRINTER_IMPLEMENTATION": "2.7",
    }

    def __init__(self, start_url: str | None = None, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        if not start_url:
            raise ValueError("start_url is required (fixture base URL)")
        base = start_url if start_url.endswith("/") else start_url + "/"
        self.start_urls = [urljoin(base, SCRAPY_START_PATH)]
        self.base_url = base

    def parse(self, response: Response):
        for raw in parse_items(response.text):
            yield FetchlaneItem(
                id=raw.get("id", ""),
                title=raw.get("title", ""),
                price=raw.get("price", ""),
                source="scrapy-list",
                url=response.url,
            )
        for href in response.css("a::attr(href)").getall():
            if href.endswith("page1.html") or href.endswith("page2.html"):
                yield response.follow(href, callback=self.parse_detail)

    def parse_detail(self, response: Response):
        items = parse_items(response.text)
        if not items:
            title = (response.css("title::text").get() or "").strip()
            items = [{"id": "", "title": title, "price": ""}]
        for raw in items:
            yield FetchlaneItem(
                id=raw.get("id", ""),
                title=raw.get("title", ""),
                price=raw.get("price", ""),
                source="scrapy-detail",
                url=response.url,
            )


def scrapy_settings_snippet() -> dict:
    return {
        "ROBOTSTXT_OBEY": True,
        "USER_AGENT": DEFAULT_USER_AGENT,
        "DOWNLOAD_DELAY": 0,
        "LOG_ENABLED": False,
        "TELNETCONSOLE_ENABLED": False,
        "COOKIES_ENABLED": False,
        "REQUEST_FINGERPRINTER_IMPLEMENTATION": "2.7",
    }


def crawl_scrapy_inprocess(base_url: str) -> list[dict]:
    """Run Spider via CrawlerProcess in **this** process (once per process)."""
    collected: list[dict] = []

    def _on_item(item, response, spider):  # noqa: ANN001, ARG001
        collected.append(dict(item))

    process = CrawlerProcess(settings=scrapy_settings_snippet(), install_root_handler=False)
    crawler = process.create_crawler(FetchlaneDemoSpider)
    crawler.signals.connect(_on_item, signal=signals.item_scraped)
    process.crawl(crawler, start_url=base_url)
    process.start()
    return collected


def crawl_scrapy(base_url: str) -> list[dict]:
    """Public entry: Scrapy crawl in a fresh interpreter (restartable)."""
    r = subprocess.run(
        [sys.executable, "-m", "fetchlane.spiders.scrapy_demo", base_url],
        capture_output=True,
        text=True,
        check=False,
    )
    if r.returncode != 0:
        raise RuntimeError(
            f"scrapy crawl failed (rc={r.returncode}): {r.stderr[-2000:] or r.stdout[-2000:]}"
        )
    # last non-empty line is JSON payload
    lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
    if not lines:
        raise RuntimeError(f"scrapy crawl produced no stdout; stderr={r.stderr[-1000:]}")
    return json.loads(lines[-1])


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        print("usage: python -m fetchlane.spiders.scrapy_demo <base_url>", file=sys.stderr)
        return 2
    items = crawl_scrapy_inprocess(args[0])
    print(json.dumps(items, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
