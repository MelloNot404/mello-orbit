from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .paths import user_config_path


class PetSettings:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or user_config_path()
        self._data = self._load()

    def _load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {}
        try:
            return json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            # 配置损坏时回退默认值，避免桌宠无法启动。
            return {}

    def position(self) -> tuple[int, int] | None:
        pos = self._data.get("position")
        if not isinstance(pos, dict):
            return None
        x = pos.get("x")
        y = pos.get("y")
        if isinstance(x, int) and isinstance(y, int):
            return x, y
        return None

    def save_position(self, x: int, y: int) -> None:
        self._data["position"] = {"x": int(x), "y": int(y)}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self._data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
