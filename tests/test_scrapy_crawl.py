"""Drive real Scrapy spider + CrawlerProcess against local fixtures."""

from pathlib import Path

import scrapy
from scrapy.http import HtmlResponse, Request

from fetchlane.crawl import run_job
from fetchlane.jobs import list_jobs
from fetchlane.pipelines import read_jsonl
from fetchlane.spiders.scrapy_demo import FetchlaneDemoSpider, crawl_scrapy
from fetchlane.server import start_fixture_server, stop_fixture_server
from fetchlane.cli import main


def test_scrapy_dependency_importable():
    assert scrapy.__version__


def test_spider_is_scrapy_spider():
    assert issubclass(FetchlaneDemoSpider, scrapy.Spider)
    assert FetchlaneDemoSpider.name == "fetchlane_demo"


def test_spider_parse_with_html_response():
    """Unit-drive spider.parse on a real HtmlResponse (no network)."""
    html = """
    <html><head><title>Catalog</title></head><body>
      <div class="item" data-id="x"><span class="title">Widget</span><span class="price">$1</span></div>
      <a href="page1.html">detail</a>
    </body></html>
    """
    spider = FetchlaneDemoSpider(start_url="http://fixture.local/")
    req = Request("http://fixture.local/index.html")
    response = HtmlResponse(url=req.url, request=req, body=html.encode("utf-8"), encoding="utf-8")
    results = list(spider.parse(response))
    items = [r for r in results if not isinstance(r, scrapy.Request)]
    requests = [r for r in results if isinstance(r, scrapy.Request)]
    assert any(dict(i).get("title") == "Widget" for i in items)
    assert any(r.url.endswith("page1.html") for r in requests)


def test_crawl_scrapy_offline_fixture_server():
    """Full CrawlerProcess path against local fixture HTTP server."""
    httpd, base = start_fixture_server()
    try:
        items = crawl_scrapy(base)
    finally:
        stop_fixture_server(httpd)
    assert len(items) >= 2
    titles = {i.get("title", "") for i in items}
    assert any("Alpha" in t for t in titles)
    sources = {i.get("source", "") for i in items}
    assert "scrapy-list" in sources or "scrapy-detail" in sources


def test_run_job_scrapy_registered(tmp_path: Path):
    ids = {j.id for j in list_jobs()}
    assert "scrapy" in ids
    items = run_job("scrapy", data_dir=tmp_path)
    assert len(items) >= 2
    exported = read_jsonl(tmp_path / "scrapy.jsonl")
    assert len(exported) == len(items)
    assert any("Alpha" in e.get("title", "") or "Beta" in e.get("title", "") for e in exported)


def test_cli_crawl_scrapy(tmp_path: Path, capsys):
    assert main(["crawl", "scrapy", "--data-dir", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "crawled" in out
    assert "scrapy" in out or "Alpha" in out or "Beta" in out
    content = (tmp_path / "scrapy.jsonl").read_text(encoding="utf-8")
    assert content.strip()
