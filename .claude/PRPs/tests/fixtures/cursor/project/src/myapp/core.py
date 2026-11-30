import os
from pathlib import Path

from myapp.utils import read_text


def cache_dir() -> Path:
    return Path(os.environ.get("MYAPP_CACHE_DIR", ".myapp-cache"))


def count_words(path: Path) -> int:
    return len(read_text(path).split())
