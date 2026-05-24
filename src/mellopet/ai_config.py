from __future__ import annotations

import json
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

from .paths import user_model_config_path


class AiMode(Enum):
    NONE = "none"
    LOCAL = "local"
    API = "api"


@dataclass(frozen=True)
class ModelConfig:
    mode: AiMode = AiMode.NONE
    model_name: str = ""
    base_url: str = ""
    api_key_env: str = "MELLOPET_API_KEY"


class ModelSettings:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or user_model_config_path()
        self._data = self._load()

    def _load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {}
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            # 模型配置损坏时只关闭 AI，不影响基础桌宠启动。
            return {}
        return data if isinstance(data, dict) else {}

    def model_config(self) -> ModelConfig:
        mode_value = self._data.get("mode", AiMode.NONE.value)
        try:
            mode = AiMode(mode_value)
        except ValueError:
            mode = AiMode.NONE
        return ModelConfig(
            mode=mode,
            model_name=str(self._data.get("model_name", "")),
            base_url=str(self._data.get("base_url", "")),
            api_key_env=str(self._data.get("api_key_env", "MELLOPET_API_KEY")),
        )

    def save_model_config(
        self,
        *,
        mode: AiMode,
        model_name: str = "",
        base_url: str = "",
        api_key_env: str = "MELLOPET_API_KEY",
    ) -> None:
        self._data = {
            "mode": mode.value,
            "model_name": model_name,
            "base_url": base_url,
            "api_key_env": api_key_env,
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self._data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
