from __future__ import annotations

import sqlite3
from pathlib import Path


def write_sqlite(path: str | Path, items: list[dict]) -> int:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(p)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id TEXT,
                title TEXT,
                price TEXT,
                source TEXT,
                url TEXT
            )
            """
        )
        conn.execute("DELETE FROM items")
        conn.executemany(
            "INSERT INTO items (id, title, price, source, url) VALUES (?, ?, ?, ?, ?)",
            [
                (
                    i.get("id", ""),
                    i.get("title", ""),
                    i.get("price", ""),
                    i.get("source", ""),
                    i.get("url", ""),
                )
                for i in items
            ],
        )
        conn.commit()
        return len(items)
    finally:
        conn.close()


def read_sqlite(path: str | Path) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    conn = sqlite3.connect(p)
    try:
        cur = conn.execute("SELECT id, title, price, source, url FROM items")
        return [
            {"id": r[0], "title": r[1], "price": r[2], "source": r[3], "url": r[4]}
            for r in cur.fetchall()
        ]
    finally:
        conn.close()
