from __future__ import annotations

import os
import sys
from pathlib import Path


def project_root() -> Path:
    """返回开发环境或 PyInstaller 解包环境下的项目根目录。"""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parents[2]


def resource_path(*parts: str) -> Path:
    if getattr(sys, "frozen", False):
        # 打包后优先读取 exe 同级目录，方便用户直接替换本地 assets。
        external = Path(sys.executable).resolve().parent.joinpath(*parts)
        if external.exists():
            return external
    return project_root().joinpath(*parts)


def user_config_path() -> Path:
    base = os.environ.get("LOCALAPPDATA")
    if base:
        return Path(base) / "MelloPet" / "settings.json"
    return Path.home() / ".mellopet" / "settings.json"


def user_model_config_path() -> Path:
    base = os.environ.get("LOCALAPPDATA")
    if base:
        return Path(base) / "MelloPet" / "model_settings.json"
    return Path.home() / ".mellopet" / "model_settings.json"


def user_preferences_path() -> Path:
    base = os.environ.get("LOCALAPPDATA")
    if base:
        return Path(base) / "MelloPet" / "user_preferences.json"
    return Path.home() / ".mellopet" / "user_preferences.json"
