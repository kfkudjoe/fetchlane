from importlib import resources
from pathlib import Path


def fixture_root() -> Path:
    return Path(resources.files("fetchlane") / "fixtures" / "site")
