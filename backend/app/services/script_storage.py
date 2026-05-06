"""Store and retrieve user-supplied script source on disk."""

import re
from pathlib import Path
from uuid import uuid4

from app.core.config import get_settings


_FILENAME_PATTERN = re.compile(r"^[0-9a-f]{32}\.py$")


def save_script_source(source: str) -> str:
    storage_dir = get_settings().script_storage_dir
    storage_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}.py"
    path = storage_dir / filename
    path.write_text(source, encoding="utf-8")
    return filename


def read_script_source(filename: str) -> str:
    if not _FILENAME_PATTERN.match(filename):
        raise ValueError(f"Invalid script filename: {filename!r}")
    path = get_settings().script_storage_dir / filename
    return path.read_text(encoding="utf-8")
