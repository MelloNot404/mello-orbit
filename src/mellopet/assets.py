from __future__ import annotations

import re
from pathlib import Path

from .paths import resource_path


def _frame_sort_key(path: Path) -> tuple[int, str]:
    match = re.search(r"pet_(\d+)\.png$", path.name, re.IGNORECASE)
    if match:
        return int(match.group(1)), path.name.lower()
    return 9999, path.name.lower()


def assets_dir() -> Path:
    return resource_path("assets")


def find_pet_frames(directory: Path | None = None) -> list[Path]:
    root = directory or assets_dir()
    numbered = sorted(root.glob("pet_*.png"), key=_frame_sort_key)
    if numbered:
        return numbered
    return sorted(root.glob("*.png"), key=lambda path: path.name.lower())
