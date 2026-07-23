# Fetchlane

Fixture-first crawl kit: parse helpers, crawl jobs against local fixtures, JSONL/SQLite export, and a simple CLI.

## Install

```bash
cd product
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## Quickstart (offline)

```bash
fetchlane list
fetchlane crawl demo
fetchlane export --format jsonl
fetchlane test
```

No external network is required. Jobs hit the bundled fixture site served on localhost during crawl.

## Jobs

| Job | Description |
|-----|-------------|
| `demo` | List + detail HTML crawl |
| `api` | JSON API scrape against fixture |
| `forms` | Form page extraction against fixture |

## License

MIT-style personal lab kit — not affiliated with any textbook.
