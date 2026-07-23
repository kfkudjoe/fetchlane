from pathlib import Path

from fetchlane.pipelines import clean_items, read_jsonl, read_sqlite, write_jsonl, write_sqlite


def test_clean_and_roundtrip(tmp_path: Path):
    raw = [{"id": " 1 ", "title": "  Alpha  ", "price": "$1", "source": "t", "url": "u"}]
    cleaned = clean_items(raw)
    assert cleaned[0]["title"] == "Alpha"
    n = write_jsonl(tmp_path / "out.jsonl", cleaned)
    assert n == 1
    assert read_jsonl(tmp_path / "out.jsonl")[0]["title"] == "Alpha"
    write_sqlite(tmp_path / "out.db", cleaned)
    rows = read_sqlite(tmp_path / "out.db")
    assert rows[0]["id"] == "1"
