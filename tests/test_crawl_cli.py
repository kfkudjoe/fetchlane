"""Drive real crawl path and CLI against local fixtures (no external network)."""

import json
import subprocess
import sys
from pathlib import Path

from fetchlane import __product__
from fetchlane.cli import main
from fetchlane.crawl import run_job
from fetchlane.jobs import list_jobs
from fetchlane.pipelines import read_jsonl


def test_product_identity():
    assert __product__ == "fetchlane"


def test_jobs_registered():
    ids = {j.id for j in list_jobs()}
    assert {"demo", "api", "forms"}.issubset(ids)


def test_run_job_demo_offline(tmp_path: Path):
    items = run_job("demo", data_dir=tmp_path)
    assert len(items) >= 2
    titles = {i["title"] for i in items}
    assert any("Alpha" in t for t in titles)
    exported = read_jsonl(tmp_path / "demo.jsonl")
    assert len(exported) == len(items)
    assert exported[0]["title"]


def test_run_job_api_offline(tmp_path: Path):
    items = run_job("api", data_dir=tmp_path)
    assert len(items) == 2
    assert items[0]["source"] == "api"
    assert "API" in items[0]["title"]


def test_run_job_forms_offline(tmp_path: Path):
    items = run_job("forms", data_dir=tmp_path)
    names = {i["id"] for i in items}
    assert "username" in names
    assert "password" in names


def test_cli_list_crawl_export(tmp_path: Path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "demo" in out
    assert main(["crawl", "demo", "--data-dir", str(tmp_path / "data")]) == 0
    out2 = capsys.readouterr().out
    assert "crawled" in out2
    assert main(["export", "demo", "--data-dir", str(tmp_path / "data")]) == 0
    out3 = capsys.readouterr().out
    # non-empty export content
    lines = [ln for ln in out3.strip().splitlines() if ln.strip()]
    assert lines
    parsed = json.loads(lines[0])
    assert parsed.get("title")


def test_cli_subprocess_module_entry(tmp_path: Path):
    r = subprocess.run(
        [sys.executable, "-m", "fetchlane", "list"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0
    assert "demo" in r.stdout
    r2 = subprocess.run(
        [sys.executable, "-m", "fetchlane", "crawl", "demo", "--data-dir", str(tmp_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r2.returncode == 0
    assert "crawled" in r2.stdout
    assert Path(tmp_path / "demo.jsonl").exists()
    content = Path(tmp_path / "demo.jsonl").read_text(encoding="utf-8")
    assert "Alpha" in content or "Beta" in content
