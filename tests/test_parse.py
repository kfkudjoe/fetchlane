"""Unit tests for pure parse helpers (real shipped functions)."""

from fetchlane.parse import clean_text, parse_form_fields, parse_items, parse_links, parse_title


SAMPLE = """
<html><head><title>  Shop  </title></head>
<body>
  <a href="page1.html">One</a>
  <a href="#top">skip</a>
  <div class="item" data-id="x1"><span class="title">Gadget</span><span class="price">$9</span></div>
</body></html>
"""


def test_parse_title():
    assert parse_title(SAMPLE) == "Shop"


def test_parse_links_absolute():
    links = parse_links(SAMPLE, "http://127.0.0.1:9/")
    assert "http://127.0.0.1:9/page1.html" in links
    assert all("#" not in u for u in links)


def test_parse_items():
    items = parse_items(SAMPLE)
    assert len(items) == 1
    assert items[0]["id"] == "x1"
    assert items[0]["title"] == "Gadget"
    assert items[0]["price"] == "$9"


def test_parse_form_fields():
    html = '<form><input name="user" type="text"/><input type="submit"/></form>'
    fields = parse_form_fields(html)
    assert any(f["name"] == "user" for f in fields)


def test_clean_text():
    assert clean_text("  a   b\n c ") == "a b c"
