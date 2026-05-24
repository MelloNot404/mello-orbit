from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from mellopet.paths import resource_path


@dataclass(frozen=True)
class SkinDefinition:
    skin_id: str
    display_name: str
    author: str
    root: Path
    layers: dict[str, dict[str, str]]
    states: dict[str, dict[str, list[str]]]
    scale: float = 1.0

    def layer_path(self, group: str, name: str) -> Path:
        relative = self.layers.get(group, {}).get(name, "")
        return self.root / relative

    def layers_for_state(self, state: str) -> list[Path]:
        state_layers = self.states.get(state) or self.states.get("idle") or {}
        paths: list[Path] = []
        for group in ("base", "expressions", "effects"):
            for name in state_layers.get(group, []):
                path = self.layer_path(group, name)
                if path.exists():
                    paths.append(path)
        return paths


class CharacterAssetManager:
    def __init__(self, assets_root: Path | None = None, default_skin: str = "lumo_v2") -> None:
        self.assets_root = assets_root or resource_path("assets")
        self.default_skin = default_skin

    def load_skin(self, skin_id: str | None = None) -> SkinDefinition:
        requested = skin_id or self.default_skin
        skin = self._try_load(requested)
        if skin is not None:
            return skin
        fallback = self._try_load(self.default_skin)
        if fallback is not None:
            return fallback
        packaged_root = resource_path("assets")
        if packaged_root != self.assets_root:
            packaged = CharacterAssetManager(packaged_root, self.default_skin)._try_load(
                self.default_skin
            )
            if packaged is not None:
                return packaged
        return self._built_in_fallback()

    def _try_load(self, skin_id: str) -> SkinDefinition | None:
        root = self.assets_root / "skins" / skin_id
        config_path = root / "skin.json"
        if not config_path.exists():
            return None
        try:
            data = json.loads(config_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
        if not isinstance(data, dict):
            return None
        layers = data.get("layers")
        states = data.get("states")
        if not isinstance(layers, dict) or not isinstance(states, dict):
            return None
        return SkinDefinition(
            skin_id=str(data.get("id") or skin_id),
            display_name=str(data.get("name") or skin_id),
            author=str(data.get("author") or ""),
            root=root,
            layers=self._dict_of_dicts(layers),
            states=self._states(states),
            scale=float(data.get("scale", 1.0)),
        )

    def _dict_of_dicts(self, data: dict[str, Any]) -> dict[str, dict[str, str]]:
        result: dict[str, dict[str, str]] = {}
        for group, values in data.items():
            if isinstance(values, dict):
                result[str(group)] = {str(k): str(v) for k, v in values.items()}
        return result

    def _states(self, data: dict[str, Any]) -> dict[str, dict[str, list[str]]]:
        result: dict[str, dict[str, list[str]]] = {}
        for state, groups in data.items():
            if not isinstance(groups, dict):
                continue
            state_groups: dict[str, list[str]] = {}
            for group, names in groups.items():
                if isinstance(names, list):
                    state_groups[str(group)] = [str(name) for name in names]
            result[str(state)] = state_groups
        return result

    def _built_in_fallback(self) -> SkinDefinition:
        return SkinDefinition(
            skin_id="fallback",
            display_name="Fallback",
            author="MelloPet",
            root=self.assets_root,
            layers={},
            states={},
        )
