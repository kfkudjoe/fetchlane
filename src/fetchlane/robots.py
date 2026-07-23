"""Minimal robots.txt check for fixture policy demos."""

from __future__ import annotations

from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser
from urllib.request import urlopen


def is_allowed(base_url: str, path: str, user_agent: str) -> bool:
    robots_url = base_url.rstrip("/") + "/robots.txt"
    rp = RobotFileParser()
    with urlopen(robots_url, timeout=2) as resp:  # noqa: S310 local fixtures only
        content = resp.read().decode("utf-8", errors="replace")
    # RobotFileParser.parse wants lines
    rp.parse(content.splitlines())
    target = base_url.rstrip("/") + "/" + path.lstrip("/")
    return rp.can_fetch(user_agent, target)
