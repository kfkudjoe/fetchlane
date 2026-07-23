"""Orchestrate fixture server + job + pipelines."""

from __future__ import annotations

from pathlib import Path

from fetchlane.jobs import get_job, list_jobs
from fetchlane.pipelines import clean_items, write_jsonl, write_sqlite
from fetchlane.server import start_fixture_server, stop_fixture_server


def default_data_dir() -> Path:
    # writable location next to CWD product/data preferred
    return Path.cwd() / "data"


def run_job(
    job_id: str,
    *,
    data_dir: str | Path | None = None,
    write_json: bool = True,
    write_db: bool = True,
) -> list[dict]:
    job = get_job(job_id)
    httpd, base = start_fixture_server()
    try:
        raw = job.runner(base)
        items = clean_items(raw)
        out = Path(data_dir) if data_dir else default_data_dir()
        if write_json:
            write_jsonl(out / f"{job_id}.jsonl", items)
        if write_db:
            write_sqlite(out / f"{job_id}.sqlite3", items)
        return items
    finally:
        stop_fixture_server(httpd)


def run_all_jobs(**kwargs) -> dict[str, list[dict]]:
    return {j.id: run_job(j.id, **kwargs) for j in list_jobs()}
