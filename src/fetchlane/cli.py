"""Fetchlane CLI entrypoint."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from fetchlane import __product__, __version__
from fetchlane.crawl import run_all_jobs, run_job
from fetchlane.jobs import list_jobs
from fetchlane.pipelines import read_jsonl, read_sqlite


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="fetchlane",
        description="Fetchlane — fixture-first crawl runner",
    )
    p.add_argument("--version", action="version", version=f"{__product__} {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="List crawl jobs")

    crawl_p = sub.add_parser("crawl", help="Run a crawl job against local fixtures")
    crawl_p.add_argument("job_id", help="Job id from `fetchlane list`")
    crawl_p.add_argument("--data-dir", default="data", help="Output directory")

    exp = sub.add_parser("export", help="Print last export for a job")
    exp.add_argument("job_id", nargs="?", default="demo")
    exp.add_argument("--format", choices=["jsonl", "sqlite"], default="jsonl")
    exp.add_argument("--data-dir", default="data")

    test_p = sub.add_parser("test", help="Run all jobs offline and report counts")
    test_p.add_argument("--data-dir", default="data")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "list":
        for job in list_jobs():
            print(f"{job.id}\t{job.description}")
        return 0
    if args.cmd == "crawl":
        try:
            items = run_job(args.job_id, data_dir=args.data_dir)
        except KeyError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        print(f"crawled {len(items)} items for job={args.job_id}")
        for it in items[:5]:
            print(json.dumps(it, ensure_ascii=False))
        if len(items) > 5:
            print(f"... ({len(items) - 5} more)")
        return 0 if items else 1
    if args.cmd == "export":
        data = Path(args.data_dir)
        if args.format == "jsonl":
            items = read_jsonl(data / f"{args.job_id}.jsonl")
        else:
            items = read_sqlite(data / f"{args.job_id}.sqlite3")
        if not items:
            print(f"no export for job={args.job_id}", file=sys.stderr)
            return 1
        for it in items:
            print(json.dumps(it, ensure_ascii=False))
        return 0
    if args.cmd == "test":
        results = run_all_jobs(data_dir=args.data_dir)
        total = sum(len(v) for v in results.values())
        print(f"{len(results)} jobs · {total} items")
        for jid, items in results.items():
            print(f"{jid}\t{len(items)}")
            if not items:
                return 1
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
