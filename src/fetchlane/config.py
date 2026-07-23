"""Default crawl policy — polite offline defaults."""

from __future__ import annotations

DEFAULT_USER_AGENT = "FetchlaneBot/0.1 (+https://github.com/kfkudjoe/fetchlane; fixture-only)"
DEFAULT_DOWNLOAD_DELAY = 0.0  # fixtures are local
ROBOTS_OBEY_DEFAULT = True
