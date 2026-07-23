"""Job registry for Fetchlane crawl targets."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from fetchlane.spiders.api_demo import crawl_api
from fetchlane.spiders.demo import crawl_demo
from fetchlane.spiders.forms_demo import crawl_forms
from fetchlane.spiders.scrapy_demo import crawl_scrapy


CrawlFn = Callable[[str], list[dict]]


@dataclass(frozen=True)
class Job:
    id: str
    description: str
    runner: CrawlFn


JOBS: dict[str, Job] = {
    "demo": Job("demo", "List + detail HTML crawl (fixtures)", crawl_demo),
    "api": Job("api", "JSON API scrape (fixtures)", crawl_api),
    "forms": Job("forms", "Form field extraction (fixtures)", crawl_forms),
    "scrapy": Job("scrapy", "Scrapy Spider crawl (fixtures)", crawl_scrapy),
}


def list_jobs() -> list[Job]:
    return [JOBS[k] for k in sorted(JOBS)]


def get_job(job_id: str) -> Job:
    if job_id not in JOBS:
        raise KeyError(f"unknown job: {job_id}")
    return JOBS[job_id]
