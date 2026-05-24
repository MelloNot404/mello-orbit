from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from mellopet.paths import user_preferences_path


@dataclass
class UserPreferences:
    current_skin: str = "lumo_v2"
    quiet_mode: bool = False
    animation_enabled: bool = True
    animation_intensity: float = 1.0
    bubble_style: str = "encouraging"
    interaction_counts: dict[str, int] = field(default_factory=dict)
    last_used_at: str = ""
    study: dict[str, Any] = field(
        default_factory=lambda: {"total_focus_minutes": 0, "streak_days": 0}
    )


class PreferenceService:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or user_preferences_path()
        self._preferences = self._load()

    def _load(self) -> UserPreferences:
        if not self.path.exists():
            return UserPreferences()
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return UserPreferences()
        if not isinstance(data, dict):
            return UserPreferences()
        prefs = UserPreferences()
        for key in asdict(prefs):
            if key in data:
                setattr(prefs, key, data[key])
        return prefs

    def preferences(self) -> UserPreferences:
        return self._preferences

    def save(self) -> None:
        self._preferences.last_used_at = datetime.now().isoformat(timespec="seconds")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(asdict(self._preferences), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def set_quiet_mode(self, enabled: bool) -> None:
        self._preferences.quiet_mode = enabled
        self.save()

    def set_skin(self, skin_id: str) -> None:
        self._preferences.current_skin = skin_id or "lumo_v2"
        self.save()

    def record_interaction(self, name: str) -> None:
        counts = dict(self._preferences.interaction_counts)
        counts[name] = counts.get(name, 0) + 1
        self._preferences.interaction_counts = counts
        self.save()

    def reset(self) -> None:
        self._preferences = UserPreferences()
        self.save()
